"""main：整条镇子脚下的土，从西头到东头一起画。剖面.py 西 | 中 | 坡 | 坑"""
from 镇 import *
import 地下 as DX
SO = [Mat(.575, .066, 42, .15, (31, 9)), Mat(.545, .066, 40, .15, (37, 9)), Mat(.508, .062, 36, .15, (43, 11)), Mat(.468, .054, 32, .15, (51, 13)), Mat(.430, .046, 30, .15, (47, 13))]      # 和 路.py 同一组。底子要静：花纹大、淡，不要满墙的斜笔
ST = dict(top=Mat(.505, .052, 44, .15, (37, 9)), hard=Mat(.560, .044, 52, .2, (27, 5)), soft=Mat(.482, .054, 36, .15, (43, 13)), white=Mat(.600, .034, 62, .2, (21, 4)), firm=Mat(.458, .050, 33, .15, (51, 13)))      # 台地的几层，切开看
DP = [Mat(.405, .040, 24, .15, (57, 13)), Mat(.462, .032, 44, .3, (31, 5)), Mat(.385, .036, 22, .15, (71, 15)), Mat(.366, .030, 12, .15, (83, 17))]      # 深处的四层
WETS = Mat(.445, .034, 62, .15, (27, 7)); BURNT = Mat(.500, .096, 34, .5, (13, 5)); SCORCH = Mat(.395, .044, 24, .5, (15, 5)); ASH = Mat(.50, .012, 60, .5, (11, 3))
def section(S):
    X, Y = S.X, S.Y; gx = ground(X[0]); G = np.broadcast_to(gx, X.shape); D = Y - G; hol = hollow(X, Y, G); solid = (Y > G) & ~hol; R, F = cavetop(X), np.round(cavef(X))
    w_ = lambda i: 3.2 * wave(X, 81 + 9 * i, 30 + i) + 1.1 * wave(X, 19, 40 + i) + .4 * wave(X, 5, 50 + i)
    calm = 1 - .6 * sm(150, 230, Y - 400); z = 12 + (1.8 * wn(X, Y, 41, 23, 3) + 1. * wn(X, Y, 15, 11, 4)) * calm
    cut = ((Y < R) & (R - Y < 3.5) & (X > 1440) & (X < 3298) | (Y < R) & (R - Y < 3.5) & (X < 0) & (X > -114)) & (Y > G + 8); z = z - 4 * (1 - np.sqrt(np.clip(1 - np.clip(1 - (R - Y) / 3.5, 0, 1) ** 2, 0, 1))) * cut
    S.put(z, solid, SO[4], over=True); yy = Y - 400
    dw = lambda t: t + 9 * wave(X, 410, 60 + t) + 4 * wave(X, 131, 61 + t) + 1.2 * wave(X, 23, 62 + t)
    for m, t in ((DP[0], 158), (DP[2], 244), (DP[3], 322)): S.put(z, solid & (yy > dw(t)), m, over=True)
    th = 13 * np.clip(.35 + 1.5 * wave(X, 210, 63), 0, 1) - 1.2; S.put(z, solid & (np.abs(yy - dw(244)) < th / 2), DP[1], over=True)      # 深处一条白泥，一段厚一段薄，慢慢收没
    S.put(z, solid & (yy < 60 + w_(3)), SO[3], over=True); E = Y - dip(X); hill = solid & (yy < 27 + w_(2) + 100 * sm(2150, 2300, X)) & (X > 1500) & (X < 3400)
    keepz = S.Z.copy(); _, lf = DX.strata(S, hill, DX.lines(X), D); S.Z[hill] += 6; S.K[hill] += lf[hill]      # 坡里的几层和碎瓦坡底下（剖面二）是同一套，接过去没有缝
    Dp = D * (1 + 3 * bumpx(X, 3124, 3758, 5) + 30 * bumpx(X, 1900, 3090, 60)); S.put(z, solid & (Dp <= 27 + w_(2)), SO[2], over=True); S.put(z, solid & (Dp <= 14 + w_(1)), SO[1], over=True); S.put(z, solid & (D <= 4 + w_(0)), SO[0], over=True)
    pit(S, X, Y, D, G, solid); DX.sandbed(S, solid & np.isin(S.I, [S.mi(PIT[1])])); DX.basecoat(S, solid, D)
    west(S, X, Y, D, G, solid); river(S, X, Y, D, G, solid); hillside(S, X, Y, D, G, solid); DX.melonbed(S, solid)
    crust(S, X, Y, D, G, solid)
    # 洞地：踩出来的一条
    fl = (Y >= F) & (Y < F + 4 + 1.2 * wave(X, 23, 81)) & ((X > -116) & (X < 0) | (X >= 1440) & (X < 3300)); S.put(15, fl, Mat(.555, .046, 44, .5, (17, 3)), over=True); S.stain(fl & (X < 40), Mat(.475, .030, 10, .4, (21, 3)), .2); S.stain(fl & (Y < F + 1.1), None, .9)
    for i, (x, w) in enumerate(((1512, 5), (1700, 4), (1718, 6), (2262, 5), (2520, 7), (2534, 4), (2812, 5), (3060, 4), (-40, 5))): S.dome(x, cavef(x) + 3.4, w, w * .66, 3, ROCKG.new(L=.50, C=.028, h=36), z=15, seed=i, rough=.35)
    # 老窑的砖拱，切开看是一圈竖砌的砖
    q = np.hypot((X - DOME[0] - 93) / 101, np.minimum(Y - 550, 0) / 68) if True else 0; ring = solid & (X > DOME[0] - 8) & (X < DOME[1] + 8) & (Y > 480) & (Y < F) & (q < 1) & ~((np.abs(X - VENT) < 11)); an = np.arctan2(np.maximum(550 - Y, 0) * 1.4, X - DOME[0] - 93); S.put(14.5, ring, Mat(.545, .072, 38, .5, (5, 5)), over=True); S.dig(ring & (np.where(Y < 550, np.mod(an * 15.3, 1) < .16, np.mod(Y, 6.5) < 1)), 1.2)
    S.I[~solid & (Y < G) | hol] = -1; S.Z[S.I < 0] = EMPTY; keep(S)
    for a in (-13.4, 13.4): S.rod(VENT + a, surf(VENT + a) + 6, VENT + a, 492, 4.4, LOG.new(L=.50), z=13, seed=int(a) + 50)      # 通风井镶的木框
    for i, y in enumerate((338, 391, 446)): S.slab(VENT - 16, y, VENT - 10.5, y + 4, 3, LOG.new(L=.53), z=14, seed=i); S.slab(VENT + 10.5, y + 2, VENT + 16, y + 6, 3, LOG.new(L=.53), z=14, seed=i + 4)
    top(S); S.I[(np.abs(X - VENT) < 11) & (Y > G + 5) & (Y < 512)] = -1; S.Z[S.I < 0] = EMPTY
    S.light(gain=.8, T=10); e_ = X + 2 * wave(X, 7, 88); S.k -= (3.4 * bumpx(e_, SHIP[0] + 36, SHIP[0] + 150, 5) * (D < 2.6 + .9 * wave(X, 11, 87)) + 1.3 * bumpx(e_, SHIP[0] + 44, SHIP[0] + 132, 9) * ((D >= 2.6) & (D < 7 + 2 * wave(X, 17, 86)))) * (D > 0); S.k -= .5 * np.clip((Y - 400) / 60, 0, 1) * (Y > np.maximum(F, 400)) * sm(-330, -30, X) * sm(1790, 1470, X) * (1 - sm(150, 330, Y - 400)); return S.paint(None)
