"""第 76～80 遍：窑坡台阶、旧土洞、水洞。窑坡上的东西是站在斜面上的：左边腿长、右边腿短，摆.py 里写 'slope': True，自动贴着坡放。"""
from 件库 import *
K_ = .353                                                # 窑坡往右每走一格升多少
DOUGH = Mat(.88, .030, 82, .25, (6, 5)); GLAZE = Mat(.55, .050, 165, .3, (6, 5)); GLAZED = Mat(.46, .046, 172, .3, (6, 5)); BARK = Mat(.50, .040, 46, .5, (3, 7)); CUTW = Mat(.76, .060, 72, .3, (3, 3)); FIRE = Mat(.78, .15, 62, 0); GREY = Mat(.60, .016, 130, .4, (6, 4)); GREYD = Mat(.52, .016, 140, .4, (6, 4)); MELON = Mat(.52, .080, 140, .3, (4, 6)); MELOND = Mat(.40, .060, 150, .2, (4, 6)); FLESH = Mat(.62, .145, 24, .2, (4, 4)); BIRD = Mat(.82, .125, 92, .2, (4, 3)); CHIVE = Mat(.58, .085, 135, .3, (3, 8)); CHIVEL = Mat(.68, .085, 125, .3, (3, 8)); PUFF = Mat(.86, .030, 330, .3, (3, 3)); SHIRT = Mat(.80, .030, 90, .3, (6, 6)); MOUSE = Mat(.58, .020, 60, .3, (3, 3)); WATER = Mat(.56, .040, 220, 0)
def G(u, c): return K_ * (u - c)
def chock(D, x0, x1, top, c):                            # 坡下那一头拿碎瓦垫平
    n = max(1, round(top / 4)); [D.box(x0 + .8 * (i % 2), max(0, i * top / n), x1 - .7 * ((i + 1) % 2), (i + 1) * top / n - .3, 3, (TERRA, BISQ)[i % 2], 3, seed=i + 3, bev=1) for i in range(n)]
# ---------------------------------------------------------------- 76 窑坡下半截
@item('发过头的一盆面')
def _(D):
    D.p([(-11, 0), (-11, 5.4), (4, 6), (4.4, 5.2)], 3, STONE.new(L=.56), .2)
    for x in (-15.4, 13.4): D.ring(x, 16.4, 1.6, 4, GLAZED, 3)
    D.vase(-1, [(5, 7), (6.6, 8), (12, 12), (18, 14.6), (22, 15)], GLAZE, 4); D.stain((D.H < 7.6) & (D.H > 5.4) & (D.Z > 5), GLAZED, 0); D.stain((np.abs(D.H - 13 - .8 * wave(D.U, 7, 3)) < .8) & (D.Z > 5) & (np.abs(D.U + 1) < 13), WHITEC, 0); D.box(-17, 19.4, 15, 22.4, 3, GLAZED, 14, bev=1.4)
    u = D.U + 1; t = np.arctan2(D.H - 25, u); q = (u / 18.6) ** 2 + ((D.H - 25) / 12.4) ** 2 < 1 + .05 * wave(t * 9, 7, 3); q &= D.H > 20 + 1. * wave(D.U, 7, 4); D.put(14 + 9 * np.sqrt(np.clip(1.05 - (u / 18.6) ** 2 - ((D.H - 25) / 12.4) ** 2, 0, 1)), q, DOUGH, 0)
    for x, lo, w in ((-9.6, 8, 3.2), (8, 15, 2.6)): D.vase(x, [(lo, w * .55), (lo + 2, w), (lo + 6, w * .75), (23, w * 1.2), (26, w * .8)], DOUGH, 23)                  # 顶出来，顺着盆边往下淌
    [D.dot(x, h, r, DOUGH.new(L=.76), 0) for x, h, r in ((-7, 28, 1.4), (6, 29, 1.2), (0, 26, .9), (-3, 32.6, .9))]
    D.p([(-15.6, 34), (13, 44), (12, 47), (-16.6, 37)], 28, WOODL, .2); D.stain((np.abs(D.H - 37.2 - D.U * .35 - 2.6) < .5) & (D.Z > 27.5), None, -1); D.p([(-5, 40.4), (1.4, 42.6), (.2, 46.6), (-6.4, 44.2)], 29, WOODD, .3)      # 盖子顶歪了，两头都悬着
