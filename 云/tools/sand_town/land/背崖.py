"""cliff：「槐树下」以外的崖面。背崖.py 沟（河沟的后壁）| 坡（晒场的坡、街尾土坡、老窑、旧土洞）| 坑（土坑的后壁）"""
from 镇 import *
import 崖 as YA
W0 = Mat(.405, .030, 24, .15, (43, 13), lo=-4); W1 = Mat(.385, .026, 8, .15, (47, 11), lo=-4); W2 = Mat(.400, .034, 30, .15, (43, 13), lo=-4); HOLE = YA.HOLE; MOSS = Mat(.535, .058, 116, .5, (6, 7)); FERN = Mat(.565, .072, 124, 0); REED = Mat(.63, .066, 106, 0)
def put_ya(S): YA.S, YA.X, YA.Y = S, S.X, S.Y; YA.quiet = 0 * S.X; YA.busy = 1 + 0 * S.X
def occ_ground(S, z=20): S.occ[(S.Y > np.broadcast_to(ground(S.X[0]), S.X.shape)) & ~hollow(S.X, S.Y, np.broadcast_to(ground(S.X[0]), S.X.shape))] = z      # 两边的土挡着太阳
def spade(S, m, w, h, slant, seed, d=1.8, skip=.25):    # 铲子印：一铲一铲往下切，每一铲中间凹、底下留一道坎
    X, Y = S.X, S.Y; u = X + slant * Y + 2.2 * wave(Y, 29, seed); i = np.floor(u / w); fu = u / w - i; v = Y + h * cellrand(i, 3, seed + 1) + 1.5 * wave(X, 31, seed + 2); j = np.floor(v / h); fv = v / h - j; r = cellrand(i, j, seed + 3); on = (bnoise(X, Y, 47, 29, seed + 4) > -skip)
    S.Z[m & on] -= (d * (.55 + .7 * r) * (1 - (2 * fu - 1) ** 2) * (.25 + .75 * fv ** 1.4))[m & on]; S.stain(m & on & (r > .82), None, .45); S.stain(m & on & (r < .14), None, -.45)