def keep(S): S.solid = S.I >= 0
def stones(S, pts, L=.50, C=.040): [S.dome(x, y, w, w * (.46 + .3 * (i * 3 % 4) / 3), 3, ROCKG.new(L=L + .03 * (i % 3 - 1), C=C, h=(38, 52, 28)[i % 3]), k=-.3, seed=i + int(x), rough=.42) for i, (x, y, w) in enumerate(pts)]
def root(S, x, y, L_, a, w, seed, M=LOG.new(L=.47, C=.040), z=13):      # 一条根，边走边弯边变细
    r = np.random.default_rng(seed); n = max(3, int(L_ / 13)); px, py = x, y
    for i in range(n): a += r.uniform(-.35, .35); qx, qy = px + L_ / n * math.cos(a), py + L_ / n * math.sin(a); S.rod(px, py, qx, qy, w * (1 - i / n) + .9, M, z=S.under(px, py, 1) + 1.5 if z is None else z, w1=w * (1 - (i + 1) / n) + .9, seed=seed + i, grain=False); px, py = qx, qy
def west(S, X, Y, D, G, solid):
    # 枯树的根：一直往下找水
    for x, y, L_, a, w, s in ((-1420, 406, 96, 1.5, 6.5, 1), (-1424, 407, 60, 2.3, 4.5, 2), (-1415, 407, 70, .8, 4.5, 3), (-1419, 452, 66, 1.1, 3, 4), (-1424, 458, 52, 2.1, 2.6, 5)): root(S, x, y, L_, a, w, s)
    DX.saltlake(S, solid); DX.scorch(S, G); DX.yard(S, solid); DX.oldroads(S, solid)
    # 老河道：一条透镜形的卵石，大的沉底，小的在上
    r = np.random.default_rng(12); lens = lambda x: 26 * np.clip(1 - ((x + 1090) / 210) ** 2, 0, 1); yb = lambda x: 512 + 10 * wave(x, 170, 71) + lens(x) * .35; q = solid & (Y < yb(X) + 2 + wave(X, 9, 72)) & (Y > yb(X) - lens(X)); S.put(S.Z, q, Mat(.448, .034, 48, .5, (11, 4)), over=True)
    for i in range(250):
        x = r.uniform(-1290, -890); h = lens(np.array(x)); u = r.uniform() ** 1.5
        if h < 3: continue
        w = (1.6 + 4.6 * (1 - u) ** 1.6) * r.uniform(.75, 1.15); S.dome(x, yb(np.array(x)) - u * h, w, w * r.uniform(.55, .8), 2.6, ROCKG.new(L=.50 + .05 * r.normal(), C=.026 + .02 * r.uniform(), h=r.choice([30, 48, 62, 20])), z=12.5, k=-.2, seed=i, rough=.18)
    # 车马店地基：两层石头
    for j, (x0, x1) in enumerate(((-900, -682), (-894, -690))):
        x = x0
        while x < x1: w = r.uniform(11, 21); S.slab(x, G[0][0] * 0 + surf(np.array(x)) + 4 + j * 9, min(x + w - 1, x1), surf(np.array(x)) + 12 + j * 9, 3.4, ROCKG.new(L=.545 - .02 * j, C=.032, h=r.choice([40, 54, 30])), z=12, k=r.uniform(-.5, .4), seed=int(x) + j, rough=1.); x += w
    # 狐狸洞：从地面斜着下去，一个小窝，叼回来的碎瓦和骨头
    M = Mat(.33, .030, 24, .3, (7, 5)); P = [(-590, 404), (-604, 424), (-630, 440), (-664, 449)]
    for a, b in zip(P, P[1:]): n = 9; [S.dig(np.hypot(X - a[0] - (b[0] - a[0]) * t / n, (Y - a[1] - (b[1] - a[1]) * t / n) * 1.1) < 5.4, 0, M, 0) for t in range(n + 1)]
    m = np.hypot((X + 676) / 21, (Y - 451) / 10.5) + .12 * bnoise(X, Y, 8, 6, 73) < 1; S.dig(m, 0, M, 0); S.stain(m & (Y > 455), DRYG.new(L=.50, C=.045), 0); S.Z[m & (S.Z > 6)] -= 7; [S.rod(x - 4, y, x + 4, y + d, 2.6, T, z=8, seed=i, grain=False) for i, (x, y, d, T) in enumerate(((-686, 457, 1.5, T_NEW.new(L=.64)), (-677, 459, -1, T_BUFF.new(L=.66)), (-665, 457, -2, CLAY.new(L=.56))))]
    stones(S, ((-1905, 470, 7), (-1893, 476, 4), (-782, 492, 8), (-540, 480, 6)))