@item('推到半坡的柴车')
def _(D):
    c = -13; w = (12, G(12, c) + 8.4)
    D.p([(-1, G(0, c) - .4), (6, G(6, c) - .6), (5.4, 9.8), (1.6, 10.4)], 10, STONE, .1)                                   # 石头垫住轮子
    D.ring(*w, 5.8, 8.4, WOODD, 5, d=2); [D.r(w[0] - 6 * math.cos(a), w[1] - 6 * math.sin(a), w[0] + 6 * math.cos(a), w[1] + 6 * math.sin(a), 1.8, WOODL, 5, grain=False) for a in (.4, 1.45, 2.5)]; D.ball(*w, 2, 2, 2, IRONM, 8)
    D.r(-12.4, .4, -9.6, 17, 2.6, WOODD, 8, seed=2); D.r(-24, 15.6, 13, 19.4, 3, WOODL, 9, seed=5); D.r(-24.4, 15.6, -20, 16, 3.4, LEATHER, 10)
    r = np.random.default_rng(5)                                                                                            # 一层层码着的劈柴
    for j, (n, h) in enumerate(((5, 22), (4, 27.2), (4, 32.2), (2, 37))):
        for i in range(n): x = -12 + i * 6 + 3 * (j % 2) + r.uniform(-.6, .6); D.ball(x, h + r.uniform(-.4, .4), 3.3, 2.9, 2, BARK, 11 + r.uniform(0, 1)); D.dot(x, h, 2.3, CUTW, .3 - .4 * (i % 2)); D.dot(x + .3, h, .9, CUTW.new(L=.64), 0)
    D.r(13.6, 19, 17, 35, 2, WOODD, 8); D.line([(-13, 20), (-12.4, 31), (-4, 41), (5, 40), (14, 32), (13.6, 20)], 1.4, HEMP, 15)
    for a, b in (((-6, 38), (-17, 46)), ((2, 39), (-3, 48)), ((6, 38), (13, 45))): D.line([a, b], 1.8, BARK, 9)
    [D.ball(x, h, 2.4, 1.8, 1.4, LEAFD, 10) for x, h in ((-16, 45), (-3, 47.6), (12.6, 44.6), (-12, 44))]
    D.p([(-23, 16), (-18, 16.4), (-18.4, 7), (-22.4, 6.4)], 14, WHITEC, .3 * wave(D.U, 2.2, 3)); D.stain((np.abs(D.H - 9.4) < .8) & (D.Z > 13.8) & (D.U < -17), BLUEC, 0)
# ---------------------------------------------------------------- 77 窑坡上半截
@item('两条腿短的坡凳')
def _(D):
    c = -12; D.r(-11.6, 0, -9.4, 21, 2.8, WOODD, 3, seed=2); D.r(9.6, G(9.6, c), 8, 21, 2.8, WOODD, 3, seed=4); D.r(-10.4, 12, 8.6, 13, 2, WOODL, 2); D.box(-14.4, 20, 13, 24, 5, WOODL, 5, seed=6); D.stain((np.abs(D.H - 21.8) < .5) & (D.Z > 6), None, -1)
    D.vase(-3, [(24, 5.6), (25.6, 7.6), (30, 8.6), (34, 7), (36, 4.4), (37, 4)], COPP, 8); D.p([(-10, 28), (-16.6, 33.6), (-15.4, 35), (-9.6, 32)], 12, COPP, .2); D.box(-7, 36, 1, 38, 3, COPP.new(L=.52), 9); D.ball(-3, 39, 1.6, 1.4, 1.4, COPP, 11); D.line([(-10, 34), (-9, 42), (-3, 45), (3, 42), (4, 34)], 1.9, BAMB, 13); D.stain((D.H < 27) & (D.Z > 8) & (np.abs(D.U + 3) < 9), SHADE.new(L=.44), 0)      # 壶底熏黑了
    D.vase(9, [(24, 2.2), (29, 3.2)], WHITEC, 9); D.stain((np.abs(D.H - 27) < .7) & (np.abs(D.U - 9) < 3.4) & (D.H > 24), BLUEC, 0)
    D.p([(3.6, 21.6), (9.4, 21.6), (10, 11), (4, 10)], 12, REDC, .3 * wave(D.U, 2.2, 5)); D.stain((np.abs(D.H - 12.8) < .7) & (D.Z > 11.8) & (D.U > 3), WHITEC, 0)
