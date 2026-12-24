"""照定稿试画：镇西一段（飞船、装车台）、上街的崖面、旧土洞东头。试三屏.py 西 | 崖 | 洞 [--存 编号]
图存到草稿区 t_<名字>.png（4 倍）和 t_<名字>_1.png；镜头和游戏里一样，脚底在屏幕 y 203。"""
from 新土 import *; from 剖面二 import jar
SC = Path('/private/tmp/claude-501/s/078176767025/scratchpad'); KEY = CLOUD / 'art/sand_town/定调一屏/分层/定稿'; rgba = lambda p: np.array(Image.open(p).convert('RGBA'))
BONE = Mat(.82, .050, 72, .2, (5, 3)); WOODD = Mat(.60, .062, 44, .3, (9, 3)); STN = Mat(.66, .050, 48, .3, (7, 5)); CLAYJ = Mat(.66, .100, 42, .3, (6, 4)); ROOT = Mat(.52, .055, 36, .3, (9, 3))
def over(im, a, x, y, add=False):                       # 贴到 270×480 的屏幕上
    h, w = im.shape[:2]; x, y = int(x), int(y); p, q, r, s = max(x, 0), max(y, 0), min(x + a.shape[1], w), min(y + a.shape[0], h)
    if r <= p or s <= q: return
    c = a[q - y:s - y, p - x:r - x]; m = c[..., 3] > 127; v = im[q:s, p:r]; v[m] = np.minimum(255, v[m].astype(int) + c[m][:, :3]) if add else c[m][:, :3]
def octo_at(im, sx, sy): over(im, rgba(KEY / '章鱼_逆光.png'), sx - 48, sy - 60)
def rootline(S, x, y, L_, a, w, seed, z=6, M=ROOT):     # 一条根，边走边弯边变细，旁边带细须
    r = np.random.default_rng(seed); n = max(4, int(L_ / 9)); px, py = x, y
    for i in range(n):
        a += r.uniform(-.34, .34) + .10 * (math.pi / 2 - a); qx, qy = px + L_ / n * math.cos(a), py + L_ / n * math.sin(a); S.rod(px, py, qx, qy, w * (1 - i / n) + 1., M, z=z, w1=w * (1 - (i + 1) / n) + 1., seed=seed + i, grain=False)
        if i > 0 and r.uniform() < .6: b = a + r.choice([-1, 1]) * r.uniform(.6, 1.2); q = L_ * r.uniform(.12, .26); S.rod(qx, qy, qx + q * math.cos(b), qy + abs(q * math.sin(b)), 1.6, M, z=z - 1, w1=1, grain=False)
        px, py = qx, qy
    return px, py
# ================================================================ 镇西：飞船 → 车马店
WX0, WW = -1820, 990
def west():
    B = Board(WX0, 340, WW, 150); xs = B.xs; g = ground(xs + .5)
    lip = lipline(xs, [(-1830, 96), (-1712, 92), (-1680, 60), (-1650, 30), (-1600, 17), (-1560, 15), (-1500, 19), (-1462, 27), (-1420, 22), (-1384, 14), (-1330, 11), (-1290, 12), (-1258, 20), (-1236, 34), (-1218, 18), (-1180, 12), (-1140, 15), (-1118, 27), (-1096, 20), (-1050, 17), (-1026, 34), (-1004, 74), (-960, 92), (-930, 70), (-908, 30), (-890, 15), (-820, 12)])
    fm, dp = bank(B, g, lip, v0=.60, fall=.0072, gl=((-1666, 430, 520, 3, 17, 7), (-1476, 426, 520, 2, 12, 6), (-1392, 424, 520, 2, 9, 5), (-1226, 432, 520, 3, 14, 7), (-1112, 430, 520, 2, 11, 5)))
    X, Y = B.X, B.Y; D = Y - g[None]; lit = lambda S: (wave(S.X, 9, 160) > -.35)
    # 从前的湖：盐结成的一层白，干裂的泥
    salt = lambda x: 428 + 2.4 * wave(x, 71, 911) + 1.1 * wave(x, 17, 912); z = fm & (X < -1250) & (np.abs(Y - salt(X)) < 1.7 + 1.3 * wave(X, 23, 913)); B.idx(z, .66 + .16 * wave(X, 13, 914) - .004 * (Y - salt(X)), G); z2 = fm & (X < -1250) & (Y > salt(X) + 1.2) & (Y < salt(X) + 3.6); shade(B, z2, .22)
    return B, fm, dp, lit