def river(S, X, Y, D, G, solid):
    wet = solid & (X > -520) & (X < 24) & (D < 30 + 4 * wave(X, 29, 81) + 8 * bumpx(X, -350, -130, 12) - 24 * sm(-440, -520, X) - 26 * sm(-150, 10, X) - 14 * sm(470, 410, G)); S.K[solid & (X > -520) & (X < 24) & (D < 46)] = 0; S.stain(wet, WETS, 0); S.stain(wet & (D < 11 + 3 * wave(X, 17, 82)), WETS.new(L=.485, C=.040, h=70), 0)
    S.stain(solid & ~wet & (X > -470) & (X < -20) & (G > 455) & (D > 8) & np.isin(S.I, [S.mi(q) for q in SO[:3]]), SO[3], 0); DX.pondroots(S, solid); DX.bank(S, solid); r = np.random.default_rng(31)
    for i in range(60):                                 # 沟底一层水冲下来的卵石
        x = r.uniform(-372, -112); w = r.uniform(2.2, 6.2); S.dome(x, surf(np.array(x)) + 5 + r.uniform(0, 9), w, w * .62, 3, ROCKG.new(L=.53 + .04 * r.normal(), C=.022, h=r.choice([60, 90, 130, 40])), z=13, k=-.1, seed=i, rough=.15)
