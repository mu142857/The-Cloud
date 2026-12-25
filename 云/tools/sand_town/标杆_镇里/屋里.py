"""屋里：谁住、刚才在忙什么。每间三张：物（室内图上面）、影（半透明，角落沉下去）、光（半透明，从门窗斜着进来的太阳）。进屋才出现。"""
from 过日子 import *
AI = (0, 46, 94, 134); LGT = (255, 214, 150)
def rect(i): x0, y0, x1, y1 = RB(i); return x0 + 4 - T.X0, y0 - T.Y0, x1 - 4 - T.X0, y1 - T.Y0
def inside(i):                                          # 室内图不透明、又在屋框里的像素（墙厚和屋顶不算）
    x0, y0, x1, y1 = rect(i); im = Image.new('RGBA', (T.W, T.H))
    if i == 'che': T.q(im, OUT / 'che' / '室内.png', 1050 + RECT['sand_zhenxi'][0], 233 + RECT['sand_zhenxi'][1])
    else:
        h = next(q for q in PI.WALK['houses'] if q['id'] == i); g = Image.new('RGBA', (GW, GH)); r = next(q for q in PI.D_['rooms'] if q['id'] == i); J = json.loads((OUT / i / f'{i}.json').read_text()); PI.put(g, Image.open(OUT / i / '室内.png').convert('RGBA'), r['rect'][0] - J['x0'], r['rect'][1] + r['rect'][3] - J['base']); im.paste(g, (T.X0, T.Y0))
    return np.array(im)[y0 + T.Y0:y1 + T.Y0, x0 + T.X0:x1 + T.X0, 3] > 0
def lighting(i, beams, glows=(), floors=(), sl=.55, hot=0):    # beams: 窗口 (x0,x1,y0,y1) 落到 yf；glows: 火和灯 (x,y,r)；floors: 每层 (顶,底)
    x0, y0, x1, y1 = rect(i); Y, X = np.mgrid[y0:y1, x0:x1].astype(float); X += .5; Y += .5; w = 3 * bnoise(X, Y, 17, 11, 301) + 1.4 * bnoise(X, Y, 5, 4, 302); d = np.full(X.shape, 99.); L = np.zeros(X.shape)
    for a, b, t0, t1, yf in beams:                      # 光柱：窗口往右下斜过去，越往下越宽一点
        u = X - (Y - t0) * sl; lo, hi = a - .04 * (Y - t0), b + .05 * (Y - t0); m = (Y > t0) & (Y < yf); e = np.where(m, np.maximum(lo - u, u - hi) + .5 * w, 99); top = Y < t0 + (u - a) * .0; e[top] = 99; d = np.minimum(d, e); s_ = hot and (a, b) == hot; L[(e < 0)] = 3 if s_ else 1; L[(e < 0) & (Y > yf - 5 - .6 * w)] = 4 if s_ else 2
    fl = np.zeros(X.shape); 
    for t, b in floors: m = (Y > t) & (Y <= b); fl[m] = np.clip((t + 17 - Y[m]) / 17, 0, 1) + .9 * np.clip((13 - np.minimum(X[m] - x0, x1 - X[m])) / 13, 0, 1)
    k = np.clip(d, 0, 60) / 21 + 1.15 * fl + .10 * w; lv = np.digitize(k, (.12, .95, 2.1)).astype(int); lv[d < 0] = 0
    for gx, gy, r in glows: q = np.hypot(X - gx, Y - gy) + w; lv[q < r * 1.7] = np.maximum(lv[q < r * 1.7] - 1, 0); lv[q < r] = 0; r < 15 and L.__setitem__(q < r * .8, np.maximum(L[q < r * .8], 1))
    IN = inside(i); lv[~IN] = 0; L[~IN] = 0; msave(shimg(lv, AI), x0, y0, f'屋里_{i}_影'); a = np.zeros((*L.shape, 4), np.uint8); a[..., :3] = LGT; a[..., 3] = np.array((0, 34, 78, 74, 116), np.uint8)[L.astype(int)]; a[L == 0] = 0; msave(a, x0, y0, f'屋里_{i}_光')
