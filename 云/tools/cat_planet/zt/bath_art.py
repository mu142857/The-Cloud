"""猫娘宝宝星球 · 13 澡堂（zt），大池子这一段的场景图（2026-12-25，Claude 云端会话，第一稿，没接进游戏）。

怎么跑：python3 tools/cat_planet/zt/bath_art.py  → art/cat_planet/zt/大池子.png 和 _preview/
画图库和布料、麻绳这些小件直接用窝街的（tools/cat_planet/street/），所以两间是同一种明暗手感。
画面 960×270（两屏宽），池边地面第一行 y=208。整间澡堂是 9×4 屏，这里只是池子这一段。

人物是占位：占位/ 里的六张图是从人物线程的草稿（PR 14 男性、PR 15 女性）原样拿来的，
只加了泳衣条纹、游泳圈、浴巾；等人物定稿以后要重画成真的怕水的姿势。
"""
import sys, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'street'))
from street_art import *          # kit 的全部 + cloth seam sisal shelf_board scribble 和窝街的材质

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'art' / 'cat_planet' / 'zt'
FONT = ImageFont.truetype(str(ROOT / 'fonts' / 'PixelFont.ttf'), 12)
W, H, F = 960, 270, 208
PX0, PX1, WS, PB = 356, 748, F + 5, 250           # 池子左右、水面、池底
LAMPS = (150, 452, 704, 846)

TILE = Mat(.775, .026, 92); TEAL = Mat(.63, .042, 192); PLAS = Mat(.69, .030, 78); CONC = Mat(.44, .020, 300)
DECK = Mat(.70, .024, 80); WATER = Mat(.60, .052, 190, lo=-6, hi=4, warm=(.045, 160), cool=(.055, 245))
LOCK = Mat(.585, .040, 198); RUST = Mat(.50, .070, 48); DUCK = Mat(.80, .115, 92); BEAK = Mat(.68, .13, 55)
FURG = Mat(.585, .028, 262); FURGD = Mat(.47, .030, 268); COPPER = Mat(.56, .070, 52)
INKRGB = oklch(.36, .03, 300)
TEXT = []                                          # (x, y, 字, rgb) 上完色以后写