def hillside(S, X, Y, D, G, solid):
    # 窑身底下烤红的土：越靠窑口越厚
    DX.kilnfoot(S, solid, D)
    # 窑口扒出来的灰，一年一年垫成一层灰白
    m = solid & (np.abs(X - 1776) < 52) & (D > 2.5) & (D < 13 * np.sqrt(np.clip(1 - ((X - 1776) / 52) ** 2, 0, 1)) + 1.2 * wave(X, 7, 92)); S.stain(m, ASH, 0); S.stain(m & (np.mod(D + 1.5 * wave(X, 15, 93), 4.2) < 1.2), Mat(.36, .018, 30, 0), 0)
    # 坡里头埋着更早的一座小窑：只剩一个压扁的砖拱
    DX.oldkiln(S, solid, 2216, 298)
    stones(S, ((2110, 420, 11), (2131, 428, 6), (2096, 431, 5), (2560, 245, 7), (2470, 512, 9), (2488, 519, 5)))
    dump(S, X, Y, D, G, solid)
YEARS = [(.66, .080, 44, 1.0), (.62, .030, 60, .55), (.70, .062, 70, 1.25), (.55, .060, 28, .6), (.645, .074, 36, 1.5), (.72, .030, 84, .5), (.585, .052, 20, .9), (.665, .070, 58, 1.2), (.53, .036, 40, .7), (.61, .070, 40, 1.1)]      # 每一年的坏货：颜色、那年有多少
def dump(S, X, Y, D, G, solid):                         # 碎瓦坡：顺着坡一层压一层，一层一个年头
    a, b = DUMP; t = np.clip((X - a) / (b - a), 0, 1); TH = lambda x: 98 * np.sin(np.pi * np.clip((x - a) / (b - a), 0, 1) ** 1.5) ** .8; th = TH(X); cum = np.cumsum([0] + [y[3] for y in YEARS]); cum = cum / cum[-1]; f = D / np.maximum(th, 1) + (.030 * wave(X, 57, 95) + .018 * wave(X, 17, 96)) * (D > 5); base = solid & (X > a) & (X < b) & (f < 1) & (th > 4)
    for i, (L, C, h, _) in enumerate(YEARS):
        m = base & (f >= cum[i]) & (f < cum[i + 1]); S.put(11 + 1.4 * wn(X, Y, 11, 7, 97 + i), m, Mat(L - .095 - .006 * i, C * .8, h, .6, (5, 3)), over=True); S.stain(m & (f > cum[i + 1] - 1.6 / np.maximum(th, 9)) & (i % 3 != 1), SO[2], -.4)      # 隔几年落一层土
    r = np.random.default_rng(41); gr = lambda x: surf(np.array(float(x)))
    pts = sorted(((r.uniform(a + 6, b - 5), r.uniform() ** 1.15) for _ in range(980)), key=lambda q: -q[1])      # 先放深的，后来倒的压在上面
    for n, (x, u) in enumerate(pts):
        T = float(TH(np.array(x)))
        if T < 5: continue
        y = gr(x) + max(1.5, u * T); i = int(np.clip(np.searchsorted(cum, u + .03 * float(wave(np.array(x), 57, 95))) - 1, 0, 9)); L, C, h, _ = YEARS[i]; sl = (gr(x + 6) - gr(x - 6)) / 12; an = math.atan(sl) + r.normal() * .20; big = 1.25 if u < .16 else 1.; w = r.uniform(2.6, 6.4) * big; th_ = r.uniform(1.5, 2.6) * big; M = Mat(L - .012 * i + .03 * r.normal(), C * r.uniform(.8, 1.15), h + r.uniform(-8, 8), .2, (4, 3)); k = r.uniform(-.7, .5); c_, s_ = math.cos(an), math.sin(an); kind = r.uniform()
        if kind < .90:                                  # 一片碎瓦：有厚度，两头断口斜着
            q = [(-w, -th_ * .5), (-w * r.uniform(.4, .9), -th_), (w * r.uniform(.5, .95), -th_), (w, -th_ * r.uniform(0, .6)), (w * r.uniform(.6, .95), th_ * .9), (-w * r.uniform(.6, .95), th_ * .9)]; S.poly([(x + px * c_ - py * s_, y + px * s_ + py * c_) for px, py in q], 12.4 + .9 * big + r.uniform(-.5, .7), M, k)
        else:                                           # 整片的弯瓦，扣着
            v = S.view(x - 9, y - 9, x + 9, y + 9); R_ = r.uniform(4.2, 6.2); dx, dy = v.X - x, v.Y - y; px, py = dx * c_ + dy * s_, -dx * s_ + dy * c_; q = np.hypot(px, py); v.put(14 + (R_ - np.abs(px)) * .2, (q < R_) & (q > R_ - 2.4) & (py < -.6), M, k + .3)
    outside = (Y < G) | ~(solid | base); S.I[outside & (Y < G)] = -1; S.Z[S.I < 0] = EMPTY
