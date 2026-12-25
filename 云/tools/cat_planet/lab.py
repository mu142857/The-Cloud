"""猫娘宝宝星球 · 地下发射场概念图（480×270，一屏）。

    python3 tools/cat_planet/lab.py [输出目录]

作者 12-25：「发射宝宝应该是地下实验室里面一个单独的场景，就是一个大炮，里面能看见把宝宝装进一个胶囊，
这里能看到猫耳朵宝宝被挤在一个胶囊里面的样子，然后被发射出去。这个就是他们和其他国家签订的合同」。

从左到右就是发货流程：保温小窝 → 装胶囊 → 盖章 → 传送带进炮膛；炮身斜着穿过井口出地面。
右边墙上：发货计数牌、太长了卷到地上的合同。
"""
import sys
from pathlib import Path
import numpy as np
from catkit import *
import folk
from folk import ORG, GRY, WHT, PNK, SLT, CY, INK

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / 'art' / 'cat_planet' / '_concept'
F = 232                                                 # 地面

ROCK = ramp((.25, .035, 278), (.31, .04, 265), (.38, .043, 252), (.46, .045, 240), (.54, .045, 228), (.62, .042, 218))
TILE = ramp((.40, .035, 300), (.49, .035, 330), (.58, .035, 25), (.67, .038, 58), (.75, .038, 76), (.82, .034, 86), (.88, .03, 92))
YEL = ramp((.40, .075, 42), (.50, .10, 56), (.60, .12, 68), (.70, .135, 80), (.79, .145, 90), (.87, .13, 97), (.93, .095, 101))
CRM = ramp((.47, .05, 345), (.57, .048, 12), (.67, .046, 42), (.76, .045, 64), (.85, .042, 82), (.92, .036, 92), (.965, .022, 96))
MET = ramp((.24, .03, 268), (.31, .036, 256), (.40, .04, 244), (.51, .04, 232), (.63, .036, 220), (.75, .03, 210))
CARD = ramp((.36, .05, 35), (.46, .065, 52), (.56, .078, 64), (.66, .085, 72), (.75, .082, 78), (.83, .07, 84))
DARK = ramp((.17, .03, 300), (.22, .038, 312), (.28, .045, 325), (.35, .055, 340))
SKIN = ramp((.62, .07, 35), (.74, .06, 48), (.83, .05, 58), (.90, .04, 66))
SKY = oklch(.86, .07, 205)
WARM = oklch(.95, .09, 95)


def wall(c):
    # 上半截是凿出来的岩壁，下半截贴了瓷砖
    c.put(np.ones((H, W), bool), ROCK, 2.0 + .9 * (noise(70, 3, 26) + (YY - 60) / 90) + .7 * (patches(34, 4, 11) > .62) - .7 * (patches(40, 5, 12) > .66))
    r = np.random.default_rng(3)
    for k in range(18):                                   # 岩层的断口：短的斜线
        x, y, w_ = r.uniform(0, W), r.uniform(8, 110), r.uniform(10, 34)
        seg = line([(x, y), (x + w_, y + r.uniform(-4, 4))], 1)
        c.shade(seg, .86); c.lit(np.roll(seg, 1, 0), ROCK[5], .18)
    ty = 118 + np.rint(1.5 * noise(40, 6)[0])
    tile = (YY >= ty[None, :]) & (YY < F)
    c.put(tile, TILE, 3.4 + .8 * (patches(38, 7, 20) > .3) - .8 * (patches(30, 8, 16) > .5) - (YY > F - 10) * .8)
    gx, gy = (XX % 16 < 1), ((YY - 118) % 12 < 1)
    c.shade(tile & (gx | gy) & (noise(18, 9) > -.35), .90)
    for k in range(22):                                   # 掉了的、换过的砖
        i, j = r.integers(0, 30), r.integers(0, 9)
        m = rect(i * 16 + 1, 119 + j * 12, i * 16 + 15, 129 + j * 12) & tile
        c.put(m, TILE if k % 3 else ROCK, (1.8 if k % 3 == 0 else 4.6 if k % 3 == 1 else 3))
    c.shade(tile & (YY < ty[None, :] + 3), .82)
    for x in (30, 143, 260, 371, 455):                    # 水渍往下淌
        hgt = 20 + (x * 7) % 34
        c.shade(tile & (np.abs(XX - x - 2 * noise(9, x)[0][0]) < 1.5) & (YY < ty[None, :] + hgt), .92)
    # 横着的一根粗管子和支架
    pipe = rect(0, 104, W, 112)
    c.put(pipe, MET, 3.4 - (YY - 104) * .42 + (YY == 105) * 1.)
    for x in range(22, W, 74):
        c.put(rect(x, 102, x + 4, 114), MET, 1.6 + (XX == x) * 1.5)
    c.shade(rect(0, 113, W, 116), .80)
    # 地面：水泥地，一条黄色安全线
    fl = YY >= F
    c.put(fl, TILE, 4.2 - (YY - F) / 12 + .7 * (patches(44, 12, 8) > .35) - .7 * (patches(30, 13, 7) > .5))
    c.lit(rect(0, F, W, F) & (noise(11, 14) > -.6), TILE[6], .6)
    st = rect(0, F + 9, W, F + 11) & (noise(14, 15) > -.55)
    c.put(st, YEL, 4 - ((XX + YY) % 12 < 5) * 3)


