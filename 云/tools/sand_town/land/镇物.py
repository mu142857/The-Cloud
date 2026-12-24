"""「槐树下」以外的 lower / upper / front，和镇西口那根土墩。镇物.py 西 | 架 | 墩 | 瓜 | 坡物 | 两头 | 前"""
from 镇 import *
WD = OLDW.new(tex=None, C=.040); POST = LOG.new(L=.545); DARK = LOG.new(L=.50, C=.040); HP = HEMP.new(L=.62, C=.042)
sf = lambda x: float(surf(np.array(float(x)))); gd = lambda x: float(ground(np.array([float(x)]))[0])
def limb(S, P, w0, w1, z, M):
    P = np.array(P, float); n = max(2, int(sum(np.linalg.norm(b - a) for a, b in zip(P, P[1:])) * 1.2))
    for a in np.linspace(0, len(P) - 1, n): i = min(int(a), len(P) - 2); f = a - i; q = P[i] * (1 - f) + P[i + 1] * f; w = w0 + (w1 - w0) * a / (len(P) - 1); v = S.view(q[0] - w - 1, q[1] - w - 1, q[0] + w + 1, q[1] + w + 1); rr = np.hypot(v.X - q[0], v.Y - q[1]); v.put(z + .8 * np.sqrt(np.clip(w * w - rr * rr, 0, None)), rr < max(w, .75), M)
def curve(P, n=8): P = [np.array(p, float) for p in P]; P = [P[0]] + P + [P[-1]]; return [tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)) for a, b, c, d in zip(P, P[1:], P[2:], P[3:]) for t in np.linspace(0, 1, n, False)] + [tuple(P[-1])]
def deck(S, line, x0, x1, seed, wmin=9, wmax=21, th=5, z=10):      # 一块一块横着的板，长短颜色都不一样，走的面一个像素不差
    r = np.random.default_rng(seed); X, Y = S.X, S.Y; x = x0; n = 0
    while x < x1:
        e = x1 if x1 - x < wmin * 1.6 else min(x1, x + round(r.uniform(wmin, wmax))); t = np.round(line(X)); h = th + r.integers(-1, 2) * .6; new = r.uniform() < .10; q = (X >= x) & (X < e - .6 * (r.uniform() < .8)) & (Y >= t) & (Y < t + h); S.put(z - 1.6 * (Y > t + h - 1.4) - 1.2 * (X > e - 1.6), q, WD.new(L=.725 if new else .655 + r.normal() * .014, C=.05 if new else .038), r.uniform(-.35, .3) + .8 * (Y < t + 1), over=True); S.put(z - 3, (X >= x) & (X < e) & (Y >= t) & (Y < t + th + 1), WD.new(L=.52), -.4); x = e; n += 1
def cloth(S, x, y, w, h, M, seed, torn=.0):             # 挂在杆子上的布旗，风从左边来
    X, Y = S.X, S.Y; t = (X - x) / w; sag = 3.2 * np.clip(t, 0, 1) ** 1.4 + 1.3 * wave(X, 7, seed); m = (t > 0) & (t < 1 - torn * (.5 + .5 * wave(Y, 3.2, seed + 1))) & (Y > y + sag) & (Y < y + sag + h * (1 - .18 * t) + .8 * wave(X, 4, seed + 2)); S.put(9 + 1.5 * wave(X + .3 * Y, 6, seed + 3), m, M, -.6 * wave(X + .3 * Y, 6, seed + 4), over=True); S.stain(m & (Y < y + sag + 1), None, .6)