@item('铁钩和一排火照')
def _(D):
    c = -17; D.r(-16, 0, -15, 41, 2.6, WOODD, 2, seed=2); D.r(15, G(15, c), 14.4, 41, 2.6, WOODD, 2, seed=5); D.r(-19, 38, 19, 38.6, 2.6, WOODL, 5, seed=7)
    for i, (m, k) in enumerate(((CLAY.new(L=.78, C=.040), 0), (TERRA.new(L=.72), 0), (TERRA.new(L=.60, C=.10), 0), (GLAZED.new(L=.52), 0), (GLAZE.new(L=.66, C=.08), .4))):      # 一回比一回深，最后一片绿出来就好了
        x = -10.6 + i * 6.2; h = 29 - 1.6 * (i % 2); D.line([(x, 38), (x, h + 3)], 1.1, HEMP, 5); D.ring(x, h, 1.1, 2.9, m, 6, k, d=1.6); D.p([(x - 1.5, h - 2), (x + 1.5, h - 2), (x + 2, h - 10), (x - 1.8, h - 10.4)], 6.4, m, k); D.stain((D.H < h - 7) & (np.abs(D.U - x) < 2.6) & (D.Z > 6), m.new(L=m.L - .1), 0)
    D.r(19.8, G(19.8, c), 17.6, 45, 1.9, IRONM.new(L=.58), 11); D.line([(17.6, 45), (16.4, 48.4), (12.6, 48.6), (11.4, 45)], 1.9, IRONM.new(L=.58), 11); D.r(19.8, G(19.8, c) + .4, 19.2, 24, 3, LEATHER, 12)
    D.sheet_(-20, -14, 39.6, 24, SHIRT, 9, 2.4, 3, 1); D.stain((np.abs(D.H - 27) < .8) & (D.Z > 8.4) & (D.U < -13), REDC, 0)
# ---------------------------------------------------------------- 78 旧土洞西边
@item('豆子的头盔和木剑', 'under')
def _(D):
    D.ball(1, 0, 11, 4.4, 4, MUDW, 1, seed=3, rough=.2); D.p([(-2.4, 2), (2.4, 2), (2.6, 26), (-2.6, 26)], 5, WOODL, 0); D.stain((np.abs(D.U) < .6) & (D.Z > 4) & (D.H < 26), None, -1.1); D.box(-9.6, 13, 9.4, 16.6, 4, WOODD, 6, seed=2); D.line([(-3, 12.4), (3, 17.4)], 1.2, HEMP, 11); D.line([(3, 12.4), (-3, 17.4)], 1.2, HEMP, 11)
    D.vase(.6, [(18, 11.6), (19.4, 12.6), (21.4, 11.8), (25, 13.2), (32, 12.4), (37, 9), (39, 6), (40, 5.6), (41, 0)], TERRA, 9); D.stain((np.abs(D.H - 34.4) < 1) & (D.Z > 9), WHITEC, 0); D.stain((np.abs(D.H - 20) < 1.2) & (D.Z > 9) & (np.abs(D.U) < 14), TERRA.new(L=.54), 0)
    for x in (-5.4, 5): D.stain((np.abs(D.U - x) < 2.9) & (np.abs(D.H - 27.6) < 1.9), SHADE, 0)                                  # 抠了两个眼洞
    D.line([(9, 38), (6.4, 33), (8, 30), (6.6, 26)], 1.1, SHADE, 24)
    for i, (x, h) in enumerate(((-7, 48), (0, 50), (7, 47.6))): D.p([(-1.4 + i * .8, 39), (1.4 + i * .8, 39), (x + 2.4, h - 4), (x + .6, h), (x - 1.6, h - 3)], 8 + i, (REDC, WHITEC, GOLDC)[i], .2)      # 头顶插三根鸡毛
    D.ball(-15, 9.4, 9.4, 9.4, 3, WOODL, 9); D.ring(-15, 9.4, 7.6, 9.4, WOODD, 12); D.ball(-15, 9.4, 2.4, 2.4, 2, IRONM, 12); [D.dot(-15 + 5 * math.cos(q), 9.4 + 5 * math.sin(q), 1.1, REDC, 0) for q in np.arange(0, 6.2, 1.05)]      # 锅盖当盾牌