def west_things(B, fm, dp, lit):
    X, Y = B.X, B.Y; am = lambda S: .10 - .0022 * np.maximum(S.Y - 430, 0) - .02
    def fish(S):                                        # 大鱼：最后一洼水里的
        fx, fy = -1596., 441.; P = [(fx + 10 * i, fy + 2.6 * math.sin(i * .8 + .4)) for i in range(10)]; [S.rod(*a, *b, 3 - .12 * i, BONE, z=8, grain=False) for i, (a, b) in enumerate(zip(P, P[1:]))]
        for i in range(15): u = .8 + i * .5; x, y = fx + 10 * u, fy + 2.6 * math.sin(u * .8 + .4); h = 14.5 * math.sin(math.pi * min(1, (u + 1.7) / 10.2)); [S.rod(x, y, x + 4.4, y + s * h, 1.25, BONE, z=7, k=-.4 * (s > 0), grain=False) for s in (-1, 1)]
        S.poly([(fx - 25, fy + 4), (fx - 17, fy - 7), (fx - 4, fy - 12), (fx + 4, fy - 7), (fx + 3, fy + 5), (fx - 4, fy + 9), (fx - 11, fy + 7), (fx - 23, fy + 9), (fx - 13, fy + 3)], 9, BONE, .1, over=True); S.dome(fx - 6, fy - 2, 10, 9, 3, BONE, z=8.2); q = np.hypot(S.X - fx + 10, S.Y - fy + 3) < 2.7; S.I[q] = -1; tx, ty = P[-1]; [S.rod(tx, ty, tx + 15, ty + s, 1.4, BONE, z=8, grain=False) for s in (-13, -8, -2, 6, 11)]
    q = np.hypot((X + 1606), (Y - 438)) < 3; relic(B, fish, base=.56, up=.30, rim=lit, dark=.30); B.put(q, G[2])
    def boat(S):                                        # 没来得及拖走的小船
        H_ = [(-1378, 424), (-1368, 443), (-1346, 455), (-1312, 458), (-1284, 451), (-1268, 435), (-1259, 416)]
        for i, t in enumerate(np.linspace(.10, .90, 8)): x = -1378 + 119 * t; yb = float(np.interp(x, *zip(*H_))); yt = float(np.interp(x, [-1378, -1340, -1300, -1274, -1259], [424, 431, 432, 423, 416])) - (4 if i % 3 else -5); S.rod(x, yb, x + (-4 + 8 * t), yt, 2.8, WOODD.new(L=.52), z=6, seed=i)
        for k, d in ((0, 0), (1, -5.5), (2, -10.5)): [S.rod(a[0], a[1] + d, b[0], b[1] + d, 4.6 - k * .5, WOODD.new(L=.60 - .03 * k), z=10 - 1.6 * k, seed=int(-a[0]) + k) for a, b in zip(H_, H_[1:]) if not (k and a[0] < -1366) and not (k == 2 and -1350 < a[0] < -1300)]
        S.rod(-1260, 420, -1253, 404 + 2, 5, WOODD, z=11, seed=4)
    sand = (X > -1372) & (X < -1264) & (Y > 437 + 3 * wave(X, 29, 170)) & (Y < np.interp(X, [-1378, -1368, -1346, -1312, -1284, -1268, -1259], [424, 443, 455, 458, 451, 435, 416])); shade(B, fm & sand, .30); relic(B, boat, base=.40, up=.36, rim=lit)
    # 枯树的根：比别处都深，扎到干泥里
    tr = lambda S: [rootline(S, x, y, L_, a, w, s, z) for x, y, L_, a, w, s, z in ((-1424, 424, 62, 1.45, 8, 1, 8), (-1432, 424, 52, 2.2, 5.5, 2, 7), (-1412, 424, 56, .95, 5.5, 3, 7), (-1445, 424, 34, 2.6, 4, 7, 6), (-1400, 423, 30, .5, 4, 5, 6))]
    relic(B, tr, base=.34, up=.30, rim=lambda S: (wave(S.X, 5, 161) > .1) & (S.Y < 440), clip=fm)
    # 装车台：摔坏的新罐子扫进一个坑
    r = np.random.default_rng(42); u = np.abs(X + 1176 - 1.5 * wave(Y, 13, 942)) / 40; pit_ = fm & (u < 1) & (Y < 420 + 44 * np.clip(1 - u ** 3, 0, 1) + 1.4 * wave(X, 9, 943)); B.idx(pit_, .13 + .05 * fb(X, Y, 15, 6, 944) + .05 * (u > .88), G)
    def crocks(S):
        yb = lambda x: 416 + 44 * max(0, 1 - (abs(x + 1176) / 40) ** 3)
        for i in range(84):
            x = -1176 + r.uniform(-37, 37); y = yb(x) - r.uniform(0, 1) ** 1.2 * (yb(x) - 424) - 1.5; w = r.uniform(2.6, 7); an = r.normal() * .45; c_, s_ = math.cos(an), math.sin(an); h = r.uniform(1.5, 2.6); M = CLAYJ.new(L=.66 + .06 * r.normal(), C=.085 + .03 * r.uniform(), h=r.choice([36, 46, 58, 70])); P = [(-w, -h * .3), (-w * .6, -h), (w * .5, -h * .8), (w, 0), (w * .7, h * .8), (-w * .7, h)]; S.poly([(x + a * c_ - b * s_, y + a * s_ + b * c_) for a, b in P], 4 + .04 * i, M, r.uniform(-1, 1))
        jar(S, -1196, 424, [(0, 5), (2, 5), (4, 4), (10, 9), (18, 10), (26, 6)], CLAYJ, 72, 8, None, None, 1, .5, 2); jar(S, -1158, 421, [(0, 5), (2, 5), (3.6, 4), (10, 9), (17, 9), (24, 5)], CLAYJ.new(L=.72, C=.075, h=62), -118, 9, lambda u_, v_: v_ > 16 + 2.4 * wave(u_, 4, 3), CLAYJ.new(L=.36), 2, .5, 2)
    relic(B, crocks, base=.36, up=.40, rim=lit)
    # 桩子底下垫过三回的石头：台子越压越沉
    def pads(S):
        for j, x in enumerate((-1094, -1046)):
            y = float(surf(np.array(float(x)))) + 14; k = 0
            for q, (ws, h, M) in enumerate((((17, 13), 7, STN.new(L=.76, h=66)), ((11, 16), 8, STN.new(L=.62, C=.080, h=34)), ((19, 9), 9, STN.new(L=.70, C=.050, h=54)))):      # 三回垫的，石头三个颜色
                a_ = x - sum(ws) / 2 + (-2, 3, -1)[(q + j) % 3]
                for w in ws[::1 if j else -1]: S.dome(a_ + w / 2 - .5, y + h / 2 + (w % 3) * .5, w / 2 + .3, h / 2 + .5, 3.6, M, z=7, k=float(np.random.default_rng(k + j).normal() * .5), seed=k + 7 * j, rough=.16, sq=2.8); a_ += w; k += 1
                y += h + .6
    for x in (-1094, -1046): e = np.hypot((X - x) / 27, (D_(B) - 27) / 20) + .15 * bn(X, Y, 9, 6, 171); shade(B, fm & (e < 1), .22); shade(B, fm & (e < .82), .18)
    relic(B, pads, base=.36, up=.42, rim=lit)
    # 车马店：石头地基压断了老路
    def base_(S):
        for j in range(3):
            x = -899. + 3 * (j % 2)
            while x < -826: w = float(np.random.default_rng(int(-x) * 7 + j).choice([9, 14, 20, 27]) + 1.3 * j); y = float(surf(np.array(x))) + 10 + 9.5 * j; S.dome(x + w / 2, y + 4.6, w / 2 - .2, 4.9, 3.6, STN.new(L=.70 - .03 * j, h=(48, 60, 36)[int(-x) % 3]), z=8, k=float(np.random.default_rng(int(-x)).normal() * .5), seed=int(-x) + j, rough=.13, sq=3.2); x += w
    relic(B, base_, base=.36, up=.42, rim=lit)
