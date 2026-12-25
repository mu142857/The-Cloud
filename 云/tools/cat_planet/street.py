"""猫娘宝宝星球 · 街道概念图（480×270，一屏）。

    python3 tools/cat_planet/street.py [输出目录]

身份色（提议，等作者定）：奶白 + 明黄，设备发青色的光。
造型特征：所有东西都是放大的猫用品，圆、鼓、有缝线；科技只在缝里露一条青光。
从远到近：天 → 远山和炮口 → 远处的窝 → 猫爬架公寓 / 带耳朵的拱顶窝 / 纸箱屋 → 路 → 前景。
"""
import sys
from pathlib import Path
import numpy as np
from catkit import *
import folk

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / 'art' / 'cat_planet' / '_concept'
G = 228                                                 # 路面

SKY_T, SKY_B = oklch(.80, .075, 208), oklch(.95, .05, 92)
YEL = ramp((.40, .075, 42), (.50, .10, 56), (.60, .12, 68), (.70, .135, 80), (.79, .145, 90), (.87, .13, 97), (.93, .095, 101))
CRM = ramp((.47, .05, 345), (.57, .048, 12), (.67, .046, 42), (.76, .045, 64), (.85, .042, 82), (.92, .036, 92), (.965, .022, 96))
CYN = ramp((.42, .07, 232), (.55, .09, 218), (.69, .11, 203), (.82, .105, 193), (.92, .065, 188))
ROPE = ramp((.38, .05, 30), (.47, .06, 46), (.57, .07, 60), (.67, .075, 70), (.76, .07, 78), (.84, .06, 84))
CARD = ramp((.36, .05, 35), (.46, .065, 52), (.56, .078, 64), (.66, .085, 72), (.75, .082, 78), (.83, .07, 84))
DARK = ramp((.20, .035, 320), (.26, .045, 332), (.33, .055, 345), (.41, .065, 5), (.50, .075, 25))
MET = ramp((.27, .03, 262), (.35, .036, 250), (.45, .04, 238), (.57, .04, 226), (.70, .035, 214), (.82, .03, 205))
PINK = ramp((.48, .10, 8), (.60, .12, 16), (.71, .115, 24), (.81, .085, 34), (.89, .055, 48))
GRD = ramp((.50, .04, 350), (.58, .042, 20), (.66, .044, 45), (.74, .045, 62), (.81, .045, 76), (.87, .04, 85), (.92, .035, 92))
GRN = ramp((.36, .07, 172), (.46, .09, 160), (.58, .11, 148), (.70, .12, 136), (.80, .11, 126))
HORIZ = np.array(SKY_B, float)


def sky(c):
    t = np.clip(YY / 215 + .02 * noise(90, 3, 9), 0, 1)
    t = np.floor(t * 11) / 11
    a, b = np.array(SKY_T, float), np.array(SKY_B, float)
    c.a[:] = (a + (b - a) * t[..., None] ** .85).round().astype(np.uint8)
    cl = ramp((.86, .04, 320), (.93, .035, 60), (.975, .02, 95))
    r = np.random.default_rng(5)
    for cx, cy, w in ((70, 40, 46), (212, 22, 38), (330, 58, 60), (452, 96, 34), (120, 92, 30)):
        m = np.zeros((H, W), bool)
        for k in range(7):
            x = cx + (k - 3) * w / 7 + r.uniform(-2, 2); rr = r.uniform(3, 6.5) * (1 - abs(k - 3) / 5)
            m |= ell(x - rr * 1.6, cy - rr, x + rr * 1.6, cy + rr)
        m &= YY <= cy + 1
        m |= rect(cx - w / 2, cy, cx + w / 2, cy + 1)
        c.put(m, cl, 1 + (YY < cy - 2) * 1.)
        c.put(m & (YY >= cy), cl, 0)


