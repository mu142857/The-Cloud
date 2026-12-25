"""铺全镇：立着的土。下街背后的崖、大台阶、晒场的坡、街尾土台阶，全在 cliff 层。用 新土.py 的 face()，逆光。
wall(B) 往一张 Board 上画，坐标是本地坐标，分块画也接得上。漏光只有两处：x 190、x 1250（定调说明 第 1 节）。"""
from 试三屏 import *; import 影子 as SH
from 背崖 import put_ya, YA
_e, _k = FACE; W_ = seq(88, ((4, 7), (13, 20), (24, 38)), 238, p=QUIET); CLIFF = (np.concatenate([_e[_e < 236], W_[0]]), np.concatenate([_k[_e < 236], W_[1]]))      # 上街看得见的那一截照旧，往下条纹放宽
SLOPE = seq(94, ((4, 6), (11, 17), (20, 34)), -700, p=(.25, .27, .09, .18, .17, .04))
ST = steps_(); TX0, TX1 = 1600, 1778
def leak(X, Y): return [np.clip(1 - np.abs((X - x - (Y - 400) * SL) / w) ** 4, 0, 1) * (Y > 181) for x, w in ((196, 19), (1252, 20))]
def left_edge(Y): return np.interp(Y, [180, 192, 210, 232, 258, 284, 306, 330, 352, 376, 403], [189, 185, 193, 200, 193, 202, 197, 183, 180, 166, 148]) + 2.6 * wave(Y, 13, 401) + 1.4 * wave(Y, 5, 402)
def left_edge2(Y): return np.interp(Y, [9, 11, 18, 32, 54, 78, 104, 140, 181], [961, 957, 949, 944, 947, 936, 939, 926, 915]) + 2.2 * wave(Y, 15, 403) + 1.2 * wave(Y, 5, 404)
def topb(x): return np.where(x > 1430, line_at(SHAI, x), 10.)
def gentle(B, m, edge, w=13, k=.16): return k * np.exp(-np.clip(B.X - edge, 0, 200) / w) * m      # 靠边的地方绕过来一点光，和后面的亮坡接得上
def rimline(B, m, k=.2):                                # 朝天的边，一段一段地亮
    e = m & ~KG.shift(m, 0, 1, False); B.put(e & (wave(B.X, 11, 405) > -k), RIM2); B.put(e & (wave(B.X, 13, 406) > .45), RIM)
# ---------------------------------------------------------------- 晒场的坡，一直到窑背后头
def back_slope(B):
    X, Y = B.X, B.Y; g = np.broadcast_to(ground(B.xs + .5), X.shape); tp = np.round(topb(B.xs + .5))[None]; ed = left_edge2(Y); m = (Y >= tp) & (X > ed) & (X < 2524) & (Y < np.where(X < 1440, 181, np.where(X < 1778, np.interp(X, [1600, 1778], [181, 394]), g + 3)))
    if not m.any(): return
    d = Y - tp
    G_ = ((1408, 74, 178, 2, 8, 5), (1068, 60, 179, 2, 11, 6), (1556, 30, 230, 2, 15, 8), (1702, 60, 330, 2, 17, 9), (1968, 70, 300, 2, 15, 7), (2150, 90, 260, 2, 12, 6), (2296, 104, 220, 2, 9, 5))
    v0 = .61 - .0013 * np.clip(d, 0, 170) + .05 * wave(X, 210, 413) + .10 * np.exp(-(181 - Y) / 16.) * (X < 1440) + gentle(B, m, ed) - .22 * np.exp(-np.maximum(d - 5, 0) / 4.) - .22 * sm(1420, 1700, X) * sm(60, 330, Y)
    face(B, m, v0, SLOPE, cm=.84, gl=G_, dark=.20, warm=1.2, rough=1.1, rib=.06, gain=.17)
    # 坡沿：一条踩实的窄边，底下压一道影子
    if (X[0].max() > 955): lip = m & (d < 5 + 1.2 * wave(X, 19, 416) + wave(X, 6, 417)); B.idx(lip, .68 - .07 * d + .06 * bn(X, Y, 13, 3, 418) - .14 * (np.mod(X + 5 * wave(X, 40, 419), 17) < 1) * (d > 1), G, 1); B.put(m & (d < 1) & (wave(X, 17, 420) > -.7), G[17]); B.put(m & (d < 1) & (wave(X, 23, 421) > .1), RIM)
    rimline(B, m & (X < 960) & (Y > 12), -.1)
    __import__('梯和树').slant(B, m)
    if B.x0 < 1420 and B.x0 + B.w > 1220: nests(B); sun_stairs(B)
    if B.x0 < 1790 and B.x0 + B.w > 1580: rub = m & (np.abs(Y - np.interp(X, [1600, 1778], [180, 392]) + 17 + 1.5 * wave(X, 29, 422)) < 2.6 + 1.2 * wave(X, 17, 423)) & (X > 1604) & (X < 1772) & (bn(X, Y, 23, 9, 424) > -.35); lab = KG.rgb2lab(B.a[rub][:, :3]); lab[:, 0] = np.minimum(lab[:, 0] + .085, .9); B.a[rub, :3] = KG.lab2rgb(lab)      # 抬瓦坯的人扶墙走，齐手高的地方磨亮了
