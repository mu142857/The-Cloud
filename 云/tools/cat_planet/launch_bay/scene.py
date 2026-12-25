"""猫娘宝宝星球 · 地下发射场（打磨稿，没接进游戏）。

    python3 scene.py            出图到 art/cat_planet/launch_bay/

造型特征（这颗星球自己的，不抄别的星球）：奶白色的圆角机器 + 明黄的箍 + 青色的小灯；
机器都大，人小；玻璃里装着软的东西。光从左上的发射井口照下来。

怎么运作（画面里从左到右看得出来）：
    过秤 → 扣上玻璃筒 → 盖爪印、挂吊牌 → 传送带尽头翻倒 → 顶杆推进转轮的格子
    → 转轮带着转一圈（底下那几个是头朝下的）→ 转到左上对准炮管
    → 右边气罐的气从轮轴进来，把胶囊顺着炮管打出井口。

画布 720×405（一屏半见方），镜头 480×270 在里面走；地面 y=345。
分层见 LAYERS，可以动的零件另存在 件/ 里。
"""
import os, sys, json, math
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
import baby as B

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'art', 'cat_planet', 'launch_bay'))
FLOOR = 345
WCX, WCY, WR = 548, 250, 88          # 转轮
D = math.sqrt(.5)

ROCK = ramp((.27, .035, 285), (.33, .04, 272), (.40, .043, 260), (.48, .045, 248), (.56, .045, 236), (.64, .042, 226))
WALL = ramp((.40, .035, 300), (.49, .035, 330), (.58, .035, 25), (.66, .038, 58), (.73, .038, 76), (.80, .034, 86), (.86, .03, 92))
YEL = ramp((.40, .075, 42), (.50, .10, 56), (.60, .12, 68), (.70, .135, 80), (.79, .145, 90), (.87, .13, 97), (.93, .095, 101))
CRM = ramp((.47, .05, 345), (.57, .048, 12), (.67, .046, 42), (.76, .045, 64), (.85, .042, 82), (.92, .036, 92), (.965, .022, 96))
MET = ramp((.26, .03, 280), (.33, .036, 266), (.42, .04, 252), (.52, .04, 240), (.63, .036, 228), (.75, .03, 215))
DARK = ramp((.19, .03, 300), (.24, .038, 305), (.30, .045, 312), (.37, .05, 322))
PAP = ramp((.60, .04, 40), (.72, .04, 62), (.82, .04, 78), (.90, .035, 88), (.95, .025, 94))
FG = ramp((.17, .03, 295), (.21, .035, 288), (.26, .04, 280), (.32, .042, 270))
BELT = ramp((.24, .025, 300), (.31, .03, 290), (.39, .03, 280), (.48, .03, 268))
HAZE = (196, 206, 224)
CYAN = oklch(.86, .10, 195)
CYAND = oklch(.66, .10, 205)
WARM = oklch(.90, .10, 85)
INK = oklch(.40, .05, 300)
SEALP = oklch(.66, .14, 8)
SKYR = ramp((.78, .06, 232), (.84, .05, 226), (.90, .035, 215), (.95, .02, 200))

rng = np.random.default_rng(7)


# ---------------------------------------------------------------- 小零件
def cyl_h(L, x0, y0, x1, y1, R, top=None):
    """横着的管子：上亮下暗，最上一行收一档，最下一行是反光。"""
    n = y1 - y0 + 1; hi = len(R) - 1
    for k in range(n):
        f = k / max(1, n - 1)
        lv = hi - 1 if f < .12 else hi if f < .34 else hi - 1 if f < .55 else hi - 2 if f < .78 else hi - 3
        if k == n - 1 and n > 4:
            lv = hi - 2
        L.put(rect(x0, y0 + k, x1, y0 + k), R, max(0, lv))


def cyl_v(L, x0, y0, x1, y1, R, drop=0):
    n = x1 - x0 + 1; hi = len(R) - 1 - drop
    for k in range(n):
        f = k / max(1, n - 1)
        lv = hi - 1 if f < .1 else hi if f < .36 else hi - 1 if f < .58 else hi - 2 if f < .8 else hi - 3
        if k == n - 1 and n > 4:
            lv = hi - 2
        L.put(rect(x0 + k, y0, x0 + k, y1), R, max(0, lv))


def box(L, x0, y0, x1, y1, R, lv, seed=0, bevel=True):
    L.put(rect(x0, y0, x1, y1), R, lv)
    if bevel and x1 - x0 > 2 and y1 - y0 > 2:
        gap = np.random.default_rng(seed + x0 * 7 + y0).random(W) < .22
        top = rect(x0, y0, x1 - 1, y0) & ~gap[None, :]
        L.put(top, R, lv + 1)
        L.put(rect(x0, y0 + 1, x0, y1 - 1), R, lv + 1)
        L.put(rect(x0 + 1, y1, x1, y1), R, lv - 1)
        L.put(rect(x1, y0 + 1, x1, y1), R, lv - 1)


def bolt(L, x, y, R, lv=1):
    L.put(rect(x, y, x, y), R, lv); L.put(rect(x, y - 1, x, y - 1), R, lv + 3)


def wear(L, mask, seed, k=.86, p=.5, cell=5):
    k = 1 - (1 - k) * .55; p = p + .28
    """掉漆、蹭脏：几块不规则的暗斑，硬边。"""
    n = noise(cell, seed) + .5 * noise(cell * .4, seed + 3)
    L.shade(mask & (n > p), k, (1., .97, .98))


def drips(L, mask, seed, n=10, k=.9):
    r = np.random.default_rng(seed)
    ys, xs = np.nonzero(mask)
    if not len(xs):
        return
    for _ in range(n):
        i = r.integers(len(xs)); x, y = xs[i], ys[i]; ln = r.integers(6, 26); w = r.integers(1, 3)
        L.shade(rect(x, y, x + w - 1, y + ln) & mask, k, (1., .98, .97))


DIG = {'0': '111101101101111', '1': '010110010010111', '2': '111001111100111', '3': '111001111001111', '4': '101101111001001',
       '5': '111100111001111', '6': '111100111101111', '7': '111001010010010', '8': '111101111101111', '9': '111101111001111', '-': '000000111000000'}


def digits(L, txt, x, y, rgb, sc=1):
    for ch in txt:
        g = DIG[ch]
        for i, c in enumerate(g):
            if c == '1':
                gx, gy = i % 3, i // 3
                L.flat(rect(x + gx * sc, y + gy * sc, x + gx * sc + sc - 1, y + gy * sc + sc - 1), rgb)
        x += 4 * sc


def paw(L, x, y, rgb):
    """5×5 的爪印。"""
    for (dx, dy) in [(0, 1), (1, 0), (3, 0), (4, 1), (1, 2), (2, 2), (3, 2), (1, 3), (2, 3), (3, 3), (2, 4)]:
        L.flat(rect(x + dx, y + dy, x + dx, y + dy), rgb)


def shift(m, dx, dy):
    out = np.zeros_like(m)
    ys, xs = np.nonzero(m)
    ok = (xs + dx >= 0) & (xs + dx < W) & (ys + dy >= 0) & (ys + dy < H)
    out[ys[ok] + dy, xs[ok] + dx] = True
    return out


# ================================================================ 天（井口外面）
def L_sky():
    L = Layer('sky')
    for i, (y0, y1) in enumerate([(0, 14), (15, 30), (31, 44), (45, 70)]):
        L.put(rect(220, y0, 440, y1), SKYR, i)
    cl = blob([(250, 12), (268, 6), (288, 9), (302, 16), (280, 20), (256, 19)])
    L.put(cl, SKYR, 3)
    L.put(blob([(372, 40), (386, 35), (402, 38), (396, 44), (378, 45)]), SKYR, 3)
    return L


