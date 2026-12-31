"""食堂里的人。来打饭的四位，和站在旁边数肉的仓鼠经理。
每位分三层：body 身子（柜台后头）、head 头（mood 0 满心欢喜 … 4 心死，每位泄气的地方不一样）、arms 两只手和托盘（压在台面上）。
兔子掉耳朵，犀牛的角软下去，企鹅把脖子缩没了，蜗牛的眼睛垂到盘子边上。脸都朝右边那只勺子。"""
from .board import *


def brow(k, x0, x1, y, tip, m="wood", l=2, w=2): k.line([(x0, y + tip), (x1, y)], m, l, w)


def mouth(k, x, y, w, m, dark="wine", teeth=False):
    """m 0..1：张着嘴笑 → 合上 → 抿平 → 往下撇。"""
    if m < .2: k.poly([(x, y), (x + w, y - 1), (x + w * .78, y + 7), (x + w * .28, y + 7)], dark, 1.6); k.poly([(x + w * .3, y + 4), (x + w * .74, y + 4), (x + w * .66, y + 7), (x + w * .36, y + 7)], "pink", 5)
    elif m < .45: k.line([(x, y), (x + w * .3, y + 3), (x + w * .72, y + 3), (x + w, y - 1)], dark, 1.6, 2)
    elif m < .7: k.line([(x + 1, y + 2), (x + w - 1, y + 1)], dark, 1.6, 2)
    else: k.line([(x, y + 5), (x + w * .3, y + 1), (x + w * .7, y + 1), (x + w, y + 4)], dark, 1.6, 2)


def eyes(k, m, look, *each):
    """each：(x, y, rx, ry, 眼眶材料, 眼眶亮度)。心越凉，眼皮越往下。"""
    for x, y, rx, ry, sk, l in each: ry -= m * 1.2; k.put(k.disc(x, y, rx + 1.6, ry + 1.6), sk, l); k.eye(x, y, rx, ry, (look, -.3 + .75 * m), .04 if m <= .3 else .1 + .40 * m, low=.12 if m < .2 else 0, pr=min(3.1 - .5 * m, rx * .62))


def tear(k, x, y): k.vol(k.blob([(x, y - 5), (x + 3.6, y + 1), (x, y + 5), (x - 3.4, y + 1)]), "glass", 6, 11, 4)


def sleeves(k, m, lo, hi, hand, hl=3.4, hh=9.4, cuff=("cloth", 6, 10.6), r=8.6, top=160):
    k.under(k.box(24, 190, 138, 206), 6, 4, -1.2); k.vol(k.area([(20, 194), (142, 194), (136, 203), (26, 203)]), "stone", 4, 9.6, 5, 3); k.rect(20, 192, 142, 195, "stone", 10)
    for s_ in (-1, 1):
        x = 80 + s_ * 54; k.limb([(80 + s_ * 40, top), (x + s_ * 6, (top + 192) / 2), (x, 191)], r, r * .75, m, lo, hi)
        if cuff: k.vol(k.disc(x - s_ * 4, 187, 7.4, 4), *cuff, 4)
        k.vol(k.disc(x - s_ * 2, 194, 7, 5.6), hand, hl, hh, 5); k.line([(x - s_ * 4, 196), (x - s_ * 3, 199)], hand, hl)


# ---------------------------------------------------------------- 兔子女仆

def hare_body(k):
    k.vol(k.blob([(40, 160), (54, 146), (80, 142), (106, 148), (120, 166), (126, 215), (32, 215)]), "stone", 1.4, 5.6, 16, 4); k.vol(k.blob([(62, 150), (96, 150), (102, 178), (106, 215), (54, 215), (58, 178)]), "cloth", 5, 9.6, 12, 6, .5)
    for x0, x1 in ((72, 70), (86, 88)): k.poly([(x0, 158), (x0 + 3, 158), (x1 + 3, 214), (x1 - 1, 214)], "cloth", 6)
    for s_ in (-1, 1): k.vol(k.blob([(79 + s_ * 2, 146), (79 + s_ * 19, 139), (79 + s_ * 22, 151), (79 + s_ * 10, 157)]), "cloth", 6, 10.6, 5, 3)
    k.vol(k.disc(79, 150, 4, 3.4), "wine", 3, 7, 4)