# ---------------------------------------------------------------- 镇西口
def west(S):
    X, Y = S.X, S.Y
    # 作者画的停着的飞船（cloud_town/ship_parked.png，142×54），一个像素不改。舱门正对落点，船肚子压进土里 4 格；竖着落下来，所以土往两头各挤出一小溜
    sh = Image.open(CLOUD / 'art' / 'cloud_town' / 'ship_parked.png').convert('RGBA'); x0, y0 = SHIP; S.ship = (sh, SHIP); occ_rect(S, x0 + 30, y0 + 16, x0 + 138, y0 + 50, 15)
    for i, (x, w, h, k) in enumerate(((-1573, 11, 6.5, 0), (-1584, 9, 4, -.2), (-1560, 8, 4.4, .1), (-1549, 5, 2.4, 0), (-1531, 6, 2.2, .2), (-1664, 10, 4, .1), (-1677, 13, 6, 0), (-1692, 8, 3.6, -.1), (-1705, 5, 2, .1))): S.dome(x, gd(x) + 1, w, h, 6, SOIL[0].new(L=.615 - .02 * (i % 3), C=.062, h=42 + 3 * (i % 3)), z=3 + i % 3, k=k, seed=i, rough=.22)
    for i, (x, y, w) in enumerate(((-1570, 5, 2.8), (-1556, 3, 2.2), (-1540, 1, 2.2), (-1520, .5, 1.6), (-1681, 5, 2.4), (-1699, 1.5, 2), (-1716, .5, 1.5))): S.slab(x - w, gd(x) - y - w * .8, x + w, gd(x) - y + w * .7, 3, SOIL[1].new(L=.565), z=9, k=(-.4, .3)[i % 2], seed=i, rough=1.2)
    # 枯树：挂着旧布和一只罐子，从盐湖过来的人拿它认路
    B = Mat(.570, .026, 58, .3, (4, 19)); g = gd(-1420)
    for P, a, b, z in (([(-1421, g + 3), (-1419, g - 18), (-1425, g - 34), (-1419, g - 50), (-1405, g - 66), (-1397, g - 84)], 6.4, 1.3, 6), ([(-1424, g - 32), (-1436, g - 46), (-1441, g - 60), (-1453, g - 69), (-1461, g - 82)], 4, .8, 5), ([(-1440, g - 56), (-1437, g - 68), (-1441, g - 78)], 1.9, .6, 5), ([(-1417, g - 52), (-1402, g - 55), (-1388, g - 62), (-1372, g - 62), (-1362, g - 69)], 3.2, .7, 7), ([(-1387, g - 62), (-1379, g - 71), (-1378, g - 80)], 1.7, .6, 6), ([(-1403, g - 68), (-1410, g - 80), (-1408, g - 90)], 1.8, .6, 5), ([(-1424, g + 2), (-1433, g + 1)], 4, 2, 4), ([(-1418, g + 2), (-1407, g + 1.5)], 4.4, 2, 4)): limb(S, curve(P), a, b, z, B)
    bark = S.I >= 0; S.dig(bark & (np.abs(X + 1420) < 12) & (Y > g - 48) & (wave(X * 1.4 + 2 * wave(Y, 19, 2), 3, 5) > .45), 1.); S.dig(np.hypot((X + 1422) / 2.6, (Y - g + 27) / 4.2) < 1, 3, B.new(L=.42), -.4)
    M = MUST.new(L=.66, C=.062, h=68); t = np.clip((Y - (g - 63)) / 27, 0, 1); m = (Y > g - 63) & (Y < g - 36 + 2.4 * wave(X, 4, 8)) & (X > -1391 + 1.2 * wave(Y, 8, 9)) & (X < -1383 + 4 * t + 1.2 * wave(Y, 9, 10)); S.put(10 + 1.2 * wave(X, 4, 11), m, M, -.2, over=True)
    S.rod(-1369, g - 62, -1369, g - 50, 1.4, HP, z=10, grain=False)
    prof = [2.6, 4.4, 5.2, 4.6, 2.6, 3.1]; h = 12; t = np.clip((g - 38 - Y) / h, 0, 1); w = np.interp(t, np.linspace(0, 1, 6), prof); S.put(8 + np.sqrt(np.clip(w * w - (X + 1369) ** 2, 0, None)), (np.abs(X + 1369) < w) & (Y < g - 38) & (Y > g - 38 - h), T_BURN.new(L=.60), 0, over=True)
    # 装车台：五根矮桩、三面旗。红的往盐湖，白的往母星驻地，黄的往下一个镇
    y0 = 382.
    for i, (x, w) in enumerate(((-1252, 6), (-1198, 7), (-1146, 5), (-1094, 7), (-1046, 6))): S.rod(x, y0 + 2, x + (.8, -.6, .5, 0, -.8)[i], gd(x) + 4, w, POST.new(L=.54 + .012 * (i % 3)), z=5, seed=i + 1, w1=w + 1, wob=.4)
    S.rod(-1250, 399, -1200, 387, 3, DARK, z=3, seed=7); S.rod(-1144, 387, -1096, 400, 3, DARK, z=3, seed=8); S.slab(-1262, 386, -1038, 390.5, 5, POST.new(L=.52), z=5, seed=9, rough=.8)
    for i, (x, yt, M, w, h, tr) in enumerate(((-1204, 316, Mat(.640, .088, 30, .3, (5, 4)), 27, 14, .16), (-1118, 311, LINEN.new(L=.83, C=.020, h=78), 25, 17, .05), (-1054, 319, MUST.new(L=.735, C=.088), 28, 13, .32))): S.rod(x, yt, x + (.8, -.7, .4)[i], y0 + 1, 2.8, POST.new(L=.57), z=6, seed=i + 30, w1=3.4); S.dome(x, yt, 2.4, 2, 2, POST.new(L=.62), z=8); cloth(S, x + 1.2, yt + 2, w, h, M, 40 + i * 5, tr); [S.rod(x - 1, yt + q, x + 2.4, yt + q, 1.4, HP, z=12, grain=False) for q in (3, h)]
    deck(S, lambda x: 0 * x + y0, -1260, -1040, 5)
    # 板车：牛卸走了，车把搁在地上。轮子高低差一点，有一根辐条是后来换的
    S.rod(-1016, 381, -1043, 403, 3.4, POST.new(L=.60), z=12, seed=3, grain=False); S.rod(-1008, 382, -1036, 404, 3, POST.new(L=.54), z=5, seed=4, grain=False)
    for i, (x, r_) in enumerate(((-996, 12.4), (-940, 12))):
        cy = gd(x) - r_; q = np.hypot(X - x, Y - cy); S.put(9, (q < r_) & (q > r_ - 3.2), POST.new(L=.555), 0, over=True); S.put(9.8, (q < r_) & (q > r_ - 1.1), IRON.new(L=.47, C=.016, h=50), .1, over=True)
        for k in range(8): a = k * math.pi / 4 + .2 + .3 * i; S.rod(x + 2 * math.cos(a), cy + 2 * math.sin(a), x + (r_ - 2.6) * math.cos(a), cy + (r_ - 2.6) * math.sin(a), 1.9, WD.new(L=.73 if (i, k) == (0, 5) else .62), z=8, grain=False)
        S.dome(x, cy, 3, 3, 3, POST.new(L=.60), z=9)
    S.slab(-1022, 379.5, -912, 384.5, 8, POST.new(L=.56), z=11, seed=12, rough=.4); deck(S, lambda x: 0 * x + 378., -1024, -912, 6, th=3, z=13); S.rod(-915, 378, -914, 364, 3, POST, z=11, seed=5); S.rod(-1019, 378, -1020, 366, 3, POST, z=11, seed=6); S.rope([(-968, 382), (-960, 391), (-951, 382)], z=15, w=1.6)
    # 拴牲口的桩和一段快倒了的篱笆
    for i, (x, lean, h) in enumerate(((-648, 0, 24), (-616, 1, 26), (-584, 5, 21), (-556, 11, 15))): S.rod(x + lean, gd(x) - h, x, gd(x) + 3, 4.6 - .3 * i, POST.new(L=.55 + .012 * (i % 2)), z=6, seed=i + 60, wob=.5); S.dome(x + lean, gd(x) - h, 2.6, 1.6, 2, POST.new(L=.62), z=8)
    S.rod(-651, gd(-650) - 18, -612, gd(-612) - 19, 3, WD.new(L=.62), z=8, seed=64, grain=False); S.rod(-618, gd(-618) - 17, -577, gd(-577) - 13, 2.8, WD.new(L=.60), z=9, seed=65, grain=False); S.rod(-590, gd(-590) - 9, -545, gd(-545) - 2, 2.8, WD.new(L=.63), z=9, seed=66, grain=False); S.rope([(-616, gd(-616) - 22), (-621, gd(-616) - 10), (-617, gd(-616) - 2), (-606, gd(-616))], z=10, w=1.6)
    bridge(S); S.light(gain=.9, T=12); return S.paint(1.4 * np.clip(1 - (np.broadcast_to(ground(X[0]), X.shape) - Y) / 26, 0, 1) * S.dark)