def far(c):
    # 远山：两道缓坡，像趴着的背脊
    for k, (y0, amp, cell, seed, col) in enumerate(((176, 16, 90, 11, (.86, .05, 150)), (192, 12, 60, 12, (.80, .06, 160)))):
        top = y0 + amp * noise(cell, seed)[0] + 3 * noise(17, seed + 1)[0]
        m = YY >= top[None, :]
        R = fade(ramp((col[0] - .05, col[1], col[2] + 20), col, (col[0] + .05, col[1] - .01, col[2] - 20)), HORIZ, .35 - .15 * k)
        c.put(m, R, 1 + (YY - top[None, :] < 3) * 1. - (patches(30, 20 + k, 12) > .45) * 1.)
    # 炮口：从镇子后面斜着伸出来，淡淡的
    R = fade(MET, HORIZ, .52)
    ax, ay, bx, by = 318, 214, 406, 66
    L = np.hypot(bx - ax, by - ay); ux, uy = (bx - ax) / L, (by - ay) / L
    s = (XX - ax) * ux + (YY - ay) * uy; t = -(XX - ax) * uy + (YY - ay) * ux        # s 沿炮身，t 横向（正 = 右下）
    hw = 15 - 3.5 * s / L
    body = (s > -20) & (s < L) & (np.abs(t) < hw)
    c.put(body, R, 3.2 - 2.4 * t / hw + .5 * (patches(22, 31) > .5))
    for s0, w_, ex in ((L - 9, 9, 4), (L * .62, 5, 2.5), (L * .30, 6, 3)):           # 箍
        m = (s > s0) & (s < s0 + w_) & (np.abs(t) < hw + ex)
        c.put(m, R, 3.6 - 2.6 * t / (hw + ex) + (s - s0 < 1.5) * 1.)
    c.put((s >= L - 1) & (s < L + 1.5) & (np.abs(t) < hw - 2.5), R, 0)                 # 炮口里
    # 刚打出去的一个：亮点 + 一小串烟圈
    r = np.random.default_rng(9)
    smoke = ramp((.88, .03, 300), (.95, .025, 80), (.985, .012, 95))
    for k, (d, rr) in enumerate(((10, 7), (22, 5.5), (33, 4), (43, 3), (52, 2))):
        x, y = bx + ux * d + r.uniform(-2, 2), by + uy * d + r.uniform(-1.5, 1.5)
        m = ell(x - rr * 1.25, y - rr, x + rr * 1.25, y + rr)
        c.put(m, smoke, 1 + relief(m, 3) * 1.6)
    px, py = bx + ux * 74, by + uy * 74
    c.glow(px, py, (5, 3), CYN[4], (.35, .6))
    c.flat(rect(px - 1, py - 1, px, py), oklch(.985, .03, 100))
    c.flat(line([(px - ux * 3, py - uy * 3), (px - ux * 9, py - uy * 9)], 1), oklch(.95, .04, 190))


def far_town(c):
    """远处一排窝：比主层淡两档，只有轮廓和一两个洞口。"""
    Y = fade(YEL, HORIZ, .50); Cc = fade(CRM, HORIZ, .45); D = fade(DARK, HORIZ, .55)
    for x, w, h, ears in ((148, 44, 34, 1), (300, 34, 26, 1), (346, 52, 40, 0), (438, 40, 30, 1), (8, 30, 24, 1)):
        base = 214
        m = ell(x, base - h, x + w, base + h) & (YY < base)
        if ears:
            for ex in (x + w * .24, x + w * .76):
                m |= poly([(ex - 5, base - h * .78), (ex, base - h - 5), (ex + 5, base - h * .78)])
        c.put(m, Y if ears else Cc, 3.4 + 1.6 * relief(m, 9) + .6 * (patches(14, x) > .5))
        d = ell(x + w * .36, base - h * .5, x + w * .64, base + 4) & (YY < base)
        c.put(d, D, 2)


