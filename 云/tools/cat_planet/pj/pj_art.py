"""猫娘宝宝星球 · 4 号爬架公寓（pj），先画最有代表性的两屏（2026-12-25，Claude 云端会话，还没接进游戏）。

怎么跑：python3 tools/cat_planet/pj/pj_art.py          → art/cat_planet/pj/*.png 和 _preview/
        python3 tools/cat_planet/pj/pj_art.py lobby    → 只出一屏（lobby / hammock）

画图库和材质、麻绳柱、绒布板这些零件直接用窝街的（tools/cat_planet/street/），所以两处是同一种手感。
每屏 480×270，地板第一行 y=226，和窝街的路面对齐。人物是纯色占位，等人物线程定稿。

  大堂    房间里大约 x 420–900、y 2394–2664：洗衣滑道、升降窝、门卫、信箱墙、墙里的小楼梯
  吊床层  房间里大约 x 2060–2540、y 674–944：一张吊床睡三个大个子，底下有人喝茶；右边是去天线林的桥
"""
import sys, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'street'))
from kit import *
import street_art as S
from street_art import (CREAM, CREAMD, YEL, YELD, YELF, PINK, PINKD, ROPE, ROPEW, WOOD, WOODD, CARD, CARDD, TAPE, DARK, DARK2,
                        IRON, TECH, TECHD, CY, CYD, CYX, WARM, WARMD, GLASS, GREEN, GREEND, WHITE, RED, BLUE, LILAC, INK,
                        CYRGB, WARMRGB, q, cloth, seam, patch, fringe, cylk, scribble, sisal, shelf_board, led_strip, cube)

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'art' / 'cat_planet' / 'pj'
G = 226
W, H = 480, 270

WALLM = Mat(.655, .040, 74, lo=-6, hi=4)                 # 屋里的绒布墙
PAD = Mat(.70, .044, 30, lo=-6, hi=4)                    # 升降井里的软包
FUR1 = Mat(.80, .030, 82); FUR2 = Mat(.67, .024, 285); FUR3 = Mat(.68, .085, 62)      # 奶白 / 灰 / 橘
PH = (*oklch(.40, .05, 320), 255)                        # 占位人物


def lit(c, m, k):
    c.add(m, k)