def shaft(c):
    """井口：左上角一块天，炮身从这里伸出去。"""
    hole = poly([(52, -2), (160, -2), (150, 20), (138, 27), (70, 25), (58, 14)])
    c.flat(hole, SKY)
    c.lit(hole & (YY > 12), oklch(.95, .05, 95), .45)
    rim = grow(hole, 3) & ~hole
    c.put(rim, ROCK, 4.6 + (YY > 22) * .8)
    # 天光落下来：一块硬边的亮
    beam = poly([(70, 25), (138, 27), (196, F), (36, F)])
    c.lit(beam, oklch(.93, .05, 190), .10)
    c.lit(poly([(84, 26), (128, 27), (166, F), (66, F)]), oklch(.95, .05, 150), .07)
    return hole


def cannon(c):
    """大炮：炮闩在右下，炮身朝左上穿过井口。比一屏还大。"""
    ax, ay, bx, by = 338, 186, 84, -24
    L = np.hypot(bx - ax, by - ay); ux, uy = (bx - ax) / L, (by - ay) / L
    s = (XX - ax) * ux + (YY - ay) * uy; t = -(XX - ax) * uy + (YY - ay) * ux          # t 正 = 炮身的下侧
    hw = 23 - 4 * np.clip(s / L, 0, 1)
    body = (s > -6) & (np.abs(t) < hw)
    v = t / hw
    lv = 4.4 + 1.6 * v - 3.4 * np.clip(-v - .15, 0, 1) * 0                              # 上侧亮（朝井口的天光）
    lv = 4.6 - 2.3 * np.abs(v + .45) ** 1.2 - 1.2 * (v > .55) + .9 * (v > .86)             # 高光带偏上，下沿一道反光
    c.put(body, CRM, lv + .6 * (patches(26, 31) > .5) - .6 * (patches(22, 32) > .55))
    # 掉漆、接缝
    r = np.random.default_rng(8)
    for k in range(9):
        s0 = r.uniform(30, L - 20); t0 = r.uniform(-.8, .8)
        chip = (np.abs(s - s0) < r.uniform(2, 5)) & (np.abs(v - t0) < r.uniform(.05, .14)) & body
        c.put(chip, MET, 2.5 + (v < 0) * 1.5)
    for s0 in (58, 120, 190, 250):
        seam = (np.abs(s - s0) < .7) & body
        c.shade(seam, .86)
    # 黄色的箍，箍上一圈青色小灯
    for s0, w_, ex in ((52, 11, 4), (158, 9, 3), (270, 8, 3)):
        m = (s > s0) & (s < s0 + w_) & (np.abs(t) < hw + ex)
        vv = t / (hw + ex)
        c.put(m, YEL, 4.4 - 2.4 * np.abs(vv + .45) ** 1.2 - 1.2 * (vv > .6) + (s - s0 < 1.2) * 1. - (s - s0 > w_ - 1.5) * 1.)
        led = (np.abs(s - s0 - w_ / 2) < 1.1) & (np.abs(t) < hw + ex - 2) & ((t + 200) % 9 < 3)
        c.flat(led, tuple(CY[3])); c.flat(led & ((t + 200) % 9 < 1), tuple(CY[4]))
        c.shade((s >= s0 + w_) & (s < s0 + w_ + 3) & body, .84)
    # 梅花印和一串编号
    px_, py_ = ax + ux * 100 + uy * 2, ay + uy * 100 - ux * 2
    pad = ell(px_ - 6, py_ + 1, px_ + 6, py_ + 9)
    for dx, dy in ((-8, -2), (-3, -6), (3, -6), (8, -2)):
        pad |= ell(px_ + dx - 2, py_ + dy - 2, px_ + dx + 2, py_ + dy + 2)
    c.put(pad & body, PNK, 2)
    for k in range(5):
        sx_, sy_ = ax + ux * (196 + k * 6) + uy * 6, ay + uy * (196 + k * 6) - ux * 6
        c.shade(rect(sx_, sy_, sx_ + 2, sy_ + (3 if k % 2 else 4)) & body, .72)
    c.shade(body & (v > .2) & (s < 20), .86)
    # 炮闩：一个大圆鼓，正面一圈螺栓，中间一只观察窗
    cx, cy, R_ = 344, 190, 37
    drum = (XX - cx) ** 2 + (YY - cy) ** 2 <= R_ * R_
    c.put(drum, MET, 2.6 + 2.0 * relief(drum, 12) + .6 * (patches(20, 33) > .45))
    ring = drum & ((XX - cx) ** 2 + (YY - cy) ** 2 >= (R_ - 7) ** 2)
    c.put(ring, YEL, 3.4 + 2.2 * relief(drum, 5) - ((np.arctan2(YY - cy, XX - cx) * 5.1) % 2 < 1) * 2.6 * 0)
    haz = ring & ((np.degrees(np.arctan2(YY - cy, XX - cx)) % 30) < 13)
    c.put(haz, MET, 1.2 + (YY < cy) * .8)
    for a_ in range(15, 360, 45):
        x, y = cx + math.cos(math.radians(a_)) * (R_ - 12), cy + math.sin(math.radians(a_)) * (R_ - 12)
        c.put(rect(x - 1, y - 1, x, y), MET, 4.6); c.put(rect(x, y, x + 1, y + 1), MET, 0.6)
    win = ell(cx - 12, cy - 12, cx + 12, cy + 12); wrim = grow(win, 3) & ~win
    c.put(wrim, MET, 4 + 1.6 * relief(wrim | win, 3))
    c.put(win, DARK, 1 + ((XX - cx) + (YY - cy) > 4) * 1.)
    # 进料口：朝左，传送带把胶囊送进来
    port = rrect(296, 170, 314, 212, 5)
    c.put(port, MET, 3 + 1.8 * relief(port, 4))
    inner = rrect(298, 174, 310, 210, 4)
    c.put(inner, DARK, .8 + (YY > 198) * .8)
    c.put(grow(inner, 1) & ~inner & port, CY, 3 + (noise(5, 3) > 0) * 1.)
    # 炮架
    base = poly([(300, F), (392, F), (384, 214), (372, 206), (316, 206), (306, 214)])
    c.put(base, MET, 2.2 + (YY < 209) * 1.4 + .7 * (patches(18, 34) > .4) - (YY > F - 4) * .8)
    c.put(rect(308, 219, 386, 222), YEL, 4 - ((XX + YY) % 10 < 5) * 3.2)
    for x in (312, 334, 356, 378):
        c.put(rect(x, 226, x + 1, 227), MET, 4.5)
    c.shade(rect(292, F, 398, F + 2), .78)
    return win, (cx, cy)