def pebble(S, L, M=ROCKG, k=-.3): [S.dome(x, y, w, w * (.5 + .25 * (i % 3) / 2), 3.4, M.new(L=M.L + .02 * (i % 3 - 1), h=(46, 58, 34)[i % 3]), k=k, seed=i + int(abs(x)), rough=.4) for i, (x, y, w) in enumerate(L)]
# ---------------------------------------------------------------- 河沟
def river(S):
    X, Y = S.X, S.Y; put_ya(S); G = np.broadcast_to(ground(X[0]), X.shape); rim = 401.6 + .9 * wave(X, 37, 301) + .5 * wave(X, 9, 302); m = (X > -474) & (X < 6) & (Y > rim) & (Y < G + 3); d = Y - rim; R, F = cavetop(X), cavef(X)
    A = [Mat(.615, .050, 46, .15, (39, 9)), Mat(.585, .046, 48, .15, (43, 10)), Mat(.555, .040, 56, .15, (41, 9)), Mat(.505, .036, 72, .15, (37, 9)), Mat(.455, .034, 92, .15, (37, 8))]      # 越往下越湿越青
    r, rr, _ = YA.ribs(X, Y, 311, 9, 33); z = 2.8 * wn(X, Y, 57, 39, 303) + 1.3 * wn(X, Y, 21, 15, 304) + .5 * fnoise(X, Y, 8, 6, 305) + d / 150 * 9 + r * .8 * bumpx(d, 26 + 10 * 0, 92, 12) * (.35 + .8 * np.clip(bnoise(X, Y, 80, 60, 306) + .3, 0, 1))
    z = z + 3.6 * sm(16, 18.5, d + 1.4 * wave(X, 11, 307)) * (1 - sm(27, 30, d + 2.2 * wave(X, 15, 308)))      # 顶上那道硬层
    for M, a in zip(A, (0, 29, 66, 101, 129)): S.put(z, m & (d > a + (0 if a == 0 else 5 * wave(X, 43, 309 + a) + 1.6 * wave(X, 11, 310 + a))), M, over=True)
    S.stain(m & (d > 17) & (d < 29), Mat(.645, .040, 56, .5, (27, 5)), 0); S.K[m] += (.9 * __import__('标杆光').calm(X, d, 311, 90, 11))[m]
    for y, k in ((519, .5), (531, .35)): S.stain(m & (np.abs(Y - y - 1.1 * wave(X, 47, 313)) < .8) & (bnoise(X, Y, 31, 5, 314) > -.25), Mat(.60, .030, 80, .2), k)      # 涨水留下的线
    # 渗水：从硬层底下冒出来往下淌，边上长苔
    for i, (x, w, y0) in enumerate(((-404, 7, 440), (-296, 14, 446), (-196, 6, 452), (-172, 4, 458), (-88, 8, 438))):
        c = x + 5 * wave(Y, 37, 320 + i) + 1.5 * wave(Y, 11, 330 + i); q = np.abs(X - c) / np.maximum((w * (.45 + .75 * sm(y0, 545, Y)) + 1.6 * wave(Y, 9, 340 + i)) * np.clip((Y - y0 - 3 * wave(X, 5, 345 + i)) / 26, 0, 1) ** .55, .3); mm = m & (Y > y0); S.stain(mm & (q < 1.9) & (bnoise(X, Y, 8, 9, 350 + i) > -.05), MOSS, -.1); S.stain(mm & (q < 1), Mat(.475, .030, 86, .4, (4, 15)), 0); S.stain(mm & (np.abs(X - c - w * .2) < 1.) & (bnoise(X, Y, 5, 17, 360 + i) > -.1), Mat(.66, .026, 180, 0), .2)
    # 左上角软土里的燕子洞，有大有小，底下挂着白的
    for i, (x, y, w) in enumerate(((-422, 439, 3.4), (-405, 441, 3.8), (-393, 449, 2.8))): S.dig(np.hypot(X - x, (Y - y) * 1.15) < w, 7, HOLE.new(L=.44, C=.03), -.2); S.stain(m & (np.abs(X - x + .3) < w * .7 - .25 * (Y - y - w)) & (Y > y + w - .6) & (Y < y + w + 5 + i % 3), None, .8)
    # 暗渠口：石头砌的拱，水从里头流出来
    x, y = -308, 517; q0 = lambda k: (np.abs(X - x) < 18 + k) & (Y > y - np.sqrt(np.clip((18 + k) ** 2 - (X - x) ** 2, 0, None)) * 1.06) & (Y < 553); ring = q0(8) & ~q0(0); ST_ = Mat(.565, .026, 84, .5, (6, 5)); S.put(12, ring, ST_, 0, over=True); an = np.arctan2(y - Y, X - x); S.dig(ring & np.where(Y < y, np.mod(an * 3.6 + .3, 1) < .10, np.mod(Y - y, 9.5) < 1.1), 1.7); i = np.floor(np.where(Y < y, an * 3.6 + .3, 20 + (Y - y) / 9.5)); S.stain(ring, None, (cellrand(i, 2 * (X > x), 371) - .5) * 1.7); S.stain(ring & (bnoise(X, Y, 7, 6, 372) > .25), MOSS, .1)
    S.dig(q0(0), 13, HOLE.new(L=.31, C=.024, h=250), -.5 - .9 * sm(530, 500, Y)); S.put(2, q0(0) & (Y > 541 + 1. * wave(X, 7, 373)), Mat(.50, .046, 208, .4, (9, 3)), 0, over=True); S.stain(q0(0) & (Y > 541) & (np.abs(np.mod(Y + 1.4 * wave(X, 9, 374), 4.4) - 2) < .6) & (wave(X, 6, 375) > -.2), Mat(.70, .040, 200, 0), .3)
    for j, (a, b, h_, k) in enumerate(((-352, -334, 13, 0), (-350, -338, 9, 12), (-281, -262, 12, 0), (-280, -268, 8, 11), (-262, -247, 8, 0))): S.slab(a, 552 - h_ - k, b, 552 - k, 5, ST_, z=9, k=(-.4, .2, 0, -.5, .3)[j], seed=j + 3, rough=1.1)
    # 垂下来的根和藤、墙上的蕨
    from 剖面 import root
    for x_, L_, a, w, s in ((-452, 58, 1.35, 3.4, 1), (-446, 40, 1.7, 2.4, 2), (-236, 66, 1.6, 3.2, 3), (-228, 38, 1.4, 2.2, 4), (-51, 52, 1.7, 3., 5)): root(S, x_, 405, L_, a, w, s + 60, LOG.new(L=.505, C=.036), z=None)
    for x_, h, n, s in ((-470, 9, 9, 1), (-440, 13, 11, 2), (-380, 7, 6, 3), (-349, 16, 13, 4), (-338, 8, 7, 5), (-240, 19, 14, 6), (-226, 11, 9, 7), (-182, 7, 6, 8), (-120, 12, 10, 9), (-64, 18, 13, 10), (-44, 9, 8, 11)): S.hang(x_, 404, h, n, GR.new(L=.56 + .015 * (s % 3), C=.062, h=112 + s % 9), s + 20, z=13)
    for x_, y_, h, n, s in ((-330, 506, 9, 8, 1), (-287, 500, 7, 7, 2), (-404, 500, 8, 7, 3), (-92, 492, 9, 8, 4), (-196, 515, 7, 6, 5), (-398, 531, 10, 9, 6), (-80, 520, 8, 7, 7)): S.hang(x_, y_, h * .8, n, FERN, s + 40, z=S.under(x_, y_, 3) + 3); S.grass(x_, y_ + 1, h * .7, n, FERN.new(L=.60), s + 50, z=S.under(x_, y_, 3) + 3)
    # 水边一排芦苇，三丛，高矮不一
    for x_, h, n, s in ((-385, 40, 9, 1), (-376, 30, 8, 2), (-366, 22, 7, 3), (-212, 34, 8, 4), (-203, 46, 9, 5), (-193, 27, 7, 6), (-142, 21, 7, 7), (-134, 30, 7, 8)): reeds(S, x_, float(surf(np.array(float(x_)))) + 2, h, n, s)
    mouth = (X > -118) & (X < 110) & (Y > np.maximum(R, surf(X) + 4) - 3) & (Y < F + 3); back(S, mouth); S.Z[((Y > G + 3) & ~mouth) | ((Y > F + 3) & (X > -114))] = EMPTY; S.I[S.Z <= EMPTY] = -1
    occ_rect(S, -476, 396, -8, 402, 15); [occ_rect(S, a, 398, a + 3, 560, 6) for a in (-388, -264, -76)]; occ_rect(S, -60, 180, -54, 480, 15); occ_ground(S, 19)
    S.occ[(X > -114) & (Y < R) & (Y > surf(X))] = 17; S.lift = np.where(mouth, 1.8 + .6 * sm(-20, -110, X) - .5 * sm(470, 440, Y), 0) - .9 * sm(440, 550, Y) * ~mouth; S.light(gain=.66, amb=-.1, T=17); im = S.paint(None); im[Y < rim] = np.where((im[..., 3:] > 0) & False, im, 0)[Y < rim]; return im