# ================================================================ 远处：保温窝的大厅
def L_far():
    L = Layer('far')
    box_ = rect(8, 96, 118, FLOOR)
    R = fade(ROCK, HAZE, .62); Dk = fade(DARK, HAZE, .66); Wm = fade(WALL, HAZE, .60)
    idx, val, seam = facets(40, 21, 1, .6, (8, 96, 118, 345))
    L.put(box_, R, 3.4 + val * .8)
    r = np.random.default_rng(5)
    # 一墙的窝：一层一层，错开排。大部分是空的
    row = 0
    for y in range(104, 322, 13):
        off = 6 if row % 2 else 0
        for x in range(10 + off - 12, 120, 13):
            m = rrect(x, y, x + 9, y + 8, 3) & box_
            if not m.any():
                continue
            L.put(grow(m, 1) & box_, Wm, 4)
            L.put(m, Dk, 1)
            L.put(m & shift(m, 0, 2) & shift(m, 2, 0), Dk, 2)
            if r.random() < .11:                         # 还有宝宝的：一点暖光，一小团
                L.put(m, fade(YEL, HAZE, .5), 4)
                L.flat(rect(x + 3, y + 5, x + 7, y + 7) & m, fade(CRM, HAZE, .3)[5])
                L.flat(rect(x + 3, y + 4, x + 3, y + 4) & m, fade(CRM, HAZE, .3)[5])
                L.flat(rect(x + 6, y + 4, x + 6, y + 4) & m, fade(CRM, HAZE, .3)[5])
            elif r.random() < .18:                      # 空的，垫子还在
                L.flat(rect(x + 2, y + 6, x + 7, y + 7) & m, Dk[3])
        row += 1
        if row % 4 == 0:                                # 走道
            L.put(rect(8, y + 10, 118, y + 11), Wm, 2)
            for x in range(12, 118, 9):
                L.put(rect(x, y + 4, x, y + 9), Wm, 2)
            L.put(rect(8, y + 4, 118, y + 4), Wm, 3)
    for x in (44, 52):
        L.put(rect(x, 96, x, 326), Wm, 2)
    L.put(rect(40, 236, 57, 239), Wm, 1); L.put(rect(40, 228, 40, 236), Wm, 1); L.put(rect(57, 228, 57, 236), Wm, 1)
    L.put(ell(42, 229, 55, 237), fade(CRM, HAZE, .45), 5); L.put(rect(44, 229, 53, 231), fade(YEL, HAZE, .45), 4)
    L.put(rect(48, 96, 48, 228), Wm, 1)
    L.put(rect(8, 326, 118, FLOOR), Wm, 3)
    L.put(rect(8, 326, 118, 327), Wm, 5)
    # 底下的雾
    L.lit(rect(8, 300, 118, FLOOR), HAZE, .35); L.lit(rect(8, 318, 118, FLOOR), HAZE, .3)
    return L


# ================================================================ 后墙
def arch_mask():
    return (rect(16, 150, 108, FLOOR) | ell(16, 108, 108, 192))


def shaft_mask():
    return poly([(290, 52), (408, 52), (356, -1), (238, -1)])


def L_back():
    L = Layer('back')
    full = rect(0, 0, W - 1, FLOOR)
    # 凿出来的岩顶和上半截岩壁
    idx, val, seam = facets(170, 3, 1., 1.6)
    lv = 2.5 + val * .62 + np.clip((YC - 40) / 120, -.5, .6)
    L.put(full, ROCK, lv)
    r = np.random.default_rng(11)
    crack = seam & (np.random.default_rng(4).random(300)[idx] < .3)
    L.shade(crack & full, .92)
    # 砌出来的墙：一块块大板，高矮不齐
    WT = 128
    wall = rect(0, WT, W - 1, FLOOR)
    edges = [0]
    while edges[-1] < W:
        edges.append(edges[-1] + int(r.integers(54, 96)))
    tops = []
    for i in range(len(edges) - 1):
        x0, x1 = edges[i], min(W - 1, edges[i + 1] - 1)
        t = WT + int(r.integers(-6, 7))
        tops.append((x0, x1, t))
        pm = rect(x0, t, x1, FLOOR)
        base = 3.6 + r.uniform(-.45, .45)
        n = noise(60, 30 + i, 90) * .5 + noise(23, 60 + i) * .18
        L.put(pm, WALL, base + n + np.clip((YC - 150) / 400, 0, .4) * -1)
        L.put(rect(x0, t, x1, t), WALL, 5)                       # 板的上沿吃光
        L.put(rect(x0, t + 1, x0, FLOOR), WALL, 2)               # 板缝
        mid = t + int(r.integers(70, 120))
        gap = np.random.default_rng(90 + i).random(W) < .3
        L.put(rect(x0 + 1, mid, x1, mid) & ~gap[None, :], WALL, 2)
        for bx in (x0 + 4, x1 - 4):
            for by in (t + 5, mid - 5, mid + 5, FLOOR - 34):
                L.put(rect(bx, by, bx, by), WALL, 1)
    wear(L, wall, 41, .93, .55, 22)
    drips(L, edge(wall, 0, -1) | (rect(0, 228, W - 1, 232) & (noise(9, 2) > .4)), 8, 46, .93)
    # 墙裙：深一档，蹭得花
    skirt = rect(0, 316, W - 1, FLOOR)
    L.shade(skirt, .84, (.97, .96, 1.03))
    L.put(rect(0, 315, W - 1, 315) & (noise(7, 5) > -.35), WALL, 1)
    wear(L, skirt, 77, .9, .3, 9)
    for k, x in enumerate(range(4, W, 31)):
        on = k % 5 != 3
        L.flat(rect(x, 313, x + 21, 313), CYAND if on else DARK[2])
        if on:
            L.flat(rect(x + 2, 313, x + 12, 313), CYAN); L.lit(rect(x, 311, x + 21, 316), CYAN, .12)
    # 柱子
    for (x0, x1) in [(0, 13), (112, 150), (640, 654)]:
        pm = rect(x0, 56, x1, FLOOR)
        L.put(pm, WALL, 4.2 + noise(30, x0 + 1, 60) * .5)
        L.put(rect(x0, 56, x0, FLOOR), WALL, 6); L.put(rect(x0 + 1, 56, x0 + 1, FLOOR) & (noise(5, x0) > -.2), WALL, 5)
        L.put(rect(x1 - 1, 56, x1, FLOOR), WALL, 2)
        L.put(rect(x0 - 2, 56, x1 + 2, 62), WALL, 5); L.put(rect(x0 - 2, 63, x1 + 2, 64), WALL, 2)
        L.put(rect(x0 - 2, FLOOR - 10, x1 + 2, FLOOR), WALL, 3); L.put(rect(x0 - 2, FLOOR - 10, x1 + 2, FLOOR - 10), WALL, 5)
        wear(L, pm, 50 + x0, .92, .45, 8)
    # 拱门（通到保温窝大厅）
    am = arch_mask()
    trim = grow(am, 5) & ~am & rect(0, 0, W - 1, FLOOR)
    L.put(trim, WALL, 5)
    L.put(grow(am, 1) & ~am & rect(0, 0, W - 1, FLOOR), WALL, 2)
    L.put(edge(grow(am, 5), -1, -1) & trim, WALL, 6)
    for a in range(-80, 81, 20):                                   # 拱石的缝
        ca, sa = math.sin(math.radians(a)), -math.cos(math.radians(a))
        L.put(line([(62 + ca * 44, 150 + sa * 40), (62 + ca * 54, 150 + sa * 49)]) & trim, WALL, 3)
    L.cut(am)
    # 发射井：砌了一圈井壁
    sm = shaft_mask()
    lin = grow(sm, 7) & ~sm & rect(0, 0, W - 1, 62)
    L.put(lin, WALL, 4)
    L.put(lin & (XC - YC > 330), WALL, 2.6)
    for y in range(6, 56, 12):
        L.put(rect(220, y, 430, y) & lin, WALL, 2)
    L.put(grow(sm, 7) & ~grow(sm, 5) & rect(0, 54, W - 1, 60), WALL, 6)
    L.cut(sm)
    # 井口照下来的天光：斜斜的一片，两档，硬边
    beam1 = poly([(290, 52), (408, 52), (640, FLOOR), (430, FLOOR)])
    beam2 = poly([(316, 52), (390, 52), (590, FLOOR), (470, FLOOR)])
    L.lit(beam1, (236, 242, 236), .13); L.lit(beam2, (242, 246, 238), .12)
    # 风管：从右边进来，拐下去接气罐
    cyl_h(L, 438, 66, W - 1, 84, CRM)
    for x in (470, 540, 612, 676):
        cyl_h(L, x, 64, x + 4, 86, YEL)
        for y in (67, 75, 83):
            bolt(L, x + 2, y, YEL, 1)
    L.put(rect(438, 64, 442, 86), MET, 2); L.put(rect(438, 64, 438, 86), MET, 4)
    for x in (500, 574, 650):                                     # 吊架
        L.put(rect(x, 44, x + 1, 64), MET, 2); L.put(rect(x - 3, 86, x + 4, 87), MET, 1)
    wear(L, rect(438, 66, W - 1, 84), 13, .9, .5, 7)
    L.shade(shift(rect(438, 66, W - 1, 84), 0, 9) & ~rect(438, 66, W - 1, 84), .82)
    # 电缆桥架：三根线，垂度不一样
    for k, (c, sag) in enumerate([(DARK[1], 5), (DARK[2], 8), (oklch(.50, .08, 30), 3)]):
        for (xa, xb) in [(150, 300), (300, 436)]:
            pts = [(x, 170 + k * 3 + sag * math.sin((x - xa) / (xb - xa) * math.pi)) for x in range(xa, xb + 1, 3)]
            L.flat(line(pts), c)
    for x in (150, 300, 436):
        L.put(rect(x - 1, 164, x + 1, 180), MET, 2); L.put(rect(x - 3, 180, x + 3, 181), MET, 1)
    # 通风格栅和一块告示牌
    box(L, 590, 140, 626, 162, MET, 2)
    for y in range(144, 160, 4):
        L.put(rect(594, y, 622, y + 1), MET, 0); L.put(rect(594, y + 2, 622, y + 2), MET, 3)
    drips(L, rect(590, 163, 626, 164), 3, 6, .88)
    box(L, 664, 96, 700, 122, YEL, 4)
    paw(L, 668, 102, INK); L.put(rect(676, 103, 696, 104), YEL, 1); L.put(rect(676, 108, 690, 109), YEL, 1); L.put(rect(676, 113, 694, 114), YEL, 1)
    # 墙上刻的「正」字，数日子（也可能是数别的）
    tx = 160
    for i in range(5):
        x = tx + i * 11; y = 153
        full5 = i < 4
        L.shade(rect(x, y, x + 6, y), .78); L.shade(rect(x + 3, y, x + 3, y + 7), .78)
        L.shade(rect(x + 3, y + 3, x + 6, y + 3), .78); L.shade(rect(x + 1, y + 3, x + 1, y + 7), .78)
        if full5:
            L.shade(rect(x, y + 8, x + 7, y + 8), .78)
    return L