def save(S, i): done(S, f'屋里_{i}_物', T=5); q, x, y = mload(f'屋里_{i}_物'); rx0, ry0, rx1, ry1 = rect(i); a = np.array(q); a[:, :max(rx0 - x, 0)] = 0; a[max(ry1 - y, 0):] = 0; a[:max(ry0 - y, 0)] = 0; a[:, rx1 - x:] = 0; msave(a, x, y, f'屋里_{i}_物')
def cat_(S, x, y, M): S.dome(x, y - 3.2, 6.4, 3.4, 4, M, z=20, seed=3); S.dome(x - 4.6, y - 5, 2.8, 2.5, 3, M.new(L=M.L + .03), z=22, seed=4); [S.poly([(x - 6.6 + d, y - 6.6), (x - 5.8 + d, y - 9), (x - 4.8 + d, y - 6.8)], 24, M, 0) for d in (0, 2.6)]; S.rod(x + 5, y - 1.4, x - 1, y - .8, 1.8, M.new(L=M.L - .05), z=23, grain=False)
def staple(S, x, y): S.rod(x - 2.2, y, x + 2.2, y, 1.2, ROCKG.new(L=.74), z=40, grain=False)
def lamp(S, x, y0, y): S.rod(x, y0, x, y - 5, 1.1, HEMP, z=20, grain=False); S.dome(x, y, 3.2, 4, 3, YEL.new(L=.83), z=21, seed=int(x), sq=2.6); S.slab(x - 3.4, y - 5.4, x + 3.4, y - 3.8, 2, CLAY.new(L=.46), z=24); S.slab(x - 3, y + 3, x + 3, y + 4.6, 2, CLAY.new(L=.46), z=24)
def gang():                                             # 缸婆：正给一口大缸打锔子，猫睡在床上
    S = board(30, 334, 136, 66); X, Y = S.X, S.Y
    S.dome(107, 399, 15, 3.4, 3, STRW, z=6, seed=2, sq=3); jar(S, 107, 361, [(0, 9), (3, 9), (5, 8), (14, 14), (22, 14.4), (35, 8)], CLAY.new(L=.60, C=.085), 0, 8, seed=9, rim=3); pts = [(104, 366), (107, 372), (103, 379), (108, 386), (105, 393)]; [S.rod(*p, *q, 1.3, HOL, z=30, grain=False) for p, q in zip(pts, pts[1:])]; [staple(S, x, y) for x, y in ((106, 369.4), (105, 375.6), (106, 383))]; [S.rod(94.5, y, 119.5, y + .8, 1.2, HEMP.new(L=.68), z=34, grain=False) for y in (377.6, 389)]
    # 墙上：弓钻、一把小锤、分颜色串起来的碎瓷
    S.rod(43, 364, 45, 379, 1.6, WD, z=9); S.rod(39, 371, 51, 368, 1.3, HEMP, z=10, grain=False); S.rod(39, 370, 40, 366, 1.4, WD, z=10); S.rod(51, 368, 50, 364, 1.4, WD, z=10); S.rod(60, 365, 61, 375, 1.5, WD, z=9); S.slab(57.4, 362.6, 64, 365.6, 2, ROCKG.new(L=.52), z=11)
    for x, M in ((70, BLU.new(L=.62)), (75, RED), (80, LIN)): S.rod(x, 360, x, 376, 1, HEMP, z=8, grain=False); [S.poly([(x - 2, y), (x + 2.2, y - .8), (x + 1.2, y + 3), (x - 1.4, y + 2.6)], 10, M, .2) for y in (363, 367.4, 372)]
    cat_(S, 140, 388.6, Mat(.60, .105, 52, .4, (4, 3))); [S.dome(x, 398.6, 3, 1.7, 2, ROSEC, z=9, seed=x) for x in (128, 134)]; drape(S, 151, 159, lambda x: 352., 24, Mat(.52, .055, 330, .3, (5, 8)), [(20, 1.2, YEL)], z=9, seed=4); lamp(S, 99, 337, 349)
    r = np.random.default_rng(4); [S.poly([(x - 2, 399.6), (x - 1, 397.4), (x + 2, 398), (x + 1.8, 399.8)], 12, Mat(*TL[i % 6], .2, (3, 3)), .2) for i, x in enumerate(r.uniform(78, 92, 5))]
    save(S, 'gang'); lighting('gang', [(48, 74, 338, 400, 400), (112, 133, 340, 366, 386)][:1] + [(84, 100, 338, 400, 400)], glows=((99, 349, 9),), floors=((336, 400),))