def D_(B): return B.Y - ground(B.xs + .5)[None]
def drape(B, fm, dp, seed=5, n=60):                     # 断口上挂着的草根、掉下去的土块
    r = np.random.default_rng(seed); X, Y = B.X, B.Y
    for _ in range(n):
        i = int(r.integers(0, B.w)); c = np.nonzero(fm[:, i])[0]
        if len(c) and dp[c[0], i] < 2: y = c[0]; h = int(r.uniform(2, 8)); x = i + 0.; [B.a.__setitem__((min(y + j, B.h - 1), int(np.clip(x + .25 * j * r.choice([-1, 0, 1]), 0, B.w - 1))), (*G[3], 255)) for j in range(h)]
def west_screen(cx, cy=202, sh=()):                            # 天和远处用定稿的分层，上移 21（定稿脚底在 224，游戏里在 203）
    im = np.zeros((270, 480, 3), np.uint8); dx = cx + 1810; info = json.loads((KEY / '层.json').read_text())
    for q in info:
        if q['文件'].startswith(('6', '7')): continue
        a = rgba(KEY / q['文件']); x = round(q['速度'] * (480 + dx)); over(im, a[:, x:x + 480], 0, -21, q['叠亮']); 
    over(im, WB.a, WB.x0 - cx, WB.y0 - cy); [over(im, a, WB.x0 - cx, WB.y0 - cy) for a in sh]; t = rgba(KEY / '6_主层_没有章鱼.png'); o = rgba(KEY / '主层_东西.png'); t[o[..., 3] < 128] = 0; over(im, t[:, 480 + dx:480 + dx + 480], 0, -21); return im
def report(n, im, cave=False):
    L = KG.lum(im); lab = KG.rgb2lab(im); C = np.hypot(lab[..., 1], lab[..., 2]); hue = np.degrees(np.arctan2(lab[..., 2], lab[..., 1])) % 360; print(n, '最暗5/中/亮5', np.percentile(L, [5, 50, 95]).round().astype(int).tolist(), '暗<45 %d%%' % round((L < 45).mean() * 100), '亮>220 %d%%' % round((L > 220).mean() * 100), '彩度 %.3f %.3f' % tuple(np.percentile(C, [50, 95])), '冷 %.1f%%' % (((hue > 110) & (hue < 330) & (C > .02)).mean() * 100))