def bridge(S):                                          # 木板桥。桥桩到沟底，桩上有水泡过的一截
    X, Y = S.X, S.Y; line = lambda x: np.interp(x, [-480, -460, -20, -10], [400.4, 396, 396, 402])
    for i, (x, w) in enumerate(((-388, 7), (-264, 8.5), (-76, 7))):
        f = gd(x) + 4; S.rod(x - 1, 400, x, f, w, POST.new(L=.53), z=5, seed=i + 80, w1=w + 1.5, wob=.8); S.rod(x + w * .9, 402, x + w * .75, f, w * .6, DARK, z=2, seed=i + 90, wob=.5)
        for q in (412, 455, 498): S.slab(x - w * .6, q + i * 3, x + w * 1.25, q + 3.4 + i * 3, 1.4, HP.new(L=.56), z=8 + w * .4, seed=i, rough=.3) if q + 12 < f else None
        S.dome(x, 402, w * .9, 3.2, 3, POST.new(L=.57), z=7)
        wet = (np.abs(X - x) < w * 1.7) & (Y > min(521, f - 20) + 2 * wave(X, 3, 95 + i)) & (S.I >= 0); S.stain(wet, Mat(.44, .034, 100, .3, (4, 9)), -.1)
    S.rod(-386, 402, -352, 432, 3.6, DARK, z=3, seed=71); S.rod(-352, 402, -384, 431, 3.6, DARK, z=2.4, seed=72); S.rod(-262, 440, -226, 402, 4, DARK, z=3, seed=73); S.rod(-266, 440, -301, 402, 4, DARK, z=3, seed=74)
    S.slab(-462, 400.5, -18, 405, 5, POST.new(L=.515), z=5, seed=75, rough=.9)
    # 栏杆：柱子高低不一，拿旧绳子和半截竹竿凑的；中间一段竹竿没了，换成绳子
    ps = [(-459, 21), (-392, 23), (-318, 21.5), (-251, 24), (-166, 21), (-99, 22.5), (-24, 21)]
    for i, (x, h) in enumerate(ps): S.rod(x + (.5, -.8, .7, 0, -.6, 1, 0)[i], 396 - h, x, 399, 3.6, POST.new(L=.56 + .012 * (i % 3)), z=7, seed=i + 76, wob=.3)
    for i, ((a, ha), (b, hb)) in enumerate(zip(ps, ps[1:])):
        if i in (2, 4): S.rope([(a, 396 - ha + 3), ((a + b) / 2, 396 - 14 - (i == 4) * 2), (b, 396 - hb + 3)], z=10, w=1.9, mat=HP)
        else: S.rod(a - 4, 396 - ha + 3.4, b + 5, 396 - hb + 2.6, 2.7, BAMB.new(L=.66, C=.052) if i % 2 else WD.new(L=.62), z=9, seed=i + 85, grain=False)
    deck(S, line, -480, -10, 7, 7, 17, 4.6, z=12)
    S.hang(-300, 404, 9, 8, GR.new(L=.55, C=.05, h=108), 5, z=9); S.hang(-31, 404, 12, 9, GR.new(L=.56, C=.05, h=108), 6, z=9)