def nests(B):                                           # 崖缝里一窝一窝的燕子窝：泥糊的半只碗，贴在硬石头底下
    X, Y = B.X, B.Y; y0 = lambda x: 43 + 3 * np.sin(np.asarray(x) * .045) + 1.4 * wave(np.asarray(x) * 1., 13, 425); crev = (X > 1226) & (X < 1342) & (np.abs(Y - y0(X) - 1) < (1.3 + .9 * bn(X, Y, 11, 5, 429)) * (bn(X, 0 * Y, 19, 9, 434) > -.45)); B.put(crev, G[4]); led = (X > 1222) & (X < 1344) & (np.abs(Y - y0(X) + 3) < 1.3 + .9 * wave(X, 17, 426) + .6 * wave(X, 6, 435)); B.idx(led, .60 + .1 * bn(X, Y, 9, 3, 427), G)
    L = ((1243, 5.5), (1253, 4.2), (1261, 5), (1286, 6), (1296, 4.4), (1322, 5))
    def f(S):
        for i, (x, w) in enumerate(L):
            y = float(y0(x)) + 1.5; q = (np.abs(S.X - x) < w) & (S.Y > y) & (S.Y < y + w * 1.25 * np.sqrt(np.clip(1 - ((S.X - x) / w) ** 2, 0, 1))); S.put(6 + np.sqrt(np.clip(w * w - (S.X - x) ** 2, 0, None)) - .4 * (S.Y - y), q, Mat(.60, .055, 44, .3, (4, 2)), .1 * (i % 3), over=True)
    relic(B, f, base=.40, up=.3)
    for i, (x, w) in enumerate(L): h = (13, 6, 9, 16, 5, 10)[i]; B.put((np.abs(X - x - (i % 2)) < 1 + (i % 3 == 0)) & (Y > y0(x) + w + 3) & (Y < y0(x) + w + 3 + h) & (bn(X, Y, 3, 5, 428 + i) > -.3), G[15])