@item('豆子落下的饭盒', 'under')
def _(D):
    for j, m in enumerate((WHITEC, BLUEC, WHITEC)): D.box(-19, 1 + j * 6.4, 3, 6.6 + j * 6.4, 5, m, 4, seed=j + 3, bev=1.6); D.stain((np.abs(D.H - 6.4 - j * 6.4) < .7) & (D.U < 4), None, -1.2)
    D.dot(-8, 10.4, 1.9, WHITEC, 0); D.line([(-20, 1), (-20.4, 20), (-18, 26), (-8, 28.6), (2, 26), (4.4, 20), (4, 1)], 2, WOODD, 8); D.box(-21, 0, 5, 2, 5, WOODD, 8)
    D.p([(-13, 20), (-3, 20), (1.4, 12.6), (-7.6, 9), (-16.4, 12.4)], 12, REDC, .4 * wave(D.U + .4 * D.H, 3, 3)); D.p([(-10, 20), (-15.4, 25.6), (-9.6, 24)], 13, REDC, .3); D.p([(-7, 20), (-1, 25.4), (-5.8, 24.4)], 13, REDC, -.2); D.ball(-8.4, 21, 2.6, 2, 2, REDC, 14); [D.dot(x, h, .8, WHITEC, .2) for x, h in ((-12, 13.6), (-8, 12), (-4, 14), (-9.6, 16.4), (-5, 17.4))]
    # 旁边一盏还亮着的灯
    D.box(8.4, 0, 21, 3, 5, IRONM, 4); D.box(10, 3, 19.4, 15, 3, FIRE, 4, bev=.5); D.dot(14.7, 8, 2.8, FIRE.new(L=.92, C=.09), 0); D.free[(D.U > 9.4) & (D.U < 20) & (D.H > 3) & (D.H < 15)] = True; [D.r(x, 2.6, x, 15.4, 1.6, IRONM, 8, grain=False) for x in (9.8, 19.6)]; D.p([(8, 15), (21.4, 15), (17.4, 20), (12, 20)], 8, IRONM, .3); D.line([(12, 20), (10.4, 25), (14.7, 29), (19, 25), (17.4, 20)], 1.6, IRONM, 8)
    D.ball(-26, 4, 4.6, 4, 3, MOUSE, 14); D.ball(-22, 7, 2.8, 2.4, 2, MOUSE, 16); D.ball(-24, 10, 1.7, 1.7, 1, PINKC, 17); D.dot(-21.4, 7.6, .8, SHADE, 0); D.dot(-19.4, 6.4, .7, PINKC, 0); D.line([(-29, 2), (-32.6, 1.4), (-34, 5)], 1, PINKC, 12)
@item('捏坏了的狮子', 'under')
def _(D):
    M = MUDL; D.box(-20, 0, 20, 3, 6, WOODL, 2, seed=4); D.ball(5, 12, 15.4, 11, 8, M, 3, sq=2.3, seed=3, rough=.05); D.ball(-10, 5, 5, 4, 4, M, 11); D.ball(1, 5, 5, 3.6, 4, M, 11); D.ball(15.4, 5, 5, 3.6, 4, M, 9); D.line([(18, 12), (23, 16), (22, 23), (18.6, 24)], 2.6, M, 6); D.ball(18.6, 25.4, 3, 2.6, 2, MUDW, 7)
    for i in range(13): a = i * .483 + .2; D.ball(-7.6 + 11.6 * math.cos(a), 21 + 10 * math.sin(a), 3.7, 3.5, 2.6, MUDW, 8, seed=i)                    # 鬃毛一团一团按上去的
    D.ball(-7.6, 20.4, 10.4, 9, 6, M, 11, sq=2.2); D.ball(-9.6, 16.8, 5.6, 4, 3, M.new(L=.68), 16); D.ball(-11, 19.4, 2.4, 1.6, 1.6, MUDW.new(L=.44), 19)
    D.ball(-13, 24, 3, 3, 1.6, WHITEC, 17); D.dot(-12.4, 23.6, 1.3, SHADE, 0); D.ball(-3.4, 22.6, 2, 2, 1.4, WHITEC, 17); D.dot(-3.8, 23.4, .9, SHADE, 0); D.line([(-14, 15.4), (-10, 14.4), (-5, 16.6)], 1.2, SHADE, 20); D.p([(-9.6, 14.6), (-5.8, 15), (-6.6, 10), (-9.4, 10.4)], 20, REDC, .1)      # 眼睛一大一小，舌头歪在外头
    D.p([(3.4, 23.6), (22, 21), (21.6, 9), (15, 6.6), (4.6, 8)], 17 + .9 * wave(D.U + .2 * D.H, 4, 5), SHIRT, 0, over=False); D.stain((D.Z > 15.6) & (np.abs(np.mod(D.H + .12 * D.U, 5) - 2.5) < .8) & (D.U > 2) & (D.I >= 0) & (D.H < 25), BLUEC, 0)
    D.p([(-17, 28.6), (1.4, 31), (.6, 33.4), (-3.4, 34), (-5, 38.6), (-12, 37.6), (-13.4, 32.4), (-17.4, 31)], 22, STRAW, .3 * wave(D.U, 2.2, 5)); D.stain((np.abs(D.H - 33.6 - D.U * .1) < .8) & (D.Z > 21.6), REDC, 0)      # 墩子拿它挂汗衫、顶帽子