def ground(c):
    m = YY >= G
    lv = 5.1 - (YY - G) / 15 + .7 * (patches(40, 41, 9) > .3) - .7 * (patches(36, 43, 8) > .5)
    c.put(m, GRD, lv)
    # 石板缝：短、断、不等距
    r = np.random.default_rng(21)
    for y in (G + 7, G + 16, G + 28):
        x = r.uniform(0, 30)
        while x < W:
            w_ = r.uniform(18, 46)
            if r.random() < .7:
                seg = rect(x, y, x + w_ * r.uniform(.4, .9), y)
                c.shade(seg, .86)
            if r.random() < .5:
                c.shade(rect(x, y - r.integers(5, 9), x, y), .88)
            x += w_
    # 梅花垫：路上压出来的几块爪印石
    for x, y in ((92, G + 12), (286, G + 22), (404, G + 10)):
        pad = ell(x - 6, y - 2, x + 6, y + 4)
        for dx in (-7, -2.5, 2.5, 7):
            pad |= ell(x + dx - 2, y - 6 + abs(dx) * .35, x + dx + 2, y - 3 + abs(dx) * .35)
        c.shade(pad, .90)
        c.lit(edge(pad, 0, -1), GRD[6], .5)
    c.lit(rect(0, G, W, G) & (noise(13, 8) > -.5), GRD[6], .7)                  # 路沿受光


def plush(c, m, R, base, depth=10, amp=2.2, seed=1, cell=22):
    c.put(m, R, base + amp * relief(m, depth) + .75 * (patches(cell, seed) > .35) - .75 * (patches(cell, seed + 50) > .55))


def sisal(c, x0, x1, y0, y1, seed=0):
    """麻绳柱子：一圈圈斜着缠，圆柱明暗。"""
    m = rect(x0, y0, x1, y1)
    u = (XX - x0) / max(1, x1 - x0)
    lv = 4.2 - 3.4 * u + 1.0 * (u < .18) - .0
    coil = ((YY + (XX - x0) * .45) % 4) < 1
    c.put(m, ROPE, lv - coil * 1. + .6 * (noise(5, 70 + seed, 9) > .4))


def cat_tree(c):
    """猫爬架公寓：比一屏还高，往上出画。"""
    sisal(c, 28, 40, -5, G, 1)
    sisal(c, 96, 107, -5, G, 2)
    sisal(c, 62, 71, 118, G, 3)
    # 斜着搭的抓板，从路面上到一层
    plank = poly([(108, 177), (115, 177), (152, G), (143, G)])
    c.put(plank, ROPE, 3.4 + (patches(8, 4) > .3) * .7)
    c.put(plank & ((((YY - 177) % 8) < 1)), ROPE, 1)
    c.put(poly([(108, 177), (110, 177), (146, G), (143, G)]), ROPE, 5)
    c.shade(poly([(115, 180), (152, G), (156, G), (118, 180)]) & (c.a.sum(2) > 0) & (YY > 184), .86)
    plats = [(12, 176, 122, 0), (44, 118, 128, 1), (4, 62, 84, 2), (52, 8, 124, 3)]
    for x0, y, x1, k in plats:
        m = rrect(x0, y, x1, y + 8, 4)
        plush(c, m, CRM if k % 2 == 0 else YEL, 4.3, 4, 1.8, 80 + k, 12)
        c.shade(rect(x0 + 3, y + 9, x1 - 2, y + 12) & (c.a.sum(2) > 0), .76)             # 平台底下的影子
        c.put(rect(x0 + 6, y + 8, x1 - 6, y + 8), CYN, 3 + (noise(9, k) > .2) * 1.)     # 底下一条青色灯带
    # 一层上的小屋：绒布箱，圆洞是窗
    for x0, y0, x1, y1, R, seed, hole in ((16, 136, 60, 176, YEL, 5, (38, 157, 12)), (74, 82, 124, 118, CRM, 6, (99, 101, 11)), (8, 26, 50, 62, YEL, 7, (28, 45, 10))):
        m = rrect(x0, y0, x1, y1, 6)
        plush(c, m, R, 3.6, 7, 2.0, seed, 16)
        hx, hy, hr = hole
        rim = ell(hx - hr - 2, hy - hr - 2, hx + hr + 2, hy + hr + 2)
        c.put(rim, CRM if R is YEL else YEL, 4.6 + 1.5 * relief(rim, 3))
        hm = ell(hx - hr, hy - hr, hx + hr, hy + hr)
        c.put(hm, DARK, 1.2 + (YY > hy + 3) * 1. + ((XX - hx) > 2) * .6)
        c.put(edge(hm, 0, -1) | edge(hm, -1, 0), DARK, 0)
    # 窗里：一盏灯、一只趴着的尾巴尖
    c.glow(38, 152, (5, 3, 1.5), YEL[6], (.25, .5, .9), clip=ell(26, 145, 50, 169))
    c.put(curve([(92, 110), (97, 104), (103, 106), (106, 101)], 2), PINK, 2)
    # 顶上一层往下吊一个毛球
    c.put(line([(70, 70), (70, 96)], 1), MET, 2)
    pm = ell(65, 95, 76, 106)
    c.put(pm, PINK, 2 + 1.6 * relief(pm, 4) + (patches(4, 3) > .4) * .6)
    # 鱼骨天线 + 小锅
    c.put(line([(112, 62), (112, 40)], 1), MET, 2)
    for k, y in enumerate((43, 47, 51)):
        c.put(line([(112 - 5 + k, y - 2), (112, y), (112 + 5 - k, y - 2)], 1), MET, 3)
    c.flat(rect(111, 38, 113, 39), CYN[4])
    # 晾着的衣服：两层之间拉一根绳
    c.put(curve([(40, 124), (52, 129), (62, 126)], 1), MET, 1)
    for x, R_, hgt in ((45, PINK, 9), (53, CYN, 7)):
        mm = poly([(x - 3, 127), (x + 3, 128), (x + 4, 128 + hgt), (x - 1, 127 + hgt + 2), (x - 4, 127 + hgt)])
        c.put(mm, R_, 2.5 + (XX < x) * 1.)