# ================================================================ 大炮（炮管、支架、气罐）
BX0, BY0 = WCX - 78 * D, WCY - 78 * D          # 炮管从转轮边上出去
BX1, BY1 = WCX - 420 * D, WCY - 420 * D
BH = 21                                         # 半宽


def L_cannon():
    L = Layer('cannon')
    # 立柱桁架：托着炮管，脚踩在地上
    for x in (424, 446):
        cyl_v(L, x, 168, x + 3, FLOOR, MET, 1)
    for y in range(176, FLOOR - 12, 34):
        L.put(line([(427, y), (446, y + 30)], 2), MET, 2); L.put(line([(446, y), (427, y + 30)], 2), MET, 3)
        L.put(rect(424, y - 2, 449, y), MET, 3); L.put(rect(424, y - 2, 449, y - 2), MET, 4)
    box(L, 418, FLOOR - 7, 455, FLOOR, MET, 2)
    for x in (421, 452):
        bolt(L, x, FLOOR - 4, MET, 0)
    # 托架：一个半圆的鞍座抱着炮管
    sad, t, s = band(WCX - 150 * D, WCY - 150 * D, WCX - 186 * D, WCY - 186 * D, 29)
    L.put(sad, MET, 2.2 + t * 1.2)
    L.put(poly([(418, 168), (454, 168), (448, 150), (424, 132)]), MET, 2)
    L.put(line([(418, 168), (424, 132)], 1), MET, 4)
    # 炮管
    bm, t, s = band(BX0, BY0, BX1, BY1, BH)
    lv = np.select([t > .86, t > .42, t > -.02, t > -.5, t > -.84, t > -.94], [4, 6, 5, 4, 3, 2], 3)
    L.put(bm, CRM, lv)
    sd = s * 342 * 1.0                           # 沿着炮管的像素距离
    # 一节一节的接缝（断开的，不是一条贯穿的亮线）
    for d0 in (58, 126, 196, 262, 330):
        seam = bm & (np.abs(sd - d0) < .8)
        L.shade(seam & (noise(4, d0) > -.5), .86)
    wear(L, bm, 21, .93, .42, 11)
    wear(L, bm & (t < 0), 22, .9, .5, 6)
    # 掉漆露出底下的铁
    chips = bm & (noise(6, 91) + .6 * noise(2.5, 92) > 1.2)
    L.put(chips, MET, 3)
    L.put(chips & shift(~chips, 1, 1), MET, 2)
    # 箍：明黄，厚一圈，带螺栓
    for d0 in (30, 96, 164, 232, 300):
        hm, ht, hs = band(BX0 - d0 * D, BY0 - d0 * D, BX0 - (d0 + 8) * D, BY0 - (d0 + 8) * D, BH + 3)
        hl = np.select([ht > .86, ht > .42, ht > -.02, ht > -.5, ht > -.84], [3, 6, 5, 4, 3], 2)
        L.put(hm, YEL, hl)
        L.put(hm & (hs > .8), YEL, hl - 1)
        for tt in (-.7, -.25, .2, .65):
            px, py = BX0 - (d0 + 4) * D + tt * (BH + 3) * D, BY0 - (d0 + 4) * D - tt * (BH + 3) * D
            bolt(L, int(px), int(py), YEL, 1)
        L.shade(shift(hm, -2, 2) & bm & ~hm, .88)
    # 炮身上的漆字：一个爪印、一串编号、一个朝上的箭头
    cx, cy = int(BX0 - 128 * D), int(BY0 - 128 * D)
    for (dx, dy) in [(0, 1), (1, 0), (3, 0), (4, 1), (1, 2), (2, 2), (3, 2), (1, 3), (2, 3), (3, 3), (2, 4)]:
        L.flat(rect(cx - 5 + dx * 2, cy - 5 + dy * 2, cx - 4 + dx * 2, cy - 4 + dy * 2), SEALP)
    L.shade(rect(cx - 6, cy - 6, cx + 6, cy + 6) & (noise(2.2, 5) > .45), .93)
    digits(L, '07', int(BX0 - 62 * D) + 2, int(BY0 - 62 * D) - 6, MET[2], 1)
    # 驻退筒：贴着炮管下沿的两根细缸，活塞杆伸出来接在箍上
    for off, d0, d1 in [(-BH - 7, 6, 104), (BH + 7, 6, 104)]:
        ox, oy = off * D, -off * D
        cm, ct, cs = band(BX0 - d0 * D + ox, BY0 - d0 * D + oy, BX0 - d1 * D + ox, BY0 - d1 * D + oy, 5)
        L.put(cm, MET, 3 + ct * 1.6)
        rm, rt, rs = band(BX0 - d1 * D + ox, BY0 - d1 * D + oy, BX0 - (d1 + 22) * D + ox, BY0 - (d1 + 22) * D + oy, 2)
        L.put(rm, MET, 4 + rt)
        em, _, _ = band(BX0 - (d1 - 4) * D + ox, BY0 - (d1 - 4) * D + oy, BX0 - d1 * D + ox, BY0 - d1 * D + oy, 6)
        L.put(em, YEL, 3)
        lug, _, _ = band(BX0 - (d1 + 20) * D + ox, BY0 - (d1 + 20) * D + oy, BX0 - (d1 + 26) * D + ox, BY0 - (d1 + 26) * D + oy, 4)
        L.put(lug, YEL, 2)
    # 气罐：立着的大罐子，圆顶，三道箍，一只压力表
    tx0, tx1, ty0 = 662, 708, 168
    cyl_v(L, tx0, ty0, tx1, FLOOR - 10, CRM)
    dome = ell(tx0, ty0 - 14, tx1, ty0 + 14) & rect(tx0, ty0 - 14, tx1, ty0)
    L.put(dome, CRM, np.select([XC < tx0 + 6, XC < tx0 + 18, XC < tx0 + 28, XC < tx0 + 38], [5, 6, 5, 4], 3))
    L.put(edge(dome, 0, -1), CRM, 6)
    for y in (ty0 + 2, ty0 + 62, ty0 + 122):
        cyl_v(L, tx0 - 1, y, tx1 + 1, y + 4, YEL)
        for x in (tx0 + 5, tx0 + 17, tx0 + 31, tx0 + 43):
            bolt(L, x, y + 2, YEL, 1)
    wear(L, rect(tx0, ty0, tx1, FLOOR - 10), 31, .92, .45, 9)
    drips(L, rect(tx0, ty0 + 67, tx1, ty0 + 68) | rect(tx0, ty0 + 127, tx1, ty0 + 128), 5, 9, .9)
    for x in (tx0 + 3, tx1 - 7):                                   # 罐脚
        box(L, x, FLOOR - 10, x + 4, FLOOR, MET, 2)
    L.put(rect(tx0 + 8, FLOOR - 10, tx1 - 8, FLOOR - 8), MET, 1)
    # 压力表：指针打在红区边上
    g = disc(tx0 + 23, ty0 + 34, 9.5)
    L.put(g, MET, 2); L.put(disc(tx0 + 23, ty0 + 34, 7.5), PAP, 4)
    L.put(disc(tx0 + 23, ty0 + 34, 7.5) & (YC > ty0 + 34) , PAP, 3)
    L.flat(ring(tx0 + 23, ty0 + 34, 5.5, 7.5) & (XC > tx0 + 25) & (YC < ty0 + 34), SEALP)
    L.flat(line([(tx0 + 23, ty0 + 34), (tx0 + 27, ty0 + 29)]), INK)
    L.put(edge(g, -1, -1), MET, 4)
    # 罐顶的管子接到风管上
    cyl_v(L, tx0 + 19, 86, tx0 + 26, ty0 - 13, MET, 1)
    cyl_h(L, tx0 + 17, 118, tx0 + 28, 122, YEL)
    # 罐身的漆字
    paw(L, tx0 + 10, ty0 + 84, SEALP)
    digits(L, '428', tx0 + 18, ty0 + 84, MET[2])
    # 送气管的右半截：罐子 → 阀门（左半截接到轮轴，画在轮子前面那层）
    cyl_h(L, 600, 244, tx0, 256, MET)
    cyl_h(L, 656, 242, 660, 258, YEL)
    return L