def hare_head(k, mood, look):
    from .canteen import hare_face
    k.vol(k.blob([(68, 122), (92, 122), (91, 146), (68, 146)]), "skin", 2.6, 6, 8, 2); hare_face(k, mood, (look, -.3))


def hare_arms(k): sleeves(k, "stone", 1.2, 6, "skin")


# ---------------------------------------------------------------- 犀牛保安：角会软

def rhino_body(k):
    k.vol(k.blob([(22, 168), (36, 142), (66, 134), (98, 136), (124, 150), (136, 176), (138, 215), (20, 215)]), "stone", 1.2, 6, 20, 14); k.vol(k.blob([(56, 132), (100, 132), (104, 146), (78, 154), (54, 146)]), "stone", 1, 4.6, 7, 3)
    k.shade(k.path([(80, 152), (79, 214)], 2), -1.6)
    for y in (162, 178): k.vol(k.disc(70, y, 3.2, 3.2), "gold", 4, 11, 3); k.vol(k.disc(90, y, 3.2, 3.2), "gold", 4, 11, 3)
    for s_, x in ((-1, 40), (1, 118)): k.vol(k.blob([(x - 15, 150), (x, 143), (x + 15, 150), (x + 13, 157), (x - 14, 157)]), "gold", 3, 9.4, 5, 5); [k.limb([(x - 10 + q * 6.6, 156), (x - 10 + q * 6.6, 163)], 2, 1.6, "gold", 3, 9) for q in range(4)]


def rhino_head(k, mood, look):
    m = mood / 4; x, y = 74, 108 + 7 * m
    for s_, bx in ((1, x + 13), (-1, x - 21)):                                          # 圆筒耳朵，往两边倒
        a = math.radians(-90 + s_ * (14 + 86 * m)); tip = (bx + 19 * math.cos(a), y - 24 + 19 * math.sin(a)); k.limb([(bx, y - 22), ((bx + tip[0]) / 2, (y - 24 + tip[1]) / 2), tip], 6.6, 5, "grey", 2.4, 8); k.limb([(bx + 1, y - 25), ((bx + tip[0]) / 2 + 1, (y - 24 + tip[1]) / 2)], 3.2, 2.2, "pink", 2, 5.4)
    k.vol(k.blob([(x - 30, y + 2), (x - 26, y - 20), (x - 4, y - 28), (x + 16, y - 20), (x + 26, y - 4), (x + 42, y + 4), (x + 46, y + 18), (x + 34, y + 29), (x + 8, y + 32), (x - 20, y + 26)]), "grey", 2, 9, 17, 9, .5)
    for p in ([(x - 27, y + 14), (x - 12, y + 22), (x + 4, y + 24)], [(x - 22, y + 21), (x - 8, y + 28), (x + 6, y + 29)], [(x + 22, y - 5), (x + 27, y + 2), (x + 27, y + 9)]): k.shade(k.path(cur(p, False, 5), 2), -1.4, only="grey"); k.shade(k.path([(a + 1, b + 2) for a, b in cur(p, False, 5)], 1), .9, only="grey")
    k.vol(k.disc(x + 38, y + 9, 3, 2.4), "grey", .6, 2, 2)
    # 角：立得笔直 → 软下来搭在鼻子上
    ln = lambda b, r0, a0, a1, n: k.limb([b, (b[0] + n * .42 * math.cos(a0), b[1] + n * .42 * math.sin(a0)), (b[0] + n * .42 * math.cos(a0) + n * .36 * math.cos((a0 + a1) / 2), b[1] + n * .42 * math.sin(a0) + n * .36 * math.sin((a0 + a1) / 2)), (b[0] + n * .42 * math.cos(a0) + n * .36 * math.cos((a0 + a1) / 2) + n * .28 * math.cos(a1), b[1] + n * .42 * math.sin(a0) + n * .36 * math.sin((a0 + a1) / 2) + n * .28 * math.sin(a1))], r0, 1.7, "cloth", 4.6, 10.6)
    R = math.radians; e = m ** 1.2; ln((x + 20, y - 8), 5.4, R(-82 + 40 * e), R(-70 + 150 * e), 20); ln((x + 35, y + 2), 7.4, R(-74 + 40 * e), R(-86 + 186 * e), 42)
    mouth(k, x + 20, y + 20, 20, m)
    eyes(k, m, look, (x - 4, y - 8, 5.6, 6.4, "grey", 3), (x + 14, y - 9, 4.6, 6, "grey", 3)); brow(k, x - 11, x + 1, y - 17 - 2 * (1 - m), 5 * m - 1, "grey", 1.4, 3); brow(k, x + 20, x + 10, y - 17 - 2 * (1 - m), 5 * m - 1, "grey", 1.4, 3)
    if m > .85: tear(k, x - 6, y + 6)
    # 大盖帽
    t = 6 * m; T = lambda p: turn(p, t - 4, 0, 0, x - 5, y - 24); k.vol(k.area(cur(T([(-21, -2), (-26, -14), (-8, -20), (12, -18), (23, -10), (18, -1)]), True, 5)), "stone", 1.4, 6.4, 7, 6); k.vol(k.area(T([(-20, -5), (18, -5), (19, 2), (-20, 2)])), "stone", 1, 3.6, 3, 2); k.limb(T([(-19, 2), (0, 4), (14, 3), (24, 6)]), 2.6, 2.4, "cloth", .6, 5); k.vol(k.disc(*T([(3, -8)])[0], 4, 4), "gold", 4, 11, 3)