def crane(S):                                           # 吊水架的西半截、吊臂、通到沟里的长梯子
    X, Y = S.X, S.Y; W = LOG.new(L=.545)
    S.rod(-60, 184, -59, gd(-60) + 4, 8.5, W, z=4, seed=1, wob=.8, w1=9.5); S.rod(-56, 300, -8, 190, 4.2, DARK, z=1, seed=5, wob=.5); S.rod(-63, 300, -112, 190, 4.2, DARK, z=1, seed=6, wob=.5)
    S.slab(-168, 185, 3, 190, 4, W.new(L=.50), z=4, seed=8, rough=.8)
    S.rod(-135, 181, -135, 132, 5.4, W, z=5, seed=11, wob=.4); S.rod(-190, 136, -126, 133.6, 5, W.new(L=.57), z=7, seed=13, wob=.4); S.rod(-135, 160, -156, 137, 3.2, DARK, z=4, seed=14); S.slab(-138.5, 146, -131.5, 149, 1.5, HP.new(L=.56), z=9, rough=.3)
    q = np.hypot(X + 183, Y - 143); S.rod(-183, 136, -183, 143, 2, IRON.new(L=.44, C=.02, h=40), z=9); S.put(8, q < 5, WD.new(L=.60), .2, over=True); S.put(9.5, q < 1.6, IRON.new(L=.42, C=.02, h=40), 0, over=True)
    S.rod(-183, 147, -183, 520, 1.6, HP, z=10, grain=False); S.rod(-178.5, 143, -137, 176, 1.6, HP, z=10, grain=False)      # 一头下到沟里，一头拴在柱子上
    S.rope([(-183, 516), (-188, 525)], w=1.5, z=9, mat=HP); S.rope([(-183, 516), (-178, 525)], w=1.5, z=9, mat=HP); t = np.clip((Y - 524) / 13, 0, 1); w = 7 - 1.6 * t; b = (np.abs(X + 183) < w) & (Y > 524) & (Y < 537); S.put(6 + .9 * np.sqrt(np.clip(w * w - (X + 183) ** 2, 0, None)), b, WD.new(L=.565, C=.044, h=54), 0, over=True); S.stain(b & ((np.abs(Y - 528) < 1) | (np.abs(Y - 533.6) < 1)), IRON.new(L=.46, C=.02, h=40), .3)
    r = np.random.default_rng(8); y = 186.; yb = sf(-148) - .4
    while y < yb - 3: S.rod(-154, y + r.uniform(-.5, .5), -142, y + r.uniform(-.5, .5), 2.2, W.new(L=.60 + .02 * (r.uniform() < .2)), z=6, k=.2, seed=int(y)); y += r.uniform(7.2, 9)
    for a, q_ in ((-153.5, 1), (-142.5, 2)): S.rod(a, 178, a, yb, 2.8, W.new(L=.575), z=5, k=.2, seed=q_, wob=.3)
    for y_ in (238, 331, 442): S.slab(-157, y_, -139, y_ + 2.6, 1.4, HP.new(L=.57), z=8, seed=y_, rough=.3)      # 长梯子是三截接起来的
    rr = np.random.default_rng(5); x = -170
    deck(S, lambda x: 0 * x + 180., -170, 0, 9, 9, 25); S.light(gain=.9, T=12); return S.paint()