def out(n, im): report(n, im); i = Image.fromarray(im); i.save(SC / f't_{n}_1.png'); i.resize((1920, 1080), 0).save(SC / f't_{n}.png')
# ================================================================ 上街的崖面
import 定稿 as DG
CX, CB = 200, -23                                       # 镜头：章鱼脚踩在 y 180
STV = DG.J.lay
def steps_():                                           # 大台阶每级 (x0, x1, y)，和 崖.py 的 bigstairs 一样
    A, B_, C = NODE['大台阶脚'], NODE['大台阶中段'], NODE['大台阶顶']; o = []
    for a, b, n in ((A, B_, 16), (B_, C, 12)): o += [(a[0] + (b[0] - a[0]) * i / n, a[0] + (b[0] - a[0]) * (i + 1) / n, round(a[1] + (b[1] - a[1]) * (i + .5) / n)) for i in range(n)]
    return o
def cliff(x0=196, x1=700):
    B = Board(x0, 176, x1 - x0, 230); X, Y = B.X, B.Y; edge = 180 + np.round(.6 * wave(B.xs, 31, 180)); m = (Y >= 180) & (Y < 403); d = Y - 180
    v0 = .60 - .0024 * np.clip(d, 0, 110) + .13 * np.exp(-(402 - Y) / 26.) + .05 * wave(X, 160, 181) - .30 * np.exp(-d / 3.2)
    G_ = ((236, 205, 398, 3, 15, 8), (352, 214, 330, 2, 8, 5), (420, 190, 402, 3, 19, 10), (662, 200, 300, 2, 7, 5))
    face(B, m, v0, gl=G_, dark=.19, warm=1.15, rough=1.2, rib=.17)
    # 面铺的烟囱贴着崖往上走，油烟把崖熏黑了一条，一直熏到上街的沿上
    c = 388 + 6 * wave(Y, 61, 182) + 2 * wave(Y, 17, 183); w = 5 + 15 * sm(320, 184, Y) + 3 * wave(Y, 23, 184); q = np.abs(X - c) / w + .55 * bn(X, Y, 10, 13, 185) + .3 * bn(X, Y, 4, 6, 186); so = m & (Y < 344 + 9 * wave(X, 5, 188)); shade(B, so & (q < 1.2), .14); shade(B, so & (q < .7), .16)
    # 大台阶：下半截夯土，上半截拿烧坏的匣钵和缸垒的
    old = rgba(LAND / 'cliff.png'); st = steps_(); top = np.interp(B.xs, [s[0] for s in st] + [st[-1][1]], [s[2] for s in st] + [st[-1][2]]); ty = np.full(B.w, 999.)
    for a, b, y in st: ty[(B.xs >= round(a)) & (B.xs < round(b))] = y
    body = (Y >= ty[None]) & (Y < 402) & (X < 684); im = np.zeros((B.h, B.w, 4), np.uint8); im[:] = old[176:406, x0:x1]; im[~body] = 0; k = np.where(X > 592, .0, .0); L = backlit(im, 230, bounce=.9, rim=False, base=.175, reach=150); B.paste(L, x0, 176); shade(B, body, .22 * sm(612, 572, X) * sm(402, 300, Y) + .06 * bn(X, Y, 33, 9, 191).clip(0, 1))
    tread = body & (Y < ty[None] + 2); n = wave(X, 13, 186); B.put(tread & (Y < ty[None] + 1) & (n > -.55), RIM2); B.put(tread & (Y < ty[None] + 1) & (n > .25), RIM); sl = np.interp(X, [440, 684], [402, 182]) - Y; sd = m & ~body & (X > 440) & (X < 684); e = 11 + 8 * bn(X, Y, 23, 15, 187) + 4 * bn(X, Y, 7, 6, 189); shade(B, sd & (sl < e), .17); shade(B, sd & (sl < e * .45), .14)
    # 草席：晾在街沿上，太阳从背后透过来一点
    u, v = X - 297 - .8 * wave(Y, 17, 192), Y - 181; z = (u >= 0) & (u < 35 - (v > 9) * 1.) & (v >= 0) & (v < 46 + 2 * wave(X, 5, 193) + 1.5 * (np.mod(X, 3) < 1)); shade(B, m & (u > -3) & (u < 38) & (v < 54) & (v >= 0) & ~z, .22)
    s_ = np.floor(u / 5.8); t = .70 + .05 * (cellrand(s_, 1, 194) - .5) - .0022 * v + .035 * (np.mod(np.floor(v / 2) + s_, 2) - .5) + .05 * wave(X * 1.2, 11, 195) - .11 * (np.mod(u, 5.8) < 1) - .13 * ((np.abs(v - 7) < .6) | (np.abs(v - 38) < .6)); STRW = KG.ramp([(.36, .06, 45), (.55, .085, 62), (.72, .085, 76), (.86, .07, 84), (.95, .045, 88)], 12); B.idx(z, t, STRW, 0); B.put(z & (v < 1), RIM)
    for x in (302, 326): B.put((np.abs(X - x) < 1) & (Y >= 180) & (Y < 184), G[4])
    # 崖上干死的草根、塌下来的土块
    ed = [(214, 7), (268, 12), (346, 9), (431, 14), (478, 6)]
    for x, h in ed:
        for i in range(5): r_ = np.random.default_rng(int(x) + i); xx = x + r_.uniform(-6, 6); hh = h * r_.uniform(.5, 1.1); [B.put((np.round(X) == round(xx + 1.6 * math.sin(t * .5 + i))) & (Y == 182 + t), G[3 if t % 5 else 5]) for t in range(int(hh))]
    curb(B, 200, 700); return B