def rhino_arms(k): sleeves(k, "stone", 1.2, 6.2, "grey", 3, 9, ("gold", 4, 9.6), 11, 158)


# ---------------------------------------------------------------- 企鹅跑腿：脖子一截截缩没了

def bird_body(k):
    k.vol(k.blob([(36, 178), (44, 154), (62, 142), (96, 142), (114, 154), (124, 180), (126, 215), (32, 215)]), "shoe", 2.4, 7.6, 20, 4); k.vol(k.blob([(58, 152), (100, 152), (108, 176), (110, 215), (50, 215), (52, 176)]), "cloth", 6, 10.4, 16, 6, .4)
    k.limb([(48, 152), (76, 176), (110, 200)], 3, 3, "wood", 2.4, 7); k.vol(k.area([(92, 184), (122, 186), (122, 210), (92, 208)]), "wood", 2.4, 7.4, 5, 4)      # 斜挎的邮包


def bird_head(k, mood, look):
    m = mood / 4; x, y = 80, 92 + 34 * m
    k.vol(k.blob([(x - 19, y + 6), (x + 17, y + 6), (x + 24, 158), (x - 27, 158)]), "shoe", 2.4, 7.4, 13, 5); k.vol(k.blob([(x - 4, y + 12), (x + 15, y + 12), (x + 20, 158), (x - 6, 158)]), "cloth", 6, 10, 8, 3)
    k.vol(k.blob([(66, 146), (100, 144), (106, 152), (96, 160), (70, 160), (60, 154)]), "wine", 2.4, 7.6, 6, 6); k.vol(k.blob([(64, 154), (74, 156), (70, 178), (60, 176)]), "wine", 2, 6.6, 5, 7)     # 围巾
    k.vol(k.blob([(x - 23, y + 2), (x - 19, y - 17), (x - 1, y - 25), (x + 17, y - 18), (x + 23, y - 2), (x + 17, y + 14), (x - 2, y + 19), (x - 18, y + 14)]), "shoe", 2.6, 7.8, 15, 8, .5)
    k.vol(k.blob([(x - 7, y - 10), (x + 5, y - 15), (x + 18, y - 10), (x + 21, y + 1), (x + 13, y + 13), (x - 2, y + 13), (x - 10, y + 3)]), "cloth", 6, 10.4, 9, 2, .3)
    # 嘴：张着等 → 合上 → 往下耷拉
    o = max(0, 8 * (1 - m * 3)); dr = 7 * m
    if o: k.poly([(x + 10, y + 1), (x + 38, y - 1), (x + 34, y + 3 + o), (x + 10, y + 7)], "wine", 1.8)
    k.vol(k.area([(x + 9, y + 3), (x + 24, y + 4 + o * .4), (x + 36, y + 3 + o + dr), (x + 22, y + 8 + o * .7 + dr * .4), (x + 9, y + 8)]), "gold", 2.4, 6.6, 3, 2); k.vol(k.area([(x + 8, y - 3), (x + 20, y - 5), (x + 43, y + 1 + dr), (x + 22, y + 4 + dr * .3), (x + 8, y + 4)]), "gold", 4, 10, 4, 3)
    eyes(k, m, look, (x - 1, y - 6, 5.4, 6.6, "cloth", 5), (x + 14, y - 7, 4.2, 6, "cloth", 5)); brow(k, x - 8, x + 3, y - 15 - 2 * (1 - m), 5 * m - 1, "cloth", 2, 2); brow(k, x + 19, x + 11, y - 15 - 2 * (1 - m), 5 * m - 1, "cloth", 2, 2)
    if m > .85: tear(k, x - 2, y + 7)
    T = lambda p: turn(p, -6 + 12 * m, 0, 0, x - 3, y - 19); k.vol(k.area(cur(T([(-17, 1), (-17, -10), (-4, -15), (12, -12), (17, 0)]), True, 5)), "wood", 2, 7.4, 7, 4); k.limb(T([(-18, 1), (0, 3), (17, 1), (27, 4)]), 2.6, 2.4, "wood", 1, 6); k.vol(k.disc(*T([(2, -7)])[0], 3.4, 3.4), "gold", 4, 10.6, 3)