def mound(S):                                           # 台地剩下的一根土墩：硬层是帽子，软层被风掏进去
    X, Y = S.X, S.Y; cx = -1866; g = gd(cx); P = [(316, 10), (320, 19), (326, 23), (333, 22), (337, 15), (350, 12.5), (362, 14), (371, 18), (374, 21), (380, 20), (384, 17), (394, 21), (404, 29), (416, 42)]; w = np.interp(Y, *zip(*P)); sh = 3 * wave(Y, 41, 601) - 2; wl = w + 1.6 * wave(Y, 7, 602) + .8 * wave(Y, 3, 603); wr = w * .92 + 1.8 * wave(Y, 8, 604) + .8 * wave(Y, 3, 605) + 5 * sm(385, 412, Y); u = X - cx - sh; m = (u > -wl) & (u < wr) & (Y > 316 + 2.4 * wave(X, 9, 606) + .02 * u * u) & (Y < g + 4); q = np.where(u < 0, u / wl, u / wr); z = 26 * np.sqrt(np.clip(1 - q * q, 0, 1)) + 1.4 * wn(X, Y, 15, 9, 607) + .7 * fnoise(X, Y, 6, 5, 608); L = lambda y0: y0 + .06 * u + 1.2 * wave(X, 13, 609)
    for y0, M in ((0, Mat(.640, .046, 48, .5, (15, 6))), (319, Mat(.690, .038, 56, .5, (17, 5))), (335, Mat(.610, .054, 40, .5, (13, 7))), (371, Mat(.700, .030, 66, .4, (15, 4))), (380, Mat(.600, .050, 42, .5, (15, 7)))): S.put(z, m & (Y > L(y0)), M, over=True)
    S.dig(m & (np.mod(Y + 1.6 * wave(X, 11, 611) + .06 * u, 5.4) < 1) & (bnoise(X, Y, 13, 5, 612) > .0) & (Y > 338), 1.1); [S.dig(m & (np.abs(X - cx - x - 1.3 * wave(Y, 9, i)) < 1) & (Y > a) & (Y < b), 2.4) for i, (x, a, b) in enumerate(((7, 319, 345), (-9, 337, 360), (11, 372, 394)))]
    for i, (dx, r_, k) in enumerate(((40, 8, 0), (52, 4.4, .2), (-42, 6, -.1), (31, 5, .1), (63, 2.6, 0), (-52, 3, .2))): S.dome(cx + dx, gd(cx + dx) + 1, r_, r_ * .72, 5, Mat(.665, .038, 54, .4, (9, 5)), z=14, k=k, seed=i, rough=.45)
    S.grass(cx - 4, 318, 7, 8, DRYG.new(L=.67, C=.05), 2, z=20); S.grass(cx + 24, g + 1, 8, 8, DRYG.new(L=.67, C=.05), 3, z=24); S.light(gain=.72, T=14); im = S.paint(1.2 * np.clip(1 - (g - Y) / 24, 0, 1) * S.dark); im[S.Y > np.broadcast_to(ground(X[0]), X.shape) + 3] = 0; return im
# ---------------------------------------------------------------- 土坑、瓜地
def melon(S):
    X, Y = S.X, S.Y; line = lambda x: np.interp(x, [3100, 3116, 3758, 3768], [401, 398, 398, 406.1])
    for i, (x, w) in enumerate(((3218, 5.6), (3382, 7), (3522, 7.5), (3662, 6))):
        f = gd(x) + 4; S.rod(x - 1, 400, x + 1, f, w, POST.new(L=.55), z=5, seed=i + 120, w1=w + 1.6, wob=.9); S.dome(x, 403, w * 1.5, 2.6, 3, POST.new(L=.58), z=6)
        for q in range(432 + i * 9, int(f) - 18, 74): S.slab(x - w * .75, q, x + w * .8, q + 3.2, 1.4, HP.new(L=.57), z=8 + w * .4, seed=q, rough=.3)
        S.rod(x + 2, 436 + i * 5, x + (19 if i % 2 else -17), 402, 3, DARK, z=3, seed=i + 130)
    deck(S, line, 3100, 3768, 11, 26, 58, 4.2, z=12)
    for x in (3291, 3452, 3611): S.slab(x - 7, 402, x + 8, 404.6, 2, WD.new(L=.58), z=8, seed=x)      # 板子接头底下垫的短木
    # 高脚瓜棚：草顶是一把一把草压上去的，檐口参差
    for i, (x, a, b, w) in enumerate(((3842, 294, 330, 3.6), (3920, 293, 330, 3.6), (3846, 330, gd(3846) + 4, 5.4), (3908, 330, gd(3908) + 4, 5.4), (3877, 332, gd(3877) + 4, 3.8))): S.rod(x + (.6, -.6, .4, 1, -2)[i], a, x, b, w, POST.new(L=.555 if i != 4 else .50), z=(6, 6, 6, 6, 2)[i], seed=i + 140, w1=w + (.8 if i > 1 else 0), wob=.5)
    S.rod(3848, 372, 3877, 336, 2.8, DARK, z=4, seed=150); S.rod(3906, 380, 3880, 338, 2.8, DARK, z=4, seed=151)
    m = (X > 3841) & (X < 3866 + 1.4 * wave(Y, 9, 152)) & (Y > 297) & (Y < 324 + 1.6 * wave(X, 6, 153)); S.put(4 + 1.1 * wave(X, 6, 154), m, LINEN.new(L=.70, C=.036, h=66), -.4, over=True); S.stain(m & (np.mod(X - 3841, 8) < 2), MUST.new(L=.60, C=.05), -.2)      # 挡风的旧床单
    S.rod(3896, 297, 3896, 303, 1.2, HP, z=5, grain=False); S.dome(3896, 306, 3, 3.6, 3, T_BURN.new(L=.58), z=5)
    S.slab(3834, 332, 3934, 336, 4, POST.new(L=.51), z=5, seed=155, rough=.6); deck(S, lambda x: 0 * x + 328., 3830, 3938, 12, 9, 19, 4.4, z=11)
    r = np.random.default_rng(14); cx = 3883
    for j in range(5):                                  # 一层压一层，从檐口往屋脊铺
        y1 = 299.5 - j * 6.6; hw = 59 - j * 10.6; x = cx - hw
        while x < cx + hw: w = r.uniform(3, 6.4); L_ = r.uniform(9, 13); d = (x - cx) / 59; S.rod(x + r.uniform(-1, 1) - d * 5, y1 - L_, x + d * 3 + r.uniform(-1, 1), y1 + r.uniform(-2.2, 2.4), w, STRAW_.new(L=.685 + .012 * j + r.normal() * .016, C=.058, h=78 + r.uniform(-6, 5)), z=10 + j * 1.6 + r.uniform(0, .8), w1=w * .7, k=r.uniform(-.5, .4), seed=int(x * 3) + j, grain=False); x += w * .62
    S.rod(3866, 268.6, 3900, 268, 5, STRAW_.new(L=.70, C=.05), z=20, seed=3, grain=False); [S.rod(x, 264, x + 2, 274, 1.8, WD.new(L=.58), z=22, grain=False) for x in (3872, 3893)]
    yb = sf(3930) - .4; y = 334.; [S.rod(a, 322, a, yb, 2.6, POST.new(L=.60), z=14, k=.1, seed=int(a), wob=.3) for a in (3925.5, 3935)]
    while y < yb - 3: S.rod(3925, y, 3936, y + r.uniform(-.6, .6), 2.2, POST.new(L=.62), z=15, k=.2, seed=int(y)); y += r.uniform(7.4, 8.8)
    vines(S, 3782, 4040); S.light(gain=.88, T=12); return S.paint(1.4 * np.clip(1 - (np.broadcast_to(ground(X[0]), X.shape) - Y) / 24, 0, 1) * S.dark)
