"""爬架公寓 · 吊床层（见 pj_art.py 的文件头）。一张吊床睡三个大个子，柱子被拉弯，底下有人照常喝茶。"""
import math
import numpy as np
from PIL import Image, ImageDraw
from pj_art import *
from pj_art import person_small

PL, PR = (186, 199), (418, 431)          # 挂吊床的两根柱子（直的时候）
E1, E2 = (207, 68), (410, 68)            # 吊床两头


def bow(y):
    """柱子被拉弯：地板那头不动，越往上越往里歪，过了挂点再慢慢回去。"""
    t = np.clip((G - np.asarray(y, float)) / G, 0, 1)
    return np.rint(8 * np.sin(math.pi * t) ** 1.3).astype(int)


def bowed_post(c, x0, x1, seed, worn, sign):
    t = Lay(W, H); sisal(t, x0, x1, 0, H - 1, seed, worn=worn)
    off = bow(np.arange(H)) * sign
    for y in range(H):
        o = int(off[y]) if y < G else 0
        row = np.roll(t.mid[y], o); lv = np.roll(t.lev[y], o)
        z = row >= 0
        c.mid[y][z] = row[z]; c.lev[y][z] = lv[z]


def fur(c, m, mat, seed, depth=10., k0=0.):
    """一团毛：鼓的，暗处的交界出齿，外轮廓零星翘几根。"""
    X, Y = c.XX, c.YY
    r = relief(m, depth)
    k = q(k0 + 2.0 * r + .35 * (cellrand(X, Y, seed) - .5) * (np.abs(r) < .5) * 3)
    c.put(m, mat, k)
    out = grow(m, 1) & ~m & (cellrand(X, Y, seed + 1) < .22)
    c.put(out & (c.mid < 0), mat, -1)
    return r