def reeds(S, x, y, h, n, seed):                         # 芦苇：直秆，叶子往一边搭，顶上一穗
    r = np.random.default_rng(seed + 400)
    for i in range(n):
        x0 = x + r.uniform(-1, 1) * n * .75; hh = h * r.uniform(.6, 1); a = r.uniform(-.13, .17); M = REED.new(L=.60 + r.uniform(-.05, .05), h=104 + r.uniform(-9, 12)); z = 17 + i * .1; S.rod(x0, y, x0 + a * hh, y - hh, 1.5, M, z=z, k=r.uniform(-.6, .5), grain=False)
        if r.uniform() < .55 and h > 24: S.rod(x0 + a * hh, y - hh, x0 + a * hh * 1.15, y - hh - 6, 2.6, DRYG.new(L=.68, C=.05), z=z + .5, w1=1.4, k=.2, grain=False)
        for t in r.uniform(.25, .8, 2): d = r.choice([-1, 1]); q = hh * .26; S.rod(x0 + a * hh * t, y - hh * t, x0 + a * hh * t + d * q * .55, y - hh * t - q * .5, 1.6, M, z=z + .3, k=.3 * d * -1, w1=1.1, grain=False); S.rod(x0 + a * hh * t + d * q * .55, y - hh * t - q * .5, x0 + a * hh * t + d * q, y - hh * t - q * .15, 1.3, M, z=z + .3, k=-.3, w1=.9, grain=False)
def back(S, m):                                         # 地下的后壁，和「槐树下」地窖同一套
    X, Y = S.X, S.Y; z = 3.4 * fnoise(X, Y, 57, 41, 171) + 1.2 * fnoise(X, Y, 25, 18, 172) + .3 * fnoise(X, Y, 9, 7, 173); a = np.where(X < 60, 1., 0); S.put(z + a * (2.6 * wave(Y + 5 * wave(X, 83, 174) + 1.5 * wave(X, 19, 175), 10, 176)), m, W0, over=True); S.stain(m & (X < 60) & (.93 + .55 * bnoise(X, Y, 61, 27, 178) + .2 * bnoise(X, Y, 17, 11, 179) > .5), W1, 0); S.stain(m & (X > 1000) & (.95 + .55 * bnoise(X, Y, 53, 25, 180) + .2 * bnoise(X, Y, 15, 11, 181) > .5), W2, 0); S.stain(m & (bnoise(X, Y, 43, 13, 177) > .4), None, .7)