def vines(S, x0, x1):                                   # 瓜藤贴着地爬：一窝一窝，叶子大小不一，藤中间连着
    r = np.random.default_rng(23)
    for cx, n, w in ((3803, 11, 15), (3832, 6, 8), (3868, 9, 13), (3956, 13, 17), (3990, 7, 9), (4019, 12, 15)):
        S.rope([(cx - w * 1.3, gd(cx) - 1), (cx - w * .3, gd(cx) - 4), (cx + w * .5, gd(cx) - 3), (cx + w * 1.5, gd(cx) - .5)], z=5, w=1.6, mat=GR.new(L=.50, C=.05, h=112))
        for _ in range(n): x = cx + r.normal() * w * .6; y = gd(x) - abs(r.normal()) * 4.5 - 1.5; q = r.uniform(2.4, 5); S.dome(x, y, q, q * .68, 2, Mat(.565 + r.normal() * .03, .060, 116 + r.uniform(-9, 9), 0), z=7 + r.uniform(0, 3), k=r.uniform(-.5, .5), seed=int(x), rough=.45)
        for _ in range(2): x = cx + r.normal() * w * .5; S.dome(x, gd(x) - 6 - r.uniform(0, 3), 1.6, 1.4, 2, Mat(.80, .10, 88, 0), z=13)
    for x, w, h in ((3812, 7, 5), (3999, 5.5, 4.2)): m = np.hypot((S.X - x) / w, (S.Y - gd(x) + h) / h) < 1; S.put(12 + 5 * np.sqrt(np.clip(1 - ((S.X - x) / w) ** 2 - ((S.Y - gd(x) + h) / h) ** 2, 0, 1)), m, Mat(.60, .055, 124, 0), 0, over=True); S.stain(m & (np.mod((S.X - x) / np.sqrt(np.clip(1 - ((S.Y - gd(x) + h) / h) ** 2, .1, 1)) + 20, 3.6) < 1.2), Mat(.50, .055, 134, 0), 0)
def hillthings(S):                                      # 坡顶赶鸟的杆子，碎瓦坡上老的几层长的草
    X, Y = S.X, S.Y
    for i, (x, h, lean) in enumerate(((2478, 38, 3), (2508, 46, -2), (2551, 33, 5))): S.rod(x + lean, gd(x) - h, x, gd(x) + 4, 2.4, POST.new(L=.58), z=6, seed=i + 160, wob=.6); cloth(S, x + lean + 1, gd(x) - h + 1, (17, 12, 20)[i], (5, 7, 4)[i], (LINEN.new(L=.80, C=.02), Mat(.63, .08, 30, .3, (5, 4)), MUST.new(L=.72))[i], 170 + i * 5, .4)
    S.rope([(2481, gd(2478) - 36), (2494, gd(2494) - 34), (2506, gd(2508) - 44)], z=9, w=1.2, mat=HP)
    S.light(gain=.9, T=10); return S.paint()