def belt(c):
    """传送带：从左边一直送到进料口。"""
    y0 = 206
    top = rect(96, y0, 300, y0 + 3)
    c.put(top, CRM, 3.2 + (YY == y0) * 1.6 - ((XX + 3) % 14 < 1) * 1.4)
    side = rect(96, y0 + 4, 300, y0 + 11)
    c.put(side, MET, 2.4 + (YY == y0 + 4) * 1.4 + .5 * (patches(20, 44) > .4))
    for x in range(102, 298, 13):
        rm = ell(x, y0 + 5, x + 5, y0 + 10)
        c.put(rm, MET, 1 + ((XX - x) + (YY - y0 - 5) < 4) * 2.4)
    for k, x in enumerate(range(110, 296, 39)):
        c.flat(rect(x, y0 + 12, x + 2, y0 + 12), tuple(CY[3 + k % 2]))
    for x in (104, 164, 228, 288):
        c.put(rect(x, y0 + 12, x + 4, F), MET, 1.6 + (XX == x) * 1.6)
        c.put(rect(x - 2, F - 2, x + 6, F), MET, 2)
    c.shade(rect(98, F, 302, F + 2), .82)
    c.shade(rect(96, y0 + 12, 300, y0 + 14), .82)
    return y0


def baby_capsule(c, x, yb, kind, wrap, awake=False, tag=None, seed=0):
    """一只胶囊，x 中线、yb 底。小一号，所以头是被两边的玻璃挤扁的，耳朵被盖子压折了。"""
    glass = rrect(x - 10, yb - 36, x + 10, yb - 1, 9)
    back = c.a.copy()
    c.lit(glass, oklch(.90, .04, 195), .34)
    inside = shrink(glass, 1)
    # 襁褓
    bd = ell(x - 11, yb - 21, x + 11, yb + 2) & inside
    c.put(bd, wrap, 2.4 + 1.6 * relief(bd, 6))
    c.shade(line([(x - 8, yb - 16), (x + 2, yb - 8), (x + 9, yb - 12)], 1) & bd, .84)
    c.shade(line([(x - 2, yb - 4), (x + 4, yb - 10)], 1) & bd, .86)
    # 头：比胶囊宽，两边被玻璃切平
    hd = ell(x - 12, yb - 33, x + 12, yb - 14) & inside
    if kind == 'fur':
        FUR = (ORG, GRY, WHT)[seed % 3]
        c.put(hd, FUR, 3.0 + 1.5 * relief(hd, 6))
        muz = ell(x - 5, yb - 23, x + 5, yb - 16) & hd
        c.put(muz, WHT, 4.4)
        ear_r, nose = FUR, True
    else:
        c.put(hd, SKIN, 2.4 + 1.2 * relief(hd, 6))
        HAIR = (ramp((.42, .06, 300), (.58, .08, 305), (.74, .07, 312)), ramp((.40, .07, 30), (.55, .09, 45), (.72, .09, 60)), ramp((.38, .05, 190), (.52, .07, 185), (.68, .07, 180)))[seed % 3]
        hair = hd & (YY < yb - 26 + 2 * np.abs((XX - x) / 6) ** 1.2)
        c.put(hair, HAIR, 1.4 + (XX < x) * 1. + (YY < yb - 30) * .6)
        ear_r, nose = HAIR, False
    # 耳朵：被盖子压折，贴着玻璃往两边趴
    for sx in (-1, 1):
        e = poly([(x + sx * 3, yb - 32), (x + sx * 9, yb - 34), (x + sx * 10, yb - 28), (x + sx * 6, yb - 29)]) & inside
        c.put(e, ear_r, 1.6 + (sx < 0) * 1.2)
        c.put(rect(x + sx * 7 - (sx > 0), yb - 31, x + sx * 7 - (sx > 0) + 1, yb - 31) & inside, PNK, 2)
    # 脸
    ey = yb - 23
    if awake:
        for sx in (-1, 1):
            c.flat(rect(x + sx * 5 - 1, ey - 1, x + sx * 5, ey + 1), INK)
            c.flat(rect(x + sx * 5 - 1, ey - 1, x + sx * 5 - 1, ey - 1), oklch(.96, .02, 90))
    else:
        for sx in (-1, 1):
            c.flat(rect(x + sx * 5 - 1, ey, x + sx * 5 + 1, ey) | rect(x + sx * 5 - 2 if sx < 0 else x + sx * 5 + 2, ey - 1, x + sx * 5 - 2 if sx < 0 else x + sx * 5 + 2, ey - 1), INK)
    if nose:
        c.put(rect(x - 1, ey + 2, x, ey + 2), PNK, 1)
        c.flat(rect(x - 1, ey + 4, x, ey + 4), INK)
    else:
        c.flat(rect(x - 1, ey + 4, x, ey + 4), oklch(.58, .10, 20))
    for sx in (-1, 1):                                      # 脸蛋贴在玻璃上，压出一块红
        c.put(rect(x + sx * 8 - (sx > 0), ey + 1, x + sx * 8 - (sx > 0) + 1, ey + 3) & hd, PNK, 2.5)
    if awake:                                               # 醒着的那只：一只小手按在玻璃上
        hand = rect(x + 3, yb - 13, x + 6, yb - 10)
        c.put(hand, SKIN if kind != 'fur' else WHT, 3); c.put(rect(x + 3, yb - 13, x + 6, yb - 13), SKIN if kind != 'fur' else WHT, 2)
    # 玻璃的反光：左边一道亮，右边一道暗
    c.lit(rect(x - 8, yb - 30, x - 8, yb - 12) | rect(x - 7, yb - 32, x - 7, yb - 30), oklch(.98, .02, 190), .7)
    c.shade(edge(glass, 1, 0) & (YY > yb - 30), .86)
    c.lit(edge(glass, -1, 0) | edge(glass, 0, -1), oklch(.96, .03, 190), .35)
    # 上下两个盖子，上盖带两只小耳朵
    for y0, y1 in ((yb - 39, yb - 34), (yb - 4, yb)):
        cap = rrect(x - 10, y0, x + 10, y1, 2)
        c.put(cap, CRM, 4.6 - (XX - x) * .13 + (YY == y0) * 1. - (YY == y1) * 1.2)
        c.put(rect(x - 10, y0 + 2, x + 10, y0 + 2) & cap, YEL, 4 - (XX > x + 4) * 1.)
    for sx in (-1, 1):
        c.put(poly([(x + sx * 9, yb - 39), (x + sx * 7, yb - 43), (x + sx * 4, yb - 39)]), CRM, 4.6 - (sx > 0) * 1.4)
    c.shade(rect(x - 9, yb + 1, x + 10, yb + 1), .80)
    if tag is not None:                                     # 发货单：盖子上拴一张
        c.put(line([(x + 8, yb - 36), (x + 13, yb - 31)], 1), MET, 1)
        tg = rect(x + 11, yb - 31, x + 18, yb - 21)
        c.put(tg, CRM, 6 - (XX > x + 16) * 1.)
        c.put(rect(x + 12, yb - 29, x + 16, yb - 29) | rect(x + 12, yb - 27, x + 15, yb - 27), MET, 2)
        if tag:
            c.put(rect(x + 13, yb - 25, x + 16, yb - 23) | rect(x + 13, yb - 26, x + 13, yb - 26) | rect(x + 16, yb - 26, x + 16, yb - 26), PNK, 1)


