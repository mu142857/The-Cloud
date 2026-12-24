"""车马店：过路的车在这儿歇脚。左边一棵老角豆树遮着车；右边接出来的草顶马棚，鞍子、草垛；屋檐下燕子窝、玉米；墙根的蹄印和草。"""
from 过日子 import *
G = lambda x: 406. + 0 * x
def back_():
    S = board(-1080, 215, 560, 193); X, Y = S.X, S.Y
    # 后院的土墙，从马棚后面一直接到篱笆
    slope_wall(S, -690, -566, [(-690, 366), (-640, 367), (-600, 370), (-584, 379), (-566, 388)], 407, 11, RAMM.new(L=.655), cap=((-672, -606),))
    # 老树：两股干，压得很低，一大片荫
    P = [(-962, 407), (-958, 378), (-966, 352), (-958, 326)]; [S.rod(*p, *q, w, LOG.new(L=.47), z=6, w1=w - 2, wob=1., seed=i) for i, (p, q, w) in enumerate(zip(P, P[1:], (17, 14, 11)))]
    for p, q, w in (((-966, 352), (-990, 326), 7), ((-990, 326), (-1008, 312), 5), ((-958, 330), (-936, 306), 7), ((-936, 306), (-914, 294), 5), ((-958, 326), (-964, 300), 6)): S.rod(*p, *q, w, LOG.new(L=.47), z=5, w1=w * .75, wob=.5)
    [S.dome(x, 407, r, 4, 4, LOG.new(L=.47), z=6, seed=i, rough=.2) for i, (x, r) in enumerate(((-972, 9), (-952, 8)))]
    for i, (cx, cy, rx, ry, n) in enumerate(((-1006, 303, 34, 14, 40), (-964, 283, 40, 18, 56), (-918, 285, 32, 15, 42), (-982, 299, 40, 12, 40), (-938, 301, 34, 10, 32))): crown(S, cx, cy, rx, ry, 0, 60 + i, n, z=9 + (i > 2) * 2, sz=(5, 8))
    # 树和房子之间拉一根绳，晾着客人的毯子
    # 马棚：草顶，三根柱子，横杆上搭着两副鞍子
    for x, y in ((-676, 347), (-642, 351), (-608, 356)): post(S, x, y, 407, 4.2, z=12)
    S.rod(-684, 380, -606, 382, 3.4, WD.new(L=.55), z=14, seed=5); thatch(S, -687, -598, 339, 352, 11, STRW.new(L=.66, C=.056), z=24, seed=21); S.rod(-684, 350, -600, 361, 2.4, WD, z=20)
    for x, c in ((-660, RED), (-628, BLU)): S.dome(x, 380, 10, 7, 5, LOG.new(L=.47, C=.06), z=17, seed=int(-x), sq=2.4); S.dome(x - 7.5, 374.6, 3, 3.6, 4, LOG.new(L=.43, C=.06), z=19, seed=3); drape(S, x - 8, x + 9, lambda q: 382, 11, c, [(8, 1., LIN)], z=16, seed=int(-x)); S.rod(x + 3, 384, x + 4, 396, 1.2, LOG, z=22, grain=False); S.dome(x + 4, 398, 2.2, 2.4, 1, ROCKG, z=22)
    stack(S, -586, 407, 48, 54, STRW.new(L=.69), z=2, seed=31); S.rod(-588, 361, -589, 343, 2.4, WD, z=6); S.rod(-574, 407, -566, 366, 2, WD, z=26); [S.rod(-566 + d, 368, -565.4 + d * 1.2, 357, 1.3, WD, z=26, grain=False) for d in (-3, 0, 3)]; S.rod(-570, 368, -561, 368.6, 1.5, WD, z=26, grain=False)
    [S.grass(x, 407, h, 8, M, x, z=26) for x, h, M in ((-1002, 9, DRYG), (-944, 11, GR), (-930, 7, DRYG), (-560, 9, DRYG), (-690, 7, GR), (-1050, 8, DRYG))]
    S.lift = -1.5 * ((X > -684) & (X < -600) & (Y > 354 + .15 * (X + 684)) & (Y < 392 + .1 * (X + 684)) & (S.Z < 23)); done(S, '车马店_后', T=20); f = ML / '车马店_后.png'; a = np.array(Image.open(f)); q = np.maximum(*[np.array(Image.open(TOWN / 'sand_zhenxi' / f'{n}.png').convert('RGBA'))[..., 3] for n in ('lower', 'main')]); k = q[215:405, 880:1062] > 0; a[:190, :182][k] = 0; Image.fromarray(a).save(f)