def curb(B, xa, xb):                                    # 街沿：踩亮的一条，扁石头和碎瓦一片挨一片，太阳擦着过来
    r = np.random.default_rng(190); x = xa; X, Y = B.X, B.Y
    while x < xb:
        w = int(r.choice([5, 8, 11, 15, 19])); h = int(r.integers(3, 6)); q = (X >= x) & (X < x + w - 1) & (Y >= 180) & (Y < 180 + h) & ~((Y == 179 + h) & ((X < x + 1) | (X > x + w - 3)))
        if not (296 <= x + w / 2 < 333): t = r.uniform(.40, .58); B.put(q, G[int(t * 19)]); B.put((X >= x) & (X < x + w - (r.uniform() < .35)) & (Y == 180), G[int(r.choice([16, 16, 17, 17, 14]))]); B.put(q & (Y == 181) & (r.uniform() < .6), G[13]); B.put((X >= x) & (X < x + w) & (Y >= 180 + h) & (Y < 181 + h), G[5])
        x += w
def street_screen(B, sh=()):
    C0, U0 = DG.C, DG.UP; ls, _ = DG.town_screen(); im = np.zeros((270, 480, 3), np.uint8)
    for l in ls[:-2]: over(im, l.a[:, :480], 0, -21, getattr(l, 'add', False))
    s = ls[-2].a.copy(); s[224:] = 0; over(im, B.a, B.x0 - CX, B.y0 - CB); [over(im, a, B.x0 - CX, B.y0 - CB) for a in sh]; over(im, backlit(np.array(STV('lower').convert('RGBA')), 420, soft=True, bounce=.5), -CX, -CB); over(im, s, 0, -21); over(im, ls[-1].a, 0, 0); return im