def dome(c):
    """带耳朵的拱顶窝：街上最体面的一栋。门是照女性的个头开的。"""
    cx, w, h = 236, 142, 128
    x0, x1 = cx - w / 2, cx + w / 2
    body = (np.abs((XX - cx) / (w / 2)) ** 2.5 + np.abs((YY - G) / h) ** 2.5 <= 1) & (YY < G)
    ears = np.zeros((H, W), bool)
    for ex, lean in ((cx - 38, -1), (cx + 38, 1)):
        ears |= blob([(ex - 15, G - h + 20), (ex - 6 + lean * 3, G - h - 2), (ex + lean * 6, G - h - 14), (ex + 7 + lean * 3, G - h - 1), (ex + 15, G - h + 20)])
    full = body | (ears & (YY < G - h + 22))
    plush(c, full, YEL, 3.5, 22, 2.9, 12, 26)
    # 耳朵里子
    for ex, lean in ((cx - 38, -1), (cx + 38, 1)):
        inner = blob([(ex - 8, G - h + 14), (ex - 3 + lean * 3, G - h + 3), (ex + lean * 5, G - h - 6), (ex + 4 + lean * 3, G - h + 4), (ex + 8, G - h + 14)])
        c.put(inner & full, PINK, 2.6 + (XX < ex) * .9 + (YY < G - h + 3) * .5)
    # 缝线：几道经线，每隔几格一针
    INNER = shrink(body, 4)
    for k, off in enumerate((-48, -24, 24, 48)):
        yy = np.arange(G - h + 6, G - 12)
        tt = (G - yy) / h
        xs = cx + off * np.cos(np.arcsin(np.clip(tt, 0, 1)) * .96) ** .8
        for x, y in zip(xs, yy):
            if abs(off) < 30 and y > G - 96:                 # 门洞那一段不缝
                continue
            if int(y) % 5 < 3 and INNER[int(y), int(round(x))]:
                c.shade(rect(round(x), y, round(x), y), .84)
    # 底下一圈厚垫子
    base = rrect(x0 - 8, G - 15, x1 + 8, G, 7)
    plush(c, base, CRM, 4.1, 7, 2.2, 14, 18)
    c.shade(rect(x0 - 2, G - 19, x1 + 2, G - 16) & full, .80)
    # 门洞：高 96，照女性的个头
    dw, dh = 35, 96
    door = ((np.abs((XX - cx) / dw) ** 2.3 + np.abs((YY - (G - 4)) / dh) ** 2.3) <= 1) & (YY < G - 4)
    rim = grow(door, 5) & (YY < G - 4) & ~door
    c.put(rim, CRM, 4.3 + 1.8 * relief(rim | door, 5) + .5 * (patches(9, 16) > .4))
    c.put(edge(rim | door, 0, 0) & False, CRM, 0)
    led = grow(door, 1) & ~door & (YY < G - 4)
    c.put(led, CYN, 3 + (noise(7, 17) > -.1) * 1.)
    # 屋里：暖的暗处，后墙一个架子、一盏吊灯、垫子的边
    inside = door
    c.put(inside, DARK, 1.4 + (YY > G - 40) * .8 + (XX > cx + 8) * .6 - (YY < G - 78) * .8)
    c.put(inside & rect(cx - 26, G - 58, cx + 30, G - 57), DARK, 3)
    for x, hh, R_, lv in ((cx - 20, 7, PINK, 1), (cx - 13, 5, YEL, 2), (cx + 12, 8, CYN, 1), (cx + 20, 6, CRM, 2), (cx + 26, 9, YEL, 1)):
        c.put(inside & rect(x, G - 58 - hh, x + 4, G - 59), R_, lv)
    c.put(inside & line([(cx + 4, G - 100), (cx + 4, G - 82)], 1), DARK, 3)
    lampm = poly([(cx, G - 76), (cx + 9, G - 76), (cx + 7, G - 82), (cx + 2, G - 82)])
    c.put(inside & lampm, YEL, 5)
    c.glow(cx + 4, G - 74, (13, 8, 4), YEL[6], (.13, .22, .35), clip=inside)
    cush = ell(cx - 30, G - 20, cx + 34, G + 8) & inside
    c.put(cush, DARK, 3 + (YY < G - 17) * 1.)
    c.shade(inside & (XX < cx - dw + 7), .78)                # 门框的厚度投的影
    # 门楣上的扫描器
    sc = rrect(cx - 9, G - 109, cx + 9, G - 101, 2)
    c.put(sc, MET, 2 + (YY < G - 107) * 1.)
    c.flat(rect(cx - 2, G - 106, cx + 1, G - 104), CYN[4]); c.flat(rect(cx - 1, G - 105, cx, G - 105), oklch(.98, .02, 190))
    # 右边一扇圆窗，左边一块设备板
    wx, wy = cx + 54, G - 58
    rimw = ell(wx - 10, wy - 10, wx + 10, wy + 10); gl = ell(wx - 7, wy - 7, wx + 7, wy + 7)
    c.put(rimw, CRM, 4.2 + 1.6 * relief(rimw, 3)); c.put(gl, CYN, 1.2 + ((XX - wx) + (YY - wy) < -3) * 1.3)
    c.put(gl & (line([(wx - 7, wy), (wx + 7, wy)], 1) | line([(wx, wy - 7), (wx, wy + 7)], 1)), CRM, 3)
    c.flat(line([(wx - 4, wy - 2), (wx - 2, wy - 4)], 1) & gl, CYN[4])
    pn = rrect(cx - 62, G - 50, cx - 49, G - 30, 2)
    c.put(pn, MET, 1.6 + (XX < cx - 58) * 1.2 + (YY < G - 48) * .8)
    for k, y in enumerate((G - 46, G - 42, G - 38)):
        c.flat(rect(cx - 59, y, cx - 57 + (k == 1) * 3, y), CYN[3 + k % 2])
    c.flat(rect(cx - 53, G - 35, cx - 52, G - 34), PINK[2])
    c.put(curve([(cx - 55, G - 30), (cx - 57, G - 22), (cx - 52, G - 16)], 1), MET, 1)          # 一根线钻进垫子
    # 屋顶鱼骨天线
    c.put(line([(cx, G - h + 2), (cx, G - h - 16)], 1), MET, 2)
    for k, y in enumerate((G - h - 13, G - h - 9, G - h - 5)):
        c.put(line([(cx - 5 + k, y - 2), (cx, y), (cx + 5 - k, y - 2)], 1), MET, 3)
    c.flat(rect(cx - 1, G - h - 18, cx + 1, G - h - 17), CYN[4])
    return door