def mian():                                             # 面铺：刚擀到一半，面粉洒了一地；屋顶那个洞漏下来一柱光
    S = board(222, 320, 214, 80); X, Y = S.X, S.Y
    S.slab(311, 381, 345, 385, 4, WD.new(L=.66), z=12, seed=2); [S.rod(x, 385, x + d, 400, 2.4, OLDP, z=11, seed=x) for x, d in ((315, -2), (341, 2))]; S.poly([(314, 379.4), (333, 378.8), (334, 381.4), (313, 381.4)], 14, Mat(.84, .032, 86, .2), .1, over=True); S.dome(338, 378, 4.6, 3.4, 4, Mat(.83, .034, 86, .2), z=14, seed=3); S.rod(312, 377.6, 331, 376.8, 2.8, WD.new(L=.60), z=17); [S.rod(x, 376.9 + e, x + 3, 376.8 + e, 1.5, WD, z=17) for x, e in ((309.5, .7), (331, -.1))]
    [sack(S, x, 400, 14, 17, LIN.new(L=.76), z=8, seed=x) for x in (328, 377)]; S.stain(((bnoise(X, Y, 11, 4, 5) > .1) & (Y > 397) & (X > 288) & (X < 352)), LIN.new(L=.84), .2)
    # 摞着的碗、挂着的蒜和葱、伙计的围裙和帽子；阁上的筐
    for x, n in ((349, 4), (357, 3)): [S.poly([(x - 3.6, 372 - 2.6 * i), (x + 3.6, 372 - 2.6 * i), (x + 2, 375 - 2.6 * i), (x - 2, 375 - 2.6 * i)], 12 + i * .3, (LIN if (i + x) % 3 else BLU.new(L=.66)), 0, over=True) for i in range(n)]
    S.slab(343, 375, 363, 377, 3, OLDP, z=9, seed=6); [S.rod(x, 377, x, 381, 1.6, WD, z=8) for x in (347, 359)]
    string_(S, 318, 325, 6, LIN, z=9, seed=3); string_(S, 326, 325, 5, YEL, z=9, seed=4); [S.rod(333 + d * .4, 325, 333 + d, 342, 1.2, GR.new(L=.52), z=9, grain=False) for d in (-3, -1, 1, 3)]
    drape(S, 372, 382, lambda x: 346., 25, BLU.new(L=.54), [(3, .9, LIN)], z=9, seed=7); S.dome(377, 343, 6, 2.6, 3, STRW, z=11, seed=8); lamp(S, 398, 324, 341)
    save(S, 'mian'); lighting('mian', [(329, 341, 322, 400, 400), (241, 262, 336, 400, 400), (395, 409, 340, 400, 400)], glows=((257, 392, 9), (398, 341, 8)), floors=((322, 400),), hot=(329, 341))