# ---------------------------------------------------------------- 两头
def slump(S):                                           # 西头：半片土崖塌下来，大块的土疙瘩滚在脚下
    X, Y = S.X, S.Y; e = -1972 - 58 * sm(232, 412, 412 - (Y - 232)) + 5 * wave(Y, 31, 701) + 2 * wave(Y, 9, 702); e = np.interp(Y, [236, 262, 300, 340, 372, 400, 416], [-2034, -2022, -2012, -2006, -1996, -1984, -1970]) + 4 * wave(Y, 23, 701) + 1.8 * wave(Y, 7, 702); m = (X < e) & (Y > 238 + 5 * wave(X, 17, 703) + 1.6 * wave(X, 6, 704)) & (Y < 418); ed = np.clip((e - X) / 26, 0, 1); z = 20 * np.sqrt(np.clip(1 - (1 - ed) ** 2, 0, 1)) + 2 * wn(X, Y, 23, 19, 705) + .8 * fnoise(X, Y, 7, 6, 706)
    for y0, M in ((0, Mat(.615, .048, 47, .5, (17, 7))), (262, Mat(.670, .040, 54, .5, (19, 5))), (279, Mat(.600, .052, 42, .5, (15, 9))), (352, Mat(.690, .032, 64, .5, (15, 4))), (362, Mat(.585, .050, 42, .5, (17, 7)))): S.put(z, m & (Y > y0 + 1.6 * wave(X, 13, 707) + .10 * (X + 2010)), M, over=True)
    for i, (x, a, b) in enumerate(((-2030, 270, 340), (-2042, 290, 372), (-2014, 330, 392))): S.dig(m & (np.abs(X - x - 2 * wave(Y, 15, 710 + i)) < 1.4), 3)
    r = np.random.default_rng(71)
    for i, (x, y, w, h) in enumerate(((-1996, 398, 19, 15), (-2022, 402, 16, 12), (-1978, 408, 10, 8), (-2008, 384, 12, 9), (-2042, 396, 15, 13), (-1988, 411, 7, 5), (-1968, 412, 4.4, 3.4), (-2030, 380, 8, 6))): S.poly([(x + w * math.cos(a) * r.uniform(.78, 1.05), y + h * math.sin(a) * r.uniform(.78, 1.05)) for a in np.arange(.3, 6.4, .9)], 20 + i % 4 + (Y - y + h) * .16 - (X - x) * .06, Mat(.625 + .03 * (i % 3), .044, 44 + 5 * (i % 3), .5, (7, 6)), (-.2, .2, 0)[i % 3])
    S.hang(-2046, 243, 14, 10, GR.new(L=.56, C=.05, h=102), 3, z=24); S.hang(-2036, 242, 8, 7, DRYG.new(L=.66), 4, z=24); S.grass(-1983, 402, 8, 7, DRYG.new(L=.67, C=.05), 5, z=28)
    S.light(gain=.75, T=16); return S.paint(1.4 * np.clip(1 - (411 - Y) / 30, 0, 1) * S.dark)
def bales(S):                                           # 东头：码得比人高的草捆，盖了半截旧席子，一捆散了
    X, Y = S.X, S.Y; r = np.random.default_rng(81); g = gd(4090); rows = [(4056, 4), (4060, 4), (4068, 3), (4082, 2)]
    for j, (x0, n) in enumerate(rows):
        x = x0 + r.uniform(-1, 1); y1 = g + 2 - j * 21.4
        for i in range(n):
            w = r.uniform(23, 29); M = STRAW_.new(L=.685 + r.normal() * .016, C=.062, h=78 + r.uniform(-5, 4), tex=lambda u, v, s: .8 * wave(v + 1.2 * wave(u, 11, s), 1.7, s) + .3 * wave(u, 5, s + 1)); S.slab(x - 1, y1 - 22.5, x + w + 1, y1 + 1, 6 + 3 * r.uniform(), M, z=5 + r.uniform(0, 3), k=r.uniform(-.4, .3), seed=j * 9 + i, rough=1.6, bev=4.5)
            for q in ((.3, .74) if r.uniform() < .7 else (.5,)): S.rod(x + w * q, y1 - 20, x + w * q + r.uniform(-1.4, 1.4), y1 - 1.5, 1.2, HP.new(L=.60), z=14, grain=False)
            for _ in range(5): a = x + r.uniform(0, w); b_ = y1 - r.uniform(1, 20); S.rod(a, b_, a + r.uniform(4, 8), b_ + r.uniform(-2, 2), 1.3, M.new(L=M.L + r.uniform(-.05, .06), tex=None), z=13.5, grain=False)
            x += w
    m = (X > 4075 + 1.4 * wave(Y, 7, 82) + .12 * (g - 60 - Y)) & (X < 4150) & (Y > g - 87 + 1.6 * wave(X, 23, 85) + 6 * sm(4090, 4076, X)) & (Y < g - 60 + 3 * wave(X, 11, 83) + 11 * bumpx(X, 4096, 4122, 9) - 7 * sm(4118, 4140, X)); S.put(17 + 2.4 * wave(X + .25 * Y, 9, 84), m, HEMP.new(L=.62, C=.034, h=70), -.1, over=True)
    for i in range(36): x = r.normal(4054, 7); y = g + 1 - abs(r.normal()) * 4 * max(0, 1 - abs(x - 4054) / 18); a = r.uniform(-.5, .5); S.rod(x - 5 * math.cos(a), y - 5 * math.sin(a), x + 5 * math.cos(a), y + 5 * math.sin(a), 1.5, STRAW_.new(L=.69 + r.normal() * .03, C=.06), z=12 + i * .05, grain=False)
    S.light(gain=.85, T=14); return S.paint(1.4 * np.clip(1 - (g - Y) / 26, 0, 1) * S.dark)