def face_():
    S = board(-910, 215, 240, 193); X, Y = S.X, S.Y
    # 屋檐下：燕子窝、一溜玉米和蒜；窗口搭出来透风的被子
    for x in (-826, -767): S.dome(x, 292, 4.6, 4, 4, EARTH.new(L=.55), z=8, seed=int(-x), rough=.25); S.stain(np.hypot((X - x - 1) / 2.2, (Y - 289.8) / 1.4) < 1, HOL, 0)
    for i, (x, M, n) in enumerate(((-757, YEL, 7), (-751, YEL.new(L=.68), 5), (-745, RED, 7), (-739, LIN, 5))): string_(S, x, 290, n, M, z=8, seed=i)
    drape(S, -746, -721, lambda x: 326., 21, Mat(.60, .058, 52, .3, (6, 6)), [(4, 1.1, LIN), (15, 1.1, LIN), (9.5, 1.6, Mat(.52, .050, 30))], z=10, seed=5); S.stain((Y < 328) & (X > -746) & (X < -721), None, .4)
    # 屋顶：晒着的一席辣椒、压瓦的石头、补过的一片、趴着的猫
    S.poly([(-846, 268), (-812, 268), (-806, 281), (-850, 281)], 8, MATW, 0, over=True); r = np.random.default_rng(8); [S.dome(x, y, 2.6, 1.7, 2, RED.new(L=.58 + .03 * r.normal()), z=10, seed=int(-x * 3), rough=.3) for x, y in zip(r.uniform(-844, -811, 34), r.uniform(270, 279, 34))]
    [S.dome(x, y, 4, 2.8, 3, ROCKG, z=8, seed=i, rough=.3) for i, (x, y) in enumerate(((-780, 262), (-772, 275), (-866, 274)))]
    # 门边：挂着的草帽、写着几个桶的木牌（画桶不写字）；栓绳的铁环换成一把旧笤帚
    S.rod(-843, 372, -840, 398, 1.6, WD, z=8); [S.rod(-840, 396, -840 + d, 406.5, 1.8, STRW.new(L=.62), z=9, grain=False) for d in (-3.4, -1.6, 0, 1.8, 3.4)]
    done(S, '车马店_墙', T=7)
    a = np.zeros((40, 560, 4), np.uint8)
def shadow_():
    def f(X, Y):
        lv = np.zeros(X.shape); w = leafy(X, Y, 41, 7, 3); lv[(X > -898) & (X < -684) & (Y > 289) & (Y < 297 + 1.6 * np.abs(np.sin(X * .6)))] = 1; m = (X > -898) & (X < -868 + w + .30 * (330 - Y)) & (Y > 243) & (Y < 350 + w); lv[m] = 1; lv[(X > -818) & (X < -700) & (Y > 344) & (Y < 372 - .18 * np.abs(X + 760) + 2 * wave(X, 17, 3))] = 1; lv[(X > -816) & (X < -704) & (Y > 344) & (Y < 354 + 2 * wave(X, 13, 4))] = 2; lv[(X > -898) & (X < -684) & (Y > 342) & (Y < 347)] = 2; return lv
    a = shade(-910, 235, 240, 172, f); M = np.zeros(a.shape[:2], bool)
    for n in ('屋身', '前墙'): q = np.array(Image.open(OUT / 'che' / f'{n}.png').convert('RGBA'))[..., 3]; ys, xs = np.nonzero(q); xs = xs + 1050 - 1960 + 910; ys = ys + 233 - 235; ok = (ys >= 0) & (ys < 172) & (xs >= 0) & (xs < 240); M[ys[ok], xs[ok]] = True
    a[~M] = 0; msave(a, -910, 235, '车马店_影')
def front_():
    S = board(-1090, 392, 580, 24); r = np.random.default_rng(12)
    for x in r.uniform(-880, -570, 60): S.rod(x, 407.6 + r.uniform(0, 1.6), x + r.uniform(3, 6), 407.2 + r.uniform(0, 1.8), 1.1, STRW.new(L=.70 + .03 * r.normal()), z=4, grain=False)
    [S.grass(x, 409, h, 8, M, x, z=5) for x, h, M in ((-1068, 8, DRYG), (-905, 8, GR), (-894, 6, DRYG), (-682, 7, DRYG), (-600, 7, GR), (-548, 9, DRYG))]; done(S, '车马店_前', T=4)
if __name__ == '__main__': back_(); face_(); shadow_(); front_()