# ================================================================ 大堂
def lobby():
    c = Lay(W, H); X, Y = c.XX, c.YY
    Xi, Yi = X.astype(int), Y.astype(int)
    # ---- 墙：一幅幅绒布钉在板上，缝不齐，下半截是麻席墙裙
    wall = c.rect(0, 0, W, G - 1)
    seams = np.array([58, 131, 214, 287, 349, 441])
    pan = np.searchsorted(seams, X)
    k = q((cellrand(pan, 2, 7) - .5) * 1.4 - 1.) - 1. * spots(X, Y, 37, 29, 11, .72) + 1. * (cellrand(X, Y, 12) < .02)
    k = k - 1. * (cellrand(X, Y, 13) < .06) - 1. * (Y < 22 + 4 * wave(X, 14, 14))              # 天花板底下暗一截
    c.put(wall, WALLM, k)
    for i, x in enumerate(seams):
        seam(c, [(x, 8), (x + (i % 2), 187)], on=wall, dk=-2., phase=i)
    dado = c.rect(0, 190, W, G - 1)
    weave = ((Xi + Yi * 2) % 4 == 0) | ((Xi - Yi) % 7 == 0)
    c.put(dado, ROPE, -2 - 1. * weave + q(.9 * bnoise(X, Y, 19, 6, 15)) - 1. * (Y > G - 7 + 3 * wave(X, 6, 16)))
    c.put(c.rect(0, 187, W, 189), WOOD, np.where(Y == 187, 1., np.where(Y == 189, -2., 0.)) - 1. * (cellrand(X, 1, 17) < .12))
    # 墙裙上蹭的一道毛（大个子肩膀那么高是墙，小个子蹭的是墙裙）
    c.add(wall & (Y > 150) & (Y < 184) & spots(X, Y * 2.2, 13, 9, 18, .42), -1.)

    # ---- 圆窗：能看见外面的天。先挖空，最后垫天
    wx, wy, wr_ = 248, 62, 25
    win = c.ell(wx - wr_, wy - wr_, wx + wr_, wy + wr_)
    rim = grow(win, 5) & ~win
    d = dist(grow(win, 5))
    c.put(rim, YELD, np.select([d <= 1, d <= 2, d <= 4], [-1., 1., 0.], -1.) - 1. * (X > wx + 6) - 1. * (Y > wy + 10))
    seam(c, [(wx + 28 * math.cos(a / 10), wy + 28 * math.sin(a / 10)) for a in range(0, 64)], on=rim, dk=-1., lip=0, on_len=1, off_len=2)
    c.cast(rim, 2, 3, 1.5, on=wall & ~rim & ~win)
    bars = win & ((Xi == wx) | (Yi == wy + 3))
    c.clear(win & ~bars); c.put(bars, YELD, -1)

    # ---- 天花板：上一层板的底
    ceil = shelf_board(c, -4, W + 4, 0, 30, CREAMD, th=7)
    c.cast(ceil, 2, 5, 2., on=wall)
    led_strip(c, 208, 290, 8, dead=(3, 4, 11))

    # ---- 升降井：两根麻绳柱中间一条软包的井，井壁被蹭得发亮
    LP, RP = (92, 104), (190, 202)
    shaft = c.rect(LP[1] + 1, 8, RP[0] - 1, G - 1)
    dia = (((Xi + Yi) % 22 == 0) | ((Xi - Yi) % 22 == 0))
    cellk = q(1.5 * np.cos(((Xi + Yi) % 22 - 11) / 11 * 1.57) * np.cos(((Xi - Yi) % 22 - 11) / 11 * 1.57))
    k = cellk - 3. - 1. * spots(X, Y, 11, 19, 40, .5) - 1. * (Y < 40) + 1. * ((Y > 120) & (Y < 200) & spots(X, Y, 5, 16, 41, .35))
    c.put(shaft, PAD, k); c.add(shaft & dia, -2.)
    c.put(shaft & dia & (((Xi + Yi) % 22 == 0) & ((Xi - Yi) % 22 == 0)), YELD, 0)              # 软包的扣子
    c.add(shaft & (X < LP[1] + 6), -2.)                                                        # 柱子的影子
    sisal(c, LP[0], LP[1], 8, G - 1, 201, worn=[(150, 178)])
    sisal(c, RP[0], RP[1], 8, G - 1, 202, worn=[(96, 120), (176, 200)])
    for x0, x1 in (LP, RP):
        b = c.rrect(x0 - 5, G - 6, x1 + 5, G - 1, 2); c.put(b, CREAMD, q(1.6 * relief(b, 3)) - 1. * spots(X, Y, 5, 3, x0, .4))
        c.cast(c.rect(x0, 8, x1, G - 7), 4, 2, 1.5, on=wall | dado)
    # 井口上的扫项圈横梁和称重牌
    beam = c.rrect(LP[0] - 3, 14, RP[1] + 3, 27, 2)
    c.put(beam, TECH, np.select([Y <= 15, Y >= 25], [2., -2.], 0.) - 1. * spots(X, Y, 9, 3, 42, .55) - 1. * (X > RP[1]))
    for x in (LP[0], RP[1] - 1, 146): c.put(c.pts([(x, 17), (x, 24)]), IRON, -1)
    scr = c.rect(116, 17, 176, 23); c.put(scr, CYX, -3)
    for i, x in enumerate(range(119, 174, 5)):                                                  # 「还能上几个」的格子：全满
        c.put(c.rect(x, 19, x + 2, 21), CYD if i < 10 else RED, 0)
    c.glow(146, 22, (30, 18), CYRGB, (.07, .10), clip=shaft | wall, sy=.55)
    c.cast(beam, 1, 3, 2., on=shaft | (c.mid == ROPE.id) | (c.mid == ROPEW.id))
    # 吊绳和升降窝：一只大甜甜圈窝，四股绳收到一只铁环上
    rope = c.rect(145, 28, 147, 118)
    c.put(rope, ROPE, np.where(Xi == 145, 1., np.where(Xi == 147, -2., 0.)) - 1. * ((Yi + Xi) % 3 == 0))
    ring_ = c.ell(142, 116, 150, 124) & ~c.ell(144, 118, 148, 122); c.put(ring_, IRON, np.where(Y < 119, 2., -1.))
    for xb in (110, 128, 164, 182):
        ln = c.line([(146, 123), (xb, 196)], 1); c.put(ln & shaft, ROPE, 1 if xb < 146 else -1)
    by = 197
    nest = c.rrect(106, by, 187, G - 2, 9)
    segx = [106, 124, 141, 160, 176, 188]
    cuts = np.zeros_like(nest)
    for x in segx[1:-1]: cuts |= c.rect(x, by, x, G)
    lab, n = ndi.label(nest & ~cuts); rr = np.zeros(nest.shape)
    for i in range(1, n + 1): rr += relief(lab == i, 6)
    c.put(nest, YEL, q(2.1 * rr + .2) - 1. * spots(X, Y, 9, 5, 44, .5) - 1. * (Y >= G - 5) + 1. * (cellrand(X, Y, 45) < .03))
    c.add(nest & cuts, -2.); c.add(nest & np.roll(cuts, -1, 1), 1.)
    for x in segx[1:-1]: c.put(c.pts([(x, by + 6), (x, by + 7)]), YELD, -2)
    c.add(nest & (Y < by + 4) & (X > 122) & (X < 172), -1.)                                     # 坐塌的沿
    patch(c, 164, by + 11, 10, 8, PINK, 46, on=nest, tilt=1)
    nplate = c.rect(128, by + 13, 138, by + 19); c.put(nplate, WHITE, np.where(Y == by + 13, 0., -1.)); c.put(c.pts([(131, by + 15), (131, by + 16), (131, by + 17), (134, by + 15), (135, by + 16), (134, by + 17), (135, by + 15)]), INK, 0)
    c.cast(nest, 0, 2, 2., on=c.mid == YELD.id)
    # 配重：一条装满猫砂的鱼形沙袋，挂在右柱外面，窝在底所以它在高处
    c.put(c.rect(212, 8, 212, 44), ROPE, -1)
    fish = c.blob([(203, 58), (207, 47), (213, 44), (219, 48), (222, 60), (219, 74), (212, 79), (206, 73)], 8) | c.poly([(212, 77), (205, 90), (220, 90)])
    cloth(c, fish, CREAMD, 47, depth=6, k0=-.2)
    seam(c, [(212, 46), (213, 78)], on=fish, dk=-1., lip=0)
    c.put(c.pts([(209, 53), (210, 53)]), INK, 0); patch(c, 213, 62, 6, 6, BLUE, 48, on=fish)
    c.cast(fish, 3, 3, 1.5, on=wall)
    # 柱子上的牌子：一个大的 = 六个小的
    sg = c.rect(76, 96, 91, 124); c.put(sg, WHITE, np.where(Y == 96, 1., 0.) - 1. * spots(X, Y, 5, 5, 49, .5)); c.put(sg & ~shrink(sg, 1), RED, -1)
    big = c.ell(79, 100, 88, 108) | c.poly([(79, 102), (80, 98), (83, 101)]) | c.poly([(88, 102), (87, 98), (84, 101)]); c.put(big, INK, 0)
    c.put(c.rect(81, 110, 86, 110) | c.rect(81, 112, 86, 112), INK, 0)
    for i in range(6): c.put(c.rect(79 + (i % 3) * 4, 115 + (i // 3) * 4, 80 + (i % 3) * 4, 116 + (i // 3) * 4), INK, 0)
    c.cast(sg, 1, 2, 1.5, on=wall)

    # ---- 洗衣滑道：一根布筒从天花板穿到地板底下，中间一截透明，卡着一件工作服
    tx0, tx1 = 22, 45
    tube = c.rect(tx0, 8, tx1, G - 1)
    ribs = (Yi % 13 == 4)
    c.put(tube, BLUE, cylk(X, tx0, tx1 - tx0 + 1) - 1. - 1. * spots(X, Y, 6, 15, 50, .5) + q(.6 * np.sin(Y / 2.07)))
    c.put(tube & ribs, TECHD, cylk(X, tx0, tx1 - tx0 + 1)); c.add(tube & np.roll(ribs, 1, 0), -1.)
    gl = c.rect(tx0, 96, tx1, 142)
    c.put(gl, GLASS, cylk(X, tx0, 24) - 1.)
    unif = (c.blob([(25, 112), (31, 106), (40, 108), (44, 118), (42, 130), (34, 137), (26, 132)], 8) | c.poly([(27, 112), (25, 98), (31, 97), (33, 110)]) | c.poly([(36, 132), (43, 132), (44, 142), (38, 142)])) & gl
    c.put(unif, YELF, q(1.4 * relief(unif, 4) - 1.) - 1. * ((Xi + Yi // 2) % 5 == 0))
    c.put(unif & c.rect(24, 98, 32, 99), CYD, 0); c.put(unif & c.rect(37, 139, 44, 140), CYD, 0)             # 袖口、裤脚的反光条
    c.add(unif & (c.line([(27, 118), (36, 114), (42, 120)], 1) | c.line([(28, 126), (35, 123), (41, 129)], 1)), -2.)   # 挤出来的褶
    c.put(unif & c.rect(33, 108, 36, 110), WHITE, 0)                                                         # 领口的名牌
    c.put(gl & (Xi == tx0 + 4) & (Yi % 9 < 6), GLASS, 3); c.put(gl & ((Yi == 96) | (Yi == 142)), IRON, 1)
    hatch = c.rrect(tx0 - 3, 160, tx1 + 3, 186, 3)
    c.put(hatch, TECH, np.select([Y <= 161, Y >= 185], [2., -2.], 0.) - 1. * (X > tx1) - 1. * spots(X, Y, 5, 4, 51, .5))
    mouth = c.rrect(tx0 + 2, 165, tx1 - 2, 181, 2); c.put(mouth, DARK, 0); c.cast(~mouth & hatch, 2, 3, 1., on=mouth)
    slv = c.poly([(29, 172), (38, 171), (40, 181), (43, 196), (41, 208), (35, 209), (33, 196), (30, 184)])    # 挂在口上的一只袖子
    c.put(slv, YELF, q(1.2 * relief(slv, 3)) - 1. * (Yi % 7 == 0)); c.put(slv & (Y > 204), CYD, 0); c.cast(slv, 2, 2, 1.5, on=tube | hatch)
    c.cast(tube, 4, 2, 1.5, on=wall | dado)
    lbl = c.rect(49, 160, 60, 172); c.put(lbl, WHITE, -1. * spots(X, Y, 4, 4, 52, .5))                         # 「往下」的牌子
    c.put(c.rect(54, 162, 55, 168) | c.pts([(52, 167), (53, 168), (57, 167), (56, 168), (54, 169), (55, 169), (54, 170)]), RED, 0)
    # 滑道旁的脏衣篮：满了，所以有人直接往口里塞
    bk = c.poly([(52, 196), (82, 196), (79, G - 1), (55, G - 1)])
    c.put(bk, ROPE, cylk(X, 52, 30) - 1. * ((Xi + Yi) % 3 == 0) - 1. * (Yi % 6 == 0))
    c.put(c.rect(51, 195, 83, 197), ROPEW, np.where(Y == 195, 1., -1.))
    heap = c.blob([(53, 195), (58, 186), (66, 182), (76, 186), (82, 195)], 6) & (Y < 196)
    c.put(heap, YELF, q(1.5 * relief(heap, 4)) - 1. * ((Xi * 2 + Yi) % 6 == 0)); c.put(heap & c.rect(60, 188, 66, 189), CYD, 0)
    c.put(c.poly([(72, 187), (80, 190), (84, 203), (80, 204), (77, 195)]), BLUE, -1 - 1. * (Yi % 3 == 0))
    c.cast(bk | heap, 3, 2, 1.5, on=dado | wall)

    # ---- 信箱墙：上面一排给大个子，下面一排给小个子
    mx0, mx1 = 300, 436
    cab = c.rrect(mx0, 84, mx1, 214, 2)
    c.put(cab, WOOD, q(.8 * wave(Y + .3 * X, 5, 60)) - 1. * spots(X, Y, 17, 5, 61, .55) - 1. * (X > mx1 - 3) + 1. * (Y <= 85))
    c.cast(cab, 4, 4, 2., on=wall | dado)
    top = c.rect(mx0 - 3, 80, mx1 + 3, 84); c.put(top, WOODD, np.where(Y == 80, 2., 0.)); c.cast(top, 1, 2, 1.5, on=cab)
    r = np.random.default_rng(3)
    # 大信箱 4 只：门大，几乎全空
    for i in range(4):
        x = mx0 + 6 + i * 33; bx = c.rrect(x, 90, x + 27, 116, 2)
        c.put(bx, TECH, np.select([Y <= 91, Y >= 115], [2., -2.], 0.) - 1. * (X > x + 24) - 1. * spots(X, Y, 6, 5, 62 + i, .5))
        slot = c.rect(x + 4, 96, x + 23, 99); c.put(slot, DARK, 0); c.cast(~slot & bx, 0, 1, 1., on=slot)
        c.put(c.rect(x + 9, 105, x + 18, 110), CREAMD, -1); scribble(c, x + 10, 106, 8, 2, INK, 70 + i)
        c.put(c.pts([(x + 23, 108)]), CYX if i != 2 else CYD, 0)
        c.cast(bx, 1, 2, 1., on=cab)
    # 第二只的口上结了蛛网，第四只里有一张明信片
    for a, b in (((338, 96), (346, 104)), ((346, 96), (339, 103)), ((342, 96), (342, 105)), ((338, 100), (346, 100))):
        c.put(c.line([a, b], 1), WHITE, -1)
    pc = c.poly([(417, 92), (426, 93), (425, 100), (416, 99)]); c.put(pc, CREAM, 0); c.put(c.pts([(419, 95), (421, 96), (423, 95)]), RED, 0)
    # 中间一条：发货通知的告示
    band = c.rect(mx0 + 4, 122, mx1 - 4, 146); c.put(band, CREAMD, -1 - 1. * spots(X, Y, 9, 7, 80, .5))
    cap = c.rrect(mx0 + 9, 126, mx0 + 21, 142, 5); c.put(cap, CYX, q(1.2 * relief(cap, 4)) + 1); c.put(c.pts([(mx0 + 13, 131), (mx0 + 17, 131), (mx0 + 12, 128), (mx0 + 18, 128)]), INK, 0)
    ar = c.poly([(mx0 + 26, 138), (mx0 + 33, 127), (mx0 + 40, 138)]) | c.rect(mx0 + 31, 138, mx0 + 35, 143); c.put(ar, RED, 0)
    scribble(c, mx0 + 46, 127, 52, 3, INK, 81, gap=3); scribble(c, mx0 + 46, 138, 70, 2, INK, 82, gap=3)
    c.put(c.ell(mx1 - 24, 126, mx1 - 10, 140) & ~c.ell(mx1 - 22, 128, mx1 - 12, 138), RED, 0); c.put(c.rect(mx1 - 19, 132, mx1 - 15, 134), RED, 0)
    # 小信箱 9 只：全塞爆
    for i in range(9):
        x = mx0 + 5 + i * 14 + (i > 4); bx = c.rrect(x, 156, x + 11, 172, 1)
        c.put(bx, TECH, np.select([Y <= 157, Y >= 171], [2., -2.], 0.) - 1. * (X > x + 9) - 1. * spots(X, Y, 4, 4, 90 + i, .5))
        c.put(c.rect(x + 2, 159, x + 9, 161), DARK, 0); c.put(c.pts([(x + 9, 168)]), CYD, 0)
        c.cast(bx, 1, 2, 1., on=cab)
        for j in range(int(r.integers(2, 5))):                                                  # 塞不进去的通知
            px = x + int(r.integers(0, 6)); h = int(r.integers(5, 12)); t = int(r.integers(-2, 3))
            pp = c.poly([(px, 158 + j), (px + 6, 158 + j), (px + 6 + t, 158 + h + j), (px + t, 158 + h + j)])
            c.put(pp, WHITE, -j * 1. + (0 if j else 1)); c.put(pp & (Yi == 160 + j + 1) & (Xi % 2 == 0), INK, 1)
            if r.uniform() < .5: c.put(c.pts([(px + 4 + t, 156 + h + j)]), RED, 0)
            c.cast(pp, 1, 1, 1., on=cab | bx)
    # 小个子够不着第二排？不，第二排就是给他们的；底下是一格格放不下的，直接捆成捆
    for i, (x, w, h) in enumerate(((mx0 + 6, 20, 11), (mx0 + 29, 16, 15), (mx0 + 50, 22, 9), (mx0 + 76, 18, 13), (mx0 + 100, 24, 10))):
        bd = c.rect(x, 210 - h, x + w, 210); lines = (Yi % 2 == 0)
        c.put(bd, WHITE, -1 - 1. * lines - 1. * (X > x + w - 3)); c.put(bd & (Xi == x + w // 2), ROPE, -1); c.put(bd & (Yi == 210 - h // 2), ROPE, -1)
    c.put(c.rect(mx0 + 3, 178, mx1 - 3, 180), WOODD, np.where(Y == 178, 1., -2.))
    c.put(c.rect(mx0 + 3, 211, mx1 - 3, 213), WOODD, np.where(Y == 211, 1., -2.))
    # 地上的一堆：从箱子里滑出来的，一直淌到门卫脚边
    hx = np.arange(W); hh = np.clip(11 - np.abs(hx - 372) / 9., 0, None) + np.clip(5 - np.abs(hx - 318) / 7., 0, None) + 1.5 * wave(hx, 7, 130)
    heap2 = (Y >= G - np.rint(hh)[Xi]) & (Y < G) & (X > 282) & (X < 452)
    lay_ = np.floor((Y + 1.6 * wave(X, 9, 131)) / 2)
    c.put(heap2, WHITE, q((cellrand(lay_, np.floor(X / 7), 132) - .5) * 2.2 - 1.) - 1. * (Yi % 2 == 0))
    c.put(heap2 & (cellrand(np.floor(X / 2), Y, 133) < .10) & (Yi % 2 == 1), INK, 1)
    c.put(heap2 & (cellrand(X, Y, 134) < .012), RED, 0)
    c.add(heap2 & ~np.roll(heap2, 1, 0), 1.)
    for (x, y, t) in ((296, G - 7, 3), (340, G - 12, -3), (398, G - 13, 2), (431, G - 8, -2), (276, G - 4, 2)):   # 几张立着、斜着的
        pp = c.poly([(x, y), (x + 7, y + t), (x + 7, y + t + 6), (x, y + 6)])
        c.put(pp, WHITE, 1); c.put(pp & ((Yi - y) % 2 == 1) & (Xi % 2 == 0) & (X > x) & (X < x + 6), INK, 1); c.put(c.pts([(x + 5, y + t + 4)]), RED, 0)
        c.cast(pp, 1, 1, 1.5, on=heap2 | dado)
    # 信箱墙上面：一排「已发货」的相框，每张盖着章；有一张被摘走了，墙上留着一块新的布色
    for i in range(5):
        x = 306 + i * 26; y = 46 + (i * 7) % 5
        if i == 3:
            c.add(c.rect(x, y, x + 14, y + 17) & wall, 1.); c.put(c.pts([(x + 7, y - 2)]), IRON, 0); continue
        fr = c.poly([(x, y + (i % 2)), (x + 14, y), (x + 14, y + 17), (x, y + 17 + (i % 2))])
        c.put(fr, WOODD, np.where(Yi <= y + 1, 1., -1.)); inn = shrink(fr, 2); c.put(inn, CREAM, -1)
        cp = c.rrect(x + 4, y + 4, x + 10, y + 13, 3) & inn; c.put(cp, CYX, 1)
        c.put(c.pts([(x + 6, y + 8), (x + 8, y + 8), (x + 5, y + 5), (x + 9, y + 5)]), INK, 0)
        c.put(c.rect(x + 8, y + 11, x + 11, y + 13) & inn, RED, 0)
        c.put(c.pts([(x + 7, y - 2)]), IRON, 0); c.put(c.line([(x + 7, y - 2), (x + 3, y + 1)], 1) | c.line([(x + 7, y - 2), (x + 11, y)], 1), INK, 1)
        c.cast(fr, 2, 3, 1.5, on=wall)

    # ---- 墙里的小楼梯：右边墙脚一扇小猫门，门上面的墙布掀开一条，看得见里面的台阶
    cut = c.poly([(462, 30), (480, 30), (480, 212), (466, 212), (464, 150), (467, 96)])
    c.put(cut, DARK, q(.6 * bnoise(X, Y, 5, 9, 100)))
    for i, y in enumerate(range(204, 30, -9)):
        xa = 466 + (i % 3) * 4
        c.put(cut & c.rect(xa, y, 480, y + 1), WOOD, np.where(Yi == y, 0., -2.))
    for y in (60, 114, 168): c.put(cut & c.rect(473, y, 474, y + 1), CYD, 0); c.glow(473, y, (8, 4), CYRGB, (.12, .18), clip=cut)
    flapc = c.poly([(455, 28), (464, 30), (466, 96), (463, 150), (465, 214), (458, 206), (459, 150), (461, 96)])   # 掀开卷着的墙布
    c.put(flapc, WALLM, q(1.5 * relief(flapc, 3) + 1.)); c.cast(flapc, 2, 2, 1.5, on=wall & ~cut)
    c.cast(~cut & grow(cut, 3), 2, 3, 1., on=cut)

    # ---- 灯：鱼骨吊灯在门卫头顶
    c.put(c.rect(270, 8, 270, 30), IRON, 0)
    shade = c.poly([(262, 38), (266, 30), (275, 30), (279, 38)]); c.put(shade, PINKD, np.where(X < 268, 1., -1.))
    bulb = c.ell(266, 37, 275, 43); c.put(bulb, WARM, 0)
    c.glow(270, 42, (62, 44, 26, 12), WARMRGB, (.05, .07, .09, .14), clip=wall | dado | cab)

    # ---- 门卫的位置：一只坐扁了的蒲团、一只保温壶、登记本（没翻开过）
    cush = c.rrect(232, G - 9, 276, G - 1, 4); cloth(c, cush, PINKD, 110, depth=4)
    seam(c, [(234, G - 5), (274, G - 5)], on=cush, dk=-1., lip=0)
    desk = c.rect(206, G - 22, 226, G - 20) | c.rect(208, G - 19, 209, G - 1) | c.rect(223, G - 19, 224, G - 1)
    c.put(desk, WOOD, np.where(Yi == G - 22, 1., -1.)); c.cast(desk, 2, 2, 1., on=dado)
    c.put(c.rect(210, G - 24, 219, G - 23), CREAM, np.where(Yi == G - 24, 0., -2.))                               # 登记本
    th_ = c.rrect(221, G - 31, 225, G - 23, 1); c.put(th_, RED, np.where(Xi == 221, 1., -1.)); c.put(th_ & (Yi <= G - 30), TECH, 1)

    # ---- 地板和地板底下
    fl = shelf_board(c, -4, W + 4, G, 120, YELD, th=6, drip=False)
    c.add(fl & (Y < G + 2) & ((X > 96) & (X < 200) | (X > 226) & (X < 300)) & spots(X, Y, 7, 2, 121, .2), -1.)   # 踩秃的地方
    jo = c.rect(0, G + 7, W, G + 12); c.put(jo, WOOD, np.select([Y == G + 7, Y >= G + 11], [0., -3.], -1.) - 1. * (Xi % 41 == 7))
    und = c.rect(0, G + 13, W, H); c.put(und, DARK, q(.8 * bnoise(X, Y, 23, 9, 122)) - 1.)
    for x in range(14, W, 67):
        j = c.rect(x, G + 13, x + 5, H); c.put(j, WOODD, np.where(Xi == x, 0., -2.) - 1.)
    tb = c.rect(tx0, G + 7, tx1, H); c.put(tb, BLUE, cylk(X, tx0, 24) - 3.); c.put(tb & ribs, TECHD, cylk(X, tx0, 24) - 2.)
    hp = c.rect(60, G + 26, W, G + 33)                                                                            # 暖管
    c.put(hp, TECH, np.select([Y == G + 26, Y == G + 27, Y >= G + 32], [0., 1., -3.], -1.) - 1. * spots(X, Y, 11, 3, 123, .55))
    for x in range(96, W, 96):
        w_ = c.rrect(x, G + 28, x + 18, G + 31, 1); c.put(w_, CYD, 0); c.put(c.rect(x + 2, G + 29, x + 9, G + 29), CY, 0)
        c.glow(x + 9, G + 30, (13, 8), CYRGB, (.10, .14), clip=und, sy=.6)

    # ---- 地上的影子（大件）
    c.cast(nest, 3, 1, 1., on=dado)
    return c, win & ~bars


def person_big_sit(d, x, face=-1, h=62):
    """坐着的大个子占位：一大团，头小，耳朵。"""
    w = 50
    d.rounded_rectangle((x - w / 2, G - h * .78, x + w / 2, G - 7), 20, fill=PH)
    d.ellipse((x - w / 2 - 3, G - 34, x + w / 2 + 3, G - 6), fill=PH)
    hx = x + face * 6
    d.ellipse((hx - 13, G - h - 4, hx + 13, G - h + 20), fill=PH)
    for sx in (-1, 1): d.polygon([(hx + sx * 12, G - h + 4), (hx + sx * 11, G - h - 11), (hx + sx * 3, G - h - 2)], fill=PH)
    a, b = sorted((x + face * 20, x + face * 36)); d.rounded_rectangle((a, G - 16, b, G - 7), 4, fill=PH)        # 伸出去的脚


def person_small(d, x, y=G, h=30, lean=0):
    w = h * .42
    d.rounded_rectangle((x - w / 2, y - h * .70, x + w / 2, y - 1), w * .3, fill=PH)
    hx = x + lean
    d.ellipse((hx - h * .19, y - h * .98, hx + h * .19, y - h * .62), fill=PH)
    for sx in (-1, 1): d.polygon([(hx + sx * h * .17, y - h * .86), (hx + sx * h * .15, y - h * 1.08), (hx + sx * h * .04, y - h * .94)], fill=PH)


def lobby_people(size):
    ph = Image.new('RGBA', size); d = ImageDraw.Draw(ph)
    person_big_sit(d, 254, -1)
    # 升降窝里挤着的一位：只看得见上半身，肉从窝沿溢出来
    d.rounded_rectangle((116, 150, 178, 206), 22, fill=PH); d.ellipse((108, 186, 186, 206), fill=PH)
    d.ellipse((134, 130, 160, 156), fill=PH)
    for sx in (-1, 1): d.polygon([(147 + sx * 12, 140), (147 + sx * 11, 125), (147 + sx * 3, 134)], fill=PH)
    person_small(d, 322, lean=-2); person_small(d, 410, h=28, lean=1)
    st = Image.new('RGBA', ph.size); person_small(ImageDraw.Draw(st), 474, y=124, h=28, lean=1)      # 墙里楼梯上的一位，只露半个
    ph.paste(st.crop((467, 0, 480, 270)), (467, 0))
    return ph


def build_lobby(people=True):
    c, win = lobby()
    art = Image.fromarray(c.render())
    sky = Image.fromarray(S.build_sky()).convert('RGBA')
    out = Image.alpha_composite(sky, art)
    if people:
        ph = lobby_people(out.size)
        # 占位人物压在场景上，但让窝沿、地上的通知盖住他们的下半截
        a = np.array(ph); m = c.mid
        front = (m == YEL.id) & (c.YY > 196) & (c.XX > 104) & (c.XX < 190)
        a[front] = 0
        out = Image.alpha_composite(out, Image.fromarray(a))
    return out


def show(im, name, scale=3):
    (OUT / '_preview').mkdir(parents=True, exist_ok=True)
    im.save(OUT / '_preview' / f'{name}.png')
    im.resize((im.width * scale, im.height * scale), Image.NEAREST).save(OUT / '_preview' / f'{name}_{scale}倍.png')


if __name__ == '__main__':
    only = sys.argv[1] if len(sys.argv) > 1 else None
    if only in (None, 'lobby'):
        show(build_lobby(False), '大堂_空场'); show(build_lobby(True), '大堂')
    if only in (None, 'hammock'):
        from pj_hammock import build_hammock
        show(build_hammock(False), '吊床层_空场'); show(build_hammock(True), '吊床层')