def bird_arms(k): sleeves(k, "shoe", 2.4, 7.4, "shoe", 3, 8, None, 9.4, 160)


# ---------------------------------------------------------------- 蜗牛会计：眼睛垂到盘子边上

def snail_body(k):
    s = k.disc(42, 150, 36, 38); k.vol(s, "copper", 2, 8.6, 18, 8, .4)                                       # 背上那只壳，三圈
    for n, (r0, dx, dy) in enumerate(((27, 1, 1), (18, 2, 2), (9, 3, 3))): a = k.disc(42 + dx, 150 + dy, r0, r0 * 1.05); k.shade(a & ~k.disc(42 + dx + 1.4, 150 + dy + 2, r0, r0 * 1.05), -2.4); k.shade(a & ~k.disc(42 + dx - 1.6, 150 + dy - 2, r0, r0 * 1.05), 1.0); k.shade(a, .35)
    k.vol(k.blob([(48, 172), (58, 150), (78, 144), (100, 148), (114, 166), (120, 215), (44, 215)]), "wine", 1.6, 6.2, 16, 4); k.vol(k.blob([(72, 148), (98, 148), (100, 180), (92, 215), (76, 215), (70, 180)]), "cloth", 5, 9.8, 10, 6, .4)
    for s_, x in ((-1, 70), (1, 100)): k.vol(k.area([(x - 5, 147), (x + 5, 147), (x + s_ * 6 + 5, 178), (x - s_ * 3, 200), (x + s_ * 5 - 6, 178)]), "wine", 3, 8, 4, 5)
    k.vol(k.area([(83, 154), (89, 154), (92, 184), (86, 192), (80, 184)]), "stone", 2, 6.4, 3, 3); k.vol(k.disc(86, 153, 4, 3.6), "stone", 3, 8, 3)