def pi():                                               # 拉坯铺：楼下一地活儿，楼上三口人住，小孩捏的泥动物到处摆
    S = board(620, 270, 244, 130); X, Y = S.X, S.Y
    # 楼下：吊在梁下的晾板，一溜刚拉好的碗；湿布盖着的泥山；墙上溅的泥点；靠墙的一排高罐
    for x in (690, 736): S.rod(x, 340, x, 354, 1.2, HEMP, z=8, grain=False)
    S.slab(684, 354, 742, 356.6, 4, OLDP, z=10, seed=3); [S.poly([(x - 4, 347.6), (x + 4, 347.6), (x + 2.2, 354), (x - 2.2, 354)], 11, BISQ.new(L=.70 + .02 * (i % 3)), .1, over=True) for i, x in enumerate((691, 701, 711, 721, 732))]; [S.stain((np.abs(X - x) < 3.2) & (np.abs(Y - 348.2) < .7), None, -.8) for x in (691, 701, 711, 721, 732)]
    S.dome(704, 400, 17, 14, 9, WET.new(L=.52), z=6, seed=4, rough=.2); drape(S, 693, 716, lambda x: 387.5 + .02 * (x - 704) ** 2, 8, LIN.new(L=.72), [(5.5, 1., BLU)], z=16, seed=5); S.stain((bnoise(X, Y, 3, 3, 6) > .85) & (np.hypot((X - 668) / 26, (Y - 374) / 16) < 1) & (S.Z <= 0), WET, 0)
    r = np.random.default_rng(2); [S.dome(652 + 7 * r.normal(), 374 + 6 * r.normal(), 1.3, 1.1, 1, WET, z=4, seed=i) for i in range(12)]; [pot(S, x, 400, rr, h, WET.new(L=.56), z=9, seed=x) for x, rr, h in ((726, 5, 22), (640, 6, 19))]
    lamp(S, 778, 339, 353); None
    def beast(x, y, M, f=1): S.dome(x, y - 3, 3.6, 2, 2, M, z=20, seed=int(x)); S.dome(x + 3.4 * f, y - 4.8, 1.7, 1.5, 2, M, z=21, seed=int(x) + 1); [S.rod(x + d, y - 2, x + d, y, 1.1, M, z=20, grain=False) for d in (-2.2, 2)]
    # 楼上：晾着的小衣裳、地上一队泥动物、碎布地毯、奶奶的摇椅
    line(S, (690, 279), (742, 281), 5, [(697, 706, 13, YEL.new(L=.70), [], SHIRT), (710, 718, 12, RED, [], PANTS), (722, 727, 8, LIN, [], None), (729, 734, 8, LIN, [], None)], z=8)
    [beast(x, 336, (CLAY, BISQ, CLAY.new(L=.52))[i % 3], 1) for i, x in enumerate((702, 712, 721))]; S.slab(660, 334.4, 696, 336, 2, ROSEC, z=6, seed=5); S.stain((np.abs(np.mod(X, 9) - 4.5) < 1.1) & (Y > 333.8) & (X > 661) & (X < 695), LIN, 0)
    S.rod(776, 334, 794, 335.4, 2, WD.new(L=.50), z=12); S.rod(779, 333, 780, 324, 2, WD, z=11); S.rod(790, 334, 790, 324, 2, WD, z=11); S.slab(777, 322.6, 792, 325.4, 4, WD, z=13); S.rod(778, 323, 773, 306, 2.6, WD, z=12); drape(S, 772, 780, lambda x: 309., 13, TEAL.new(L=.58, C=.03), [(4, .9, LIN), (8, .9, LIN)], z=15, seed=7); S.dome(786, 320.8, 3.4, 2.4, 3, RED, z=17, seed=8)
    save(S, 'pi'); lighting('pi', [(630, 662, 344, 400, 400), (793, 806, 344, 400, 400), (648, 669, 283, 336, 336), (722, 744, 283, 336, 336), (812, 826, 283, 336, 336)], glows=((778, 353, 9), (712, 349, 17)), floors=((272, 336), (337, 400)))