def nursery(c):
    """保温小窝：墙上一架小猫窝，每格一盏暖灯。"""
    x0, y0 = 6, 126
    frame = rrect(x0 - 3, y0 - 5, x0 + 61, y0 + 80, 3)
    c.put(frame, MET, 2.6 + (YY < y0 - 3) * 1.4 + .6 * (patches(16, 51) > .4))
    k = 0
    for j in range(3):
        for i in range(2):
            cx_, cy_ = x0 + 14 + i * 30, y0 + 11 + j * 26
            cell = rrect(cx_ - 13, cy_ - 11, cx_ + 13, cy_ + 11, 4)
            c.put(cell, DARK, 2 + (YY > cy_ + 3) * 1.)
            c.glow(cx_, cy_ - 9, (16, 10, 5), WARM, (.16, .24, .34), clip=cell)
            bed = ell(cx_ - 12, cy_ + 2, cx_ + 12, cy_ + 15) & cell
            c.put(bed, CRM if (i + j) % 2 else YEL, 2.6 + (YY < cy_ + 5) * 1.6)
            if k not in (1, 4):                               # 两格已经空了
                FUR = (ORG, SKIN, GRY, WHT, SKIN, ORG)[k]
                hd = ell(cx_ - 6, cy_ - 4, cx_ + 5, cy_ + 5)
                ears = poly([(cx_ - 6, cy_ - 1), (cx_ - 5, cy_ - 7), (cx_ - 1, cy_ - 3)]) | poly([(cx_ + 5, cy_ - 1), (cx_ + 4, cy_ - 7), (cx_, cy_ - 3)])
                if FUR is SKIN:
                    hr = ramp((.40, .07, 30 + k * 60), (.56, .09, 40 + k * 60), (.72, .08, 50 + k * 60))
                    c.put(ears, hr, 1.4); c.put(hd, SKIN, 2.6); c.put(hd & (YY < cy_ - 1), hr, 1.6)
                else:
                    c.put(hd | ears, FUR, 3.2 + (XX < cx_) * .8)
                c.flat(rect(cx_ - 4, cy_ + 1, cx_ - 3, cy_ + 1) | rect(cx_ + 1, cy_ + 1, cx_ + 2, cy_ + 1), INK)
                blk = ell(cx_ - 3, cy_ + 3, cx_ + 11, cy_ + 12) & cell
                c.put(blk, (PNK, CY, YEL, CRM, CY, PNK)[k], 2.2 + (YY < cy_ + 6) * 1.2)
            c.flat(rect(cx_ + 9, cy_ - 10, cx_ + 10, cy_ - 10), tuple(CY[4] if k not in (1, 4) else MET[2]))
            k += 1
    c.shade(rect(x0 - 3, y0 + 81, x0 + 61, y0 + 83), .82)
    for x in (x0, x0 + 54):
        c.put(rect(x, y0 + 81, x + 3, F), MET, 1.6 + (XX == x) * 1.4)