# ---------------------------------------------------------------- 79 旧土洞东边
@item('一拖板灰泥', 'under')
def _(D):
    D.line([(-25, 12), (-24.4, 7), (-21, 3), (-16, 1.4), (23, 1.2)], 3, WOODL, 9); D.box(-17, 3, 23, 6.6, 5, WOODL, 7, seed=4); [D.stain((np.abs(D.U - x) < .5) & (D.H > 3) & (D.H < 7), None, -1.3) for x in (-7, 3, 13)]
    D.ball(-1, 8, 19, 11, 6, GREY, 5, sq=2.5); D.ball(-6, 16, 11, 9, 6, GREY, 6, sq=2.2); D.ball(-1, 23, 7.4, 6, 5, GREY, 7); D.ball(12, 12, 9.6, 7.4, 6, GREYD, 7); D.stain((D.H < 6.4) & (D.Z > 12.2) & (np.abs(D.U) < 20) & (D.H > 5.6), None, -1)
    D.p([(3, 29), (8.6, 25), (12, 18), (4.6, 17.4), (1, 24)], 14, GREY.new(L=.68), .3); [D.line([(3.4 + i * 2, 27 - i * 1.6), (3.6 + i * 2.2, 19)], 1, GREY.new(L=.56), 15) for i in range(3)]      # 铲子刚切过的一面是平的，还湿着
    D.stain((np.hypot((D.U + 7) / 4, (D.H - 21) / 1.6) < 1) & (D.Z > 5), GREY.new(L=.67), .2); D.stain((np.hypot((D.U + 13) / 3, (D.H - 13) / 1.4) < 1) & (D.Z > 5), GREY.new(L=.67), .2)
    [D.vase(x, [(lo, 1.4), (lo + 2, 2), (9, 1.4)], GREYD, 13) for x, lo in ((-4, 2.6), (9.4, 1))]
    D.r(9, 22, 17, 44, 2.2, WOODL, 13, seed=3); D.r(13.6, 44.8, 20, 42.8, 2.4, WOODL, 14); D.p([(5, 25), (12.4, 27), (13.2, 18), (8, 14.6)], 14, IRONM.new(L=.62), .3)
    D.line([(-24.6, 9), (-28.4, 5), (-27, .8), (-20, .8)], 1.8, HEMP, 14)