PIT = [Mat(.505, .062, 40, .15, (37, 9)), Mat(.492, .058, 46, .15, (43, 11)), Mat(.500, .028, 58, .15, (47, 9)), Mat(.44, .024, 20, .15, (47, 9))]
def pit(S, X, Y, D, G, solid):
    # 坑两边切开的土：和坑壁同一套颜色，挖到哪层脚下就是哪层
    for m, c0, h_, xa, xb in ((PIT[1], 552, 128, 2470, 4700), (PIT[2], 668, 90, 2640, 4560)):      # 两层好泥，往西慢慢收薄，往东一直伸出镇外
        t = sm(xa, 3190, X) * (.92 + .08 * wave(X, 170, 107)); S.stain(solid & (X > 2470) & (h_ * t > 3) & (np.abs(Y - c0 - 5 * wave(X, 61, 101) - 1.6 * wave(X, 13, 102)) < h_ / 2 * t) & (D > 3), m, 0)
    stones(S, ((3962, 566, 9),))
SILL = [Mat(.725, .042, 62, 0), Mat(.69, .048, 52, 0), T_BUFF.new(L=.735, C=.045), Mat(.68, .030, 68, 0), T_BURN.new(L=.66)]
def crust(S, X, Y, D, G, solid):                        # 脚踩的那一条：路面铺碎瓦，别处是踩硬的土，坡上松一点
    paved = ((X > -10) & (X < 1772)) | ((X > -500) & (X < -470)); dirt = solid & (D < 3.4 + .7 * wave(X, 13, 111)) & ~paved & ~((X > DUMP[0]) & (X < DUMP[1] - 8)); S.put(13.5 - .8 * (D > 2.2), dirt, SO[0].new(L=.665, C=.058, h=48), 0, over=True); S.stain(dirt & (D < 1.1), None, 1.2); gr = dirt & (X > -360) & (X < -112); S.stain(gr, Mat(.545, .036, 74, .4, (9, 3)), 0)
    DX.dirtroad(S, solid, G, -2060, -500, 71, ruts=((-1880, 7), (-1853, 7), (-1330, 7), (-1303, 7), (-948, 7), (-921, 7), (-632, 7)), puddles=((-1484, 11),)); DX.dirtroad(S, solid, G, 2456, 2590, 72); DX.dirtroad(S, solid, G, 3066, 3120, 73); DX.dirtroad(S, solid, G, 3764, 4140, 74, ruts=((3790, 7), (4056, 7), (4083, 7)))
    DX.street(S, solid, G, 1440, 1772, 75, doors=((1552, 30),), bricks=((1492, 26),), puddles=((1616, 9),), bare=((1650, 1676), (1716, 1772)))