def board(c):
    """计数牌：不写字，一只胶囊的图标后面一个数；下面那个大得多的数是合同还差的。"""
    x0, y0 = 392, 40
    bd = rrect(x0, y0, x0 + 62, y0 + 44, 3)
    c.put(bd, MET, 1.4 + (YY < y0 + 2) * 1.6 + .5 * (patches(14, 61) > .5))
    c.put(rrect(x0 + 3, y0 + 3, x0 + 59, y0 + 41, 2), DARK, 1.6)
    font = str(Path(__file__).resolve().parents[2] / 'fonts' / 'PixelFont.ttf')
    ic = rrect(x0 + 7, y0 + 7, x0 + 12, y0 + 17, 2)
    c.flat(ic, tuple(CY[3])); c.flat(rect(x0 + 7, y0 + 7, x0 + 12, y0 + 8), tuple(CRM[5]))
    c.flat(text_mask('0428', font, 12, x0 + 18, y0 + 4), tuple(CY[4]))
    c.flat(rect(x0 + 6, y0 + 21, x0 + 56, y0 + 21), tuple(MET[3]))
    ic2 = rect(x0 + 7, y0 + 26, x0 + 12, y0 + 36)                                  # 合同的小图标：一张纸
    c.flat(ic2, tuple(CRM[5])); c.flat(rect(x0 + 8, y0 + 28, x0 + 11, y0 + 28) | rect(x0 + 8, y0 + 31, x0 + 10, y0 + 31), tuple(MET[2])); c.flat(rect(x0 + 10, y0 + 34, x0 + 11, y0 + 35), tuple(PNK[1]))
    c.flat(text_mask('-9572', font, 12, x0 + 16, y0 + 23), tuple(PNK[2]))
    c.shade(rect(x0 + 2, y0 + 45, x0 + 62, y0 + 47), .82)
    for x in (x0 + 10, x0 + 50):
        c.put(line([(x, y0), (x, 0)], 1), MET, 2)