def wall(c):
    X, Y = c.XX, c.YY
    top = c.rect(0, 24, W, 63)                     # 上半截抹灰，水汽熏得起皮
    k = q(.6 * bnoise(X, Y, 53, 9, 2)) - 1. * spots(X, Y, 29, 7, 4, .85) - 1. * (Y < 30)
    c.put(top, PLAS, k)
    peel = spots(X, Y, 9, 5, 6, .78) & top; c.put(peel, PLAS, -2); c.add(edge(peel, 0, 1), 3.)
    for x in (72, 233, 391, 668, 803):             # 管子漏水留下的水渍，往下淌
        n = 14 + (x * 7) % 22
        c.add(c.rect(x, 24, x + 1, 24 + n) | c.rect(x + 3, 24, x + 3, 24 + n // 2), -1.)
    t = c.rect(0, 64, W, F - 1)                    # 下半截瓷砖 12×8
    tx, ty = np.floor(X / 12), np.floor((Y - 64) / 8)
    gx, gy = (X.astype(int) % 12) == 0, ((Y - 64).astype(int) % 8) == 0
    k = q((cellrand(tx, ty, 3) - .5) * 1.5) + 1. * (((Y - 64).astype(int) % 8) == 1) - 1. * (gx | gy)
    k = k - 1. * spots(X, Y, 31, 19, 8, .95) - 1. * (Y > F - 14 + 5 * wave(X, 17, 5))          # 墙根发霉
    c.put(t, TILE, k)
    band = t & (ty >= 5) & (ty <= 6)               # 一道青色的腰线
    c.put(band, TEAL, q((cellrand(tx, ty, 9) - .5) * 1.6) - 1. * (gx | gy) + 1. * (((Y - 64).astype(int) % 8) == 1))
    for a, b in ((7, 3), (29, 9), (52, 12), (63, 2), (71, 14), (38, 15), (18, 11)):   # 掉了的砖，露出水泥
        hole = t & (tx == a) & (ty == b) & ~gx & ~gy
        c.put(hole, CONC, q(1 + .8 * bnoise(X, Y, 3, 3, a))); c.add(edge(hole, 0, -1) | edge(hole, -1, 0), -2.)
    c.put(c.rect(0, 62, W, 64), TEAL, np.where(Y == 62, 1., np.where(Y == 64, -2., -1.)))  # 压顶的一条边
    return top | t


def ceiling(c):
    X, Y = c.XX, c.YY
    m = c.rect(0, 0, W, 23)
    c.put(m, CONC, q(-1 + .8 * bnoise(X, Y, 31, 7, 11)) - 1. * (Y > 20) - 1. * spots(X, Y, 13, 5, 12, .6))
    p = c.rect(0, 7, W, 14)                        # 热水管
    c.put(p, TECH, np.select([Y == 7, Y <= 9, Y <= 11, Y <= 13], [0., 2., 0., -1.], -3.) - 1. * spots(X, Y, 17, 3, 13, .6))
    for x in range(28, W, 118):
        b = c.rect(x, 5, x + 5, 16); c.put(b, TECHD, np.where(Y <= 7, 1., np.where(Y >= 14, -2., 0.)))
        c.put(c.pts([(x + 1, 8), (x + 4, 8), (x + 1, 13), (x + 4, 13)]), IRON, -1)
    p2 = c.rect(0, 18, W, 20); c.put(p2, COPPER, np.where(Y == 18, 2., np.where(Y == 20, -2., 0.)) - 1. * spots(X, Y, 9, 2, 14, .5))
    for x in (316, 742):                           # 阀门
        v = c.ell(x - 6, 12, x + 6, 24); c.put(v & ~c.ell(x - 4, 14, x + 4, 22), RED, q(1.4 * relief(v, 3)))
        c.put(c.rect(x - 5, 18, x + 5, 18) | c.rect(x, 13, x, 23), RED, -1); c.put(c.rect(x - 1, 17, x + 1, 19), IRON, 1)
    for x in (97, 318, 489, 744, 911):             # 挂着的水珠
        c.put(c.pts([(x, 21), (x, 22)]), TECH, 3)
    c.cast(p, 0, 3, 1., on=m & ~p & ~p2)


def lamps(c, wallm):
    X, Y = c.XX, c.YY
    lit = np.zeros((H, W), np.float32)
    for x in LAMPS:
        lit = np.maximum(lit, 1 - np.hypot((X - x) * .35, (Y - 52) * 1.25) / 200.)   # 压扁成横着的一片，灯和灯之间不出尖角
    c.add(wallm, q(1.7 * lit - 1.0))
    for x in LAMPS:
        c.put(c.rect(x, 21, x, 41), IRON, -1)
        sh = c.poly([(x - 3, 41), (x + 3, 41), (x + 9, 49), (x - 9, 49)])
        c.put(sh, TEAL, np.where(X < x - 2, 1., np.where(X > x + 3, -2., -1.)) + 1. * (Y == 41))
        c.put(c.rect(x - 6, 50, x + 6, 51), WARM, 0); c.put(c.rect(x - 3, 52, x + 3, 53), WARMD, 0)
        c.glow(x, 54, (30, 16), WARMRGB, (.07, .12))


def locker_area(c, wallm):
    X, Y = c.XX, c.YY
    # 小个子的柜子：四层小格子，够不着最上面，所以有个踏脚凳
    for r_ in range(4):
        for col in range(3):
            x0, y0 = 5 + col * 12, 152 + r_ * 14
            d = c.rect(x0, y0, x0 + 10, y0 + 12)
            c.put(d, LOCK, q((cellrand(col, r_, 31) - .5) * 1.4) + 1. * (Y == y0) - 1. * (Y == y0 + 12) - 1. * (X == x0 + 10))
            c.put(c.rect(x0 + 2, y0 + 2, x0 + 6, y0 + 2) | c.rect(x0 + 2, y0 + 4, x0 + 6, y0 + 4), LOCK, -3)
            c.put(c.pts([(x0 + 8, y0 + 7)]), WARMD if (col + r_) % 4 else IRON, 0)
    c.put(c.rect(18, 180, 26, 185) & (cellrand(X, Y, 3) < 2), WHITE, np.where(Y > 183, -2., 0.))   # 门缝里夹着的袜子
    c.cast(c.rect(4, 151, 40, 207), 2, 2, 2., on=wallm)
    # 大个子的柜子：一扇门顶小个子十二扇
    x0, x1, y0 = 44, 92, 82
    m = c.rect(x0, y0, x1, F - 1)
    k = np.where(X < x0 + 2, 1., np.where(X > x1 - 2, -2., 0.)) + 1. * (Y <= y0 + 1) - 1. * spots(X, Y, 13, 21, 33, .55)
    c.put(m, LOCK, k)
    rust = m & (Y > F - 16 + 7 * wave(X, 5, 34)) & spots(X, Y, 4, 5, 35, .0)
    c.put(rust, RUST, q(.8 * bnoise(X, Y, 3, 3, 36)) - 1)
    for j in range(5): c.put(c.rect(x0 + 8, y0 + 9 + j * 3, x1 - 8, y0 + 9 + j * 3), LOCK, -3)
    c.put(c.rect(x1 - 7, 140, x1 - 5, 152), IRON, np.where(X == x1 - 7, 2., -1.))
    plate = c.rect(x0 + 15, y0 + 28, x0 + 31, y0 + 41); c.put(plate, WHITE, -1); TEXT.append((x0 + 17, y0 + 28, '07', INKRGB))
    for (dx, dy) in ((10, 60), (24, 96), (15, 78)):                      # 爪子从里面顶出来的鼓包
        b = c.ell(x0 + dx, y0 + dy, x0 + dx + 7, y0 + dy + 6); c.add(b & (X + Y < x0 + dx + y0 + dy + 7), 1.); c.add(b & ~(X + Y < x0 + dx + y0 + dy + 7), -1.)
    c.cast(m, 3, 3, 2., on=wallm)
    c.put(c.rect(x0 - 1, y0 - 3, x1 + 1, y0 - 1), LOCK, np.where(Y == y0 - 3, 2., -1.))
    tw = c.rrect(x0 + 6, y0 - 13, x1 - 8, y0 - 4, 2)                     # 柜顶叠着的浴巾
    c.put(tw, WHITE, q(1.2 * relief(tw, 3)) - 1. * (((Y - y0).astype(int) % 3) == 0))
    c.put(tw & (X > x0 + 26) & (X < x0 + 30), PINK, 0)
    # 挂着的工作服，大得像帐篷；底下露出一截迷路的小个子的尾巴，里面有手电的光
    hx = 119
    c.put(c.rect(hx - 1, 84, hx + 1, 88), IRON, 1); c.put(c.line([(hx - 16, 94), (hx, 88), (hx + 16, 94)], 1), IRON, 0)
    suit = c.poly([(hx - 17, 93), (hx - 8, 91), (hx, 95), (hx + 8, 91), (hx + 17, 93), (hx + 25, 104), (hx + 24, 150), (hx + 19, 151), (hx + 17, 118),
                   (hx + 19, 160), (hx + 21, 201), (hx + 3, 201), (hx, 168), (hx - 3, 201), (hx - 21, 201), (hx - 19, 160), (hx - 17, 118), (hx - 19, 151), (hx - 24, 150), (hx - 25, 104)])
    form = np.clip(-(X - hx) / 24., -1, 1) * .7 + .4 * np.sin((X - hx) * .5 + Y * .05)
    cloth(c, suit, YEL, 41, depth=4., form=form, stain=.5)
    c.put(suit & (np.abs(X - hx) < 1) & (Y > 96) & (Y < 160), YELD, -2)                       # 拉链
    c.put(suit & (np.abs(Y - 140) < 1.5) & (np.abs(X - hx) < 18), YELD, -1)                   # 腰带
    pk = c.rect(hx + 5, 108, hx + 13, 117) & suit; c.add(edge(pk, 0, 1) | edge(pk, 1, 0) | edge(pk, -1, 0), -2.)
    c.put(suit & (Y > 194) & (Y < 197), CY.new(emis=False, L=.70), 0)                         # 裤脚的反光条
    c.cast(suit, 3, 3, 2., on=wallm)
    glowm = suit & (np.hypot(X - (hx - 9), (Y - 176) * 1.1) < 6); c.tint(glowm, WARMRGB, .5)   # 里面有人打着手电
    c.tint(suit & (np.hypot(X - (hx - 9), (Y - 176) * 1.1) < 11) & ~glowm, WARMRGB, .2)
    tail = c.curve([(hx - 12, 200), (hx - 14, 205), (hx - 22, 206), (hx - 26, 201)], 2)
    c.put(tail, RED.new(L=.62, C=.085, h=50), np.where(X < hx - 23, 2., 0.))


def lost_found(c, wallm):
    """失物柜：玻璃门，两排钩子，挂的全是洗澡时摘下来忘了拿的项圈和铃铛。"""
    X, Y = c.XX, c.YY
    x0, y0, x1, y1 = 148, 84, 206, 126
    box = c.rect(x0, y0, x1, y1); c.put(box, WOOD, np.where(Y <= y0 + 1, 2., np.where(X >= x1 - 1, -2., 0.)))
    g = c.rect(x0 + 3, y0 + 3, x1 - 3, y1 - 3); c.put(g, DARK2, q(.5 * bnoise(X, Y, 11, 9, 51)) + 1)
    cols = (RED, BLUE, PINK, IRON, LILAC, GREEN, RED, BLUE)
    BELL = DUCK.new(L=.76, C=.105, h=84)
    for row in range(2):                                                   # 一排钩子，挂着项圈，每只底下一个铃铛
        hy = y0 + 7 + row * 17
        c.put(c.rect(x0 + 3, hy - 1, x1 - 3, hy - 1) & g, WOOD, -1)
        for i in range(4):
            mat = cols[row * 4 + i]; cx = x0 + 10 + i * 13 + (row * 2 - 1); big = (i + row) % 3 == 0
            rx, ry = (5, 6) if big else (4, 5)
            c.put(c.pts([(cx, hy), (cx, hy + 1)]) & g, IRON, 2)             # 钩子
            band = c.ell(cx - rx, hy + 1, cx + rx, hy + 1 + 2 * ry) & ~c.ell(cx - rx + 2, hy + 3, cx + rx - 2, hy - 1 + 2 * ry)
            c.put(band & g, mat, np.where(X < cx - 1, 1., np.where(X > cx + 2, -2., 0.)) + 1. * (Y < hy + 3))
            by = hy + 1 + 2 * ry
            if (i + row) % 4 == 2:                                          # 带青光小屏的那种
                c.put(c.rect(cx - 1, by - 1, cx + 1, by) & g, CYD, 0); c.put(c.pts([(cx, by - 1)]) & g, CY, 0)
            else:
                bell = c.ell(cx - 2, by - 1, cx + 2, by + 3)
                c.put(bell & g, BELL, np.where((X < cx) & (Y < by + 1), 2., np.where(Y > by + 1, -2., 0.)))
                c.put(c.pts([(cx - 1, by + 2), (cx, by + 2), (cx + 1, by + 2), (cx, by + 3)]) & g, INK, -1)   # 铃铛的口
    c.add(g & (X - Y > x0 - y0 + 10) & (X - Y < x0 - y0 + 14), 1.)                                     # 玻璃反光
    c.put(c.rect((x0 + x1) // 2, y0 + 3, (x0 + x1) // 2, y1 - 3), WOOD, -1)
    c.cast(box, 3, 3, 2., on=wallm)


def board(c, wallm):
    """池子正上方的牌子。"""
    X, Y = c.XX, c.YY
    x0, y0, x1, y1 = 398, 72, 474, 92
    c.put(c.rect(x0 + 8, 64, x0 + 8, y0) | c.rect(x1 - 8, 64, x1 - 8, y0), IRON, 0)
    b = c.rect(x0, y0, x1, y1); c.put(b, WOOD, np.where(Y == y0, 2., np.where(Y == y1, -2., 0.)))
    p = c.rect(x0 + 2, y0 + 2, x1 - 2, y1 - 2); c.put(p, WHITE, q(-1 + .7 * bnoise(X, Y, 21, 9, 61)) - 1. * spots(X, Y, 9, 6, 62, .7))
    card = c.rect(x0 + 45, y0 + 3, x0 + 55, y0 + 16); c.put(card, DARK2, np.where(Y == y0 + 9, -1., 0.))       # 翻牌，永远是 0
    c.cast(b, 3, 3, 2., on=wallm)
    TEXT.extend([(x0 + 6, y0 + 3, '目前有', INKRGB), (x0 + 47, y0 + 3, '0', oklch(.9, .06, 88)), (x0 + 59, y0 + 3, '人', INKRGB)])
    # 墙上的抓痕，一道一道往池子那边拖（原来旁边有块「请勿抓墙」的牌子，作者 12-25 说加上去的中文字和便签都不要）
    for (x, y, n) in ((346, 132, 30), (352, 158, 34), (340, 108, 24), (300, 84, 30), (356, 184, 26)):
        for j in range(4):
            ln = c.line([(x, y + j * 3), (x + n - j * 2, y + j * 3 + 7)], 1) & wallm
            c.add(ln, -2.); c.add(np.roll(ln, 1, 0) & wallm & ~ln, 1.)


def chute(c, wallm):
    """公寓的洗衣滑道，出口正对着池子。作者 12-25 说没有逻辑、不需要，build() 里不再调用，留着备查。"""
    X, Y = c.XX, c.YY
    P = [(540, 0), (604, 0), (598, 50), (548, 62)]
    tube = c.poly(P)
    t = (X - (540 + (Y / 60.) * 6)) / 58.
    k = np.select([t < .1, t < .34, t < .6, t < .82], [0., 2., 0., -1.], -3.) - 1. * (((Y + (X - 540) * .2).astype(int) % 16) == 0)
    c.put(tube, TECH, k - 1. * spots(X, Y, 17, 9, 71, .8))
    mouth = c.poly([(545, 57), (601, 44), (603, 52), (547, 66)]); c.put(mouth, TECHD, np.where(Y < 50 + (601 - X) * .23, 2., -1.))
    inner = c.poly([(551, 61), (597, 50), (598, 53), (552, 64)]); c.put(inner, DARK, 0)
    c.cast(tube | mouth, 4, 5, 2., on=wallm)
    sock = c.poly([(590, 52), (594, 51), (595, 64), (599, 66), (598, 69), (591, 68)]); c.put(sock, WHITE, np.where(Y > 65, -1., 0.)); c.put(sock & (Y < 55), RED, 0)
    plate = c.rect(612, 28, 676, 42); c.put(plate, YELF, np.where(Y == 28, 1., -1. * (Y == 42))); c.cast(plate, 2, 2, 2., on=wallm)
    TEXT.append((615, 28, '脏衣服出口', INKRGB))
    # 正往下掉的：一条大裤衩、一只袜子、一包扎起来的床单
    pants = c.poly([(560, 84), (590, 80), (593, 104), (580, 105), (577, 93), (573, 107), (561, 106)])
    cloth(c, pants, BLUE, 72, depth=4., stain=.6); c.put(pants & (Y < 86 - (X - 560) * .13 + 3) , WHITE, -1)
    for x, y in ((566, 96), (584, 92), (572, 100), (588, 99)): c.put(c.pts([(x, y), (x + 1, y)]), WHITE, 0)      # 鱼骨头花纹省成小白点
    c.put(c.poly([(604, 120), (608, 119), (610, 131), (614, 132), (613, 135), (606, 135)]), LILAC, 0)
    bun = c.blob([(566, 150), (580, 143), (594, 149), (597, 162), (586, 170), (570, 168), (563, 160)])
    cloth(c, bun, CREAM, 73, depth=6., stain=.5)
    c.put(c.poly([(578, 144), (574, 136), (581, 140)]) | c.poly([(583, 144), (589, 136), (586, 143)]), CREAM, 1)   # 扎的结，像两只耳朵
    for d in (4, 9, 14):                                                # 往下掉的速度线
        c.add(c.rect(566 + d * 2, 132 - d, 566 + d * 2, 140 - d) & wallm, 1.)


STEPS = ((0, 8, F + 11), (8, 22, F + 23), (22, 36, F + 35))      # 离池壁多远到多远、台阶面在哪一行；池底是 PB + 1


def paint_water(c, wat, stepv=None):
    X, Y = c.XX, c.YY
    dep = (Y - WS)
    shaft = np.sin((X + dep * .55) * .085) + .6 * np.sin((X - dep * .3) * .21 + 2)
    k = 2. - np.floor(dep / 7.) + 1. * (shaft > 1.05) - 1. * (shaft < -1.2)
    k = k - 1. * (((X.astype(int) % 12 == 0) | ((Y - WS).astype(int) % 8 == 7)) & (dep > 3))        # 隔着水看见的池壁砖缝
    if stepv is not None:
        k = np.where(stepv, k + 1. + 1. * np.isin(Y.astype(int), [t for _, _, t in STEPS]), k)      # 水里的台阶浅一点
        k = np.where(dep == 0, 4. - 2. * (((X + 3 * np.sin(X * .13)).astype(int) % 11) < 3), k)     # 水面一条亮线，断断续续
        k = np.where(dep == 1, 3. - 2. * (((X * 1.0).astype(int) % 17) < 9), k)
    c.put(wat, WATER, k)


def pool(c, water=True):
    X, Y = c.XX, c.YY
    # 池边的地面：正面只看得见一条边
    for x0, x1 in ((0, PX0 - 1), (PX1 + 1, W)):
        d = c.rect(x0, F, x1, F + 6)
        ed = np.cumsum(np.random.default_rng(81).integers(14, 27, 90)); gap = np.isin(X, ed)
        c.put(d, DECK, q((cellrand(np.searchsorted(ed, X), 1, 82) - .5) * 1.5) + 1. * (Y == F) - 1. * (Y >= F + 5) - 1. * (gap & (Y > F)))
        under = c.rect(x0, F + 7, x1, H)
        lay_ = np.floor((Y - F + 2.5 * wave(X, 41, 83)) / 8)
        c.put(under, EARTHD, q((cellrand(lay_, 2, 84) - .5) * 1.6 - (Y - F - 7) / 22. + .7 * bnoise(X, Y, 13, 4, 85)) - 1. * spots(X, Y, 6, 3, 86, .66))
        c.put(under & (Y <= F + 9), STONED, -2)
    # 池壁和池底
    shell = c.rect(PX0, F, PX1, PB + 7)
    c.put(shell, DECK, q(-1 + (cellrand(np.floor(X / 12), np.floor(Y / 8), 87) - .5) * 1.4) - 1. * ((X.astype(int) % 12 == 0) | (Y.astype(int) % 8 == 0)))
    c.put(c.rect(PX0, PB + 8, PX1, H), EARTHD, q(-2 + .8 * bnoise(X, Y, 13, 4, 88)))
    for y0 in (PB + 11,):                                               # 池底下烧水的管子，发烫
        hp = c.rect(PX0 + 14, y0, PX1 - 14, y0 + 4); c.put(hp, COPPER, np.select([Y == y0, Y == y0 + 1, Y >= y0 + 4], [1., 3., -2.], 0.))
        for x in range(PX0 + 40, PX1 - 30, 64):
            c.put(c.rect(x, y0 - 1, x + 3, y0 + 5), IRON, np.where(Y < y0 + 1, 1., -1.))
            c.glow(x + 34, y0 + 2, (20, 11), WARMRGB, (.10, .16), clip=~hp, sy=.45)
    # 池子里面：后壁的砖、左右各三级台阶（右边那三级是 12-25 加的，游戏里主角要能从两头上下）
    basin = c.rect(PX0 + 6, F + 1, PX1 - 6, PB)
    c.put(basin, TILE, q(-3 + (cellrand(np.floor(X / 12), np.floor((Y - WS) / 8), 89) - .5) * 1.3 - (Y - WS) / 30.)
          - 1. * ((X.astype(int) % 12 == 0) | ((Y - WS).astype(int) % 8 == 7)))
    c.put(basin & (Y < WS) , TILE, -3)                                              # 水面以上那几行在池沿的影子里
    stepv = np.zeros((H, W), bool)
    for i, (w0, w1, top) in enumerate(STEPS):
        for side in (0, 1):
            xa, xb = (PX0 + 6 + w0, PX0 + 6 + w1 - 1) if side == 0 else (PX1 - 6 - w1 + 1, PX1 - 6 - w0)
            st = c.rect(xa, top, xb, PB); stepv |= st
            c.put(st, DECK, q(0 - (Y - top) / 14.) + 2. * (Y == top) - 1. * (X.astype(int) % 12 == 0) - 1. * (Y.astype(int) % 8 == 0))
    wat = basin & (Y >= WS)
    if water:
        paint_water(c, wat, stepv)
    # 池底：地漏和链子
    dr = c.rect(598, PB - 1, 610, PB); c.put(dr, IRON, np.where(X.astype(int) % 2 == 0, -1., 1.))
    c.put(c.pts([(604 + int(3 * math.sin(i * .7)), PB - 2 - i) for i in range(0, 30, 2)]), TECH, 0)
    if water:
        for (x, y) in ((604, WS + 22), (606, WS + 14), (603, WS + 8), (480, WS + 12), (722, WS + 17), (724, WS + 9)):   # 气泡
            c.put(c.pts([(x, y)]), WATER, 4)
    under_things(c)
    return wat


def under_things(c):
    """地面底下：左边是烧水的锅炉，右边是被毛堵住的排水管。"""
    X, Y = c.XX, c.YY
    tank = c.rrect(60, F + 14, 150, H + 8, 8)
    c.put(tank, TECH, q(1.8 * relief(tank, 6)) - 1. * spots(X, Y, 9, 7, 151, .6))
    for x in (82, 128): c.put(tank & (np.abs(X - x) < 1), TECHD, -1)
    for x in range(64, 150, 7): c.put(c.pts([(x, F + 17 + (0 if 70 < x < 140 else 3))]) & tank, IRON, 1)
    fire = c.rrect(96, F + 30, 116, F + 46, 2); c.put(grow(fire, 2) & tank, IRON, np.where(Y < F + 30, 1., -1.))
    c.put(fire, WARMD, 0); c.put(fire & (Y > F + 38 + 3 * wave(X, 3, 152)), WARM, 0)
    for j in range(1, 4): c.put(fire & (X == 96 + j * 5), IRON, -1)
    c.glow(106, F + 38, (34, 22), WARMRGB, (.10, .16), clip=~fire)
    dial = c.ell(132, F + 22, 142, F + 32); c.put(dial, WHITE, 0); c.put(c.line([(137, F + 27), (141, F + 24)], 1), RED, 0)     # 温度表顶到头
    pipe = c.rect(150, F + 26, PX0 - 1, F + 32) | c.rect(PX0 - 8, F + 26, PX0 - 1, H)
    c.put(pipe, COPPER, np.where(X < PX0 - 8, np.select([Y == F + 26, Y == F + 27, Y >= F + 31], [1., 3., -2.], 0.), cylk(X, PX0 - 8, 8)))
    for x in range(176, PX0 - 20, 46): c.put(c.rect(x, F + 25, x + 3, F + 33), IRON, np.where(Y < F + 28, 1., -1.))
    c.cast(pipe | tank, 0, 2, 2., on=~(pipe | tank) & (Y > F + 7))
    coal = c.rect(8, H - 14, 52, H) & (Y > H - 12 + 6 * np.abs(X - 30) / 22. + 2 * wave(X, 3, 153))
    c.put(coal, DARK, q(1.2 * bnoise(X, Y, 3, 3, 154)))
    # 右边：排水管里一大团毛
    dp = c.rect(PX1 + 1, F + 24, W, F + 36)
    c.put(dp, TECH, np.select([Y == F + 24, Y <= F + 26, Y <= F + 30, Y <= F + 34], [0., 2., 0., -1.], -3.) - 1. * spots(X, Y, 13, 3, 155, .6))
    for x in range(PX1 + 18, W, 52): c.put(c.rect(x, F + 22, x + 4, F + 38), TECHD, np.where(Y < F + 25, 1., np.where(Y > F + 35, -2., 0.)))
    gl = c.rrect(868, F + 25, 912, F + 35, 3); c.put(gl, GLASS, np.where(Y == F + 26, 2., 0.))
    hair = c.ell(876, F + 25, 904, F + 35) & gl
    c.put(hair, FURG, q(1.3 * relief(hair, 3) + .8 * bnoise(X, Y, 3, 2, 156))); c.put(c.rect(864, F + 29, 876, F + 30) & gl, FURG, -1)
    c.put(c.rect(PX1 + 1, F + 27, 867, F + 29) & ~c.rect(820, 0, 826, H), WATER, 1)
    c.cast(dp, 0, 2, 2., on=~dp & (Y > F + 7))
    for (x, y) in ((915, F + 39), (915, F + 43), (916, F + 49)): c.put(c.pts([(x, y), (x, y + 1)]), WATER, 3)                   # 接头在漏


def floats_duck(c, x, y, wat=None, s=1):
    """小黄鸭：整间屋子里唯一高兴的。"""
    X, Y = c.XX, c.YY
    body = c.ell(x, y - 5 * s, x + 11 * s, y + 2 * s); head = c.ell(x + 6 * s, y - 11 * s, x + 13 * s, y - 4 * s)
    m = (body | head) & (Y <= y)
    c.put(m, DUCK, q(1.6 * relief(body | head, 3)) + 1. * (Y < y - 7 * s)); c.put(m & (Y == y), DUCK, -3)
    c.put(c.rect(x + 13 * s, y - 8 * s, x + 15 * s, y - 7 * s), BEAK, 0); c.put(c.pts([(x + 10 * s, y - 8 * s)]), INK, -1)
    c.put(c.poly([(x + 2 * s, y - 3 * s), (x + 6 * s, y - 2 * s), (x + 3 * s, y - 1)]), DUCK, -1)
    if wat is not None: c.put(c.rect(x - 2, y + 1, x + 12 * s + 1, y + 1) & wat, WATER, 4)


def floats(c, wat):
    X, Y = c.XX, c.YY
    floats_duck(c, 486, WS, wat); floats_duck(c, 712, WS, wat)


def blow_room(c, wallm):
    """吹风间：门是按湿的时候的宽度开的。"""
    X, Y = c.XX, c.YY
    x0, x1, y0 = 870, 936, 72
    jamb = c.rect(x0 - 5, y0 - 5, x1 + 5, F - 1) & ~c.rect(x0, y0, x1, F - 1)
    c.put(jamb, WOOD, np.where(X < x0, np.where(X == x0 - 5, 2., 0.), np.where(Y < y0, np.where(Y == y0 - 5, 2., 0.), -1.)) - 1. * spots(X, Y, 3, 11, 101, .5))
    door = c.rect(x0, y0, x1, F - 1)
    c.put(door, WARMD.new(emis=False, L=.62, C=.085, h=62), q(1.5 - np.hypot(X - 903, (Y - 96)) / 34.) - 1. * (Y > F - 12))
    for j in range(3):                                                  # 里面墙上一排吹风筒
        cx = x0 + 12 + j * 21; c.put(c.ell(cx - 6, y0 + 8, cx + 6, y0 + 20), TECHD, -1); c.put(c.ell(cx - 3, y0 + 11, cx + 3, y0 + 17), DARK, 0)
    c.cast(jamb, 3, 3, 2., on=wallm)
    for (x, y) in ((x0 - 6, 118), (x0 - 7, 139), (x1 + 6, 127), (x1 + 5, 160), (x0 - 6, 171), (x0 + 20, y0 - 6)):   # 门框上蹭下来的毛
        c.put(c.pts([(x, y), (x + 1, y + 1), (x - 1, y + 1), (x, y + 2)]), FURG, 1)
    for (x, y) in ((826, 205), (858, 206), (941, 205), (950, 203), (812, 206)):            # 地上滚着的毛团
        c.put(c.ell(x - 2, y - 2, x + 2, y + 1), FURG, q(1 * relief(c.ell(x - 2, y - 2, x + 2, y + 1), 2)))


def diving_board(c, wallm):
    """跳板：从装好那天起没人上去过。上面晾着浴巾，长了一盆猫草，角上结了网。"""
    X, Y = c.XX, c.YY
    post = c.rect(752, 150, 757, F - 1) | c.rect(768, 150, 773, F - 1)
    c.put(post, IRON, np.where((X == 752) | (X == 768), 2., -1.))
    for y in range(160, F - 4, 12): c.put(c.rect(758, y, 767, y), IRON, 0)                  # 梯子
    plank = c.rect(672, 146, 776, 149); c.put(plank, TEAL, np.where(Y == 146, 2., np.where(Y == 149, -2., 0.)) - 1. * spots(X, Y, 9, 2, 161, .5))
    c.put(c.rect(672, 146, 676, 149), WHITE, 0)
    c.cast(plank | post, 3, 4, 2., on=wallm)
    tw = c.poly([(700, 145), (722, 145), (722, 166), (700, 163)]); cloth(c, tw, WHITE, 162, depth=3., stain=.6)
    c.put(tw & ((Y == 158) | (Y == 160)), PINK, 0); fringe(c, 700, 722, 165, WHITE, 163, 2, -1)
    pot = c.poly([(684, 139), (694, 139), (692, 145), (686, 145)]); c.put(pot, RED.new(L=.55, C=.07, h=40), np.where(X < 688, 1., -1.))
    r = np.random.default_rng(164)
    for x in range(683, 696):
        n = int(r.integers(4, 12)); c.put(c.line([(x, 139), (x + int(r.integers(-2, 3)), 139 - n)], 1), GREEN if x % 2 else GREEND, float(r.integers(-1, 2)))
    for i in range(5):                                                                 # 蛛网
        c.add(c.line([(752, 150), (752 - 16 + i * 4, 150 + i * 4)], 1) & wallm, 2.)
    for rr in (6, 11, 15): c.add((np.abs(np.hypot(X - 752, Y - 150) - rr) < .6) & (X < 752) & (Y > 150) & (X - 752 > -(Y - 150) * 4) & wallm, 2.)


def guard_chair(c):
    """救生员的高椅是一根猫抓柱。他从来没下去过。"""
    X, Y = c.XX, c.YY
    sisal(c, 806, 813, 150, F - 1, 111, worn=((168, 188),))
    shelf_board(c, 793, 827, 144, 112, mat=PINK)
    ring = c.ell(815, 168, 829, 186) & ~c.ell(819, 172, 825, 182)
    c.put(ring, WHITE, q(1.4 * relief(c.ell(815, 168, 829, 186), 3))); c.put(ring & ((np.abs(X - 822) < 2) | (np.abs(Y - 177) < 2)), RED, 0)
    c.put(c.rect(796, F, 824, F), DECK, -2)


def puff(c, cx=905, cy=150, r=53):
    """吹干以后胖三圈的大个子：一个毛球，脸陷在里面。"""
    X, Y = c.XX, c.YY
    ang = np.arctan2(Y - cy, X - cx); d = np.hypot(X - cx, (Y - cy) * 1.02)
    rr = r + 2.2 * wave(ang * 40, 2.6, 121) + 1.6 * wave(ang * 40, 1.1, 122)
    m = d <= rr
    tuft = (d <= rr + 3) & (cellrand(np.floor(ang * 34), 0, 123) < .3) & ~m       # 炸出去的毛尖
    form = np.clip((-(X - cx) * .62 - (Y - cy) * .78) / r, -1, 1)
    k = q(2.4 * form + .3) + q(.9 * bnoise(X, Y, 9, 7, 124))
    lump = spots(X, Y, 13, 10, 125, .45); k = k - 1. * (edge(lump, 1, 1) & m)       # 一团一团的毛，只在团的背光边压一格
    c.put(m, FURG, k); c.put(tuft, FURG, np.where(form > 0, 2., -1.))
    belt = m & (np.abs(Y - (cy + 14 + 5 * ((X - cx) / r) ** 2)) < 1.6)              # 浴袍的腰带，勒不住
    c.add(grow(belt, 1) & m & (Y < cy + 14), -1.)
    c.put(belt, PINK, np.where(X < cx, 1., -1.))
    bow = c.poly([(cx - 9, cy + 9), (cx - 2, cy + 14), (cx - 9, cy + 20)]) | c.poly([(cx + 5, cy + 9), (cx - 2, cy + 14), (cx + 5, cy + 20)])
    c.put(bow, PINK, np.where(X < cx - 2, 1., -1.)); c.put(c.rect(cx - 3, cy + 13, cx - 1, cy + 16), PINKD, 0)
    for sx in (-1, 1):                                                             # 两只手只露出指头
        hx = cx + sx * (r - 3); hand = c.ell(hx - 5, cy + 2, hx + 5, cy + 11)
        c.put(hand, FURGD, q(1.2 * relief(hand, 3))); c.put(c.pts([(hx - 3, cy + 11), (hx, cy + 12), (hx + 3, cy + 11)]), WHITE, 0)
    return m


# ---------------------------------------------------------------- 占位人物
def spr(name):
    return Image.open(HERE / '占位' / f'{name}.png').convert('RGBA')


def stripes(im, pick, every=5, t=.55):
    """把衣服改成老式条纹连体泳衣：衣服的像素每隔几行往奶白靠。"""
    a = np.array(im).astype(float); hsv = np.array(im.convert('RGB').convert('HSV')).astype(float)
    hue = hsv[..., 0] * 360 / 255; sat = hsv[..., 1] / 255
    m = (a[..., 3] > 0) & pick(hue, sat) & ((np.arange(a.shape[0])[:, None] % every) < 2)
    a[m, :3] = a[m, :3] * (1 - t) + np.array(oklch(.86, .03, 88)) * t
    return Image.fromarray(a.round().astype(np.uint8))


def lean(im, s):
    """一行一行错开：往右探着身子推。"""
    w, h = im.size; pad = int(h * s) + 1
    out = Image.new('RGBA', (w + pad, h)); a = np.array(im); o = np.array(out)
    for y in range(h):
        dx = int(round((h - 1 - y) * s)); o[y, dx:dx + w] = a[y]
    return Image.fromarray(o)


ALL = False        # 作者 12-25：人都去掉，池边最多留一个。True = 第一稿那一屋子人


def people(img):
    d = ImageDraw.Draw(img)
    f1 = stripes(spr('f1'), lambda h, s: (h > 170) & (h < 250) & (s > .25))
    f3 = stripes(spr('f3'), lambda h, s: ((h > 320) | (h < 8) | ((h > 200) & (h < 260))) & (s > .22), every=6)
    # 后面那个被两个小个子叠着推
    if ALL: img.alpha_composite(f3, (176, F + 1 - 136))
    # 前面那个脚趾已经到池边了，腰上套着小黄鸭游泳圈
    x1, y1 = 246, F + 1 - 136
    ring_y = y1 + 96; cx = x1 + 67
    Y_, YH, YL, YD = oklch(.80, .115, 92), oklch(.88, .09, 95), oklch(.70, .11, 80), oklch(.58, .09, 66)
    YY, XX = np.mgrid[0:H, 0:W]
    outer = ((XX - cx) / 48.) ** 2 + ((YY - ring_y) / 11.) ** 2 <= 1
    inner = ((XX - cx) / 31.) ** 2 + ((YY - ring_y + 2) / 4.5) ** 2 <= 1
    ring = outer & ~inner
    col = np.zeros((H, W, 4), np.uint8); col[..., :3] = Y_; col[..., 3] = 255
    col[(YY - ring_y) > 5 - ((XX - cx) / 48.) ** 2 * 4] = (*YL, 255); col[(YY - ring_y) > 8] = (*YD, 255)
    col[((YY - ring_y) < -6 + ((XX - cx) / 48.) ** 2 * 5) & (XX < cx + 10)] = (*YH, 255)
    col[inner | (np.abs(((XX - cx) / 31.) ** 2 + ((YY - ring_y + 2) / 4.5) ** 2 - 1.25) < .25) & (YY < ring_y - 2)] = (*YL, 255)
    back = col.copy(); back[~(ring & (YY < ring_y - 2))] = 0
    front = col.copy(); front[~(ring & (YY >= ring_y - 2))] = 0
    img.alpha_composite(Image.fromarray(back)); img.alpha_composite(f1, (x1, y1)); img.alpha_composite(Image.fromarray(front))
    d.ellipse((cx + 30, ring_y - 24, cx + 45, ring_y - 9), fill=Y_); d.arc((cx + 31, ring_y - 23, cx + 42, ring_y - 12), 180, 290, fill=YH)
    d.rectangle((cx + 45, ring_y - 18, cx + 49, ring_y - 16), fill=oklch(.68, .13, 55)); d.point((cx + 40, ring_y - 19), fill=oklch(.3, .03, 300))
    d.line((cx + 32, ring_y - 9, cx + 43, ring_y - 9), fill=YL)
    # 小个子：一个顶着大个子，一个顶着前一个
    ma, mb = lean(spr('ma'), .34), lean(spr('mb'), .30)
    if ALL: img.alpha_composite(mb, (136, F + 1 - 56)); img.alpha_composite(ma, (164, F + 1 - 56))
    # 高椅上的救生员
    if ALL: img.alpha_composite(spr('mc'), (793, 144 - 54))


def burrito(c, x=836):
    """刚洗完的：毛一湿，人缩成一根，裹着浴巾排队等吹风。"""
    X, Y = c.XX, c.YY
    body = c.rrect(x, 90, x + 31, 199, 12)
    form = np.clip(-(X - x - 15) / 15., -1, 1)
    cloth(c, body, WHITE, 131, depth=6., form=form * .9, k0=-.4, stain=.72)
    fold = c.curve([(x + 30, 124), (x + 18, 133), (x + 8, 150), (x + 4, 196)], 1) & body
    c.add(fold, -2.); c.add(np.roll(fold, -1, 1) & body, 1.)
    c.put(body & (Y > 190) & (Y < 193), PINK, np.where(X < x + 14, 0., -1.))
    for sx in (7, 19):
        c.put(c.rect(x + sx, 200, x + sx + 3, 204), FURGD.new(L=.40, C=.05, h=45), np.where(X == x + sx, 1., -1.))
        c.put(c.rect(x + sx - 1, 205, x + sx + 5, 207), FURGD.new(L=.40, C=.05, h=45), np.where(Y == 205, 1., -1.))
    c.put(c.rect(x - 4, F, x + 37, F), WATER, 3); c.put(c.rect(x + 4, F + 1, x + 30, F + 1), WATER, 1)       # 脚下一滩水
    for (dx, dy) in ((2, 150), (29, 171), (33, 188), (-1, 178)): c.put(c.pts([(x + dx, dy), (x + dx, dy + 1)]), WATER, 3)
    return body


def steam_layer():
    """热气：硬边的几团，越往上越淡。单独一层（透明底），盖在所有东西前面。"""
    a = np.zeros((H, W, 4), float); YY, XX = np.mgrid[0:H, 0:W]
    r = np.random.default_rng(141); a[..., :3] = oklch(.93, .015, 100)
    for i in range(34):
        x = r.uniform(PX0 + 10, PX1 - 10); y = r.uniform(96, WS - 4); t = .03 + .08 * (y - 96) / (WS - 96)
        rx = r.uniform(12, 30) * (1.25 - (y - 96) / 260.); ry = rx * r.uniform(.3, .5)
        m = ((XX - x) / rx) ** 2 + ((YY - y) / ry) ** 2 <= 1
        m |= ((XX - x - rx * .6) / (rx * .6)) ** 2 + ((YY - y + ry * .5) / (ry * .7)) ** 2 <= 1
        a[m, 3] = 1 - (1 - a[m, 3]) * (1 - t)
    a[..., 3] *= 255
    return Image.fromarray(a.round().astype(np.uint8))


def write_text(img, skip=()):
    d = ImageDraw.Draw(img); d.fontmode = '1'
    for x, y, s, rgb in TEXT:
        if s not in skip: d.text((x, y), s, fill=rgb, font=FONT)


def build_layers():
    """给游戏用的分层：layers/ 里的 bg（没有水、没有人、牌子上的数字空着）、water（一池水，游戏里按水面高低一列一列画）、
    npc、duck、steam，和 pos.json。"""
    TEXT.clear()
    c = Lay(W, H)
    wm = wall(c); ceiling(c); lamps(c, wm)
    locker_area(c, wm); lost_found(c, wm); board(c, wm); blow_room(c, wm); diving_board(c, wm)
    pool(c, water=False); guard_chair(c)
    bg = Image.fromarray(c.render()); write_text(bg, skip=('0',))
    w = Lay(W, H); paint_water(w, w.rect(PX0 + 6, WS, PX1 - 6, PB))
    water = Image.fromarray(w.render()).crop((PX0 + 6, WS, PX1 - 5, PB + 1))
    npc = Image.new('RGBA', (W, H)); people(npc); nb = npc.getbbox()
    dk = Lay(40, 20); floats_duck(dk, 2, 14); duck = Image.fromarray(dk.render()); db = duck.getbbox()
    out = OUT / 'layers'; out.mkdir(exist_ok=True)
    bg.save(out / 'bg.png'); water.save(out / 'water.png'); npc.crop(nb).save(out / 'npc.png'); duck.crop(db).save(out / 'duck.png')
    steam_layer().save(out / 'steam.png')
    card = [t for t in TEXT if t[2] == '0'][0]
    pos = dict(size=[W, H], floor=F, pool=[PX0 + 6, PX1 - 6], surface=WS, bottom=PB + 1,
               steps=[[a, b, t] for a, b, t in STEPS], npc=[nb[0], nb[1]], digit=[card[0], card[1]],
               ducks=[[486, WS], [712, WS]], duck_origin=[0, db[3] - db[1] - 1], lamps=[[x, 52] for x in LAMPS])
    (out / 'pos.json').write_text(json.dumps(pos, ensure_ascii=False, indent=1), encoding='utf8')


def build():
    c = Lay(W, H)
    wm = wall(c); ceiling(c); lamps(c, wm)
    locker_area(c, wm); lost_found(c, wm); board(c, wm); blow_room(c, wm); diving_board(c, wm)
    wat = pool(c); floats(c, wat); guard_chair(c)
    base = Image.fromarray(c.render())
    img = base.copy(); people(img)
    if ALL:
        f = Lay(W, H); pm = puff(f); bm = burrito(f)
        front = Image.fromarray(f.render())
        # 毛球的脸、脚：从占位图上取
        f2 = spr('f2')
        img.alpha_composite(f2.crop((44, 118, 98, 136)), (905 - 27, F + 1 - 18))
        img.alpha_composite(front)
        face = f2.crop((56, 10, 94, 41)); fm = Image.new('L', face.size, 0); dd = ImageDraw.Draw(fm)
        dd.rectangle((0, 0, 37, 14), fill=255); dd.ellipse((1, 4, 36, 30), fill=255)
        img.paste(face, (905 - 19, 108), Image.fromarray(np.minimum(np.array(fm), np.array(face.split()[3]))))
        face = spr('f3').crop((52, 31, 88, 51)).resize((26, 18), Image.NEAREST)
        fm = Image.new('L', face.size, 0); ImageDraw.Draw(fm).rounded_rectangle((0, 0, 25, 17), 6, fill=255)
        img.paste(face, (839, 100), fm)
    img.alpha_composite(steam_layer()); write_text(img)
    return img


if __name__ == '__main__':
    (OUT / '_preview').mkdir(parents=True, exist_ok=True)
    img = build()
    img.save(OUT / '大池子.png')
    build_layers()
    img.resize((W * 2, H * 2), Image.NEAREST).save(OUT / '_preview' / '大池子_2倍.png')
    for i, x in enumerate((0, 480)):
        img.crop((x, 0, x + 480, H)).resize((1440, 810), Image.NEAREST).save(OUT / '_preview' / f'镜头{i + 1}_3倍.png')
    for i, x in enumerate(range(0, W, 240)):
        img.crop((x, 30, x + 240, H)).resize((960, 960), Image.NEAREST).save(f'/tmp/zt{i}.png')
    print('ok', img.size)