@item('挖土人的鸟笼', 'under')
def _(D):
    D.p([(-14, 0), (14, 0), (11, 12), (-11, 12)], 2 + 3 * np.sqrt(np.clip(1 - (D.U / 15) ** 2, 0, 1)), REED.new(L=.60), 0); D.weave((D.H < 12) & (D.I >= 0), None, 4, 3.2, .7); D.box(-13.4, 11, 13.4, 13.6, 4, WOODD, 4)      # 倒扣的土筐当桌子
    top = lambda x: 29 + 12 * np.sqrt(np.clip(1 - (x / 13.4) ** 2, 0, 1)); b = (np.abs(D.U) < 13) & (D.H > 13.6) & (D.H < top(D.U)); D.free |= b      # 笼子是空的，看得穿
    D.r(-12, 18.6, 12, 18.8, 1.8, WOODL, 3); D.ball(-3.4, 24.4, 5.6, 5, 2.6, BIRD, 5); D.ball(-6.4, 30.4, 3.7, 3.5, 2, BIRD, 6); D.dot(-7, 31, .9, SHADE, 0); D.p([(-9.4, 30.8), (-12, 29.4), (-9, 28.6)], 8, FIRE.new(L=.70), 0); D.p([(1, 25), (7.4, 18), (4.4, 16.6), (-.4, 21)], 6, BIRD.new(L=.70), 0); D.ball(-1.6, 24, 3, 3, 1, BIRD.new(L=.72), 7)
    for x in (-13, -1.4, 4.6, 13): D.line([(x, 13.6), (x, 29), (x * .72, float(top(x * .8)) - .6)], 1.5, BAMB, 9, .3)
    for x in (-7.6, 9): D.r(x, 34, x * .8, float(top(x * .8)), 1.4, BAMB, 9); D.r(x, 13.6, x, 17.6, 1.4, BAMB, 9)
    D.line([(-13, 29), (-12, 34), (-8.6, 38.4), (-3, 41)], 1.6, BAMB, 9)
    D.r(-13.4, 15, 13.4, 15, 1.8, BAMB, 10); D.r(-13, 34.4, 13, 34.4, 1.6, BAMB, 10)
    D.ball(0, 41.4, 3.4, 1.8, 2, WOODL, 11); D.ring(0, 45.6, 1.8, 3.4, IRONM, 10); D.p([(12, 39), (3.4, 42), (4.6, 34), (6, 23), (11, 21.6), (16, 23.6)], 14, PLUM, .4 * wave(D.U + .2 * D.H, 3, 4)); D.stain((np.abs(D.H - 25) < .8) & (D.Z > 13.8) & (D.U > 4), GOLDC, 0)
# ---------------------------------------------------------------- 80 水洞西半边
@item('长疯了的一盆葱', 'under')
def _(D):
    D.vase(0, [(0, 10), (2, 11), (9, 14.6), (13, 15.4), (15, 15)], TERRA, 4); D.stain((np.abs(D.H - 10) < .9) & (D.Z > 4), WHITEC, 0); D.p([(8, 15.4), (13, 15.4), (12, 9.6), (10, 12)], 19, MUDW.new(L=.42), 0); D.line([(-6, 14), (-3, 9), (-5, 5), (-2.4, 1)], 1.2, SHADE, 20); [D.line([(-6.4 + i * .6, 10 - i * 3.6), (-2 + i * .6, 9.4 - i * 3.6)], 1.3, IRONM.new(L=.66), 21) for i in range(2)]; D.ball(0, 15, 14, 2, 2, MUDW, 6)
    r = np.random.default_rng(12); Q = lambda h: 14 + (h - 14) * .76; T = [(-22, 37), (-17, 46), (-12, 52), (-7, 46), (-3, 57), (3, 50), (7, 56), (12, 45), (17, 51), (22, 40), (-24, 27), (25, 29), (0, 43), (-10, 38), (10, 38)]
    for i, (x, h) in enumerate(T): h = Q(h); a = x * .42; D.line([(a, 14), (a + (x - a) * .28, 14 + (h - 14) * .5), (a + (x - a) * .68, 14 + (h - 14) * .84), (x, h)], 2.5 - .5 * (i % 2), (CHIVE, CHIVEL, CHIVE.new(L=.50))[i % 3], 8 + (i * 5) % 9, .3 * math.sin(i * 2.2))
    for x, h in ((-12, 53), (-3, 57.6), (7, 57), (17, 52)): D.ball(x, Q(h), 3.7, 3.4, 2.6, PUFF, 19, seed=int(h), rough=.12)
    D.line([(-24, 24), (-26.4, 19), (-25.6, 15)], 2, CHIVEL, 9); D.line([(25, 25.4), (27.4, 21)], 2, CHIVE, 9)
    D.ball(18, 2, 4, 2, 2, STONE, 3); D.tuft(-15, 5, 4, CHIVE, seed=3)