def contract(c):
    """合同：钉在墙上，太长了，下半截卷在地上。两个章：一个爪印，一个别的星球的。"""
    x0, x1, y0 = 440, 466, 96
    paper = rect(x0, y0, x1, F - 6)
    PAP = ramp((.60, .04, 40), (.72, .04, 62), (.82, .04, 78), (.90, .035, 88), (.95, .025, 94))
    c.put(paper, PAP, 3.2 + .7 * (patches(16, 71, 30) > .3) - (XX > x1 - 3) * 1. - ((YY - y0) % 34 > 31) * 1.)
    c.shade(rect(x1 + 1, y0 + 3, x1 + 2, F - 6), .80)
    r = np.random.default_rng(4)
    for y in range(y0 + 5, F - 30, 3):
        if (y - y0) % 34 > 28:
            continue
        w_ = r.integers(12, 21) if (y // 3) % 7 else 8
        c.put(rect(x0 + 3, y, x0 + 3 + w_, y), MET, 3)
    # 章
    sx_, sy_ = x0 + 8, F - 26
    pad = ell(sx_ - 3, sy_ - 1, sx_ + 3, sy_ + 3)
    for dx in (-3, -1, 1, 3):
        pad |= rect(sx_ + dx, sy_ - 4 + abs(dx) // 3, sx_ + dx, sy_ - 3 + abs(dx) // 3)
    c.put(pad, PNK, 1)
    st2 = ell(x0 + 15, F - 31, x0 + 23, F - 23)
    c.put(st2 & ~shrink(st2, 1), CY, 0); c.put(rect(x0 + 17, F - 28, x0 + 21, F - 28) | rect(x0 + 19, F - 30, x0 + 19, F - 25), CY, 0)
    # 钉子
    for x in (x0 + 2, x1 - 3):
        c.put(rect(x, y0 + 1, x + 1, y0 + 2), MET, 1)
    # 卷在地上的那一截
    roll = blob([(x0 - 6, F - 6), (x0 + 6, F - 9), (x1, F - 8), (x1 + 3, F - 2), (x1 - 4, F + 4), (x0 + 4, F + 5), (x0 - 8, F + 1)])
    c.put(roll, PAP, 2.6 + 1.6 * relief(roll, 5))
    c.put(curve([(x0 - 4, F - 2), (x0 + 8, F - 4), (x1 - 4, F - 3)], 1) & roll, PAP, 0)
    sp = ell(x1 - 9, F - 4, x1 + 1, F + 4)
    c.put(sp, PAP, 3); c.put(sp & ~shrink(sp, 1), PAP, 1); c.put(shrink(sp, 3), PAP, 0)
    c.shade(rect(x0 - 6, F + 5, x1 + 2, F + 6), .82)


def console(c):
    x0, y0 = 396, 190
    bodym = poly([(x0, F), (x0 + 36, F), (x0 + 36, y0 + 8), (x0 + 30, y0), (x0 + 4, y0 + 4)])
    c.put(bodym, MET, 2.6 + (YY < y0 + 10) * 1. + .6 * (patches(14, 81) > .4) - (XX > x0 + 31) * 1.)
    scr = rect(x0 + 5, y0 + 12, x0 + 22, y0 + 24)
    c.put(scr, DARK, 1);
    arc = curve([(x0 + 6, y0 + 23), (x0 + 11, y0 + 15), (x0 + 17, y0 + 14), (x0 + 21, y0 + 18)], 1) & scr
    c.flat(arc, tuple(CY[3])); c.flat(rect(x0 + 20, y0 + 17, x0 + 21, y0 + 18), tuple(CY[4]))
    c.glow(x0 + 13, y0 + 18, (15,), CY[4], (.08,))
    # 发射钮：罩在一个小罩子底下
    c.put(rect(x0 + 25, y0 + 15, x0 + 31, y0 + 20), PNK, 1.4 + (YY < y0 + 17) * 1.2)
    c.lit(rrect(x0 + 24, y0 + 12, x0 + 32, y0 + 21, 2), oklch(.92, .04, 195), .3)
    for k in range(3):
        c.flat(rect(x0 + 6 + k * 5, y0 + 29, x0 + 8 + k * 5, y0 + 30), tuple((CY[3], YEL[5], CY[2])[k]))
    c.shade(rect(x0 - 2, F, x0 + 38, F + 2), .80)
    # 台子上一杯没喝完的牛奶
    mug = rect(x0 + 9, y0 - 5, x0 + 15, y0 + 2)
    c.put(mug, WHT, 5 - (XX > x0 + 13) * 1.4); c.put(rect(x0 + 10, y0 - 4, x0 + 14, y0 - 4), WHT, 3)
    c.put(rect(x0 + 16, y0 - 3, x0 + 17, y0), WHT, 3)


def lamps(c):
    """吊灯也是逗猫玩具：一根线吊着的铃铛球。"""
    for x, y, R_ in ((424, 150, YEL),):
        c.put(line([(x, y - 60 if x > 300 else 112), (x, y - 7)], 1), MET, 1)
        ball = ell(x - 7, y - 7, x + 7, y + 7)
        c.glow(x, y + 2, (34, 24, 15), WARM, (.07, .10, .14))
        c.put(ball, R_, 2.6 + relief(ball, 4) * 1.6)
        holes = shrink(ball, 2) & (((XX - x) * .9 + (YY - y)) % 6 < 2.5) & (((XX - x) * .9 - (YY - y)) % 6 < 2.5)
        c.flat(holes, WARM)
    pool = ell(205, F - 3, 300, F + 12) & (YY >= F)
    c.lit(pool, WARM, .14)


def cast(c, y0):
    # 传送带上的四只：刚放上去的、正在盖章的、排着队的、快进炮膛的
    baby_capsule(c, 136, y0, 'skin', folk.CY, seed=0)
    baby_capsule(c, 186, y0, 'fur', YEL, tag=False, seed=0)
    baby_capsule(c, 236, y0, 'skin', PNK, awake=True, tag=True, seed=1)
    baby_capsule(c, 281, y0, 'fur', CRM, tag=True, seed=1)
    # 装胶囊的那位：手里还捧着一只
    folk.female(c, 70, F + 4, GRY, 6, apron=True, devices=True)
    baby_capsule(c, 103, F - 16, 'fur', CRM, seed=2)
    paw = ell(92, F - 22, 114, F - 9)
    c.put(paw, WHT, 3 + 1.6 * relief(paw, 5)); c.put(paw & (YY > F - 13), WHT, 2)
    # 盖章的那位：够不着，踩在两只纸箱上
    for k, (bx, by, w_, h_) in enumerate(((203, F - 13, 20, 13), (205, F - 24, 16, 11))):
        b = rect(bx, by, bx + w_, by + h_ - 1)
        c.put(b, CARD, 3.6 + .7 * (patches(9, 90 + k) > .3) - (YY > by + h_ - 3) * 1. - (XX > bx + w_ - 3) * .8)
        c.put(rect(bx + w_ // 2 - 2, by, bx + w_ // 2 + 1, by + h_ - 1), CRM, 4.6 - (YY > by + h_ - 3) * 1.)
    c.shade(rect(203, F, 224, F + 1), .82)
    P1 = folk.pal(((.36, .07, 20), (.52, .10, 32), (.70, .10, 48)), ((.28, .05, 262), (.38, .07, 258), (.8, .05, 90)), (.62, .12, 195))
    folk.boy(c, folk.BOY_A, 203, F - 25, P1, flip=True, tail_to=1)
    # 伸出去的手和爪印章
    c.put(rect(198, F - 41, 203, F - 40), SKIN, 2)
    c.put(rect(195, F - 44, 198, F - 39), PNK, 1 + (YY < F - 42) * 1.2); c.put(rect(194, F - 38, 199, F - 38), PNK, 0)


def foreground(c):
    FG = ramp((.19, .035, 290), (.24, .04, 282), (.30, .045, 272), (.38, .045, 262))
    # 左下：一只空胶囊筐的角
    crate = poly([(-4, 272), (-4, 256), (40, 259), (44, 272)])
    c.put(crate, FG, 1.2 + (YY < 261) * 1.4 - ((XX + 2) % 12 < 1) * 1.)
    # 右下：栏杆
    c.put(rect(418, 250, 482, 252), FG, 2.4); c.put(rect(418, 262, 482, 263), FG, 1.4)
    for x in (424, 452, 478):
        c.put(rect(x, 250, x + 2, 272), FG, 1.6)


def build():
    c = Cv()
    wall(c)
    hole = shaft(c)
    nursery(c)
    board(c); contract(c)
    lamps(c)
    y0 = belt(c)
    win, (wx, wy) = cannon(c)
    console(c)
    cast(c, y0)
    # 观察窗里：炮膛里排着的一只，只看得见头顶和耳朵
    hd = ell(wx - 9, wy - 1, wx + 9, wy + 16) & win
    for sx in (-1, 1):
        e = poly([(wx + sx * 9, wy + 3), (wx + sx * 7, wy - 7), (wx + sx * 2, wy)]) & win
        c.put(e, ORG, 3 + (sx < 0) * 1.)
        c.put(poly([(wx + sx * 7, wy + 1), (wx + sx * 6, wy - 4), (wx + sx * 4, wy)]) & win, PNK, 2)
    c.put(hd, ORG, 3 + (XX < wx) * 1.)
    c.put(ell(wx - 5, wy + 6, wx + 5, wy + 14) & win, WHT, 4)
    c.flat((rect(wx - 6, wy + 5, wx - 4, wy + 5) | rect(wx + 3, wy + 5, wx + 5, wy + 5)) & win, INK)
    c.put(rect(wx - 1, wy + 8, wx, wy + 8) & win, PNK, 1)
    c.lit(win, oklch(.90, .05, 195), .16); c.lit(line([(wx - 8, wy - 2), (wx - 3, wy - 8)], 1) & win, oklch(.97, .02, 190), .6)
    foreground(c)
    return c


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    c = build()
    c.save(OUT / '地下发射场.png'); c.save(OUT / '地下发射场_3倍.png', 3)