def box_house(c):
    """纸箱屋：不戴设备的人住。没有一点青光。箱口朝外，四片盖子都掀着。"""
    x0, y0, x1, y1 = 366, 152, 474, G
    # 上盖掀起来当雨棚，左盖朝外甩开，下盖摊在路上
    flap = poly([(x0 - 2, y0 + 1), (x1 + 2, y0 + 1), (x1 + 9, y0 - 14), (x0 + 5, y0 - 18)])
    c.put(flap, CARD, 4.2 + .8 * (patches(18, 31) > .3) - (YY > y0 - 3) * 1.2)
    c.put(flap & (YY < y0 - 13 + (XX - x0) * .04) & edge(flap, 0, -1), CARD, 5)
    lflap = poly([(x0, y0 + 2), (x0 - 13, y0 + 9), (x0 - 12, y1 - 2), (x0, y1)])
    c.put(lflap, CARD, 4.6 + .7 * (patches(13, 38) > .3) - (XX > x0 - 3) * 1.4)
    bflap = poly([(x0 + 6, G), (x1 - 32, G), (x1 - 26, G + 7), (x0 - 3, G + 7)])
    c.put(bflap, CARD, 4.8 - (YY > G + 5) * 2 + .6 * (patches(16, 39) > .4))
    body = rect(x0, y0, x1, y1)
    c.put(body, CARD, 3.4 + .8 * (patches(24, 32, 14) > .25) - .8 * (patches(20, 33) > .6) - (YY > y1 - 4) * 1.)
    c.shade(rect(x0, y0, x1, y0 + 4), .80)                                   # 上盖的影子
    opening = rect(x0 + 6, y0 + 9, x1 - 34, y1 - 1)
    rim = grow(opening, 2) & body & ~opening
    c.put(rim, CARD, 5 - (XX > x1 - 34) * 2)
    c.put(opening, DARK, 1.5 + (YY > y1 - 26) * .9 + (XX > x0 + 50) * .5)
    c.shade(opening & ((XX < x0 + 11) | (YY < y0 + 13)), .75)
    # 里面：一盏小油灯
    c.put(opening & rect(x1 - 47, y1 - 21, x1 - 37, y1 - 20), CARD, 2)
    lm = rect(x1 - 44, y1 - 27, x1 - 41, y1 - 22)
    c.put(lm, YEL, 5); c.glow(x1 - 42.5, y1 - 28, (9, 5), YEL[6], (.14, .28), clip=opening)
    # 胶带、标签、朝上箭头
    tape = rect(x1 - 27, y0, x1 - 19, y1)
    c.put(tape, CRM, 4.4 + (patches(6, 35, 16) > .2) * .8 - (YY > y1 - 4) * 1.)
    c.shade(rect(x1 - 18, y0 + 5, x1 - 18, y1), .88)
    lab = rect(x1 - 14, y0 + 14, x1 - 3, y0 + 28)
    c.put(lab, CRM, 6)
    for k, y in enumerate(range(y0 + 17, y0 + 27, 3)):
        c.put(rect(x1 - 12, y, x1 - 7 + (k % 2) * 2, y), DARK, 3)
    ar = tuple(CARD[1])
    for ax in (x1 - 12, x1 - 5):
        c.flat(line([(ax, y1 - 11), (ax, y1 - 22)], 1) | poly([(ax - 2, y1 - 21), (ax, y1 - 25), (ax + 2, y1 - 21)]), ar)
    c.flat(rect(x1 - 15, y1 - 8, x1 - 2, y1 - 8), ar)
    # 摞在上面的小箱子：阁楼，侧着放，胶带横着
    bx0, by0, bx1, by1 = x0 + 46, y0 - 52, x0 + 92, y0 - 16
    c.put(rect(bx0, by0, bx1, by1), CARD, 3.8 + .8 * (patches(15, 36) > .3) - (YY > by1 - 3) * 1. - (XX > bx1 - 3) * .8)
    c.shade(rect(bx0 + 2, by1 + 1, bx1 + 6, by1 + 3) & flap, .80)
    c.put(rect(bx0, by0 + 6, bx1, by0 + 11), CRM, 4.6 - (XX > bx1 - 3) * 1.)
    win = poly([(bx0 + 9, by0 + 17), (bx0 + 24, by0 + 16), (bx0 + 25, by0 + 30), (bx0 + 8, by0 + 29)])
    c.put(win, DARK, 2 + (XX > bx0 + 17) * .7)
    c.put(grow(win, 1) & ~win & ((XX < bx0 + 9) | (YY < by0 + 17)), CARD, 1)
    c.put(grow(win, 1) & ~win & (YY > by0 + 29), CARD, 5)
    # 窗台上一个罐头当花盆
    c.put(rect(bx0 + 30, by0 + 23, bx0 + 35, by0 + 30), MET, 3 + (XX < bx0 + 32) * 1.)
    for dx, hh in ((30, 6), (32, 9), (34, 7), (35, 5)):
        c.put(line([(bx0 + dx, by0 + 22), (bx0 + dx + (dx % 3) - 1, by0 + 22 - hh)], 1), GRN, 2 + dx % 2)
    # 屋顶盖一块旧毯子挡雨
    bl = blob([(bx0 - 5, by0 + 2), (bx0 + 8, by0 - 4), (bx0 + 30, by0 - 5), (bx1 + 3, by0 - 3), (bx1 + 6, by0 + 5), (bx1 - 4, by0 + 4), (bx0 + 22, by0 + 2), (bx0 + 4, by0 + 7)])
    c.put(bl, PINK, 2.0 + 1.6 * relief(bl, 4) + (patches(11, 37) > .5) * .7)
    return opening