def snail_head(k, mood, look):
    m = mood / 4; x, y = 86, 116 + 5 * m
    for back in (1, 0):                                                                 # 眼柄：直着 → 打弯 → 挂下来
        s_ = 1 if back else -1; a0 = math.radians(-90 + (15 if back else -9) + 24 * m * s_); a1 = math.radians(-90 + (7 if back else -4) + (168 if back else 176) * m ** 1.25 * s_); b = (x + (9 if back else -4), y - 12); n = 25
        p1 = (b[0] + n * math.cos(a0), b[1] + n * math.sin(a0)); a2 = (a0 + a1) / 2; p2 = (p1[0] + 15 * math.cos(a2), p1[1] + 15 * math.sin(a2)); e = (p2[0] + 15 * math.cos(a1), p2[1] + 15 * math.sin(a1)); k.limb([b, p1, p2, e], 5, 3.4, "skin", 2.4 if back else 3.4, 8 if back else 9.6)
        ex, ey = e; k.vol(k.disc(ex, ey, 9.6, 9.6), "skin", 3, 8.4, 7, 3); k.eye(ex + 1, ey, 7.4, 7.6 - m, (look, -.3 + .7 * m), .04 if m < .3 else .1 + .36 * m, ("gold", 10.4), pr=3.2)
        if m > .85 and not back: tear(k, ex, ey + 13)
    k.vol(k.blob([(x - 15, 158), (x - 18, y + 12), (x - 17, y - 6), (x - 5, y - 18), (x + 12, y - 17), (x + 25, y - 7), (x + 31, y + 6), (x + 24, y + 17), (x + 13, y + 22), (x + 12, 158)]), "skin", 2.8, 9.4, 15, 8, .45)
    k.shade(k.blob([(x - 12, y + 24), (x + 10, y + 24), (x + 11, 158), (x - 12, 158)]), -1.2, only="skin"); k.vol(k.blob([(x - 18, 145), (x + 14, 145), (x + 17, 155), (x - 2, 158), (x - 21, 154)]), "cloth", 6, 10.6, 5, 3)
    mouth(k, x + 9, y + 9, 17, m)
    for q in (0, 1): k.limb([(x + 26, y + 2 + q * 8), (x + 35, y + 1 + q * 10 + 5 * m), (x + 37, y - 3 + q * 15 + 10 * m)], 2.6, 1.8, "skin", 4, 9.4)       # 嘴边两根短须


def snail_arms(k): sleeves(k, "wine", 1.6, 6.6, "skin", 3.4, 9.4)


WHO = {"hare": (hare_body, hare_head, hare_arms), "rhino": (rhino_body, rhino_head, rhino_arms), "penguin": (bird_body, bird_head, bird_arms), "snail": (snail_body, snail_head, snail_arms)}


# ---------------------------------------------------------------- 仓鼠经理

BX, BY = 414, 150


def boss_body(k):
    x, y = BX, BY
    k.vol(k.blob([(x - 34, 190), (x - 26, 172), (x, 166), (x + 28, 172), (x + 42, 190), (x + 46, 216), (x - 38, 216)]), "wine", 1.6, 6.4, 15, 3); k.vol(k.blob([(x - 18, 172), (x + 8, 170), (x + 12, 216), (x - 22, 216)]), "cloth", 4.6, 9, 9, 7); k.poly([(x - 7, 176), (x + 3, 176), (x + 1, 200), (x - 3, 205), (x - 7, 200)], "stone", 3); k.poly([(x - 7, 176), (x - 3, 176), (x - 4, 203), (x - 7, 200)], "stone", 5.4)
    for q in ((x - 20, 172, x - 14, 200), (x + 10, 170, x + 16, 202)): k.poly([(q[0] - 3, q[1]), (q[0] + 7, q[1]), (q[2] + 2, q[3])], "wine", 7 if q[0] < x else 3)
    k.line([(x + 16, 192), (x + 22, 198), (x + 32, 196), (x + 38, 190)], "gold", 8.6, 2)