def hammock_layer():
    c = Lay(W, H); X, Y = c.XX, c.YY
    Xi, Yi = X.astype(int), Y.astype(int)
    ropeish = lambda: (c.mid == ROPE.id) | (c.mid == ROPEW.id)

    # ---- 板底下：柱子一直往下，斜撑
    for (xa, ya, xb, yb) in ((132, 232, 186, 270), (431, 232, 380, 270), (60, 232, 20, 270)):
        br = c.line([(xa, ya), (xb, yb)], 3); c.put(br, WOODD, -1 - 1. * (cellrand(X, Y, 3) < .1))
    # ---- 左边一根直柱子，和两根被拉弯的
    sisal(c, 120, 132, 20, H - 1, 301, worn=[(150, 176)])
    bowed_post(c, PL[0], PL[1], 302, [(96, 120)], +1)
    bowed_post(c, PR[0], PR[1], 303, [(150, 180)], -1)

    # ---- 上一层伸出来的一截板，底下吊着毛球
    up = shelf_board(c, -4, 150, 20, 310, YEL)
    c.cast(up, 2, 5, 2., on=ropeish())
    led_strip(c, 8, 110, 27, dead=(2, 9, 10))
    sx, sy = 60, 29
    for i in range(22): c.put(c.pts([(sx + (1 if (i // 2) % 2 else -1) * (i % 2), sy + i)]), IRON, 1 if i % 2 else -1)
    pom = c.ell(sx - 7, sy + 22, sx + 7, sy + 36); c.put(pom, PINK, q(2 * relief(pom, 5)) - 1. * (cellrand(X, Y, 160) < .25) + 1. * (cellrand(X, Y, 161) < .12))
    for a in range(0, 360, 30): c.put(c.pts([(sx + 8 * math.cos(math.radians(a)), sy + 29 + 8 * math.sin(math.radians(a)))]), PINK, 1 if 150 < a < 300 else -2)

    # ---- 吊床
    bot = spline([E1, (226, 138), (262, 184), (308, 198), (354, 184), (390, 138), E2], False, 14)
    rimP = spline([E1, (234, 116), (270, 142), (308, 148), (346, 142), (382, 116), E2], False, 14)
    backP = spline([E1, (236, 104), (272, 126), (308, 131), (344, 126), (380, 104), E2], False, 14)
    front = c.poly(np.vstack([bot, rimP[::-1]]))
    back = c.poly(np.vstack([rimP, backP[::-1]]))
    c.put(back, LILAC, -4 - 1. * ((Xi + Yi) % 4 == 0))
    # 三位：底下两个头朝外，第三个横在上面
    A = c.blob([(232, 132), (238, 108), (262, 98), (292, 104), (312, 128), (296, 152), (250, 152)], 8)
    B = c.blob([(302, 130), (322, 104), (352, 97), (378, 108), (386, 132), (368, 152), (328, 150)], 8)
    Cb = c.blob([(258, 100), (270, 80), (304, 72), (342, 76), (360, 92), (350, 110), (306, 116), (270, 113)], 8)
    fur(c, B, FUR2, 320, 12, -.3)
    fur(c, A, FUR1, 321, 12, -.2)
    # 头：A 的头搭在左边的沿上，B 的头搭在右边
    for (hx, hy, mat, sd, flip) in ((236, 108, FUR1, 322, -1), (383, 109, FUR2, 323, 1)):
        ears = c.poly([(hx - 10, hy - 4), (hx - 9, hy - 16), (hx - 2, hy - 9)]) | c.poly([(hx + 10, hy - 4), (hx + 9, hy - 16), (hx + 2, hy - 9)])
        c.put(ears, mat, np.where(X < hx, 1., -1.)); c.put(shrink(ears, 2), PINK, -1)
        hd = c.ell(hx - 12, hy - 11, hx + 12, hy + 11); fur(c, hd, mat, sd, 7, .2)
        for sx_ in (-5, 4):                                                   # 闭着的眼睛
            c.put(c.pts([(hx + sx_ - 1, hy), (hx + sx_, hy + 1), (hx + sx_ + 1, hy + 1), (hx + sx_ + 2, hy)]), INK, 0)
        c.put(c.pts([(hx, hy + 4), (hx - 1, hy + 5), (hx + 1, hy + 5)]), PINKD, -1)                  # 鼻子
        c.put(c.pts([(hx, hy + 7), (hx + flip, hy + 8), (hx + flip, hy + 9)]), CYD if False else WHITE, 0)   # 一道口水
    c.cast(Cb, -1, 5, 1.5, on=A | B)
    rC = fur(c, Cb, FUR3, 324, 10, 0.)
    c.add(Cb & ((Xi + (Yi // 2)) % 11 < 2) & (rC < .6), -1.)                                           # 橘猫的纹
    # C 的头在右边朝天，一条腿翘在左边的柱子方向
    hx, hy = 352, 84
    ears = c.poly([(hx - 3, hy - 9), (hx + 1, hy - 20), (hx + 6, hy - 10)]) | c.poly([(hx + 7, hy - 6), (hx + 17, hy - 14), (hx + 14, hy - 2)])
    c.put(ears, FUR3, np.where(Y < hy - 12, 1., 0.)); c.put(shrink(ears, 2), PINK, -1)
    hd = c.ell(hx - 9, hy - 12, hx + 15, hy + 10); fur(c, hd, FUR3, 325, 7, .2)
    c.put(c.pts([(hx + 2, hy - 3), (hx + 3, hy - 2), (hx + 4, hy - 2), (hx + 5, hy - 3)]), INK, 0)
    c.put(c.ell(hx + 8, hy + 1, hx + 12, hy + 5), DARK, 1); c.put(c.pts([(hx + 12, hy - 2)]), PINKD, -1)       # 张着嘴打呼
    leg = c.curve([(268, 96), (254, 84), (246, 66), (249, 52)], 9); fur(c, leg, FUR3, 326, 5, 0.)
    paw = c.ell(243, 44, 256, 56); fur(c, paw, FUR3, 327, 5, .4); c.put(c.pts([(247, 49), (250, 48), (253, 49), (250, 52), (249, 52), (251, 52)]), PINK, -1)
    # 吊床的前片：旧布，竖条，被撑出三个包
    form = relief(front, 22, 2.)
    lumps = c.ell(232, 138, 300, 200) | c.ell(318, 138, 386, 200)
    lr = relief(lumps & front, 14, 1.5)
    k = q(1.6 * form + 1.8 * lr + .2)
    u = X - 308
    stripe = ((u + np.sign(u) * (Y - 150) * .16).astype(int) % 9 < 2)
    k = k - 1. * spots(X, Y, 13, 9, 330, .58) + 1. * (cellrand(X, Y, 331) < .02) - 1. * ((Xi + Yi) % 4 == 0)
    c.put(front, LILAC, k); c.put(front & stripe, CREAMD, k - 1.)
    for i, (px, py) in enumerate(((222, 100), (228, 122), (392, 100), (388, 124), (240, 140), (376, 142))):   # 从两头扯过来的褶
        e = E1 if px < 308 else E2
        c.add(c.line([e, (px, py), (px + (14 if px < 308 else -14), py + 26)], 1) & front, -1.)
    seam(c, [(x, y + 2) for x, y in rimP], on=front, dk=-2., lip=1., on_len=2, off_len=1)
    c.add(front & ~np.roll(front, 1, 0), 1.)
    c.add(front & (Y > 186 + 1.5 * wave(X, 6, 332)), -1.)
    patch(c, 286, 166, 13, 11, YELF, 333, on=front, tilt=1); patch(c, 338, 174, 10, 9, PINK, 334, on=front, tilt=-1)
    patch(c, 276, 160, 9, 9, BLUE, 335, on=front)
    # 最底下磨穿了一个洞，露出一撮毛；洞边挂着线头
    hole = c.ell(302, 189, 312, 196) & front; c.put(hole, FUR1, q(1.2 * relief(hole, 3)) - 1.)
    c.add(grow(hole, 1) & front & ~hole, -2.)
    for x, n in ((301, 5), (306, 8), (311, 4), (314, 6)): c.put(c.rect(x, 197, x, 197 + n), LILAC, -1 - (x % 2))
    # A 的一只胳膊搭在沿外面垂下来；B 的尾巴从右边挂下来
    arm = c.curve([(262, 136), (258, 150), (259, 166), (257, 176)], 8); fur(c, arm, FUR1, 336, 4, .2)
    c.put(c.pts([(254, 178), (257, 179), (260, 178)]), PINK, -1); c.cast(arm, 2, 2, 1.5, on=front)
    tb = c.curve([(380, 146), (392, 160), (389, 182), (396, 204), (391, 216)], 6) & ~front
    fur(c, tb, FUR2, 337, 3, 0.); c.add(tb & (Yi % 9 < 3), -1.)
    # 两头：布收成一束，铁环，绳子缠了很多圈；左边断了一股
    for (ex, ey), sg in ((E1, -1), (E2, 1)):
        px = ex + sg * 5
        knot = c.rect(min(ex, px) - 1, ey - 4, max(ex, px) + 1, ey + 4)
        c.put(knot, ROPEW, np.where(Y < ey - 1, 1., -1.) - 1. * (Xi % 2 == 0))
        band = c.rect(px + (0 if sg > 0 else -15), ey - 5, px + (15 if sg > 0 else 0), ey + 5)
        band &= ropeish()
        c.put(band, ROPEW, cylk(X, band.nonzero()[1].min(), 14) - 1. * (Yi % 2 == 0))
        rg = c.ell(ex - 4, ey - 5, ex + 4, ey + 5) & ~c.ell(ex - 2, ey - 3, ex + 2, ey + 3); c.put(rg, IRON, np.where(Y < ey - 2, 2., -1.))
    c.put(c.curve([(E1[0] + 3, E1[1] + 5), (E1[0] + 9, E1[1] + 16), (E1[0] + 5, E1[1] + 27), (E1[0] + 8, E1[1] + 34)], 1), ROPEW, 0)
    for i in range(4): c.put(c.pts([(E1[0] + 7 + (i % 2) * 2, E1[1] + 35 + i)]), ROPEW, 1 - i % 2)
    # 柱子顶上：有人拿两根木条把柱子对撑住了（没用，木条也弯了）
    strut = c.curve([(203, 18), (258, 12), (308, 10), (358, 12), (414, 18)], 3)
    c.put(strut, WOOD, np.where(strut & ~np.roll(strut, 1, 0), 1., -1.) - 1. * (cellrand(X, Y, 340) < .1))
    for x in (203, 414): tp = c.rect(x - 5, 14, x + 5, 22); c.put(tp, TAPE, q(.8 * bnoise(X, Y, 3, 2, 341)) - 1. * (Yi % 3 == 0))
    crack = c.line([(302, 9), (306, 11), (311, 10)], 1); c.put(crack, DARK, 0); c.put(c.rect(298, 7, 316, 13) & ~crack & (Yi % 3 == 0), TAPE, 0)

    # ---- 左边：一户人家的箱子，窗台上贴着意见条；晾衣绳拉到直柱子上
    A_, hA = cube(c, 22, 168, 102, G - 1, YEL, 350, hole=(58, 198, 17))
    c.put(hA & c.rect(49, 186, 54, 193), CREAMD, -3); c.put(hA & c.rect(50, 187, 53, 191), LILAC, -2)
    bulb = hA & c.ell(63, 186, 69, 191); c.put(bulb, WARM, 0); c.glow(66, 189, (16, 10, 5), WARMRGB, (.10, .14, .22), clip=hA)
    qlt = hA & (Y > 205 + 2 * np.sin(X * .5)); c.put(qlt, PINKD, -1 - 1. * (((Xi // 4) + (Yi // 4)) % 2 == 0))
    note = c.poly([(82, 180), (96, 179), (97, 196), (83, 197)]); c.put(note, WHITE, -1. * spots(X, Y, 4, 4, 351, .55)); scribble(c, 84, 182, 11, 4, INK, 352, gap=3, on=note)
    c.put(c.rect(86, 178, 92, 180), TAPE, 0); c.put(c.pts([(93, 193), (94, 193), (94, 194)]), RED, 0); c.cast(note, 1, 2, 1., on=A_)
    for i, (x, h, m_) in enumerate(((30, 6, RED), (36, 5, CREAMD))):
        cn = c.rect(x, 168 - h, x + 4, 167); c.put(cn, m_, np.where(Xi == x, 1., np.where(Xi == x + 4, -2., 0.))); c.put(cn & (Yi == 168 - h), TECH, 2)
    pot = c.poly([(78, 158), (92, 158), (90, 167), (80, 167)]); c.put(pot, RED, np.where(X < 82, 0., -2.) + 1. * (Yi == 158))
    for i in range(9): c.put(c.line([(79 + i * 1.5, 158), (76 + i * 2.2, 146 - (i * 3) % 7)], 1), GREEN if i % 2 else GREEND, 1 - i % 3)
    # 耳塞罐：住在吊床旁边的人家门口一罐耳塞
    f = lambda x: 62 + (x - 132) * .11 + 9 * 4 * ((x - 10) / 122.) * (1 - (x - 10) / 122.)
    c.put(c.line([(x, f(x)) for x in range(0, 121, 4)], 1), WOODD, -1)
    for (x, w, h, m_) in ((14, 26, 30, CREAM), (48, 9, 10, BLUE), (86, 22, 26, PINK)):
        y = int(f(x + w / 2)) + 1
        if x == 48: continue
        g_ = c.poly([(x, y), (x + w, y), (x + w + 1, y + h - 2), (x + w * .5, y + h), (x, y + h - 1)])
        c.put(g_, m_, q(1.0 * wave(X + .3 * Y, max(3, w / 4), x)) + 1. * (X < x + 2) - 1. * (Yi % 7 == 0)); c.put(c.pts([(x + 2, y - 1), (x + w - 2, y - 1)]), WOOD, 1)

    # ---- 吊床底下：矮桌、茶壶、杯子、一摞垫子；一根量高的杆（红夹子夹在今天的高度）
    tbl = c.rect(292, G - 11, 322, G - 9) | c.rect(294, G - 8, 295, G - 1) | c.rect(319, G - 8, 320, G - 1)
    c.put(tbl, WOOD, np.where(Yi == G - 11, 1., -1.))
    potm = c.ell(300, G - 20, 311, G - 11) ; c.put(potm, CREAM, q(1.8 * relief(potm, 4)) - 1. * (Yi == G - 16)); c.put(c.rect(304, G - 22, 307, G - 21), CREAMD, 0)
    c.put(c.line([(311, G - 16), (315, G - 19)], 2), CREAM, -1); c.put(c.pts([(298, G - 17), (298, G - 15), (297, G - 16)]), CREAM, 0)
    c.put(c.rect(316, G - 15, 319, G - 12), WHITE, np.where(Xi == 316, 0., -1.))
    for i in range(3): c.put(c.pts([(317 + (i % 2), G - 17 - i * 2)]), WHITE, 0)                          # 茶的热气
    rod = c.rect(336, G - 44, 337, G - 1); c.put(rod, CREAM, np.where(Xi == 336, 0., -2.)); c.put(rod & (Yi % 4 == 0), INK, 1)
    c.put(c.rect(334, G - 31, 340, G - 29), RED, np.where(Yi == G - 31, 1., 0.))
    for i, (m_, w) in enumerate(((PINK, 20), (BLUE, 18), (YELF, 19))):                                     # 一摞垫子
        cu = c.rrect(266 - w // 2, G - 5 - i * 4, 266 + w // 2, G - 2 - i * 4, 2); c.put(cu, m_, np.where(Yi == G - 5 - i * 4, 1., -1.))
    # 三双大拖鞋，一双小的
    for i, (x, m_) in enumerate(((356, PINKD), (372, BLUE), (388, YELD))):
        for dx in (0, 7):
            sl = c.rrect(x + dx, G - 4, x + dx + 5, G - 1, 2); c.put(sl, m_, np.where(Yi == G - 4, 1., -1.)); c.put(c.pts([(x + dx + 1, G - 2)]), CREAM, 0)
    c.put(c.rect(404, G - 2, 406, G - 1), CREAM, 0); c.put(c.rect(408, G - 2, 410, G - 1), CREAM, -1)
    # 柱子上的牌子：吊床限一位（画着一个头）。牌子歪了
    sg = c.poly([(170, 136), (185, 133), (187, 156), (172, 159)]); c.put(sg, WHITE, -1. * spots(X, Y, 5, 5, 360, .5)); c.put(sg & ~shrink(sg, 1), RED, -1)
    hdm = c.ell(175, 141, 183, 148) | c.poly([(175, 143), (175, 138), (178, 141)]) | c.poly([(183, 142), (182, 137), (180, 140)]); c.put(hdm, INK, 0)
    c.put(c.rect(176, 151, 177, 155) | c.pts([(175, 152)]), RED, 0); c.put(c.rect(180, 151, 183, 151) | c.rect(180, 153, 183, 153), INK, 0)

    # ---- 这层的板
    fl = shelf_board(c, -4, 452, G, 370, CREAM, th=6)
    c.cast(fl, 2, 5, 2., on=ropeish() | (c.mid == WOODD.id))
    led_strip(c, 140, 300, G + 7, dead=(5, 6, 17))
    c.add(fl & (Y < G + 2) & (X > 250) & (X < 360) & spots(X, Y, 7, 2, 371, .2), -1.)
    # 影子：吊床的影子落在板上，一大片
    sh = fl & (Y <= G + 1) & (X > 232) & (X < 400); c.add(sh, -1.)
    c.cast(A_, 3, 3, 2., on=fl | ropeish())

    # ---- 右边：去天线林的绳桥，从板头搭出去
    f2 = lambda x: G + 1 + 5 * (max(0, x - 452) / 60.) ** .8
    for x in range(452, 482, 6):
        y = int(f2(x)); pl = c.rect(x, y, x + 4, y + 2); c.put(pl, WOOD, np.where(Yi == y, 1., -1.) - 1. * (x % 12 == 0))
    c.put(c.line([(x, f2(x) + 3) for x in range(450, 484, 3)], 1), ROPE, -2)
    for yy, lv in ((G - 24, 0), (G - 12, -1)):
        c.put(c.line([(430 - 6, yy - 6), (452, yy), (482, yy + 5)], 1), ROPE, lv)
    for x in range(456, 482, 9): c.put(c.rect(x, G - 23 + int((x - 452) * .17), x, int(f2(x))), ROPE, -1)
    bsg = c.rect(440, G - 44, 462, G - 34); c.put(bsg, WOOD, np.where(Yi == G - 44, 1., -1.)); c.put(c.poly([(462, G - 45), (468, G - 39), (462, G - 33)]), WOOD, -1)
    for i, x in enumerate((444, 449, 454)):                                                                 # 鱼骨：天线林的记号
        c.put(c.rect(x, G - 42, x, G - 36), CREAM, 0)
    c.put(c.rect(442, G - 39, 458, G - 39), CREAM, 0)
    return c, dict(front=front, A=A, B=B, Cb=Cb)


def backdrop():
    """天、很远的丘陵、炮口（从这么高看过去只露上半截）、底下镇子的剪影。"""
    out = Image.fromarray(S.build_sky()).convert('RGBA')
    for im, dx, dy in ((S.build_ridge(), -60, 96), (S.build_far(), -2, 136), (S.build_midfar(), -200, 118)):
        t = Image.new('RGBA', (W, H)); t.paste(Image.fromarray(im), (dx, dy)); out = Image.alpha_composite(out, t)
    return out


def people(size):
    ph = Image.new('RGBA', size); d = ImageDraw.Draw(ph)
    # 吊床底下喝茶的小个子：坐在垫子上
    d.rounded_rectangle((276, G - 16, 288, G - 1), 4, fill=PH); d.rectangle((284, G - 5, 293, G - 1), fill=PH)
    d.ellipse((276, G - 27, 288, G - 15), fill=PH)
    for sx in (-1, 1): d.polygon([(282 + sx * 5, G - 23), (282 + sx * 5, G - 31), (282 + sx * 1, G - 26)], fill=PH)
    d.line((287, G - 12, 296, G - 14), fill=PH, width=2)
    person_small(d, 150, h=30, lean=1)        # 站在牌子前面抬头看的
    return ph


def build_hammock(with_people=True):
    c, _ = hammock_layer()
    out = Image.alpha_composite(backdrop(), Image.fromarray(c.render()))
    if with_people: out = Image.alpha_composite(out, people(out.size))
    return out