# ---------------------------------------------------------------- 窑坡
def slope(S):                                           # 晒场的坡往东延：和 崖.py 的 slope_ 同一套起伏
    X, Y = S.X, S.Y; SL = Mat(.735, .034, 62, .15, (49, 9)); SL2 = Mat(.700, .040, 54, .15, (53, 11)); SLH = Mat(.752, .038, 64, .2, (37, 6)); DPK = Mat(.655, .036, 48, .4, (6, 12))
    G = np.broadcast_to(ground(X[0]), X.shape); top = np.where(X > 1430, line_at(SHAI, X), 10.); d = Y - 5 * wave(X, 230, 131) - 2 * wave(X, 61, 132) - .8 * wave(X, 11, 133); m = (Y >= np.round(top)) & (Y < G + 3) & (X < 2524)
    r, _, _ = YA.ribs(X, Y, 141, 14, 38); zf = 2.6 * fnoise(X, Y, 67, 41, 142) + 1.2 * fnoise(X, Y, 21, 15, 143) + .4 * fnoise(X, Y, 8, 6, 146); r3, _, _ = YA.ribs(X, Y, 149, 19, 52)
    z = zf + (np.minimum(Y, 180) - 10) / 170 * 9 + np.maximum(Y - 180, 0) / 40 + r * .5 * bumpx(d, 74, 118, 9) * (bnoise(X, Y, 90, 50, 144) > -.1) + 3.4 * sm(48, 50, d) * (1 - sm(61, 63.5, d + 2 * wave(X, 13, 145))) * sm(-.35, -.1, bnoise(X, Y * .3, 64, 60, 147)) + r3 * .22 * bumpx(d, 150, 300, 24) * np.clip(bnoise(X, Y, 130, 90, 148) + .35, 0, 1) + 3.2 * sm(204, 206, d + 1.2 * wave(X, 9, 155)) * (1 - sm(216, 219, d + 2 * wave(X, 14, 156)))
    S.put(z, m, SL, over=True); S.put(z, m & (d > 63), SL2, over=True); S.put(z, m & (d > 48) & (d < 62) & (bnoise(X, Y * .3, 64, 60, 147) > -.25), SLH, over=True); S.stain(m & (d > 205) & (d < 217), SLH.new(L=.725), 0); S.stain(m & (d > 219 + 4 * wave(X, 57, 157)), Mat(.680, .043, 50, .15, (47, 11)), 0); S.K[m] += (.9 * __import__('标杆光').calm(X, d, 148, 130, 11))[m]
    for i, (a, b, y, dp) in enumerate(((1548, 1716, 112, 3), (1880, 2076, 128, 3.8), (1960, 2100, 172, 2.6), (2150, 2310, 104, 3.2))):      # 露头的硬层：断断续续，上沿亮、底下压着影子，崩下来的石块停在坡上
        t = np.clip((X - a) / (b - a), 0, 1); th = (7, 13, 6, 9)[i] * np.sin(np.pi * t) ** .4 * (1 + .3 * wave(X, 23, 180 + i)); yy = d - y - 2.4 * wave(X, 47, 181 + i) - 1.2 * wave(X, 9, 182 + i); q = m & (t > 0) & (t < 1) & (yy > 0) & (yy < th); S.Z[q] += dp * np.sqrt(np.clip(yy / 2.4, 0, 1))[q]; S.stain(q, SLH.new(L=.735, C=.036), 0); S.stain(q & (yy < 1.2), None, .6); S.stain(m & (t > 0) & (t < 1) & (yy >= th) & (yy < th + 2.4 + wave(X, 13, 183 + i)), DPK, -.2); [S.dig(q & (np.abs(X - c - 1.5 * wave(Y, 7, int(c))) < .7), 2, None, -.8) for c in np.random.default_rng(190 + i).uniform(a + 10, b - 10, 5)]
    for gx, w0, w1, dd, sd_ in ((1405, 3, 9, 6, 152), (1846, 2.5, 8, 5, 153), (2118, 2, 6, 4, 154)): c = gx + 4 * wave(Y, 47, sd_) + 1.4 * wave(Y, 12, sd_ + 1); y0 = float(line_at(SHAI, gx)) + 4; t = np.clip((Y - y0) / 166, 0, 1); q = np.abs(X - c) / (w0 + (w1 - w0) * t); S.dig(m & (q < 1), dd * (1 - q ** 1.5) * sm(0, .2, t)); S.stain(m & (q < .4), DPK, .2)
    # 两段干垒的矮挡土墙：雨季坡上的土往下跑，挡着不让它压到窑背。一段完整，一段右头垮了
    rr = np.random.default_rng(9)
    for xa, xb, yb, n, fall in ((1584, 1660, 156, 3, 0), (1694, 1752, 206, 2, 1)):
        top_ = yb - n * 6.2; q = m & (X > xa - 9) & (X < xb + 7) & (Y < top_ + 2) & (Y > top_ - 2.2 + 1.2 * wave(X, 15, 410))
        for j in range(n):
            x = xa + rr.uniform(-5, 4) + j * 1.5
            while x < xb - (n - 1 - j) * fall * 13 + rr.uniform(-6, 3): w = rr.uniform(6, 15); y = yb - j * 6.2 + 1.2 * wave(np.array(x), 23, 411); S.slab(x, y - 5.9, x + w - .5, y + .3, 3.4, ROCKG.new(L=.685 + .022 * rr.normal(), C=.034, h=rr.choice([48, 56, 40])), z=S.under(x + w / 2, y - 3, 2), k=rr.uniform(-.4, .4), seed=int(x) + j, rough=.9, bev=1.8); x += w
    for i, (x, y, w) in enumerate(((1752, 206, 5), (1760, 210, 4), (1749, 214, 3.4), (1768, 219, 3), (1757, 224, 2.4))): S.dome(x, y, w, w * .66, 3, ROCKG.new(L=.67, C=.034), k=-.2, seed=i, rough=.4)
    # 一条踩出来的小路，从坯棚斜着下到窑背
    P = [(1770, 12), (1812, 44), (1792, 78), (1850, 118), (1838, 150), (1898, 196), (1884, 236), (1928, 292)]; dist = np.full(X.shape, 99.)
    P = [(np.interp(t, range(len(P)), [q[0] for q in P]) + 9 * math.sin(t * 2.6), np.interp(t, range(len(P)), [q[1] for q in P])) for t in np.linspace(0, len(P) - 1, 26)]; xs_ = np.convolve([P[0][0]] * 3 + [q[0] for q in P] + [P[-1][0]] * 3, np.ones(7) / 7, 'valid'); P = [(x_, q[1]) for x_, q in zip(xs_, P)]
    for (x0, y0), (x1, y1) in zip(P, P[1:]): ln = math.hypot(x1 - x0, y1 - y0); t = np.clip(((X - x0) * (x1 - x0) + (Y - y0) * (y1 - y0)) / ln ** 2, 0, 1); dist = np.minimum(dist, np.hypot(X - x0 - t * (x1 - x0), (Y - y0 - t * (y1 - y0)) * 1.15))
    dist = dist + 1.1 * wave(X, 9, 403) + .8 * wave(Y, 7, 404); S.stain(m & (dist < 4.2), SL.new(L=.775, C=.036), .1); S.Z[m & (dist < 4.2)] -= 1.6
    for x, y, h, n, s in ((1500, 66, 8, 9, 1), (1512, 69, 6, 6, 2), (1602, 137, 8, 9, 3), (1640, 136, 6, 6, 4), (1712, 193, 7, 7, 5), (1956, 92, 8, 9, 6), (2052, 128, 7, 7, 7), (1764, 216, 6, 6, 8), (2230, 92, 7, 7, 9), (1870, 162, 8, 8, 10)): S.grass(x, y, h, n, DRYG.new(L=.72 if s % 3 else .66, C=.048, h=82 + s % 5 * 3), s, z=S.under(x, y, 3) + 1)
    pebble(S, ((1548, 104, 6), (1561, 109, 4), (1986, 60, 7), (2002, 66, 4), (2150, 74, 5)), ROCKG.new(L=.70, C=.030)); return m