def boss_head(k, puff, mood=0, chew=0):
    """puff 0..8 腮帮塞了多少。mood 0 数着，1 皱眉，2 满意。chew 0/1 嚼。腮帮鼓起来，眼镜被顶歪，嘴挤成一个点。"""
    x, y = BX, BY; p = puff / 8; j = 1.0 if chew else 0.0; far = 11 + 11 * p + j * .8; near = 15 + 17 * p - j * .8
    for ex, ey, r in ((x - 20, y - 27, 8), (x + 23, y - 27, 9.4)): k.vol(k.disc(ex, ey, r, r * 1.05), "ham", 2, 7.4, 6, 4); k.vol(k.disc(ex + .6, ey + 1.6, r * .6, r * .66), "pink", 2.6, 7, 4, 2)
    k.vol(k.blob([(x - 30, y + 4), (x - 28, y - 15), (x - 14, y - 27), (x + 6, y - 30), (x + 24, y - 23), (x + 33, y - 7), (x + 33, y + 12), (x + 20, y + 24), (x - 8, y + 25), (x - 25, y + 18)]), "ham", 2.6, 8.8, 17, 5, .5)
    k.poly([(x - 9, y - 28), (x - 1, y - 29), (x + 1, y - 12), (x - 7, y - 11)], "ham", 4)                    # 头顶那道深色
    # 腮帮：两只越来越大的口袋，近的那只能把肩膀盖住
    fx, fy = x - 27 - 9 * p, y + 9 + 3 * p; a = k.disc(fx, fy, far, far * .94 + j); k.under(a, 2, 4, -1.3); k.vol(a, "ham", 3.4, 9.8, max(8, far * .75), 7, .35)
    nx, ny = x + 11 + 5 * p, y + 11 + 4 * p; a = k.disc(nx, ny, near, near * .92 + j); k.under(a, 3, 4, -1.4); k.vol(a, "ham", 3.4, 10.2, near * .72, 9, .35)
    for cx, cy, r in ((fx, fy, far), (nx, ny, near)): k.put(k.disc(cx - r * .1, cy + r * .28, r * .74, r * .56) & (k.m == kit.M["ham"]), "cloth", np.clip(k.l + 1.2, 5, 10.6)); k.shade(k.disc(cx, cy, r, r) & ~k.disc(cx - r * .16, cy - r * .2, r * 1.0, r * 1.0), -1.1, only=("cloth", "ham"))
    if p > .3:                                                                            # 里头有棱有角的，一看就是方块肉
        for cx, cy, r, s_ in ((fx, fy, far, 1), (nx, ny, near, -1)):
            for dx, dy, w in ((-.30, -.24, .36), (.30, .14, .32))[: 1 + (p > .6)]:
                at = lambda u, v: (cx + (dx + u * w) * r, cy + (dy + v * w) * r); on = k.disc(cx, cy, r * .9, r * .84); k.shade(k.area([at(-1, .1), at(-.1, -.9), at(.9, -.2), at(.1, .5)]) & on, .9, only=("cloth", "ham")); k.shade(k.area([at(.1, .5), at(.9, -.2), at(.8, .7), at(.1, 1.1)]) & on, -.9, only=("cloth", "ham"))
    # 鼻子和嘴夹在当中
    mx, my = x - 14 - 3 * p, y + 6 + 1 * p; k.vol(k.blob([(mx - 9, my - 1), (mx, my - 7), (mx + 9, my - 1), (mx + 7, my + 8), (mx, my + 11), (mx - 7, my + 8)]), "cloth", 6, 10.6, 6, 3); k.vol(k.blob([(mx - 4, my - 5), (mx + 3, my - 5), (mx, my)]), "pink", 3.4, 9, 3)
    if mood == 1: k.poly([(mx - 2, my + 4), (mx + 2, my + 4), (mx + 1, my + 7 + j), (mx - 1, my + 7 + j)], "wine", 1.4)
    else: k.line([(mx - 4 + 2 * p, my + 4), (mx, my + 6 + j), (mx + 4 - 2 * p, my + 4)], "wine", 1.4)
    k.poly([(mx - 2, my + 7 + j), (mx + 2, my + 7 + j), (mx + 2, my + 10 + j), (mx - 2, my + 10 + j)], "cloth", 11)                         # 两颗小门牙
    for s_, q in ((-1, 0), (-1, 5), (1, 0), (1, 5)): k.line([(mx + s_ * 8, my + 2 + q * .5), (mx + s_ * 21, my - 1 + q)], "cloth", 4)
    ey = y - 9 - 4 * p; tl = 3 * p
    for ex, rr, d in ((x - 23, 8, tl), (x + 1, 9.6, -tl)):
        yy = ey + d; k.vol(k.disc(ex, yy, rr + 2, rr + 2), "gold", 4, 10, 3); k.oval(ex, yy, rr, rr, "glass", 4.4)
        if mood == 2: k.put(k.disc(ex, yy + 3, rr * .62, rr * .56) & ~k.disc(ex, yy + 5.4, rr * .66, rr * .56), "cloth", 0)
        else: k.poly([(ex - rr * .5, yy + 2), (ex + rr * .5, yy + 2), (ex + rr * .34, yy + 5), (ex - rr * .34, yy + 5)], "stone", 9); k.put(k.disc(ex - 1, yy - .4, 2.6 if mood else 3.4, 2.2) & k.disc(ex, yy, rr, rr), "meat", 7); k.poly([(ex - rr * .7, yy - 3), (ex - rr * .1, yy - rr * .86), (ex + rr * .1, yy - rr * .8), (ex - rr * .6, yy - 1)], "glass", 10)
    k.line([(x - 13, ey), (x - 9, ey - 1)], "gold", 8, 2); k.line([(x + 12, ey - tl), (x + 30, ey - 3)], "gold", 5, 2)
    if mood == 1: k.line([(x - 31, ey - 13), (x - 17, ey - 9)], "wood", 1, 3); k.line([(x - 7, ey - 11), (x + 9, ey - 15)], "wood", 1, 3)
    hy = y - 23 - 2 * p; k.vol(k.blob([(x - 22, hy - 1), (x + 24, hy + 1), (x + 28, hy + 5), (x - 25, hy + 4)]), "stone", 2.4, 7, 3); k.vol(k.blob([(x - 14, hy - 1), (x - 12, hy - 15), (x + 3, hy - 19), (x + 16, hy - 13), (x + 18, hy + 1)]), "stone", 1.6, 7, 9, 6); k.poly([(x - 14, hy - 2), (x - 13, hy - 6), (x + 18, hy - 5), (x + 18, hy)], "wine", 5)