def wand_lamp(c, x, top, reach, kind):
    """逗猫棒路灯：底座、一根弯杆、一截线、吊着的灯。"""
    basem = rrect(x - 7, G - 5, x + 7, G, 2)
    c.put(basem, MET, 2 + (YY < G - 3) * 1.4 + (XX < x - 3) * .6)
    P = [(x, G - 5), (x - 1, G - 70), (x + reach * .12, top + 18), (x + reach * .55, top + 1), (x + reach, top + 6)]
    rod = curve(P, 2)
    c.put(rod, MET, 2.2 + (edge(rod, -1, 0)) * 1.6)
    for y in (G - 30, G - 62):
        c.put(rect(x - 2, y, x + 1, y + 2), CYN, 2 + (XX < x) * 1.)
    tx, ty = x + reach, top + 6
    c.put(line([(tx, ty), (tx, ty + 16)], 1), MET, 3)
    cx_, cy_ = tx, ty + 23
    if kind == 'feather':
        for ang, R_, ln in ((-.9, PINK, 15), (-.25, CYN, 17), (.45, YEL, 14)):
            ex, ey = cx_ + math.sin(ang) * ln, cy_ + 4 + math.cos(ang) * ln
            f = blob([(cx_, cy_ + 2), ((cx_ + ex) / 2 - 3, (cy_ + ey) / 2), (ex, ey), ((cx_ + ex) / 2 + 3, (cy_ + ey) / 2 + 1)])
            c.put(f, R_, 2.4 + (XX < (cx_ + ex) / 2) * .9)
            c.put(line([(cx_, cy_ + 3), (ex, ey)], 1) & f, R_, 1)
        ball = ell(cx_ - 6, cy_ - 6, cx_ + 6, cy_ + 6)
        c.glow(cx_, cy_, (15, 10), YEL[6], (.16, .26))
        c.put(ball, YEL, 5 + relief(ball, 4) * 1.4)
        c.flat(rect(cx_ - 2, cy_ - 3, cx_ - 1, cy_ - 2), oklch(.99, .02, 100))
    else:                                                    # 铃铛球：镂空的球，里面一颗亮铃
        ball = ell(cx_ - 8, cy_ - 8, cx_ + 8, cy_ + 8)
        c.glow(cx_, cy_, (16, 11), CYN[4], (.14, .24))
        c.put(ball, PINK, 2.4 + relief(ball, 5) * 1.8)
        holes = ball & ((((XX - cx_) * .9 + (YY - cy_)) % 7 < 3) & (((XX - cx_) * .9 - (YY - cy_)) % 7 < 3)) & shrink(ball, 2)
        c.put(holes, DARK, 2)
        c.put(ell(cx_ - 3, cy_ - 2, cx_ + 3, cy_ + 4), YEL, 5)
        c.flat(rect(cx_ - 1, cy_ - 1, cx_, cy_), oklch(.99, .02, 100))