def terrace(S):                                         # 上街到头：一段土台阶，踏步边上嵌圆木，肚子里掏空堆柴
    X, Y = S.X, S.Y; put_ya(S); (xa, ya), (xb, yb) = STAIR[-2], STAIR[-1]; line = lambda x: np.interp(x, [xa, xb], [ya, yb]); keepZ, keepI, keepK = S.Z.copy(), S.I.copy(), S.K.copy(); S.Z[:] = EMPTY; S.I[:] = -1; S.K[:] = 0
    YA.cliffbody(); cut = (X > 1778) | (Y < line(X) - 1) | (Y < 180) | (Y > ground(X[0])[None, :] + 3); ed = np.clip((X - (xa + (Y - ya) * (xb - xa) / (yb - ya)) + 20) / 20, 0, 1); S.Z[Y > 190] -= (10 * (1 - np.sqrt(np.clip(1 - ed ** 2, 0, 1))))[Y > 190]
    YA.crack([(1523, 200), (1526, 216), (1521, 236), (1524, 252)], 1.4, 4, 9)
    # 手够得着的地方，一排小孩按的泥手印
    for i, (x, y) in enumerate(((1571, 226), (1581, 231), (1590, 225), (1597, 236))):
        M = (WHITE_ := YA.WHITE.new(L=.735)); S.stain(np.hypot(X - x, (Y - y) * 1.1) < 2.6, M, .2); [S.stain((np.abs(X - x - dx) < .8) & (Y > y - 6 + abs(dx) * .5) & (Y < y), M, .2) for dx in (-2.2, -.6, 1, 2.4)]
    # 堆柴的窟窿
    x0, x1, y1 = 1640, 1706, 396; arch = lambda k: (X > x0 - k) & (X < x1 + k) & (Y > 344 - k + 9 * ((X - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2) & (Y < y1); S.dig(arch(0), 15, HOLE, -.2); S.slab(x0 - 7, 335, x1 + 8, 342, 4, LOG, z=17, seed=4); r = np.random.default_rng(3); y = 393.; row = 0
    while y > 352:
        x = x0 + 3 + (row % 2) * 3
        while x < x1 - 3:
            q = r.uniform(2.9, 4.4)
            if y > 366 or x < x0 + 40: S.dome(x + r.uniform(-.5, .5), y, q, q * .95, 1.6, [OLDW.new(L=.66, C=.05, tex=None), OLDW.new(L=.61, C=.052, tex=None), OLDW.new(L=.70, C=.046, tex=None)][r.integers(0, 3)], z=5, k=r.uniform(-.5, .4), seed=int(x)); S.dig(np.abs(np.hypot(X - x, Y - y) - q * .5) < .45, .7)
            x += q * 2 + .3
        y -= 6.6; row += 1
    S.Z[cut] = EMPTY; S.I[cut] = -1
    n = 26; r = np.random.default_rng(17)
    for i in range(n):
        a0, a1 = xa + (xb - xa) * i / n, xa + (xb - xa) * (i + 1) / n; y = round(ya + (yb - ya) * (i + .5) / n); q = (X >= round(a0)) & (X < round(a1)) & (Y >= y) & (Y < y + 9.5); S.put(15, q, YA.RAM, r.uniform(-.4, .3), over=True); S.put(18 - .7 * np.abs(Y - y - 1.6), (X >= round(a0) - 1.4) & (X < round(a1) + .6) & (Y >= y) & (Y < y + 3.6), OLDW.new(L=.67 + .02 * r.normal(), C=.044, tex=None), r.uniform(-.3, .4) + .6 * (Y < y + 1), over=True); S.stain(q & (Y > y + 3) & (X > a1 - 1.5), None, -.9); above = (X >= round(a0) - (i == 0) * 0) & (X < round(a1)) & (Y < y); S.I[above] = -1; S.Z[above] = EMPTY
    YA.street_edge(1436, 1600, 180, 25); S.stain((X < 1600) & (Y >= 180) & (Y < 181), None, .3)
    for x, h, n_, s in ((1476, 8, 8, 1), (1560, 11, 10, 2), (1572, 6, 6, 3)): S.hang(x, 184, h, n_, GR.new(L=.555, C=.046, h=100 - s), s, z=8.5)
    t = S.I < 0; S.Z[t], S.I[t], S.K[t] = keepZ[t] - 0, keepI[t], keepK[t]; S.Z[t & (keepI >= 0)] -= 12
def tunnel(S):
    X, Y = S.X, S.Y; G = np.broadcast_to(ground(X[0]), X.shape); h = hollow(X, Y, G); m = h & (X > 1330); grow = m | np.roll(m, 3, 0) | np.roll(m, -3, 0) | np.roll(m, 3, 1) | np.roll(m, -3, 1); m = grow & (X >= 1340) & (Y > G + 2); F, R = cavef(X), cavetop(X); back(S, m)
    seam = 634 - .012 * (X - 2300) - 30 * sm(2500, 3250, X) + 6 * wave(X, 83, 411); wd = 1 + 13 * sm(2450, 3200, X) + 3 * wave(X, 37, 412); S.stain(m & (np.abs(Y - seam) < wd) & (X > 2440), Mat(.47, .024, 52, .5, (21, 5), lo=-4), 0)      # 顺着白泥往前挖的
    r = np.random.default_rng(66)
    for cx, n in ((1490, 7), (1660, 9), (1800, 6), (2390, 8), (2700, 12), (2860, 9), (3060, 13), (3220, 9)):
        for _ in range(n): x, y = cx + r.normal(0, 24), float(cavef(np.array(cx))) - 36 + r.normal(0, 10); L_ = r.uniform(5, 9); u = Y - y; v = X - x + .6 * u; S.dig(m & (np.abs(v) < 1.8 * (1 - np.abs(u) / L_)) & (np.abs(u) < L_), 1.8)
    # 撑木：粗细、斜法、顶板都不一样；有一根断了，旁边又补了一根
    for i, (x, w, lean, cap) in enumerate(((1600, 6, 1, 16), (2220, 7, -2, 19), (2340, 5, 1, 13), (2460, 7, 3, 17), (2580, 6, 0, 22), (2940, 7, -1, 16), (3190, 6, 2, 15))):
        y = float(cavef(np.array(float(x)))); t = float(cavetop(np.array(float(x)))) + 5; S.rod(x + lean, t + 5, x, y + 2, w, LOG.new(L=.505, lo=-5), z=6, seed=i + 20, wob=.6, w1=w + 1); S.slab(x - cap, t, x + cap + (i % 3) * 3, t + 6, 5, PLANK.new(L=.53, lo=-5), z=6, seed=i + 3)
        if i in (1, 4): S.rod(x, y - 28, x + 14, t + 6, 3.6, LOG.new(L=.49, lo=-5), z=5, seed=i)
        if i == 3: S.rod(x + 9, t + 6, x + 11, y - 30, 5, LOG.new(L=.47, lo=-5), z=5.4, seed=77); S.rod(x + 13, y - 3, x + 34, y + 1, 5, LOG.new(L=.48, lo=-5), z=7, seed=78)
    y = float(cavef(np.array(2760.)))      # 塌下来的一堆土
    for i, (dx, w, h) in enumerate(((0, 21, 13), (-15, 12, 8), (17, 13, 7), (30, 6, 4), (-27, 5, 3.4))): S.dome(2760 + dx, y + 1, w, h, 5, W2.new(L=.425), z=5, seed=i, rough=.35, k=.1)
    pebble(S, ((2738, y - 1, 4), (2771, y - 9, 5), (2794, y, 3)), ROCKG.new(L=.47, C=.022, lo=-4))
    from 剖面 import root
    for x, L_, a, s in ((1530, 36, 1.4, 1), (1536, 24, 1.9, 2), (2130, 30, 1.7, 3), (2650, 26, 1.3, 4), (3120, 34, 1.7, 5), (3126, 22, 1.2, 6)): root(S, x, float(cavetop(np.array(float(x)))) - 2, L_, a, 2.8, s + 90, Mat(.455, .034, 40, 0))
    # 老窑里头：发黑的砖，墙上挂着烧化的釉
    x0, x1, cx = DOME[0], DOME[1], DOME[0] + 93; q = m & (X > x0 - 3) & (X < x1 + 3) & (Y > domey(X) - 4); B = Mat(.400, .036, 34, .6, (7, 6), lo=-5); j = np.floor(Y / 6.5); xx = X + (j % 2) * 7.5 + 4 * cellrand(j, 1, 421); i = np.floor(xx / 15); S.put(1.4 * fnoise(X, Y, 47, 31, 422), q, B, (cellrand(i, j, 423) - .5) * 1.3, over=True); S.dig(q & ((xx - i * 15 < 1) | (Y - j * 6.5 < 1)) & (bnoise(X, Y, 31, 19, 424) > -.45), .9)
    S.stain(q & (Y < domey(X) + 20 + 7 * wave(X, 23, 425)), Mat(.355, .026, 26, .5, (9, 6), lo=-4), 0); S.stain(q & (np.hypot((X - VENT) / 40, (Y - 505) / 30) + .2 * bnoise(X, Y, 11, 9, 426) < 1), None, -.8)
    for k, (x, w, L_) in enumerate(((1938, 4, 30), (1947, 2.6, 17), (1964, 4.4, 38), (2068, 3, 22), (2078, 4.6, 34))): yt = float(domey(np.array(float(x)))) + 16; c = x + 1.2 * wave(Y, 11, 430 + k); t = np.clip((Y - yt) / L_, 0, 1); v = q & (np.abs(X - c) < w * (1 - .6 * t)) & (Y > yt) & (Y < yt + L_); S.put(S.Z + .9, v, Mat(.415, .022, 140, .4, (4, 9), lo=-4), 0, over=True); S.stain(v & (X < c - w * .2) & (X > c - w * .55), Mat(.50, .024, 140, 0), .1)
    fy = lambda x: float(cavef(np.array(float(x))))
    for k, (a, b, y) in enumerate(((1926, 1968, 560),)): S.slab(a, y, b, y + 3.6, 5, PLANK.new(L=.56, lo=-5), z=3, seed=k); S.rod(a + 5, y + 3, a + 5, y + 9, 2.6, LOG.new(L=.48), z=3); S.rod(b - 6, y + 3, b - 6, y + 9, 2.6, LOG.new(L=.48), z=3)
    for cx_, prof, h_, M in ((1933, [3, 4, 2.4, 1.8], 8, SAG_ := Mat(.60, .05, 44, .3)), (1944, [2.4, 4, 4.6], 5, T_BUFF.new(L=.66)), (1957, [2.4, 3.6, 3.8, 1.6, 2], 10, T_BURN.new(L=.56))): t = np.clip((560 - Y) / h_, 0, 1); w = np.interp(t, np.linspace(0, 1, len(prof)), prof); S.put(3 + np.sqrt(np.clip(w * w - (X - cx_) ** 2, 0, None)), (np.abs(X - cx_) < w) & (Y < 560) & (Y > 560 - h_), M, 0)
    f0 = fy(1950); [S.dome(1950 + dx, f0 + 1, w, h_, 5, STRAW_.new(L=.60, C=.052, lo=-4), z=4, seed=i, rough=.25, k=(0, -.4, .3)[i % 3]) for i, (dx, w, h_) in enumerate(((0, 28, 9), (-16, 13, 7), (18, 14, 6)))]; M = LINEN.new(L=.60, C=.036, h=20, lo=-4, tex=lambda u, v, s: -1.1 * (np.mod(u, 7) < 2.2)); mm = (X > 1938) & (X < 1972 - .4 * (f0 - Y)) & (Y > f0 - 9 + 1.3 * wave(X, 9, 441)) & (Y < f0 + .5 - .2 * np.abs(X - 1955)); S.put(9, mm, M, 0, over=True)      # 墩子的铺盖
    YA.ladder_(S, VENT, float(surf(np.array(2030.))) + 6, fy(2030) - .5, LOG.new(L=.56, lo=-5), 9)
    S.lift[:] = np.where(m, -.5 * sm(35, 5, Y - R) * ((X < DOME[0]) | (X > DOME[1])) + -.4 * sm(3080, 3180, X) + 1. * sm(3230, 3295, X) + .8 * np.exp(-((X - VENT) / 26) ** 2) * (Y > 480), 0); S.free |= False; return m
def hill(S):
    G = np.broadcast_to(ground(S.X[0]), S.X.shape); ms = slope(S); terrace(S); up = S.I >= 0
    occ_ground(S, 14); S.occ[(S.X > 1360) & (S.X < 1433) & (S.Y >= np.interp(S.X, [1367, 1430], [64, 10])) & (S.Y < np.interp(S.X, [1367, 1430], [77, 23]))] = 15; occ_rect(S, 1446, 304, 1626, 400, 17); occ_rect(S, 1650, 196, 1762, 10, 15)      # 通铺投下来的影子
    S.occ[(S.X > 1890) & (S.X < 2432) & (S.Y > np.interp(S.X, [1836, 2432], [304, 80.5])) & (S.Y < np.interp(S.X, [1836, 2432], [364, 140.5]))] = 15      # 窑背
    P = S.light(gain=.62, T=17); a = S.paint(1.6 * np.clip(1 - (G - S.Y) / 40, 0, 1) * S.dark); a[S.Y > G + 3] = 0
    T = Relief(S.x0, S.y0, S.w, S.h, base=510); m = tunnel(T); T.occ[~hollow(T.X, T.Y, G) & (T.Y > G)] = 22; T.light(gain=.62, amb=-.5, T=14); b = T.paint(None); b[~m] = 0; o = np.where(b[..., 3:] > 0, b, a); return o
# ---------------------------------------------------------------- 土坑
PM = [Mat(.600, .054, 44, .15, (41, 9)), Mat(.605, .064, 40, .15, (41, 11)), Mat(.635, .060, 55, .15, (43, 11)), Mat(.655, .030, 66, .15, (41, 11)), Mat(.565, .030, 40, .15, (37, 11))]
def quarry(S):
    X, Y = S.X, S.Y; G = np.broadcast_to(ground(X[0]), X.shape); rim = 401.4 + .8 * wave(X, 41, 501) + .5 * wave(X, 9, 502); m = (X > 3112) & (X < 3772) & (Y > rim) & (Y < G + 3); z = 2.2 * wn(X, Y, 71, 37, 503) + 1.1 * wn(X, Y, 23, 15, 504) + .4 * fnoise(X, Y, 8, 6, 505)
    E = [lambda x: 0 * x, lambda x: 436 + 5 * wave(x, 67, 511) + 1.6 * wave(x, 13, 512), lambda x: 503 + 7 * sm(3380, 3400, x) - 9 * sm(3560, 3574, x) + 3 * wave(x, 71, 513) + 1.2 * wave(x, 11, 514), lambda x: 566 - 8 * sm(3330, 3346, x) + 10 * sm(3500, 3516, x) + 3 * wave(x, 59, 515) + 1.2 * wave(x, 13, 516), lambda x: 629 + 6 * sm(3420, 3436, x) + 2.4 * wave(x, 47, 517) + 1.1 * wave(x, 9, 518), lambda x: 690 + 3 * wave(x, 51, 519) + 1.2 * wave(x, 12, 520)]      # 每一层台子的边
    for i, e in enumerate(E):                           # 一层台子往前出来一截，上沿磨圆
        t = Y - e(X); z = z + (0 if i == 0 else (7.5 if i != 1 else 1.5) * np.sqrt(np.clip(1 - (1 - np.clip(t / 6, 0, 1)) ** 2, 0, 1)))
    for i, e in enumerate(E): S.put(z, m & (Y >= e(X)), PM[min(i, 4)] if i < 5 else PM[4], over=True)
    S.stain(m & (Y >= E[5](X)), PM[3].new(L=.60, C=.026, h=50), 0)
    # 刚挖过的地方才有铲印，一片一片的；别处让风雨磨平了，只剩顺着层走的几道细纹
    from 标杆光 import calm
    lf = np.zeros(X.shape); FRESH = ((3318, 470, 52, 20), (3560, 462, 46, 22), (3404, 536, 50, 20), (3640, 545, 44, 18), (3500, 600, 60, 22), (3340, 598, 40, 17), (3560, 668, 54, 20), (3440, 722, 60, 18))
    for i, (cx, cy, rx, ry) in enumerate(FRESH):
        q = m & (np.hypot((X - cx) / rx, (Y - cy) / ry) < 1 + .22 * wave(X + Y, 23, 530 + i) + .12 * wave(X - Y, 9, 540 + i)); k = int(np.searchsorted([503, 566, 629, 690], cy)); q &= (Y > E[k + 1](X) + 4) & (Y < (E[k + 2](X) - 1 if k < 4 else 999)); spade(S, q, (10, 8.5, 11, 9)[i % 4], (15, 12, 18)[i % 3], (.3, -.34, .16)[i % 3], 530 + i * 7, 2.4, 2); lf += np.where(q, .35, 0)
    for i, e in enumerate(E): q = m & (Y > e(X) + 3) & (Y < (E[i + 1](X) if i < 5 else 999)); lf += np.where(q, .75 * calm(X, Y - e(X), 560 + 5 * i, 130, 12), 0); d = Y - e(X) - (17, 26, 38, 21, 30, 24)[i] - 3 * wave(X, 83, 570 + i); lf += np.where(q & (np.abs(d) < 1.1) & (wave(X, 47, 580 + i) > -.2), -.9, 0) + np.where(q & (d > -2.4) & (d < -1) & (wave(X, 47, 580 + i) > 0), .7, 0)
    # 雨水冲出来的沟：从台沿往下，上宽下窄，底下摊一小堆泥
    for i, (gx, k, ln) in enumerate(((3254, 1, 44), (3292, 1, 30), (3487, 1, 48), (3676, 1, 40), (3310, 2, 40), (3472, 2, 34), (3590, 2, 46), (3420, 3, 38), (3622, 3, 42), (3380, 4, 40))):
        t = (Y - E[k](X)) / ln; u = X - gx - 5 * wave(Y, 31, 590 + i) - 2 * wave(Y, 9, 600 + i); w = 6.5 * np.clip(4 * t, 0, 1) * np.clip(1 - t, 0, 1) ** .7 + .8; q = m & (t > 0) & (t < 1) & (np.abs(u) < w); S.dig(q, .5, None, 0); lf += np.where(q & (u < .15 * w), -1.0, 0) + np.where(q & (u > .55 * w), .6, 0); yb = E[k + 1](X) if k < 5 else 750; f = np.clip(1 - np.abs(X - gx - 5) / 17, 0, 1); q = m & (Y > yb - 8 * f) & (Y < yb) & (f > 0); S.put(S.Z + 4 * f, q, PM[min(k, 4)].new(L=PM[min(k, 4)].L + .015), over=True)
    wet = m & (Y > E[3](X) + 1) & (Y < E[3](X) + 12 + 16 * np.clip(wave(X, 37, 611), 0, 1) + 5 * wave(X, 7, 612)); lf += np.where(wet, -.8, 0)      # 灰白的好泥不透水，水贴着它的顶上渗出来
    # 上头一层是老镇子的土：挖坑挖出半只大缸、一段墙脚；有人在壁上掏了个小龛点灯
    from 剖面二 import jar, footing
    for x, y, tl, sc, M in ((3338, 432, 16, 1., Mat(.715, .046, 74, .2, (9, 6))), (3636, 430, -24, .82, Mat(.66, .066, 44, .2, (9, 6)))): jar(S, x, y, [(a * sc, b * sc) for a, b in ((0, 9), (3, 9), (5, 7.6), (12, 14), (21, 15.5), (31, 11), (37, 7))], M, tl, float(S.under(x, y + 14, 6)) + .5, None, None, int(x), .5, 3 * sc); S.stain(m & (np.hypot((X - x - 9) / 17, (Y - y - 24) / 13) < 1), None, -.4)
    footing(S, 3540, 438, 5, 95); x, y = 3292, 447; q = m & (np.abs(X - x) < 9) & (Y < y) & (Y > y - 9 - 7 * np.sqrt(np.clip(1 - ((X - x) / 9.4) ** 2, 0, 1))); S.dig(q, 7, Mat(.40, .045, 30, 0), -.2); S.slab(x - 11, y, x + 11, y + 3, 3, STON_ := ROCKG.new(L=.68), z=S.under(x, y + 2, 2) + 1, seed=5); S.dome(x, y - 2, 4, 2.4, 2, T_BURN.new(L=.60), z=float(S.under(x, y - 2, 1)) + 4); S.dome(x + 3, y - 5, 1.2, 2, 1, Mat(.86, .12, 78, 0), z=30)
    # 太阳从左上来：左边坑沿的影子斜着落到坑壁上
    sh = m & (X < 3136 + .92 * (Y - 403) + 5 * wave(X, 37, 620) + 2.5 * wave(X, 11, 621)); lf += np.where(sh, -1.5, 0)
    for i, e in enumerate(E[2:]): S.stain(m & (Y > e(X) - 1) & (Y < e(X) + 2.2), None, .8)
    # 没挖的土柱子：顶上还是原来的地面
    cx = 3452; w = np.interp(Y, [398, 420, 503, 566, 640, 742], [15, 12.5, 14.5, 16, 21, 27]) + 1.8 * wave(Y, 23, 541) + .8 * wave(Y, 7, 542); u = up = (X - cx - 3 * wave(Y, 90, 543)) / w; p = (np.abs(u) < 1) & (Y > 398 + 1.6 * wave(X, 9, 544)) & (Y < G + 3); zz = 40 + 15 * np.sqrt(np.clip(1 - u * u, 0, 1)) + 1.4 * wn(X, Y, 13, 17, 545)
    lay = [0, 436, 500, 563, 632, 691]
    for i, y in enumerate(lay): S.put(zz, p & (Y > y + (0 if i == 0 else 2 * wave(X, 17, 546 + i))), PM[min(i, 4)].new(L=PM[min(i, 4)].L + .012), over=True)
    spade(S, p & (Y > 408), 11, 17, .14, 555, 2.6, .5); S.dig(p & (np.abs(u - .25 * wave(Y, 40, 552) + .2) < .06) & (Y > 470) & (Y < 610), 2); [S.grass(cx + dx, 400, h, n, DRYG.new(L=.68, C=.055), s, z=70) for dx, h, n, s in ((-6, 9, 8, 1), (5, 7, 7, 2))]; S.hang(cx - 9, 402, 9, 7, GR.new(L=.58), 3, z=62); S.hang(cx + 10, 402, 7, 6, GR.new(L=.56), 4, z=62)
    from 剖面 import root
    for x, L_, a, s in ((3170, 34, 1.4, 1), (3176, 22, 1.9, 2), (3330, 28, 1.6, 3), (3612, 38, 1.5, 4), (3619, 24, 1.1, 5), (3700, 26, 1.8, 6)): root(S, x, 405, L_, a, 2.8, s + 70, LOG.new(L=.50, C=.040), z=None)
    for x, h, n, s in ((3150, 8, 8, 1), (3262, 6, 6, 2), (3334, 11, 10, 3), (3556, 7, 7, 4), (3616, 12, 11, 5), (3728, 8, 7, 6)): S.hang(x, 404, h, n, GR.new(L=.57, C=.050, h=100), s + 80, z=9)
    pebble(S, ((3240, 462, 7), (3252, 467, 4), (3585, 480, 8), (3300, 535, 5), (3541, 600, 6), (3414, 420, 5)), ROCKG.new(L=.64, C=.036))
    # 靠在台子上的一架短梯，两把铲子
    x = 3558; y1, y0 = 629, 566; YA.ladder_(S, x, y0 - 6, y1 + 8, LOG.new(L=.58), 40); S.rod(3601, 633, 3607, 604, 2.2, PLANK.new(L=.66), z=40, grain=False); S.poly([(3597, 632), (3605, 633.5), (3603, 642), (3599, 641)], 44, IRON.new(L=.50, C=.015, h=60), .2)
    S.Z[~m & ~p] = np.where(Y < rim, S.Z, EMPTY)[~m & ~p]; S.I[S.Z <= EMPTY] = -1
    occ_rect(S, 3100, 398, 3768, 403, 60); [occ_rect(S, a, 402, a + 3, 760, 8) for a in (3218, 3382, 3522, 3662)]; occ_ground(S, 34); S.lift = -.8 * sm(560, 740, Y) + np.where(p, np.where(sh, 0, -1.2 * (up > .25)), lf); S.light(gain=.78, T=22); im = S.paint(None); im[Y > G + 3] = 0; return im
PARTS = dict(沟=(river, -520, 60, 380, 580), 坡=(hill, 1380, 3320, -20, 650), 坑=(quarry, 3100, 3780, 380, 760))
if __name__ == '__main__':
    for a in sys.argv[1:]: fn, x0, x1, y0, y1 = PARTS[a]; save_layer(chunked(fn, x0, x1, y0, y1), x0, y0, f'cliff_{a}')