def flight2(S, a, b, n, foot, seed, wall, tread, right=0): put_ya(S); return YA.flight(a, b, n, foot, wall, tread, z=15., seed=seed, right=right)
def sun_stairs(B):                                      # 上街到晒场的台阶：下半截贴着坡，上半截嵌在坡里切出来的一条槽里
    X, Y = B.X, B.Y; a, b = NODE['晒场台阶脚'], NODE['晒场台阶口']; ln_ = lambda x: np.interp(x, [1232, 1367, 1430], [180, 64, 10]); dy = ln_(X) - Y; al = 11 + 6 * bn(X, Y, 21, 13, 430) + 3 * bn(X, Y, 7, 5, 431); z = (X > 1236) & (X < 1436) & (Y > 12); shade(B, z & (dy < al) & (dy > -3), .20); shade(B, z & (dy < al * .45) & (dy > -3), .16)
    RW, TR = Mat(.66, .055, 46, .3, (11, 4)), Mat(.80, .050, 64, .3, (9, 3))
    def f(S):
        flight2(S, a, b, 14, 181, 151, RW, TR, right=5)
        for i in range(7): a0, a1 = 1367 + 9 * i, 1367 + 9 * (i + 1) + (3 if i == 6 else 0); y = round(64 - 54 * (i + .5) / 7); S.put(15, (S.X >= a0) & (S.X < a1) & (S.Y >= y) & (S.Y < y + 13 - 2 * (S.X > a1 - 2)), RW, (.2, -.3, .1, -.1, .35, -.2, 0)[i] * .6, over=True); S.put(20 - 1.4 * (S.Y > y + 2.4), (S.X >= a0 - 1) & (S.X < a1 + 1) & (S.Y >= y) & (S.Y < y + 3.4), TR, .2, over=True)
        x0, x1 = 1322, 1350; m = (S.X > x0) & (S.X < x1) & (S.Y > 146 + 9 * ((S.X - 1336) / 14) ** 2) & (S.Y < 180); S.dig(m, 12, Mat(.36, .05, 26, .2, (7, 5)), -4); [S.rod(bx, 180, bx + (.6 if i % 2 else -.4), 147 + 9 * ((bx - 1336) / 14) ** 2, 2.5, WOODD, z=10, seed=i) for i, bx in enumerate((1325.5, 1331, 1336.2, 1342, 1347))]; S.slab(1322, 168, 1350, 171, 1.6, WOODD, z=12, seed=4)
    was = B.a.copy()
    relic(B, f, base=.37, up=.40, rim=lambda S: (wave(S.X, 9, 432) > -.2) & (np.abs(S.Y - ln_(S.X)) < 7), amb=-.10 * sm(1300, 1372, X) * sm(60, 160, Y) + .05 * bn(X, Y, 31, 9, 433), warm=1.1, dark=.20)
    # 台阶底下：不砌墙，就是背光的崖，岩层照样看得见。暗的一直跟到台阶顶，右边顺着岩缝一截一截退回来
    low = np.floor((Y + 3 * wave(X, 41, 436)) / 13); xr = np.interp(Y, [8, 40, 64, 120, 181], [1441, 1428, 1416, 1398, 1386]) + 17 * (cellrand(low, 0 * low, 437) - .5) + 3 * wave(Y, 9, 438); gate = (X > 1319) & (X < 1353) & (Y > 143); un = (X > 1232) & (X < 1446) & (Y < 181) & (dy < -9 - 2 * (X > 1367)) & ~gate & (was[..., 3] > 0); B.a[un] = was[un]
    k = np.clip((xr - X + 13 * bn(X, Y, 23, 5, 439) + 5 * bn(X, Y, 7, 3, 440)) / 9 + .5, 0, 1) * (.42 - .12 * np.clip((-dy - 10) / 90, 0, 1)); shade(B, un, np.ceil(k * 7 - .3) / 7)
    hu = un & (k > .04); lab = KG.rgb2lab(B.a[hu][:, :3]); h = np.degrees(np.arctan2(lab[:, 2], lab[:, 1])); c = np.hypot(lab[:, 1], lab[:, 2]); w = np.clip(k[hu] / .16, 0, 1); h2 = np.radians(np.where(h > 38, h + (38 + .08 * (h - 38) - h) * w, h)); lab[:, 1], lab[:, 2] = c * np.cos(h2), c * np.sin(h2); B.a[hu, :3] = KG.lab2rgb(lab)      # 黄土层落在暗影里别发绿：色相收到 38 上下，亮度不动
# ---------------------------------------------------------------- 下街背后的崖
def street_wall(B):
    X, Y = B.X, B.Y; ed = left_edge(Y); d = Y - 180; tl = np.interp(X, [1600, 1778], [180, 392]); g = np.broadcast_to(ground(B.xs + .5), X.shape); m = (Y >= 180) & (X > ed) & (Y < np.where(X < 1440, 403, g + 3)) & (X < 1778) & (Y >= np.round(tl))
    if not m.any(): return
    L1, L2 = leak(X, Y); G_ = ((236, 205, 398, 3, 13, 7), (420, 190, 402, 3, 17, 8), (872, 186, 402, 3, 11, 9), (1036, 200, 330, 2, 8, 5), (1174, 188, 300, 2, 7, 5), (1508, 190, 398, 2, 13, 8))
    v0 = np.interp(d, [0, 10, 40, 75, 130, 200, 222], [.58, .57, .50, .37, .29, .31, .38]) + .04 * wave(X, 180, 181) - .30 * np.exp(-d / 3.2) + gentle(B, m, ed, 17, .24) + .30 * L1 + .22 * L2 * sm(250, 390, Y)
    ga = np.interp(Y, [215, 262], [.22, .085]); face(B, m, v0, CLIFF, cm=.84, gl=G_, dark=.18, warm=1., rough=1.1, rib=np.interp(Y, [210, 260], [.15, .045]), gain=ga)
    c = 268 + 6 * wave(Y, 61, 182) + 2 * wave(Y, 17, 183); w = 6 + 17 * sm(300, 184, Y) + 3 * wave(Y, 23, 184); q = np.abs(X - c) / w + .5 * bn(X, Y, 10, 13, 185) + .3 * bn(X, Y, 4, 6, 186); so = m & (Y < 300 + 9 * wave(X, 5, 188)) & (Y > 181); shade(B, so & (q < 1.3), .16); shade(B, so & (q < .95), .18); shade(B, so & (q < .55), .16)      # 油烟：贴着面铺烟囱往上，一直熏到上街的沿上
    if B.x0 < 700 and B.x0 + B.w > 280: big_stairs(B, m); mat_(B, m)
    if B.x0 < 1480 and B.x0 + B.w > 1100: yard(B, m)
    if B.x0 < 1790 and B.x0 + B.w > 1590: terrace(B)
    rimline(B, m & (X < ed + 9) & (Y > 183) & (X < 260), .1)
    roots_dry(B, ((214, 7), (346, 9), (431, 14), (478, 6), (742, 9), (806, 6), (1022, 12), (1108, 7), (1322, 10), (1466, 9), (1560, 13)))
    curb_all(B)