# ================================================================ 旧土洞东头：灰泥越走越厚，追到头就是外面的大坑
HX, HY = 2930, 425; WELL = (3056, 3086)                 # 打下来探泥的井，井口盖着木板
def roof2(x): return cavef(x) - 74 - 52 * bumpx(x, 2985, 3225, 34) + 6 * wave(x, 63, 201) + 3 * wave(x, 21, 202) + 1.7 * wave(x, 8, 203) + .8 * wave(x, 3, 204)
SL = .52                                                # 光柱：每往下 1 往右 .52
def cave():
    B = Board(HX - 20, 395, 540, 310); X, Y = B.X, B.Y; g = ground(B.xs + .5); Gd = np.broadcast_to(g, X.shape); F = np.round(cavef(X)); R = np.maximum(roof2(X), np.where(X > 3119, Gd + 12, 0)); hol = (X < 3298) & (Y >= R) & (Y < F); out_ = (X > 3100) & (Y < Gd) & (Y > 398); q = X - (Y - 401) * SL; xw = q - .0 * Y
    well = (q > WELL[0] + 3 * wave(Y, 15, 210) + 1.3 * wave(Y, 5, 211)) & (q < WELL[1] + 3 * wave(Y, 17, 212) + 1.3 * wave(Y, 4, 213)) & (Y >= 404) & (Y < R + 2) & ~out_; shaft = (q > WELL[0] + 3) & (q < WELL[1] - 2)
    lit = np.exp(-((q - 3071) / 44.) ** 2)          # 靠近光柱的墙接到一点光
    # 坑的后壁：露天，背着太阳，地面反光照着。昨天挖的晒白了，今天挖的还是湿的
    wall = (X > 3095) & (Y >= np.where(X < 3119, Gd, 401)); low_ = sm(520, 740, Y); wet = bn(X, Y, 41, 60, 214) + .3 * bn(X, Y, 11, 9, 215) > .12
    face(B, wall, .72 - .16 * low_ + .06 * bn(X, Y, 90, 50, 216) - .09 * (wet & (Y > 500) & (Y < 612)), CAVEB, dark=.22, warm=1.2, rough=1.3, rib=.10, gain=.20, gl=((3262, 440, 640, 3, 14, 6), (3398, 420, 690, 4, 20, 8)))
    cut_ = wall & (Y > 505) & (Y < 612); i = np.floor((X + .32 * Y + 2 * wave(Y, 19, 217)) / 10.5); f = np.mod(X + .32 * Y + 2 * wave(Y, 19, 217), 10.5); j = np.floor((Y + 13 * cellrand(i, 2, 218)) / 15); on = cut_ & (bn(X, Y, 43, 31, 219) > -.05); lab = (cellrand(i, j, 220) - .5); len_ = 6 + 9 * cellrand(i, j, 221); pv = np.mod(Y + 13 * cellrand(i, 2, 218), 15); k_ = on & (cellrand(i, j, 222) > .42) & (pv < len_); shade(B, k_ & (f > 1) & (f < 8), .09); shade(B, k_ & (f <= 1.2), .13); shade(B, k_ & (pv > len_ - 1.4) & (f < 7), .08)      # 一铲一铲的，一窝有一窝没有
    # 洞的后墙
    E = .34 * lit + .20 * np.exp(-np.abs(X - 3180) / 60.) * sm(560, 628, Y); inn = hol & (X < 3298)
    face(B, inn, .20 + E + .04 * bn(X, Y, 70, 44, 221), CAVEB, dark=.17, warm=.5, rough=1.2, gain=.17, rib=.06)
    # 追着挖的那条灰泥：从西边薄薄一线，到这头比人还高
    mid = cavef(X) - 34 + 7 * wave(X, 140, 222) + 2.5 * wave(X, 37, 223); hh = np.interp(X, [2900, 2960, 3060, 3180, 3300], [5, 8, 15, 27, 34]) * (1 + .16 * wave(X, 29, 224)) + 1.2 * wave(X, 7, 225); u = (Y - mid) / hh; se = inn & (np.abs(u) < 1); T = KG.ramp([(.24, .046, 26), (.36, .046, 34), (.50, .042, 44), (.66, .034, 62), (.82, .034, 74), (.93, .03, 84)], 14)
    ii = np.floor((X - .55 * Y + 3 * wave(Y, 21, 226)) / 8.5); ff = np.mod(X - .55 * Y + 3 * wave(Y, 21, 226), 8.5); jj = Y + 11 * cellrand(ii, 4, 227); dug = np.clip(bn(X, Y, 37, 23, 228) + .55, 0, 1); pk = (ff < 1.6) & (np.mod(jj, 17) < 11)      # 镐印：一把一把斜着的
    B.idx(se, .36 + E * 1.15 - u * .06 + .10 * fb(X, Y, 23, 7, 229) - .13 * pk * dug + .07 * (ff > 1.6) * (ff < 3) * (np.mod(jj, 17) < 11) * dug, T, 1); ed = inn & ~se & (np.abs(u) < 1 + 2.4 / hh); shade(B, ed & (u > 0), .24); B.put(se & (u < -1 + 1.6 / hh) & (lit * 1. + .3 * wave(X, 7, 230) > .28), G[12])
    # 剖面：洞顶上的土，洞底下的土
    sol = ~hol & (Y >= Gd) & ~well; top_ = sol & (Y < F); bot_ = sol & (Y >= F)
    face(B, top_, .27 - .10 * sm(440, 540, Y) - .10 * np.exp(-(R - Y) / 5.) + .16 * np.exp(-np.abs(q - 3071) / 16.) * (Y < R), dark=.17, warm=.6, rough=1.1, gain=.17)
    wl = well; B.idx(wl, .99 - .0042 * (Y - 404) - .10 * np.abs(q - 3071) / 15 + .10 * fb(X, Y, 9, 13, 231), G); B.put(top_ & (KG.shift(wl, 1, 0, False) | KG.shift(wl, -1, 0, False)), G[11])
    # 洞地：踩实的，光落下来的地方发白
    cx = 3071 + (628 - 401) * SL; dd = Y - F; pool = ((X - cx - dd * .4) / 36) ** 2 + ((dd - 5) / 9) ** 2 + .8 * bn(X, Y, 9, 3.5, 232) < 1; fl = bot_ & (X < 3302 + 8 * wave(Y, 7, 241)) & (dd < 26 * sm(3306, 3262, X) + 3); n = fb(X, Y, 40, 5, 233); B.idx(fl & (dd < 26 + 5 * wave(X, 31, 234)), .17 + .20 * np.exp(-((X - cx) / 75.) ** 2) * np.clip(1 - dd / 30, 0, 1) + .11 * n - .003 * dd + .07 * (dd < 2), G); pd = ((X - cx - dd * .4) / 36) ** 2 + ((dd - 5) / 9) ** 2 + .8 * bn(X, Y, 9, 3.5, 232); B.idx(fl & (pd < 1.75), .40 + .16 * n, G); B.idx(fl & (pd < 1.32), .62 + .16 * n, G); B.idx(fl & pool, .92 + .16 * n - .016 * dd - .10 * (pd > .75), G)
    face(B, bot_ & ~(fl & (dd < 26 + 5 * wave(X, 31, 234))), .17 - .0005 * dd, CAVEB, dark=.16, warm=.6, gain=.14)
    lipm = fl & (dd >= 26 + 5 * wave(X, 31, 234)) & (dd < 28 + 5 * wave(X, 31, 234)); shade(B, lipm, .3)
    return B, dict(shaft=shaft, hol=hol, well=well, q=q, F=F, R=R, sol=sol, lit=lit, G=Gd)