def che():                                              # 车马店：楼上三张铺，走了一个、睡着一个、还有一个没回来；楼下有人修车轮
    S = board(-902, 276, 222, 131); X, Y = S.X, S.Y
    # 楼下：卸下来的车轮架在墩子上，旁边刨花、辐条、木槌；横杆上搭着鞍子；挂着的缰绳
    q = np.hypot(X + 806, Y - 389); S.put(16, (q < 14) & (q > 10.8), WD.new(L=.55), .2, over=True); [S.rod(-806 - 11 * math.cos(a), 389 - 11 * math.sin(a), -806 + 11 * math.cos(a), 389 + 11 * math.sin(a), 1.8, WD, z=14, grain=False) for a in (.25, 1.05, 1.85)]; S.dome(-806, 389, 3, 3, 3, WD.new(L=.48), z=18); S.dome(-806, 406, 13, 4, 4, LOG, z=8, seed=2, sq=3)
    r = np.random.default_rng(3); [S.dome(x, 406 - .6 * abs(r.normal()), 2, 1.2, 1, STRW.new(L=.74), z=18, seed=i, rough=.5) for i, x in enumerate(r.uniform(-830, -784, 16))]; [S.rod(-786 + 2.6 * i, 407, -781 + 2.6 * i, 385 + i, 1.7, WD.new(L=.62), z=10, seed=i) for i in range(4)]; S.rod(-824, 405, -834, 400, 1.8, WD, z=17); S.slab(-838, 396.6, -831, 402, 4, WD.new(L=.48), z=18)
    S.dome(-770, 377, 10, 6.6, 5, LOG.new(L=.47, C=.06), z=20, seed=5, sq=2.4); S.dome(-777, 372, 3, 3.4, 4, LOG.new(L=.43, C=.06), z=22, seed=6); drape(S, -778, -763, lambda x: 379., 10, RED, [(7, 1., LIN)], z=18, seed=8)
    for x, l in ((-877, 20), (-869, 15), (-862, 23)): S.rope([(x, 349), (x - 3, 349 + l * .7), (x + 1, 349 + l), (x + 4, 349 + l * .6), (x + 1, 349)], 1, 1.4, HEMP.new(L=.56), z=9)
    lamp(S, -816, 346, 360)
    # 楼上：床边脱下的靴子、敞着的行囊、挂着的毯子隔断、窗边一双晾着的袜子、摊开的画着路的布
    drape(S, -822, -811, lambda x: 283., 56, Mat(.60, .055, 52, .3, (6, 6)), [(8, 1.6, RED), (13, 1., LIN), (44, 1.6, RED)], z=10, seed=9)
    [(S.dome(x, 341, 3, 2, 2, LOG.new(L=.42), z=20, seed=int(-x)), S.slab(x - 2.8, 334.4, x + .4, 341, 2, LOG.new(L=.44), z=20)) for x in (-852, -846)]; S.dome(-778, 339, 8, 5.4, 5, OCH.new(L=.60), z=18, seed=3, rough=.2); S.dome(-774, 334, 4, 2.4, 3, BLU, z=20, seed=4); S.rod(-784, 335, -772, 332.6, 1.5, LOG, z=24, grain=False); S.dome(-769, 341, 2.6, 1.6, 2, RED, z=21)
    S.poly([(-802, 292), (-783, 291), (-782, 304), (-801, 305)], 9, LIN.new(L=.74), 0, over=True); [S.rod(*a, *b, 1.1, RED.new(L=.55), z=11, grain=False) for a, b in (((-799, 301), (-795, 297)), ((-795, 297), (-789, 299)), ((-789, 299), (-785, 294)))]
    line(S, (-752, 287), (-716, 289), 4, [(-745, -741, 9, LIN, [], None), (-738, -734, 9, LIN, [], None), (-729, -720, 14, BLU.new(L=.6), [], SHIRT)], z=9)
    save(S, 'che'); lighting('che', [(-884, -864, 285, 343, 343), (-818, -782, 285, 343, 343), (-734, -718, 285, 343, 343), (-812, -760, 349, 407, 407)], glows=((-816, 360, 9),), floors=((279, 343), (344, 407)))
if __name__ == '__main__': [globals()[k]() for k in (sys.argv[1:] or ('gang', 'mian', 'pi', 'che'))]