def roots_dry(B, L):
    for x, h in L:
        if not B.x0 - 10 < x < B.x0 + B.w + 10: continue
        for i in range(5): r_ = np.random.default_rng(int(x) + i); xx = x + r_.uniform(-6, 6); hh = h * r_.uniform(.5, 1.1); [B.put((B.X == round(xx + 1.6 * math.sin(t * .5 + i))) & (B.Y == 184 + t), G[3 if t % 5 else 5]) for t in range(int(hh))]
def curb_all(B):                                        # 上街的沿：和 curb() 一样，整条一次算好，分块画接得上
    r = np.random.default_rng(190); x = 186; X, Y = B.X, B.Y
    while x < 1600:
        w = int(r.choice([5, 8, 11, 15, 19])); h = int(r.integers(3, 6)); w = min(w, 1601 - x); t = r.uniform(.40, .58); cu = r.uniform(); hi = G[int(r.choice([16, 16, 17, 17, 14]))]; u2 = r.uniform()
        if x + w > B.x0 and x < B.x0 + B.w and not (296 <= x + w / 2 < 333): q = (X >= x) & (X < x + w - 1) & (Y >= 180) & (Y < 180 + h) & ~((Y == 179 + h) & ((X < x + 1) | (X > x + w - 3))); B.put((X >= x) & (X < x + w) & (Y >= 180) & (Y < 181), G[int(t * 19)]); B.put(q, G[int(t * 19)]); B.put((X >= x) & (X < x + w - (cu < .35)) & (Y == 180), hi); B.put(q & (Y == 181) & (u2 < .6), G[13]); B.put((X >= x) & (X < x + w) & (Y >= 180 + h) & (Y < 181 + h), G[5])
        x += w
def big_stairs(B, m):                                   # 大台阶：下半截夯土一板一板，上半截拿烧坏的匣钵和缸垒的，圆底朝外
    X, Y = B.X, B.Y; ln_ = lambda x: np.interp(x, [444, 581, 680], [400, 272, 180]); s = ln_(X) - Y; al = 12 + 8 * bn(X, Y, 23, 15, 187) + 4 * bn(X, Y, 7, 6, 189); z = m & (X > 440) & (X < 684); shade(B, z & (s < al), .18); shade(B, z & (s < al * .45), .16)
    keep = YA.RAM, YA.TREAD, YA.SAG, YA.SAGL, YA.SAGD, YA.HOLE, YA.LOG; YA.RAM, YA.TREAD, YA.SAG, YA.SAGL, YA.SAGD, YA.HOLE, YA.LOG = Mat(.60, .070, 44, .3, (17, 4)), Mat(.80, .055, 62, .3, (9, 3)), Mat(.60, .100, 40, .3, (4, 3)), Mat(.70, .080, 58, .3, (4, 3)), Mat(.50, .075, 32, .3, (4, 3)), Mat(.36, .05, 26, .2, (7, 5)), WOODD
    dk = .11 * sm(330, 402, Y) + .10 * sm(560, 684, X); relic(B, lambda S: (put_ya(S), YA.bigstairs()), base=.35, up=.42, rim=lambda S: (wave(S.X, 13, 186) > -.35) & (np.abs(S.Y - ln_(S.X)) < 7), amb=-dk + .05 * bn(X, Y, 41, 7, 191), warm=1., dark=.19); YA.RAM, YA.TREAD, YA.SAG, YA.SAGL, YA.SAGD, YA.HOLE, YA.LOG = keep