# ---------------------------------------------------------------- 前景：两头各空 20 像素，暗、少细节
def fronts():
    G1, G2, R1 = Mat(.47, .056, 104, 0, lo=-2), Mat(.52, .056, 92, 0, lo=-2), Mat(.50, .050, 98, 0, lo=-2); C1, C2 = Mat(.445, .046, 38, .3, (5, 7), lo=-3), Mat(.475, .040, 50, .3, (5, 7), lo=-3)
    def run(name, W, H, base, gr, pots, extra=None):
        S = Relief(0, base - 46, W, 48, base=base); X, Y = S.X, S.Y
        for x, h, n, s_ in gr: [S.grass(x + d, base + 1, h * k, n + 2, G1 if (s_ + d) % 2 else G2, s_ + abs(d), z=2) for d, k in ((0, 1), (4, .72), (-5, .55))]
        for cx, prof, h, M in pots: t = np.clip((base + 1 - Y) / h, 0, 1); w = np.interp(t, np.linspace(0, 1, len(prof)), prof); m = (np.abs(X - cx) < w) & (Y > base + 1 - h); S.put(2 + .8 * np.sqrt(np.clip(w * w - (X - cx) ** 2, 0, None)), m, M); S.stain(m & (Y < base + 1 - h + 2.4), None, .9); S.stain(m & (Y > base + 1 - h + 2.4) & (Y < base + 1 - h + 4), None, -1.)
        if extra: extra(S, base)
        S.light(gain=.8, amb=-.4, T=8); im = Image.new('RGBA', (W, H)); im.alpha_composite(Image.fromarray(S.paint()), (0, base - 46)); d = np.array(im); d[:, :20] = 0; d[:, -20:] = 0; return Image.fromarray(d)
    def ex(S, b):
        for x, w, h in ((742, 21, 12), (766, 11, 7), (1246, 14, 8)): S.dome(x, b + 1, w, h, 5, Mat(.45, .040, 40, .4, (9, 6), lo=-3), z=2, seed=x, rough=.4)
        for x0 in (1980, 1998, 2196): [reedf(S, x0 + d, b + 2, h, i + x0) for i, (d, h) in enumerate(((-9, 24), (-4, 34), (1, 40), (6, 29), (11, 20)))]
    def reedf(S, x, y, h, s): r = np.random.default_rng(s); a = r.uniform(-.08, .16); S.rod(x, y, x + a * h, y - h, 1.8, R1, z=3, grain=False, seed=s); S.rod(x + a * h, y - h, x + a * h * 1.2, y - h - 6, 3, Mat(.50, .045, 74, 0, lo=-2), z=4, w1=1.6, grain=False, seed=s); S.rod(x + a * h * .5, y - h * .5, x + a * h * .5 + 6, y - h * .72, 1.7, R1, z=4, w1=1, grain=False, seed=s)
    def ex2(S, b):
        r = np.random.default_rng(91)
        for cx in (905, 1068): [S.dome(cx + r.normal() * 13, b - abs(r.normal()) * 6, q, q * .66, 2, Mat(.475 + r.normal() * .02, .054, 118, 0, lo=-2), z=3 + r.uniform(0, 3), k=r.uniform(-.4, .4), seed=i, rough=.4) for i, q in enumerate(r.uniform(4, 8, 13))]
        for x, w, h in ((330, 17, 9), (352, 9, 5)): S.dome(x, b + 1, w, h, 5, Mat(.45, .040, 40, .4, (9, 6), lo=-3), z=2, seed=x, rough=.4)
    run('西', 2450, 680, 472, ((118, 17, 7, 1), (133, 11, 6, 2), (702, 19, 8, 3), (1262, 13, 6, 4), (1640, 23, 9, 5), (1657, 15, 7, 6), (1962, 20, 9, 7), (2208, 22, 9, 8), (2380, 16, 7, 9)), ((1500, [15, 17, 13, 12, 14.5], 22, C1),), ex).save(LY / 'front_西.png')
    run('坑', 1175, 560, 253, ((64, 20, 8, 1), (80, 12, 6, 2), (560, 15, 7, 3), (930, 21, 9, 4), (1090, 17, 8, 5)), ((612, [10, 13, 13.5], 14, C2),), ex2).save(LY / 'front_坑.png')
def do(k):
    if k == '西': S = Relief(-1960, 280, 1960, 300, base=402); a = Image.fromarray(west(S)); sh, at = S.ship; b = Image.new('RGBA', a.size); b.alpha_composite(sh, (at[0] + 1960, at[1] - 280)); b.alpha_composite(a); save_layer(b, -1960, 280, 'lower_西')
    if k == '架': save_layer(crane(Relief(-200, 120, 200, 450, base=402)), -200, 120, 'upper_西')
    if k == '墩': save_layer(mound(Relief(-1960, 296, 200, 130, base=402)), -1960, 296, 'cliff_墩')
    if k == '瓜': save_layer(melon(Relief(3100, 240, 940, 520, base=402)), 3100, 240, 'lower_坑')
    if k == '坡物': save_layer(hillthings(Relief(2420, 60, 180, 110, base=150)), 2420, 60, 'lower_坡物')
    if k == '两头': save_layer(slump(Relief(-2060, 220, 110, 200, base=402)), -2060, 220, 'lower_西头'); save_layer(bales(Relief(4040, 300, 110, 125, base=402)), 4040, 300, 'lower_东头')
    if k == '前': fronts()
if __name__ == '__main__': [do(a) for a in sys.argv[1:]]