def cat_grass(c, x0, x1, seed, tall=9):
    r = np.random.default_rng(seed)
    x = x0
    while x < x1:
        hgt = r.uniform(tall * .5, tall); lean = r.uniform(-2.5, 2.5)
        bl = poly([(x - 1, G), (x + 1, G), (x + lean, G - hgt)])
        c.put(bl, GRN, r.integers(1, 4))
        x += r.uniform(1.2, 3.2)


def foreground(c):
    FG = ramp((.24, .04, 300), (.30, .045, 290), (.37, .05, 280), (.46, .05, 268))
    # 左下：一大团毛线球出画，拖出一根线
    yb = ell(-46, 214, 44, 304)
    c.put(yb, FG, 1.2 + 1.6 * relief(yb, 16))
    for k in range(-3, 6):
        s_ = curve([(-46 + k * 9, 300), (-22 + k * 10, 252), (2 + k * 9, 222), (20 + k * 9, 208)], 1)
        c.put(s_ & yb, FG, 2.8 if k % 2 else .2)
    c.put(curve([(38, 246), (62, 262), (96, 257), (124, 266), (150, 270)], 2), FG, 1)
    # 右下：一盆猫草
    r = np.random.default_rng(77)
    for k in range(46):
        x = 424 + r.uniform(0, 60); hgt = r.uniform(22, 52); lean = r.uniform(-9, 9)
        bl = poly([(x - 1.5, 272), (x + 1.5, 272), (x + lean, 272 - hgt)])
        c.put(bl, FG, r.integers(0, 3))
    pot = rrect(430, 258, 486, 280, 4)
    c.put(pot, FG, 1 + (YY < 261) * 1.5)