def mat_(B, m):                                         # 晾在街沿上的草席，太阳从背后透过来一点（和 023 一样）
    X, Y = B.X, B.Y; u, v = X - 297 - .8 * wave(Y, 17, 192), Y - 181; z = (u >= 0) & (u < 35 - (v > 9) * 1.) & (v >= 0) & (v < 46 + 2 * wave(X, 5, 193) + 1.5 * (np.mod(X, 3) < 1)); shade(B, m & (u > -3) & (u < 38) & (v < 54) & (v >= 0) & ~z, .22); s_ = np.floor(u / 5.8); t = .70 + .05 * (cellrand(s_, 1, 194) - .5) - .0022 * v + .035 * (np.mod(np.floor(v / 2) + s_, 2) - .5) + .05 * wave(X * 1.2, 11, 195) - .11 * (np.mod(u, 5.8) < 1) - .13 * ((np.abs(v - 7) < .6) | (np.abs(v - 38) < .6)); STRW = KG.ramp([(.36, .06, 45), (.55, .085, 62), (.72, .085, 76), (.86, .07, 84), (.95, .045, 88)], 12); B.idx(z, t, STRW, 0); B.put(z & (v < 1), RIM); B.put((X >= 296) & (X < 334) & (Y == 180), G[17]); [B.put((np.abs(X - x) < 1) & (Y >= 180) & (Y < 184), G[4]) for x in (302, 326)]