@item('镇瓜的木盆', 'under')
def _(D):
    D.vase(-3, [(0, 14.6), (2, 15), (12, 17.6), (13, 17.6)], WOODL, 3, flat=.35)
    for x in (-19, 13): D.p([(x - 2.4, 10), (x + 2.4, 10), (x + 2.6, 19), (x - 2.6, 19)], 6, WOODL, .1); D.dot(x, 16, 1.2, SHADE, 0)      # 两只耳朵，好抬
    [D.stain((np.abs(D.U + 3 - x * (1 + D.H * .012)) < .5) & (D.H < 13) & (D.I >= 0), None, -1.1) for x in range(-14, 16, 5)]; [D.stain((np.abs(D.H - h) < .9) & (D.I >= 0) & (D.Z > 2), IRONM, .3) for h in (3.6, 9.4)]; D.ball(-3, 13, 16, 1.6, 1, WATER, 9)
    dx, dy = D.U + 3, D.H - 24.4; q = (np.hypot(dx / 13, dy / 11.6) < 1) & (D.H > 13); a = np.degrees(np.arctan2(dy, dx)); cut = (a > 28) & (a < 72); z = 9 + 8 * np.sqrt(np.clip(1 - (dx / 13) ** 2 - (dy / 11.6) ** 2, 0, 1)); D.put(z, q & ~cut, MELON, 0); D.stain(q & ~cut & (D.Z > 9.4) & (np.abs(np.mod(dx / np.sqrt(np.clip(1.06 - (dy / 12.2) ** 2, .1, 1)) + 1.1 * wave(D.H, 5, 3), 5.4) - 2.7) < 1.2), MELOND, 0)
    e = q & ~cut & (((a > 72) & (a < 72 + 160 / np.maximum(np.hypot(dx, dy), 3))) | ((a < 28) & (a > 28 - 160 / np.maximum(np.hypot(dx, dy), 3)))); D.stain(e, FLESH, .3); D.stain(e & (np.hypot(dx / 13, dy / 11.6) > .82), WHITEC, 0); D.line([(-6, 35), (-8, 38.4), (-11.4, 37.6)], 1.8, LEAFD, 14)      # 真的少了一牙，从外形上就看得出来
    c = np.hypot(D.U - 21.6, D.H - 9.6); s = (c < 9.4) & (D.H < 9.6); D.put(12, s, FLESH, .3); D.stain(s & (c > 6), WHITEC, 0); D.stain(s & (c > 7.2), MELON, 0); [D.dot(x, h, .7, SHADE, 0) for x, h in ((19, 7), (24.4, 6.6), (21.6, 5))]; k = (np.hypot(D.U - 26, D.H - 10) < 2.6) | (np.hypot(D.U - 22.6, D.H - 10.6) < 2.4); D.I[k & s] = -1; D.Z[k & s] = -60      # 啃过两口
WETW2 = Mat(.70, .030, 200, .3, (6, 5)); COPP = Mat(.62, .090, 48, .3, (5, 4))
def slope_shadow(im, dark):                              # 斜坡上的影子：贴着坡往右下拖一小条
    a = np.array(im)[..., 3] > 0; h, w = a.shape; low = np.array([h - 1 - np.argmax(c[::-1]) if c.any() else -99 for c in a.T]); q = low + K_ * np.arange(w); g = q[low >= 0].max(); d = np.zeros((h + 2, w + 8, 4), np.uint8); C = (*from_lch(*dark)[:3], 255)
    for x in range(w):
        if low[x] >= 0 and q[x] > g - 2.6:
            for e in range(6): y = round(g - K_ * (x + e)); d[max(0, y + 1):max(0, min(h + 2, y + 3 - (e > 3))), min(w + 7, x + e)] = C
    return Image.fromarray(d)
SLOPE = {'发过头的一盆面', '推到半坡的柴车', '两条腿短的坡凳', '铁钩和一排火照'}
if __name__ != '__main__':
    import 件库 as K; _s = K.save
    def save(n):
        im = _s(n)
        if n == '豆子落下的饭盒':                             # 那段路往右低，饭盒和老鼠抬高一点才站得住
            o = Image.new('RGBA', (im.width, im.height + 4)); k = 42; o.paste(im.crop((0, 0, k, im.height)), (0, 0)); o.paste(im.crop((k, 0, im.width, im.height)), (k, 4)); im = o.crop((0, o.getbbox()[1], o.width, o.height)); im.save(OUT2 / f'{n}.png')
            d = np.zeros((im.height + 2, im.width + 6, 4), np.uint8); C = (*from_lch(*DARKS['under'])[:3], 255); [d.__setitem__((slice(im.height - u, im.height - u + 2), slice(a, b)), C) for a, b, u in ((4, 18, 4), (17, 43, 4), (43, 61, 0))]; Image.fromarray(d).save(OUT2 / f'{n}_影.png')
        if n in SLOPE: slope_shadow(im, (.44, .075, 32)).save(OUT2 / f'{n}_影.png')
        return im
    K.save = save