def build():
    c = Cv()
    sky(c); far(c); far_town(c)
    haze = (YY > 196) & (YY < G)
    c.lit(haze, SKY_B, .22)
    ground(c)
    cat_tree(c)
    door = dome(c)
    opening = box_house(c)
    wand_lamp(c, 150, 92, 22, 'feather')
    wand_lamp(c, 346, 104, -20, 'bell')
    cat_grass(c, 0, 26, 1); cat_grass(c, 44, 60, 2, 7); cat_grass(c, 120, 146, 3); cat_grass(c, 312, 338, 4, 8); cat_grass(c, 352, 366, 5, 7)
    # 猫爬架到窝的耳朵之间拉一串小鱼旗
    P = spline([(127, 122), (150, 138), (176, 128), (196, 106)], False, 10)
    c.put(line(P, 1), MET, 2)
    for k, i in enumerate(range(4, len(P) - 2, 5)):
        x, y = P[i]
        R_ = (PINK, CYN, CRM, YEL)[k % 4]
        fish = poly([(x - 3, y + 1), (x, y + 6), (x + 3, y + 1)]) | poly([(x - 2, y + 7), (x, y + 5), (x + 2, y + 7)])
        c.put(fish, R_, 2 + (XX < x) * 1.)
    folk.street_cast(c, G, door, opening)
    # 激光灯打在路上的红点
    c.glow(300, G + 14, (4, 2), PINK[2], (.3, .6)); c.flat(rect(300, G + 14, 300, G + 14), oklch(.93, .09, 30))
    foreground(c)
    return c


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    c = build()
    c.save(OUT / '街道.png'); c.save(OUT / '街道_3倍.png', 3)