def yard(B, m):
    X, Y = B.X, B.Y
    # 泥场东头：早先的人直接从崖上抠白泥，抠进去一长条，上头的土檐悬着
    a = np.clip((X - 1300) / 34, 0, 1) * np.clip((1446 - X) / 30, 0, 1); f = 372 + 5 * wave(X, 43, 123) + 1.5 * wave(X, 9, 124) + 9 * sm(1390, 1440, X); hh = (17 + 4 * wave(X, 83, 121) + 1.4 * wave(X, 29, 126)) * a ** .35; e = f - hh + .7 * wave(X, 9, 122); q = m & (Y > e) & (Y < f) & (a > 0); t = (Y - e) / np.maximum(f - e, 1); T = KG.ramp([(.19, .046, 22), (.27, .052, 28), (.37, .050, 34), (.48, .044, 44), (.58, .040, 56), (.68, .036, 66)], 9); ii = np.floor((X - .5 * Y + 5 * wave(Y, 21, 440)) / 11); ff = np.mod(X - .5 * Y + 5 * wave(Y, 21, 440), 11); jj = np.mod(Y + 17 * cellrand(ii, 4, 441), 23); pk = (ff < 1.4) & (jj < 9) & (bn(X, Y, 31, 19, 442) > .15); B.idx(q, .60 + .13 * fb(X, Y, 37, 6, 443) + .08 * (t > .72) - .34 * (Y - e < 2.6 + 1.2 * wave(X, 23, 449)) - .12 * (Y - e < 6 + 2 * wave(X, 31, 451)) - .15 * pk, T, 2); lp = m & (Y >= f) & (Y < f + 1.6) & (a > .1) & (wave(X, 19, 448) > -.1); B.idx(lp, .60 + .1 * wave(X, 9, 444), G); shade(B, m & (Y >= f + 2) & (Y < f + 5 + 2 * wave(X, 13, 445)) & (a > .1), .2)
    for i, (x, w) in enumerate(((1330, 6), (1341, 4), (1379, 7), (1391, 5), (1399, 3))): u = (np.abs(X - x) / w) ** 1.6 + (np.abs(Y - 401) / (w * .8)) ** 1.6 < 1; B.idx(u & m, .50 + .03 * (401 - Y) + .1 * bn(X, Y, 5, 3, 446 + i), T, 0)      # 掉在底下的几坨
    # 砌死的旧窑口，砖缝里还熏得出黑；小龛里两只喝水的碗
    LB = Mat(.60, .085, 38, .3, (4, 3)); AD = Mat(.64, .070, 50, .3, (7, 4)); DK = Mat(.34, .05, 26, .2, (6, 5))
    def f_(S):
        X, Y = S.X, S.Y; x, y0, R = 1262, 402, 21; arch = lambda k: (np.abs(X - x) < R + k) & (Y > 372 - np.sqrt(np.clip((R + k) ** 2 - (X - x) ** 2, 0, None)) * .95) & (Y < y0); ring = arch(6) & ~arch(0); S.put(8., ring, LB, 0, over=True); an = np.arctan2(372 - Y, X - x); S.dig(ring & (np.mod(an * 6.2 + .3, 1.) < .11) & (Y < 373), 2.2); S.dig(ring & (np.mod(Y, 9) < 1) & (Y >= 373), 2.2)
        S.put(1.2, arch(0), AD, 0, over=True); j = np.floor((Y + .8 * wave(X, 13, 450)) / 7.5); xx = X + (j % 2) * 6.5 + 2.5 * cellrand(j, 2, 451); i = np.floor(xx / 13); gap = (xx - i * 13 < 1) | (Y + .8 * wave(X, 13, 450) - j * 7.5 < 1); S.stain(arch(0), None, (cellrand(i, j, 5) - .5) * 2.6); S.dig(arch(0) & gap, 1.4, None, -2.2 * (Y < 384)); S.dig(arch(0) & (np.hypot((X - x - 9) / 5.5, (Y - 362) / 4) + .3 * wave(X, 3, 2) < 1), 6, DK, -3)
        x, y = 1210, 236; q = (np.abs(X - x) < 11) & (Y < y) & (Y > y - 13 - 6.5 * np.sqrt(np.clip(1 - ((X - x) / 11.5) ** 2, 0, 1))); S.put(-6, q, DK, -2, over=True); S.slab(x - 14, y, x + 14, y + 3.4, 4, Mat(.76, .055, 60, .3, (7, 3)), z=5, seed=4)
        for cx, prof, h, M in ((x - 4, [2, 3.6, 4.4], 5, CLAYJ), (x + 5, [2, 3.2, 4], 4, CLAYJ.new(L=.78, C=.05, h=68))): t = np.clip((y - Y) / h, 0, 1); w = np.interp(t, np.linspace(0, 1, len(prof)), prof); S.put(3 + np.sqrt(np.clip(w * w - (X - cx) ** 2, 0, None)), (np.abs(X - cx) < w) & (Y < y) & (Y > y - h), M, .8)
    relic(B, f_, base=.36, up=.36, rim=lambda S: (S.Y < 240), amb=.16 * leak(X, Y)[1] * (Y > 300), warm=1., dark=.18); q = np.hypot((X - 1258 - 4 * wave(Y, 11, 452)) / 15, (Y - 338) / 16) + .35 * bn(X, Y, 9, 9, 453); shade(B, m & (q < 1) & (Y < 348), .2)
def terrace(B):                                         # 街尾土台阶：踏步边上嵌圆木
    X, Y = B.X, B.Y; (xa, ya), (xb, yb) = STAIR[-2], STAIR[-1]; n = 26; RW, LG = Mat(.60, .070, 44, .3, (11, 4)), Mat(.72, .065, 54, .3, (7, 3))
    def f(S):
        r = np.random.default_rng(17)
        for i in range(n): a0, a1 = xa + (xb - xa) * i / n, xa + (xb - xa) * (i + 1) / n; y = round(ya + (yb - ya) * (i + .5) / n); q = (S.X >= round(a0)) & (S.X < round(a1)) & (S.Y >= y) & (S.Y < y + 9.5); S.put(15, q, RW, r.uniform(-.4, .3), over=True); S.put(18 - .7 * np.abs(S.Y - y - 1.6), (S.X >= round(a0) - 1.4) & (S.X < round(a1) + .6) & (S.Y >= y) & (S.Y < y + 3.6), LG, r.uniform(-.3, .4), over=True); S.stain(q & (S.Y > y + 3) & (S.X > a1 - 1.5), None, -.9)
    relic(B, f, base=.36, up=.42, rim=lambda S: wave(S.X, 9, 455) > -.3, warm=1., dark=.19)
def wall(B): back_slope(B); street_wall(B)
if __name__ == '__main__':
    import time; t = time.time()
    for a in sys.argv[1:]: x0, x1 = map(int, a.split(',')); B = Board(x0, -30, x1 - x0, 440); wall(B); Image.fromarray(B.a).save(SC / f'w_{x0}.png'); print(a, round(time.time() - t, 1))