# ================================================================ 转轮
SLOT_R0, SLOT_R1, SLOT_H = 42, 82, 12.5
ANG = [0, 45, 90, 135, 180, 225, 270, 315]      # 顺时针，从正上开始


def slot(a, r0=SLOT_R0, r1=SLOT_R1, half=SLOT_H):
    sa, ca = math.sin(math.radians(a)), -math.cos(math.radians(a))
    return band(WCX + sa * r0, WCY + ca * r0, WCX + sa * r1, WCY + ca * r1, half)


def L_wheel():
    L = Layer('wheel')
    dx, dy = XC - WCX, YC - WCY
    rr = np.hypot(dx, dy); th = np.degrees(np.arctan2(dx, -dy)) % 360
    # 齿圈
    teeth = (rr <= WR + 3) & (rr > WR - 1) & ((th % 6) < 3.2)
    L.put(teeth, MET, 2)
    rim = (rr <= WR) & (rr > WR - 9)
    lit = (dx * -.62 + dy * -.78) / np.maximum(rr, 1)
    L.put(rim, MET, 2.6 + lit * 1.7)
    L.put((rr <= WR) & (rr > WR - 1.2) & (lit > .25), MET, 5)
    L.put((rr <= WR - 7.6) & (rr > WR - 9), MET, 1)
    for a in range(0, 360, 15):
        x, y = WCX + math.sin(math.radians(a + 7)) * (WR - 4.5), WCY - math.cos(math.radians(a + 7)) * (WR - 4.5)
        bolt(L, int(x), int(y), MET, 0)
    # 盘面：奶白的漆，左上亮、右下暗，分三档，硬边
    face = rr <= WR - 9
    shade = (dx * -.62 + dy * -.78) / WR
    L.put(face, CRM, 4.3 + shade * 1.6 + noise(26, 71) * .35)
    wear(L, face, 72, .93, .5, 10)
    # 八块扇形板的缝，缝两头有螺栓
    for a in range(0, 360, 45):
        a2 = a + 22.5
        sx, sy = math.sin(math.radians(a2)), -math.cos(math.radians(a2))
        sm = line([(WCX + sx * 30, WCY + sy * 30), (WCX + sx * (WR - 10), WCY + sy * (WR - 10))])
        L.shade(sm & (noise(5, int(a)) > -.55), .82)
        for r_ in (36, 56, 74):
            bolt(L, int(WCX + sx * r_ + 2), int(WCY + sy * r_ + 1), CRM, 2)
    # 八个格子：金属框 + 里面的暗槽
    for i, a in enumerate(ANG):
        m, t, s = slot(a)
        fr = grow(m, 2) & face
        L.put(fr, MET, 2.6 + (dx * -.62 + dy * -.78) / WR * 1.2)
        L.put(edge(fr, -1, -1), MET, 5)
        L.put(m, DARK, 2)
        L.put(m & shift(~m, 1, 1), DARK, 1)
        # 格子的号码
        sx, sy = math.sin(math.radians(a + 15)), -math.cos(math.radians(a + 15))
        digits(L, str(i + 1), int(WCX + sx * 70) - 1, int(WCY + sy * 70) - 2, MET[2])
    # 掉漆
    chips = face & (noise(5, 201) + .6 * noise(2.2, 202) > 1.05)
    for a in ANG:
        chips &= ~grow(slot(a)[0], 3)
    L.put(chips, MET, 3)
    return L


def L_wheel_caps(place):
    """转轮里的七只胶囊（左上那一格对着炮管，被炮闩挡住）。"""
    L = Layer('wheel_caps')
    for i, a in enumerate(ANG):
        if a == 315:
            continue
        n = 6 + i
        spr = rot_sprite(B.capsule(n, seal=True), a)
        r_ = (SLOT_R0 + SLOT_R1) / 2
        cx, cy = WCX + math.sin(math.radians(a)) * r_, WCY - math.cos(math.radians(a)) * r_
        x, y = int(round(cx - spr.shape[1] / 2)), int(round(cy - spr.shape[0] / 2))
        L.paste(spr, x, y)
        place.append(dict(件='胶囊', 宝宝=n, 在哪='转轮%d号格' % (i + 1), x=x, y=y, 转=a))
    return L