def cave_things(B, K):
    X, Y = B.X, B.Y; lit = K['lit']; br = lambda S: (np.exp(-((S.X - (S.Y - 401) * SL - 3071) / 40.) ** 2) > .35)
    am = lambda k=.5: np.where(True, k * lit - .05, 0); old = CLOUD / 'art/sand_town/陶瓦镇'
    # 台阶：越往下砖越新
    def st(S):
        for (xa, ya), (xb, yb), n in STEPS[1:]:
            if xa > 3480: continue
            for i in range(n):
                x0, x1 = xa + (xb - xa) * i / n, xa + (xb - xa) * (i + 1) / n; y = round(ya + (yb - ya) * (i + .5) / n); w = sm(400, 740, y); M = Mat(.62, .085 + .035 * w, 38, .3, (5, 3)); q = (S.X >= round(x0) - 13) & (S.X < round(x1)) & (S.Y >= y + 2) & (S.Y < y + 9.6); S.put(4 - .5 * (S.Y > y + 7.6), q, M, -.6, over=False)
                for jx in np.arange(round(x0) - 13 + (i % 2) * 3.5, round(x1), 7): S.dig((np.abs(S.X - jx) < .6) & q, 1.5, None, -1)
                r = 1.4 * (1 - w); S.put(6 - 1.5 * (S.Y > y + 1.6), (S.X >= round(x0) - 2) & (S.X < round(x1) + 2) & (S.Y >= y + (np.abs(S.X - x1 - 1) < r) * 1.) & (S.Y < y + 2.6), Mat(.80, .055, 62, .2, (7, 2)), 0, over=True)
    relic(B, st, base=.40, up=.40, rim=lambda S: wave(S.X, 7, 240) > -.5)
    # 撑洞顶的木头：两根柱子一根梁
    def props(S):
        for x, w in ((2972, 8), (3052, 9), (3236, 8)):
            t = float(np.maximum(roof2(np.array(float(x))), 0)); t = max(t, float(ground(np.array([x + .5]))[0]) + 14 if x > 3119 else 0); S.rod(x, float(cavef(np.array(float(x)))) - w / 2 + 1, x + 1.5, t - 3, w, WOODD.new(L=.54), z=8, seed=x, w1=w * .86); S.rod(x - 17, t + 4, x + 19, t + 2.5, 6.6, WOODD.new(L=.58), z=9, seed=x + 1)
            S.rod(x + 1, t + 24, x + 15, t + 6, 3.6, WOODD.new(L=.55), z=7, seed=x + 2)
    X_ = B.X; relic(B, props, base=.22, up=.16, rim=br, amb=.55 * lit - .03, warm=.5)
    # 光底下留着上回挖剩的：一堆灰泥、一把插着的镐、一只泥筐
    def heap(S):
        for i, (x, y, w, h) in enumerate(((3150, 624, 9, 5), (3164, 625, 7, 4), (3156, 618, 8, 5), (3143, 626, 5, 3), (3172, 627, 4, 2.4), (3160, 612, 5, 3.4))): S.dome(x, y + 3, w, h, 4, Mat(.78, .034, 68, .3, (4, 3)), z=5 + i * .3, k=(-.5, .3, .6, -.3, .2, .8)[i], seed=i, rough=.22, sq=2.4)
        S.rod(3131, 630, 3140, 586, 2.6, WOODD.new(L=.66), z=12, seed=3); [S.rod(a[0], a[1], b[0], b[1], w, Mat(.50, .030, 40, .2, (4, 3)), z=13, w1=w2, seed=4, grain=False) for a, b, w, w2 in (((3140, 586), (3126, 588), 3.8, 1.2), ((3140, 586), (3151, 592), 3.8, 1.2))]
    relic(B, heap, base=.36, up=.40, rim=br, amb=.30 * lit)
    # 井口的木板：人从上面走过去
    def lid(S):
        for i in range(3): S.slab(3050 + i * 13.6, 401 + (i % 2) * .4, 3050 + i * 13.6 + 12.2, 405, 3, WOODD.new(L=.66), z=9, seed=i)
    relic(B, lid, base=.45, up=.4, rim=lambda S: S.X > 0)
    # 洞顶边：垂着的干根，掉渣
    r = np.random.default_rng(250)
    for x in (2948, 2996, 3004, 3032, 3112, 3121, 3158, 3204):
        y0 = int(K['R'][0, x - B.x0]); h = int(r.uniform(7, 24)); px = float(x); s_ = r.choice([-1, 1])
        for t in range(h): px += .22 * s_ + .5 * math.sin(t * .45 + x) * .5; i, j = int(round(px)) - B.x0, y0 - 1 + t - B.y0; B.a[j, i] = (*G[9 if 0 < px - (y0 + t - 401) * SL - 3056 < 30 else 2], 255); (t < h * .4) and B.a.__setitem__((j, i + 1), (*G[3], 255))