def boss_book(k):
    x = BX; k.under(k.box(x - 4, 192, x + 34, 218), 4, 4); k.vol(k.area([(x - 8, 194), (x + 30, 190), (x + 34, 214), (x - 4, 218)]), "wine", 3, 7.4, 4, 9); k.poly([(x - 4, 197), (x + 27, 193.6), (x + 30, 210), (x - 1, 213.6)], "cloth", 9); [k.line([(x + 1, 201 + q * 4), (x + 22 - q * 4, 198.6 + q * 4)], "cloth", 4) for q in range(3)]
    k.vol(k.disc(x + 34, 204, 8, 7), "pink", 4, 9.4, 6); [k.limb([(x + 30, 200 + q * 4), (x + 22, 200 + q * 4)], 2.4, 1.8, "pink", 4, 10) for q in range(3)]


def boss_arm(k, point):
    x = BX; px, py = x - 36 - 14 * point, 194 - 26 * point; k.limb([(x - 28, 188), (x - 42, 204), (px, py + 8)], 8.6, 7, "wine", 1.6, 7); k.vol(k.disc(px, py + 5, 7, 4.6), "cloth", 6, 10.6, 4); k.vol(k.disc(px, py, 7.6, 6.6), "pink", 4, 9.8, 6)
    for q in range(3): ln = (13 if q == 0 else 7) if point > .4 else 7; k.limb([(px - 4, py - 4 + q * 4), (px - ln, py - 5 - 5 * point * (q == 0) + q * 4.4)], 2.6, 2.0, "pink", 4, 10)