def top(S):                                             # 最后加的：台阶的踏面、散在路边的石头和草。高出地面的只有草
    X, Y = S.X, S.Y; r = np.random.default_rng(61)
    for k, ((xa, ya), (xb, yb), n) in enumerate(STEPS):
        DX.stair(S, (xa, ya), (xb, yb), n, 80 + k, *((Mat(.665, .028, 72, .2, (7, 2)), Mat(.585, .028, 66, .25, (5, 3))) if k == 0 else (DX.Mat(.70, .046, 60, .25, (7, 2)), DX.BRICKO.new(L=.535, C=.062, amp=.25, cell=(5, 3)))))
    for i, (x, h, n, g) in enumerate(((-1938, 8, 7, 0), (-1804, 6, 5, 0), (-1790, 9, 8, 0), (-1552, 7, 6, 0), (-1434, 10, 9, 0), (-1408, 7, 6, 0), (-1290, 6, 6, 0), (-890, 6, 5, 0), (-650, 8, 8, 0), (-572, 6, 5, 0), (-506, 9, 9, 1), (-492, 7, 6, 1), (-452, 8, 7, 1), (-1455, 5, 4, 0), (1486, 6, 5, 1), (1530, 7, 6, 1), (2516, 8, 7, 0), (2566, 6, 6, 0), (2584, 9, 7, 0), (3072, 9, 8, 0), (3090, 6, 5, 0), (4022, 8, 8, 0), (3786, 5, 5, 1))): S.grass(x, float(ground(np.array([x]))[0]) + .4, h, n, GR.new(h=96 + (i * 7) % 13, C=.056, L=.585 if i % 3 else .64) if g else DRYG.new(L=.68 if i % 2 else .64, C=.055, h=80 + (i * 5) % 11), i, z=15)
    for i, (x, dy) in enumerate(((-440, 0), (-418, 0), (-398, 0), (-384, 0), (-371, 0), (-28, 0), (-52, 0), (-92, 0), (-136, 0), (-164, 0), (-352, 0), (-336, 0))): S.grass(x, float(ground(np.array([x]))[0]) + .4, 5 + i * 5 % 7, 5 + i % 4, GR.new(h=118 + i * 5 % 14, C=.068, L=.54 + .02 * (i % 4)), i + 40, z=15)
    # 沟里那一汪水：浅浅一层，看得见底下的石头
    g0 = float(surf(np.array(-250.))); m = (X > -352 + 3 * wave(Y, 5, 121)) & (X < -168) & (Y >= np.round(surf(X))) & (Y < g0 + 6.5 * np.sqrt(np.clip(1 - ((X + 260) / 94) ** 2, 0, 1)) + .6); S.put(14, m, Mat(.585, .050, 205, .4, (15, 3)), 0, over=True); S.stain(m & (Y < np.round(surf(X)) + 1), Mat(.80, .030, 200, 0), .2); S.stain(m & (Y >= np.round(surf(X)) + 1) & (wave(X, 9, 122) > .35) & (Y < np.round(surf(X)) + 2), Mat(.72, .040, 200, 0), 0)
PARTS = dict(西=(-2060, 60, 360, 780), 中=(0, 1440, 540, 780), 坡=(1380, 3100, 100, 780), 坑=(3100, 4140, 360, 780))
if __name__ == '__main__':
    for a in sys.argv[1:]: x0, x1, y0, y1 = PARTS[a]; save_layer(chunked(section, x0, x1, y0, y1), x0, y0, f'main_{a}')