def cave_screen(B, K, sh=()):
    im = np.zeros((270, 480, 3), np.uint8); im[:] = KG.AIR[0]; over(im, B.a, B.x0 - HX, B.y0 - HY); [over(im, a, B.x0 - HX, B.y0 - HY) for a in sh]
    for n, d in (('sand_tukeng', (3100, 220)),):         # 坑里的桩子还是原来那张，只换光
        a = rgba(TOWN / n / 'lower.png'); over(im, backlit(a, 520, bounce=.9, rim=False), d[0] - HX, d[1] - HY)
    return im
def beam(im, B, K, cy, cx):                              # 光柱：叠亮，只在洞里；接一层更窄的，撒灰
    X, Y = B.X, B.Y; F = K['F']; a = np.zeros((B.h, B.w, 3), int); m = K['hol'] & K['shaft']; a[m] += (34, 25, 14); nn = 3.5 * bn(X, Y, 40, 60, 260); m2 = K['hol'] & (K['q'] > 3062 + nn) & (K['q'] < 3075 + nn * 1.4); a[m2] += (24, 17, 9); r = np.random.default_rng(261)
    for _ in range(44):
        y = int(r.uniform(515, 622)); x = int(3056 + r.uniform(4, 27) + (y - 401) * SL); i, j = x - B.x0, y - B.y0
        if K['hol'][j, i]: a[j, i] = (100, 84, 56)
    sx, sy = B.x0 - cx, B.y0 - cy; h, w = a.shape[:2]; y0, y1, x0, x1 = max(0, sy), min(270, sy + h), max(0, sx), min(480, sx + w); im[y0:y1, x0:x1] = np.minimum(255, im[y0:y1, x0:x1] + a[y0 - sy:y1 - sy, x0 - sx:x1 - sx]); return im
if __name__ == '__main__':
    A = sys.argv[1:]
    import 影子 as SH
    if '西' in A:
        WB, fm, dp, lit = west(); west_things(WB, fm, dp, lit); drape(WB, fm, dp); Image.fromarray(WB.a).save(SC / 't_西_条.png'); S0 = SH.west(WB); SH.save(SC / 't_影_镇西.png', SH.layer(WB, S0))
        for n, cx, px in (('飞船', -1810, -1498), ('装车台', -1330, -1230)):
            f_ = round(float(surf(np.array(float(px))))); o = [SH.layer(WB, np.maximum(S0, SH.octo_west(WB, px, f_, cx)))] if n == '飞船' else [SH.layer(WB, S0)]
            im = west_screen(cx, sh=o); octo_at(im, px - cx, f_ - 202) if n == '飞船' else None; out(n, im)
    if '崖' in A:
        B = cliff(); Image.fromarray(B.a).resize((B.w * 3, B.h * 3), 0).save(SC / 't_崖_条.png'); S0 = SH.street(B); SH.save(SC / 't_影_上街.png', SH.dim(B, S0)); im = street_screen(B, [SH.dim(B, np.maximum(S0, SH.puddle(B, 439, 180, 35, 4.6, 1., .8)))]); octo_at(im, 238, 203); out('上街', im)
    if '洞' in A:
        B, K = cave(); cave_things(B, K); fy_ = int(K['F'][0, 3192 - B.x0]); print('洞地脚下', fy_); S0 = SH.cave(B, K, SL); SH.save(SC / 't_影_旧土洞.png', SH.dim(B, S0)); im = cave_screen(B, K, [SH.dim(B, np.maximum(S0, SH.octo_cave(B, K, 3192, fy_, HX, HY)))]); beam(im, B, K, HY, HX); octo_at(im, 3192 - HX, fy_ - HY); out('旧土洞', im)
    if '查' in A:                                         # 能走的线：每列第一行实的像素和线对不对
        def chk(n, B, g, xs, y0=-99):
            al = B.a[..., 3] > 0; d = [int(np.argmax(al[max(0, int(y0) - B.y0):, x - B.x0])) + max(int(y0), B.y0) - int(gg) for x, gg in zip(xs, g)]; print(n, '列', len(d), '差', sorted(set(d)), '半透明', set(np.unique(B.a[..., 3])) - {0, 255} or '没有')
        WB, fm, dp, lit = west(); west_things(WB, fm, dp, lit); xs = np.arange(-1815, -835); chk('镇西', WB, ground(xs + .5), xs)
        B = cliff(); xs = np.arange(210, 690); chk('上街', B, np.full(480, 180), xs)
        B, K = cave(); a0 = B.a.copy(); cave_things(B, K); xs = np.arange(2915, 3119); xs = xs[ground(xs + .5) >= 395]; chk('坡脚和井口', B, ground(xs + .5), xs); xs = np.arange(2915, 3300); print('洞地', '第一行都是地', bool((K['F'][0, xs - B.x0] == np.round(cavef(xs + 0.))).all()))