def L_wheel_front():
    L = Layer('wheel_front')
    dx, dy = XC - WCX, YC - WCY
    rr = np.hypot(dx, dy)
    # 轮轴盖：气从这里进来
    hub = rr <= 26
    L.put(hub, MET, 3 + (dx * -.62 + dy * -.78) / 26 * 1.6)
    L.put((rr <= 26) & (rr > 24.5) & (dx + dy > 0), MET, 1)
    L.put((rr <= 26) & (rr > 24.8) & (dx + dy < -12), MET, 5)
    L.put(rr <= 15, YEL, 4 + (dx * -.62 + dy * -.78) / 15 * 1.5)
    L.put((rr <= 15) & (rr > 13.6) & (dx + dy > 0), YEL, 2)
    for a in range(0, 360, 45):
        bolt(L, int(WCX + math.sin(math.radians(a + 22)) * 20.5), int(WCY - math.cos(math.radians(a + 22)) * 20.5), MET, 0)
    L.put(rr <= 6, MET, 1); L.put((rr <= 6) & (dx + dy < -3), MET, 3)
    # 轮轴盖上一截弯头：气管从轮子背后接进来（右半截在大炮那层）
    cyl_h(L, WCX + 2, 245, WCX + 16, 255, MET)
    cyl_h(L, WCX + 14, 243, WCX + 17, 257, YEL)
    # 阀门：一只手轮
    vx, vy = 648, 250
    cyl_h(L, vx - 8, 240, vx + 8, 260, MET)
    cyl_v(L, vx - 2, 226, vx + 2, 240, MET, 1)
    hw = ring(vx, 222, 7.2, 10.2)
    L.put(hw, ramp((.45, .12, 20), (.55, .15, 25), (.66, .15, 32), (.76, .12, 40)), 1.6 + (XC - vx) * -.08 + (YC - 222) * -.1)
    VR = ramp((.45, .12, 20), (.55, .15, 25), (.66, .15, 32), (.76, .12, 40))
    L.put(rect(vx - 9, 222, vx + 9, 222) | rect(vx, 213, vx, 231), VR, 1)
    L.put(disc(vx + .5, 222.5, 2.6), VR, 2)
    # 炮闩：扣在转轮左上那一格上，把格子和炮管锁在一起
    bm, t, s = band(WCX - 50 * D, WCY - 50 * D, WCX - 106 * D, WCY - 106 * D, 26)
    L.put(bm, MET, np.select([t > .86, t > .4, t > -.1, t > -.6], [3, 5, 4, 3], 2))
    L.put(bm & (s < .08), MET, 1)
    L.put(bm & (s > .93), MET, 2)
    # 两道黄黑警示条（短的，不贯穿）
    hz = bm & (s > .12) & (s < .26)
    k = ((XC + YC) // 5).astype(int) % 2 == 0
    L.put(hz & k, YEL, 4); L.put(hz & ~k, DARK, 1)
    L.put(hz & (t > .86), YEL, 2)
    # 锁销和一盏青色的「就绪」灯
    for tt in (-.62, .62):
        px, py = WCX - 78 * D + tt * 26 * D, WCY - 78 * D - tt * 26 * D
        L.put(disc(px, py, 4.6), YEL, 3); L.put(disc(px - .8, py - .8, 2.2), YEL, 5); L.put(disc(px + .5, py + .5, 1.2), MET, 1)
    lx, ly = WCX - 90 * D, WCY - 90 * D
    L.put(disc(lx, ly, 4.5), MET, 1); L.flat(disc(lx, ly, 3.2), CYAND); L.flat(disc(lx - .8, ly - .8, 1.6), CYAN)
    wear(L, bm, 55, .9, .5, 6)
    # 每个格子前面一块玻璃：左上角两道短的斜反光
    for a in ANG:
        if a == 315:
            continue
        r_ = (SLOT_R0 + SLOT_R1) / 2
        cx, cy = WCX + math.sin(math.radians(a)) * r_, WCY - math.cos(math.radians(a)) * r_
        m = slot(a)[0]
        g1 = line([(cx - 9, cy - 3), (cx - 2, cy - 10)]) | line([(cx - 9, cy + 1), (cx - 6, cy - 2)])
        L.a[g1 & m] = (L.a[g1 & m] * 0 + np.array((236, 246, 244))).astype(np.uint8); L.al |= g1 & m
    # 底座：轮子坐在两只托辊上
    for x in (500, 596):
        rm = disc(x, 334, 9.5)
        L.put(rm, MET, 3 + (XC - x) * -.1 + (YC - 334) * -.12); L.put(disc(x, 334, 3), YEL, 3)
    base = poly([(476, FLOOR), (486, 330), (610, 330), (620, FLOOR)])
    L.put(base, MET, 2.4 + noise(14, 9) * .5)
    L.put(rect(486, 330, 610, 330), MET, 4); L.put(line([(476, FLOOR), (486, 330)]), MET, 4)
    k2 = ((XC - YC) // 6).astype(int) % 2 == 0
    hz2 = rect(490, 337, 606, 341)
    L.put(hz2 & k2, YEL, 4); L.put(hz2 & ~k2, DARK, 1)
    wear(L, hz2, 66, .8, .35, 4)
    for x in (481, 546, 614):
        bolt(L, x, FLOOR - 3, MET, 0)
    # 驱动的小齿轮和电机：咬着齿圈
    gx, gy = 470, 318
    g = (np.hypot(XC - gx, YC - gy) <= 10 + 2 * (((np.degrees(np.arctan2(XC - gx, YC - gy)) % 30) < 15)))
    L.put(g, MET, 2 + (XC - gx) * -.08 + (YC - gy) * -.1)
    L.put(disc(gx, gy, 4), YEL, 3); L.put(disc(gx, gy, 1.5), MET, 0)
    box(L, 452, 328, 476, FLOOR, CRM, 3, 3)
    L.put(rect(456, 333, 462, 334), DARK, 1); L.put(rect(456, 337, 462, 338), DARK, 1); L.flat(rect(469, 333, 470, 334), CYAN)
    return L


# ================================================================ 传送带、工位、合同
BX_0, BX_1, BTOP = 214, 402, 265


def L_main(place):
    L = Layer('main')
    # ---- 地面
    L.put(rect(0, FLOOR, W - 1, H - 1), WALL, 3 + noise(40, 3, 9) * .6)
    L.put(rect(0, FLOOR, W - 1, FLOOR), WALL, 6)
    L.put(rect(0, FLOOR + 1, W - 1, FLOOR + 2) & (noise(8, 6) > -.3), WALL, 5)
    L.put(rect(0, FLOOR + 9, W - 1, FLOOR + 9) & (noise(11, 8) > -.5), WALL, 2)
    r = np.random.default_rng(3)
    for x in range(-10, W, 62):                                   # 地板的缝
        x2 = x + int(r.integers(-8, 9))
        L.put(rect(x2, FLOOR + 1, x2, FLOOR + 8) & (speck(x2 + 9, .8)), WALL, 2)
    # 地面前沿：一道磨花了的黄线，然后往下是暗的
    yl = rect(0, FLOOR + 5, W - 1, FLOOR + 6) & (noise(6, 12) + noise(2.5, 13) * .5 > -.25)
    L.put(yl, YEL, 4)
    L.put(rect(0, FLOOR + 10, W - 1, FLOOR + 24), WALL, 1.6 + noise(30, 14, 6) * .5)
    L.put(rect(0, FLOOR + 25, W - 1, H - 1), FG, 2)
    wear(L, rect(0, FLOOR, W - 1, FLOOR + 9), 15, .92, .4, 12)
    # 传送带和机器落在地上的影子
    for (x0, x1) in [(BX_0 - 4, BX_1 + 60), (470, 626), (656, 712), (60, 118)]:
        L.shade(rect(x0, FLOOR, x1, FLOOR + 3), .8)

    # ---- 龙门架：横梁在上面，工位的家伙都吊在它底下
    for x in (BX_0 + 2, 303):
        cyl_v(L, x, 196, x + 4, FLOOR, MET, 1)
        box(L, x - 3, FLOOR - 5, x + 7, FLOOR, MET, 2)
    L.put(rect(BX_0 - 6, 190, 404, 197), MET, 3)
    L.put(rect(BX_0 - 6, 190, 404, 190) & (noise(6, 31) > -.6), MET, 5)
    L.put(rect(BX_0 - 6, 196, 404, 197), MET, 1)
    for x in range(BX_0, 404, 14):
        L.put(rect(x, 193, x + 5, 194), MET, 1)
    L.put(rect(404, 186, 426, 199), MET, 2)                       # 接到炮架的立柱上

    # ---- 传送带
    belt = rect(BX_0, BTOP, BX_1, BTOP + 3)
    L.put(belt, BELT, 2); L.put(rect(BX_0, BTOP, BX_1, BTOP) & (noise(5, 44) > -.7), BELT, 3)
    for x in range(BX_0 + 3, BX_1, 9):                            # 带子上的防滑条
        L.put(rect(x, BTOP + 1, x, BTOP + 3), BELT, 1)
    fr = rect(BX_0 - 2, BTOP + 4, BX_1 + 2, BTOP + 10)
    L.put(fr, CRM, 4); L.put(rect(BX_0 - 2, BTOP + 4, BX_1 + 2, BTOP + 4), CRM, 2)
    L.put(rect(BX_0 - 2, BTOP + 5, BX_1 + 2, BTOP + 5) & (noise(7, 45) > -.5), CRM, 6)
    L.put(rect(BX_0 - 2, BTOP + 10, BX_1 + 2, BTOP + 10), CRM, 2)
    wear(L, fr, 46, .9, .45, 6)
    for x in range(BX_0 + 4, BX_1, 12):                           # 托辊
        L.put(rect(x, BTOP + 6, x + 2, BTOP + 8), MET, 1); L.put(rect(x, BTOP + 6, x, BTOP + 6), MET, 4)
    L.put(rect(BX_0, BTOP + 13, BX_1, BTOP + 14), BELT, 1)         # 回程的带子，垂一点
    L.put(curve([(BX_0, BTOP + 14), (270, BTOP + 17), (340, BTOP + 16), (BX_1, BTOP + 14)], 2), BELT, 1)
    for d in (disc(BX_0, BTOP + 7, 7.5), disc(BX_1, BTOP + 7, 7.5)):   # 两头的滚筒
        L.put(d, MET, 2); L.put(d & shift(d, 2, 2), MET, 3)
    L.put(disc(BX_0, BTOP + 7, 2.5), YEL, 4); L.put(disc(BX_1, BTOP + 7, 2.5), YEL, 4)
    for x in (236, 300, 372):                                     # 腿：A 字的，带脚
        L.put(line([(x, BTOP + 11), (x - 6, FLOOR)], 3), MET, 2); L.put(line([(x + 4, BTOP + 11), (x + 10, FLOOR)], 3), MET, 3)
        L.put(rect(x - 4, 308, x + 8, 309), MET, 2)
        box(L, x - 9, FLOOR - 3, x - 3, FLOOR, MET, 1, bevel=False); box(L, x + 7, FLOOR - 3, x + 13, FLOOR, MET, 1, bevel=False)
    box(L, 252, 296, 284, 322, CRM, 3, 5)                          # 带子底下的电机箱
    L.put(rect(256, 301, 266, 302), DARK, 1); L.put(rect(256, 305, 266, 306), DARK, 1); L.put(rect(256, 309, 266, 310), DARK, 1)
    L.flat(rect(276, 301, 277, 302), CYAN); L.put(rect(274, 314, 280, 318), YEL, 3)
    L.put(curve([(284, 310), (296, 326), (312, 330), (330, 344)], 2), DARK, 1)
    wear(L, rect(252, 296, 284, 322), 9, .9, .4, 5)

    # ---- 工位一：过秤。带子上一只秤盘，上面吊着表盘，青色的光往下扫
    sx = 232
    box(L, sx - 14, BTOP - 4, sx + 14, BTOP - 1, YEL, 4, 2)
    L.put(rect(sx - 10, BTOP - 1, sx + 10, BTOP), MET, 1)
    cyl_v(L, sx - 2, 198, sx + 1, 206, MET, 1)
    dial = disc(sx, 215, 10.5)
    L.put(dial, MET, 2); L.put(disc(sx, 215, 8.5), PAP, 4); L.put(disc(sx, 215, 8.5) & (YC > 217), PAP, 3)
    for a in range(-120, 121, 40):
        L.flat(rect(int(sx + math.sin(math.radians(a)) * 6.5), int(215 - math.cos(math.radians(a)) * 6.5), int(sx + math.sin(math.radians(a)) * 6.5), int(215 - math.cos(math.radians(a)) * 6.5)), INK)
    L.flat(line([(sx, 215), (sx - 4, 210)]), SEALP); L.put(edge(dial, -1, -1), MET, 4)
    L.put(rect(sx - 4, 225, sx + 4, 227), MET, 2); L.flat(rect(sx - 2, 228, sx + 2, 228), CYAN)
    place.append(dict(件='扫描的光', x=sx - 13, y=229, 说明='从 (%d,229) 往下张开到秤盘，画在 光 那层' % sx))

    # ---- 工位二：扣筒。上面一根装空筒的玻璃管，一只夹子夹着筒往下扣
    cx2 = 274
    tube = rect(cx2 - 14, 52, cx2 + 13, 188)
    L.put(rect(cx2 - 16, 186, cx2 + 15, 198), CRM, 4); L.put(rect(cx2 - 16, 186, cx2 + 15, 186), CRM, 6); L.put(rect(cx2 - 16, 197, cx2 + 15, 198), CRM, 2)
    L.put(rect(cx2 - 16, 190, cx2 + 15, 191), YEL, 4)
    for y in (96, 142):                                           # 管子的卡箍
        L.put(rect(cx2 - 16, y, cx2 + 15, y + 2), MET, 3); L.put(rect(cx2 - 16, y, cx2 + 15, y), MET, 5)
        L.put(rect(cx2 + 16, y, cx2 + 24, y + 1), MET, 2)
    L.put(rect(cx2 + 24, 60, cx2 + 26, 186), MET, 2)               # 管子背后的支杆
    # 夹子：两根导杆 + 两只爪
    for x in (cx2 - 13, cx2 + 12):
        L.put(rect(x, 199, x + 1, 222), MET, 4)
    L.put(rect(cx2 - 15, 221, cx2 + 14, 224), YEL, 4); L.put(rect(cx2 - 15, 221, cx2 + 14, 221), YEL, 6); L.put(rect(cx2 - 15, 224, cx2 + 14, 224), YEL, 2)
    L.put(rect(cx2 - 15, 225, cx2 - 13, 232), MET, 2); L.put(rect(cx2 + 12, 225, cx2 + 14, 232), MET, 2)

    # ---- 工位三：盖章。一只机械臂，头上是印章，刚从玻璃上抬起来
    ax = 344
    cyl_v(L, ax + 9, 198, ax + 13, 214, MET, 1)
    L.put(disc(ax + 11.5, 216.5, 4.5), YEL, 4); L.put(disc(ax + 11, 216, 1.6), MET, 1)
    arm, t, s = band(ax + 11.5, 216.5, ax + 22, 238, 2.6)
    L.put(arm, CRM, 4 + t)
    L.put(disc(ax + 22.5, 238.5, 3.6), YEL, 4); L.put(disc(ax + 22, 238, 1.3), MET, 1)
    arm2, t, s = band(ax + 22, 238.5, ax + 11, 250, 2.3)
    L.put(arm2, CRM, 4 + t)
    L.put(rect(ax + 6, 247, ax + 12, 255), MET, 2)
    L.flat(rect(ax + 4, 246, ax + 5, 256), SEALP); L.put(rect(ax + 6, 247, ax + 6, 255), MET, 4)
    # 印泥盒吊在旁边
    box(L, ax + 26, 200, ax + 38, 207, MET, 2); L.flat(rect(ax + 28, 208, ax + 36, 209), SEALP)

    # ---- 带子尽头：翻倒架 + 滚槽 + 顶杆
    L.put(rect(404, 262, 462, 264), MET, 3); L.put(rect(404, 262, 462, 262), MET, 5)
    for x in range(407, 460, 7):
        L.put(disc(x + .5, 259.5, 2.6), MET, 2); L.put(rect(x - 1, 258, x - 1, 258), MET, 5)
    L.put(rect(404, 265, 462, 270), CRM, 3); L.put(rect(404, 270, 462, 270), CRM, 1)
    for x in (410, 452):
        L.put(rect(x, 271, x + 3, FLOOR), MET, 2); L.put(rect(x, 271, x, FLOOR), MET, 3)
    box(L, 406, FLOOR - 3, 458, FLOOR, MET, 1, bevel=False)
    # 翻倒架：一只 L 形的托盘，轴在右下，正翻到一半
    px, py = 429, 259
    back_ = band(428.5, 259, 398, 228.5, 1.8)[0]
    L.put(back_, YEL, 4); L.put(back_ & shift(back_, 1, -1) & shift(back_, -1, 1) & shift(back_, 0, 1), YEL, 2)
    foot = band(427, 257.5, 445, 239.5, 1.8)[0]
    L.put(foot, YEL, 3)
    rod = band(416, 262, 412, 246, 1.3)[0]                       # 底下顶着托盘的小气缸
    L.put(rod, MET, 4)
    L.put(disc(px + .5, py + .5, 4.6), YEL, 4); L.put(disc(px, py, 1.6), MET, 1)
    place.append(dict(件='翻倒架', 轴=[px, py], 说明='托盘绕轴转：立着 0°，倒下 90°（头朝左），图里是 45°'))
    # 顶杆：一只横着的气缸，在滚槽上面，把躺倒的胶囊推进轮子的格子
    cyl_h(L, 404, 240, 420, 247, CRM); L.put(rect(404, 240, 405, 247), YEL, 3); L.put(rect(419, 240, 420, 247), YEL, 3)
    L.put(rect(421, 243, 428, 244), MET, 5); L.put(rect(428, 240, 430, 247), MET, 2)

    # ---- 计数牌：吊在梁上的翻页牌
    bx0, by0, bx1, by1 = 146, 88, 228, 148
    for x in (bx0 + 10, bx1 - 11):
        L.put(rect(x, 50, x + 1, by0), MET, 2)
    box(L, bx0, by0, bx1, by1, DARK, 1, 4)
    L.put(rect(bx0 + 2, by0 + 2, bx1 - 2, by1 - 2), DARK, 2)
    L.put(rect(bx0, by0, bx1, by0), MET, 3)
    # 上排：这个月已经发了多少（青色）；下排：合同还差多少（粉红，前面一个减号）
    def flap(x, y, ch, rgb):
        L.put(rect(x, y, x + 10, y + 17), DARK, 0); L.put(rect(x, y, x + 10, y), DARK, 3)
        L.put(rect(x, y + 8, x + 10, y + 8), DARK, 1)
        digits(L, ch, x + 2, y + 4, rgb, 2)
        L.put(rect(x, y + 8, x + 1, y + 8), DARK, 3); L.put(rect(x + 9, y + 8, x + 10, y + 8), DARK, 3)
    # 左边两个小图标：一只胶囊、一张合同
    L.put(rrect(bx0 + 6, by0 + 8, bx0 + 14, by0 + 22, 2), ramp((.66, .10, 205), (.86, .10, 195)), 1)
    L.put(rect(bx0 + 6, by0 + 8, bx0 + 14, by0 + 10), YEL, 4); L.put(rect(bx0 + 6, by0 + 20, bx0 + 14, by0 + 22), YEL, 4)
    L.put(rect(bx0 + 8, by0 + 12, bx0 + 8, by0 + 17), PAP, 4)
    L.put(rect(bx0 + 6, by0 + 35, bx0 + 14, by0 + 50), PAP, 3)
    for y in (38, 41, 44):
        L.flat(rect(bx0 + 8, by0 + y, bx0 + 12, by0 + y), INK)
    L.flat(rect(bx0 + 10, by0 + 47, bx0 + 12, by0 + 48), SEALP)
    for i, ch in enumerate('0428'):
        flap(bx0 + 22 + i * 13, by0 + 7, ch, CYAN)
    L.flat(rect(bx0 + 17, by0 + 42, bx0 + 20, by0 + 43), SEALP)
    for i, ch in enumerate('9572'):
        flap(bx0 + 22 + i * 13, by0 + 34, ch, SEALP)
    L.put(rect(bx0 + 4, by0 + 29, bx1 - 4, by0 + 29) & (noise(5, 3) > -.6), DARK, 3)
    place.append(dict(件='计数牌', x=bx0, y=by0, 说明='上排「本月已发」青色 0428，下排「合同还差」粉色 -9572；每格 11×18，可以一格一格翻'))

    # ---- 合同：钉在柱子上，太长了，下半截堆在地上
    px0, px1 = 118, 144
    sc = rect(px0, 96, px1, 330)
    L.put(sc, PAP, 3.4 + noise(60, 17, 30) * .5)
    L.put(rect(px0, 96, px0 + 1, 330), PAP, 4); L.put(rect(px1 - 2, 96, px1, 330), PAP, 2)
    wav = curve([(px1, 96), (px1 + 1, 150), (px1 - 1, 210), (px1 + 1, 270), (px1, 330)], 1)
    L.put(wav, PAP, 1)
    L.put(rect(px0 - 2, 92, px1 + 2, 97), MET, 2); L.put(rect(px0 - 2, 92, px1 + 2, 92), MET, 4)
    bolt(L, px0 + 2, 95, YEL, 2); bolt(L, px1 - 2, 95, YEL, 2)
    r2 = np.random.default_rng(31)
    y = 102
    while y < 326:
        kind = r2.random()
        if kind < .12:                                            # 一段条款的标题：粗一点
            L.flat(rect(px0 + 4, y, px0 + 4 + int(r2.integers(8, 14)), y + 1), INK); y += 5
        elif kind < .2:                                           # 盖过的章
            paw(L, px0 + int(r2.integers(12, 19)), y, SEALP); y += 8
        elif kind < .26:                                          # 被划掉又重写的一行
            n_ = int(r2.integers(10, 18)); L.flat(rect(px0 + 4, y, px0 + 4 + n_, y), fade(np.array([INK]), PAP[3], .35)[0])
            L.flat(rect(px0 + 3, y, px0 + 6 + n_, y), SEALP) if r2.random() < .5 else None; y += 3
        else:
            x = px0 + 4
            while x < px1 - 5:
                n_ = int(r2.integers(2, 7))
                L.flat(rect(x, y, min(px1 - 4, x + n_), y), fade(np.array([INK]), PAP[3], .3)[0]); x += n_ + 2
            y += 3
    # 签名和两个章
    L.flat(curve([(px0 + 5, 312), (px0 + 8, 308), (px0 + 10, 313), (px0 + 13, 309), (px0 + 17, 312)], 1), INK)
    paw(L, px0 + 19, 316, SEALP)
    L.put(disc(px0 + 9, 321, 3.6), PAP, 3); L.flat(ring(px0 + 9, 321, 2.2, 3.6), oklch(.52, .10, 250)); L.flat(rect(px0 + 8, 320, px0 + 9, 321), oklch(.52, .10, 250))
    # 堆在地上的那几卷
    for (cx_, cy_, r_) in [(136, 338, 7.5), (120, 340, 5.5), (150, 341, 4.5)]:
        L.put(disc(cx_, cy_, r_), PAP, 3 + (XC - cx_) * -.12 + (YC - cy_) * -.14)
        L.put(ring(cx_, cy_, r_ * .45, r_ * .62), PAP, 1); L.put(disc(cx_, cy_, 1.2), PAP, 0)
    fold = poly([(118, 330), (144, 330), (150, 336), (128, 333), (112, 338), (114, 332)])
    L.put(fold, PAP, 3); L.put(line([(114, 333), (128, 333), (150, 337)]), PAP, 1)
    for x in range(px0 + 4, px1 - 4, 5):
        L.flat(rect(x, 331, x + 2, 331), fade(np.array([INK]), PAP[3], .4)[0])
    L.shade(rect(110, FLOOR, 158, FLOOR + 2), .8)

    # ---- 值班的小桌：发货单、印泥、没喝完的牛奶
    box(L, 60, 296, 112, 300, CRM, 4, 8)
    L.put(rect(60, 301, 112, 302), CRM, 2)
    for x in (64, 105):
        L.put(rect(x, 303, x + 3, FLOOR), CRM, 3); L.put(rect(x + 3, 303, x + 3, FLOOR), CRM, 2)
    L.put(rect(68, 322, 104, 323), CRM, 2)
    box(L, 64, 303, 86, 314, CRM, 3, 9); L.put(rect(73, 308, 77, 309), YEL, 3)      # 抽屉
    # 一摞发货单，最上面一张盖了章
    for k in range(5):
        L.put(rect(64 + (k % 2), 294 - k * 1, 80 + (k % 2), 294 - k), PAP, 3 if k % 2 else 4)
    L.put(rect(64, 288, 80, 290), PAP, 4); L.flat(rect(66, 289, 72, 289), INK)
    L.flat(rect(75, 289, 77, 290), SEALP)
    # 印泥盒 + 印章
    L.put(rect(84, 292, 93, 295), MET, 2); L.flat(rect(85, 292, 92, 292), SEALP)
    L.put(rect(87, 284, 90, 291), ramp((.42, .07, 45), (.55, .08, 55), (.66, .08, 62)), 1); L.put(rect(86, 282, 91, 284), ramp((.42, .07, 45), (.55, .08, 55), (.66, .08, 62)), 2)
    # 牛奶：玻璃杯，剩半杯
    L.flat(rect(99, 285, 105, 295), (214, 232, 232)); L.flat(rect(100, 290, 104, 294), (250, 248, 240))
    L.flat(rect(99, 285, 99, 295), (236, 246, 244)); L.flat(rect(105, 285, 105, 295), (150, 180, 196)); L.flat(rect(100, 295, 104, 295), (176, 200, 210))
    L.flat(rect(100, 290, 104, 290), (232, 230, 222))
    # 逗猫棒台灯：一根弯杆吊着一只发光的铃铛球
    L.put(curve([(110, 296), (112, 262), (104, 246), (90, 244)], 2), MET, 3)
    L.put(rect(108, 293, 113, 295), MET, 2)
    L.flat(rect(90, 245, 90, 251), INK)
    bl = disc(90.5, 256.5, 5.2)
    L.put(bl, YEL, 5 + (XC - 90) * -.2 + (YC - 256) * -.2); L.put(rect(87, 257, 94, 257), YEL, 2); L.flat(rect(90, 259, 91, 260), INK)
    return L


def L_caps(place):
    """传送带上的胶囊，一只一只都能单独挪。"""
    L = Layer('caps')
    # 空筒：玻璃管里摞着的
    cx2 = 274
    bk, fr = B.make_shell()
    empty = B.over(bk, fr)
    tb = np.zeros((137, 28, 4), np.uint8)
    tb[:, :, :3] = (204, 232, 232); tb[:, :, 3] = 46
    tb[:, 0] = (*B.GLASS_L, 255); tb[:, 27] = (*B.GLASS_R, 255); tb[:, 1, 3] = 120; tb[:, 24:27, 3] = 90; tb[:, 24:27, :3] = (150, 186, 204)
    L.paste(tb, cx2 - 14, 52)
    for k, y in enumerate(range(150, 30, -37)):
        L.paste(empty, cx2 - 11, y)
    for y in list(range(60, 92)) + list(range(104, 118)) + list(range(150, 176)):    # 管子上一道断开的反光
        L.lit(rect(cx2 - 11, y, cx2 - 10, y), (250, 252, 248), .7)
    # 工位一：秤盘上，还没装筒的宝宝（耳朵还竖着）
    b0 = dict(B.BABIES[9], ears=('up', 'up'))
    spr = B.make_baby(b0)
    L.paste(spr, 232 - 11, BTOP - 4 - 32)
    place.append(dict(件='宝宝', 宝宝=9, 在哪='秤盘', x=221, y=BTOP - 36))
    # 工位二：筒扣到一半，耳朵开始被压弯
    b1 = dict(B.BABIES[2], ears=('fold', 'up'))
    L.paste(B.make_baby(b1), cx2 - 11, BTOP - 36)
    L.paste(B.over(bk, fr)[:32], cx2 - 11, BTOP - 36 - 10)
    L.paste(fr[32:], cx2 - 11, BTOP - 4)
    place.append(dict(件='胶囊', 宝宝=2, 在哪='扣筒（筒还差 10 格落到底）', x=cx2 - 11, y=BTOP - 36))
    # 工位三之后：盖了章的
    for (x, n, tag) in [(322, 4, False), (374, 0, True)]:
        L.paste(B.capsule(n, seal=True, tag=tag), x, BTOP - 36)
        if tag:
            L.paste(B.make_tag(n), x + 20, BTOP - 36 + 7)
        place.append(dict(件='胶囊', 宝宝=n, 在哪='传送带', x=x, y=BTOP - 36, 吊牌=tag))
    # 翻倒架上的一只：倒到一半
    spr = rot_sprite(B.capsule(5, seal=True), 315)
    L.paste(spr, 400, 213)
    place.append(dict(件='胶囊', 宝宝=5, 在哪='翻倒架', x=400, y=213, 转=315))
    return L


# ================================================================ 成年人（占位，等人物线程定稿再换）
def L_folk():
    L = Layer('folk_placeholder')
    P = ramp((.50, .03, 300), (.58, .03, 300), (.66, .028, 300))
    # 女性：很大的一团，站在带子起点，手伸向秤盘
    body = blob([(160, 345), (154, 300), (158, 264), (172, 248), (192, 248), (206, 262), (210, 300), (206, 345)])
    head = blob([(166, 246), (168, 228), (182, 222), (197, 228), (199, 246), (183, 254)])
    ears = poly([(168, 232), (168, 218), (177, 225)]) | poly([(197, 232), (198, 218), (189, 225)])
    armm = blob([(200, 268), (214, 262), (224, 258), (225, 264), (214, 270), (202, 278)])
    L.put(body | head | ears | armm, P, 1)
    L.put((body | head | ears | armm) & shift(body | head | ears | armm, 3, 2) & shift(body | head | ears | armm, 0, 3) & (XC < 186), P, 2)
    L.put(rect(160, 338, 206, 345) & body, P, 0)
    return L


# ================================================================ 光（发光的东西和光晕，单独一层，可以开关）
def light_pass(img):
    """直接画在拼好的图上：硬边的光晕。返回新图。"""
    L = Layer(); L.a = img.copy(); L.al[:] = True
    # 扫描的青光：一个往下张开的扇面
    cone = poly([(230, 229), (234, 229), (245, 261), (219, 261)])
    L.lit(cone, CYAN, .22); L.lit(poly([(231, 229), (233, 229), (239, 261), (225, 261)]), CYAN, .2)
    # 铃铛灯的暖光
    L.glow(90, 257, (30, 20, 11), WARM, (.10, .12, .16))
    # 炮闩的就绪灯
    L.glow(WCX - 90 * D, WCY - 90 * D, (12, 7), CYAN, (.14, .18))
    # 计数牌的数字发一点光
    L.lit(rect(144, 86, 230, 150), (150, 220, 220), .05)
    return L.a


# ================================================================ 前景
def L_front():
    L = Layer('front')
    # 左下：一筐等着用的空胶囊，只是剪影
    for (x, y) in [(3, 322), (22, 317), (41, 324)]:
        L.put(rrect(x, y + 3, x + 15, y + 34, 2), FG, 3)
        L.put(ell(x, y - 2, x + 15, y + 8) & rect(x, y - 2, x + 15, y + 3), FG, 1); L.put(rect(x, y + 3, x + 15, y + 4), FG, 1)
        L.put(rect(x + 2, y + 7, x + 2, y + 16), FG, 3); L.put(rect(x + 2, y + 19, x + 2, y + 21), FG, 3)
        L.put(rect(x + 13, y + 5, x + 15, y + 34), FG, 1)
    crate = poly([(0, H), (0, 344), (60, 344), (64, H)])
    L.put(crate, FG, 1); L.put(rect(0, 344, 60, 345), FG, 3)
    for x in (8, 28, 48):
        L.put(rect(x, 348, x + 1, H - 1), FG, 0)
    L.put(rect(0, 362, 62, 363), FG, 0); L.put(rect(0, 364, 62, 364), FG, 2)
    # 右下：栏杆和一截粗管子
    L.put(rect(600, 372, W - 1, 375), FG, 1); L.put(rect(600, 372, W - 1, 372), FG, 3)
    for x in range(604, W, 26):
        L.put(rect(x, 372, x + 2, H - 1), FG, 1); L.put(rect(x, 372, x, H - 1), FG, 2)
    L.put(rect(600, 388, W - 1, 389), FG, 1)
    pipe = rect(310, 392, 600, H - 1)
    L.put(pipe, FG, 1); L.put(rect(310, 392, 600, 393), FG, 3); L.put(rect(310, 394, 600, 396), FG, 2)
    for x in (360, 470, 560):
        L.put(rect(x, 389, x + 5, H - 1), FG, 2); L.put(rect(x, 389, x + 5, 389), FG, 3)
    L.put(rect(62, 396, 310, H - 1), FG, 0)
    # 右上角垂下来的两根缆线
    L.put(curve([(W - 1, 20), (690, 60), (672, 40), (664, 0)], 3), FG, 1)
    L.put(curve([(W - 1, 60), (704, 96), (700, 130)], 2), FG, 1)
    L.put(rect(697, 130, 703, 138), FG, 2)
    return L


# ================================================================ 拼
def build():
    place = []
    sky, far, back = L_sky(), L_far(), L_back()
    cannon, wheel = L_cannon(), L_wheel()
    wcaps, wfront = L_wheel_caps(place), L_wheel_front()
    folk = L_folk()
    main, caps = L_main(place), L_caps(place)
    front = L_front()
    # 大炮和轮子投在后墙上的影子（硬边，往右下偏）
    sh = shift(cannon.al | wheel.al | wfront.al, 8, 10) & ~(cannon.al | wheel.al | wfront.al)
    back.shade(sh, .80)
    back.shade(shift(main.al & (YC < FLOOR), 5, 6) & ~main.al, .86)
    # 炮闩压在轮子上的影子；轮子压在炮架上的影子
    wheel.shade(shift(wfront.al, 3, 4) & ~wfront.al, .82)
    cannon.shade(shift(wheel.al, 4, 5), .8)
    order = [sky, far, back, cannon, wheel, wcaps, wfront, folk, main, caps, front]
    return order, place


def main_():
    os.makedirs(os.path.join(OUT, '层'), exist_ok=True)
    os.makedirs(os.path.join(OUT, '件'), exist_ok=True)
    os.makedirs(os.path.join(OUT, '_preview'), exist_ok=True)
    order, place = build()
    for i, l in enumerate(order):
        l.save(os.path.join(OUT, '层', '%02d_%s.png' % (i, l.name)))
    img = light_pass(stack(order))
    Image.fromarray(img).save(os.path.join(OUT, '_preview', '发射场_全图.png'))
    big(img, 2).save(os.path.join(OUT, '_preview', '发射场_全图_2倍.png'))
    noppl = light_pass(stack([l for l in order if l.name != 'folk_placeholder']))
    Image.fromarray(noppl).save(os.path.join(OUT, '_preview', '发射场_全图_不带人.png'))
    for name, (x, y) in {'镜头_流水线': (150, 135), '镜头_转轮': (240, 135), '镜头_炮管': (200, 0)}.items():
        big(img[y:y + 270, x:x + 480], 3).save(os.path.join(OUT, '_preview', name + '_3倍.png'))
    # 零件
    for i in range(len(B.BABIES)):
        Image.fromarray(B.make_baby(B.BABIES[i])).save(os.path.join(OUT, '件', '宝宝_%02d.png' % i))
    bk, fr = B.make_shell(); Image.fromarray(bk).save(os.path.join(OUT, '件', '胶囊_后壁.png')); Image.fromarray(fr).save(os.path.join(OUT, '件', '胶囊_前壁.png'))
    bk, fr = B.make_shell(seal=True); Image.fromarray(fr).save(os.path.join(OUT, '件', '胶囊_前壁_盖了章.png'))
    Image.fromarray(B.make_tag(0)).save(os.path.join(OUT, '件', '吊牌.png'))
    json.dump(dict(画布=[W, H], 地面=FLOOR, 转轮=dict(圆心=[WCX, WCY], 半径=WR, 格子朝向_顺时针从上=ANG, 对着炮管的是=315),
                   炮管=dict(从=[round(BX0), round(BY0)], 方向='左上 45°', 半宽=BH), 东西=place),
              open(os.path.join(OUT, '件', '位置.json'), 'w'), ensure_ascii=False, indent=1)
    # 十个宝宝的放大图
    n = 10
    sheet = np.zeros((B.CH + 8, (B.CW + 6) * n + 6, 3), np.uint8); sheet[:] = (150, 156, 176)
    for i in range(n):
        c = B.capsule(i, seal=False); x = 6 + i * (B.CW + 6); a = c[..., 3:4] / 255.
        reg = sheet[4:4 + B.CH, x:x + B.CW]
        sheet[4:4 + B.CH, x:x + B.CW] = (reg * (1 - a) + c[..., :3] * a).round().astype(np.uint8)
    big(sheet, 6).save(os.path.join(OUT, '_preview', '十个宝宝_6倍.png'))
    print('ok', len(np.unique(img.reshape(-1, 3), axis=0)), '色')


if __name__ == '__main__':
    main_()
