"""上街这屏新加的层。上街.py 后二 | 后一 | 街后 | 墙根 | 晾 | 前 | 全部。u() 把「镜头在上街时屏里的 x」换成慢层图里的 x。"""
from 镇里库 import *; import 房库 as 房
CX = 170; U = lambda n: CX + off(n, CX)
LIM = Mat(.735, .034, 66, .5, (15, 9)); ADB = Mat(.640, .058, 50, .5, (13, 7)); RAMM = Mat(.640, .054, 50, .4, (23, 6)); PNK = Mat(.700, .046, 30, .5, (13, 9)); OCH = Mat(.700, .066, 72, .5, (13, 9))
TL = [(.665, .074, 42), (.700, .066, 60), (.625, .070, 34), (.690, .050, 78), (.650, .060, 26), (.720, .056, 66)]
HOL = Mat(.37, .034, 24, 0); LEAF = [(.560, .062, 118), (.610, .070, 110), (.515, .050, 128), (.650, .072, 104)]
def wall(S, x0, x1, yt, yb, M, t, z=6, seed=0, base=.75):      # 一面墙：抹子印、雨水道、墙脚溅红、掉皮
    X, Y = S.X, S.Y; e = .5 * wave(Y, 13, seed) + .3 * wave(Y, 4, seed + 1); m = (X > x0 + e) & (X < x1 + e) & (Y > yt + .7 * wave(X, 17, seed + 2)) & (Y < yb); S.put(z + 1.1 * wn(X, Y, 21, 13, seed + 3), m, air(M, t), over=True)
    S.stain(m & (Y > yb - base * 9 - 3 * wave(X, 11, seed + 4)), air(RAMM.new(L=.60), t), -.1); p = m & (bnoise(X, Y, 19, 11, seed + 5) + .3 * bnoise(X, Y, 6, 5, seed + 6) > .62); S.dig(p, 1.2, air(ADB.new(L=.60), t), 0); S.stain(m & (np.abs(wave(X, 9, seed + 7)) < .10) & (Y < yt + (yb - yt) * (.4 + .5 * bnoise(X, 0 * Y, 7, 9, seed + 8))), None, -.45); return m
def hole(S, x, y, w, h, t, arch=False, lint=True, z=0, shut=None, k=0):      # 窗洞、门洞：挖进去，上面一根过梁，下面一道窗台
    X, Y = S.X, S.Y; m = (np.abs(X - x) < w / 2) & (Y > y) & (Y < y + h)
    if arch: m &= (np.hypot((X - x) / (w / 2), np.minimum(Y - y - w * .5, 0) / (w * .5)) < 1)
    S.dig(m, 7, air(HOL, t), k)
    if lint and not arch: S.rod(x - w / 2 - 1.6, y - .4, x + w / 2 + 1.8, y - .2, 1.8, air(LOG.new(L=.49), t), z=9, grain=False)
    if shut: S.slab(x - w / 2 - shut[0], y + .5, x - w / 2, y + h, 1.4, air(shut[1], t), z=7); S.slab(x + w / 2, y + .5, x + w / 2 + shut[0], y + h, 1.4, air(shut[1], t), z=7)
def roof(S, x0, x1, yt, yb, ins, t, seed=0, cw=5., rw=6., z=12, pal=TL, sag=1.):      # 筒瓦顶：一列列鼓起来，每片颜色差一点，檐口一个个圆头
    X, Y = S.X, S.Y; r = (Y - yt) / (yb - yt); sg = sag * 2.4 * np.sin(np.pi * np.clip((X - x0) / (x1 - x0), 0, 1)); y_ = Y - sg; r = (y_ - yt) / (yb - yt); u = (X - x0) / cw; i = np.floor(u); fu = u - i; m = (r > 0) & (y_ < yb + 1.6 * np.sqrt(np.clip(1 - (2 * fu - 1) ** 2, 0, 1)) + .6 * cellrand(i, 0, seed)) & (X > x0 + ins * (1 - r)) & (X < x1 - ins * (1 - r)); v = (y_ - yt) / rw + cellrand(i, 1, seed + 1) * .8; j = np.floor(v); c = cellrand(i, j, seed + 2)
    zz = z + 1.5 * np.sqrt(np.clip(1 - (2 * fu - 1) ** 2, 0, 1)) + 1.1 * (v - j); [S.put(zz, m & (np.floor(c * len(pal) * .999) == a), air(Mat(*pal[a], .2, (4, 5)), t), (c * 7 % 1 - .5) * .7, over=True) for a in range(len(pal))]
    S.stain(m & (bnoise(X, Y, 15, 6, seed + 5) > .68), air(Mat(.60, .050, 104), t), 0); yy = yt + 2.4 * sag * .0; n = int((x1 - x0 - 2 * ins) / 9) + 1
    for q in range(n): a = x0 + ins + (x1 - x0 - 2 * ins) * q / n; b = x0 + ins + (x1 - x0 - 2 * ins) * (q + 1) / n; g = lambda x: yt + sag * 2.4 * math.sin(math.pi * (x - x0) / (x1 - x0)); S.rod(a, g(a), b, g(b), 3.4, air(Mat(*pal[(q * 5 + seed) % len(pal)]), t), z=z + 3, grain=False, k=.3)
    e = (Y > yb + 1) & (Y < yb + 5 + 1.2 * wave(X, 7, seed)) & (X > x0 + 3) & (X < x1 - 1) & (S.I >= 0) & ~m; S.stain(e, None, -1.3)
def flat(S, x0, x1, yt, t, M, seed=0, beams=True, h=3.6):      # 平顶：女儿墙压顶，底下一排露头的椽子
    S.slab(x0 - 1.5, yt - h, x1 + 1.5, yt + 1, 3, air(M.new(L=M.L + .02), t), z=8, seed=seed, rough=.7)
    if beams: r = np.random.default_rng(seed); [S.rod(x, yt + 5.4, x + .4, yt + 8 + r.uniform(0, 1), 2, air(LOG, t), z=9, grain=False) for x in np.arange(x0 + 5, x1 - 3, 8) + r.uniform(-1.5, 1.5, len(np.arange(x0 + 5, x1 - 3, 8)))]
def chim(S, x, y0, y1, w, t, seed=0, pot=True, M=ADB):  # 烟囱：越往上越收，箍两道，顶上扣个陶罐
    X, Y = S.X, S.Y; r = w / 2 * np.interp(Y, [y0, y0 + 3, y0 + 3.5, y1], [1.25, 1.25, .86, 1.1]); m = (np.abs(X - x - .4 * wave(Y, 11, seed)) < r) & (Y > y0) & (Y < y1); S.put(9 + .5 * np.sqrt(np.clip(r * r - (X - x) ** 2, 0, None)), m, air(M.new(L=.60), t), .4 * bnoise(X, Y, 6, 5, seed), over=True); S.stain(m & (Y < y0 + 9 + 3 * wave(X, 5, seed)), air(SOOT.new(L=.50), t), 0)
    if pot: S.dome(x, y0 - 3, w * .42, 4, 3, air(CLAY, t), z=10, seed=seed)
def crown(S, cx, cy, rx, ry, t, seed, n=26, z=9, sz=(4, 7)):      # 树冠：一团团小叶簇前后叠，左上亮，缝里漏天
    r = np.random.default_rng(seed)
    for i in range(n):
        a, q = r.uniform(0, 2 * math.pi), r.uniform() ** .55; x, y = cx + rx * q * math.cos(a), cy + ry * q * math.sin(a); w = r.uniform(*sz) * (1.1 - .3 * q); L = LEAF[int(r.integers(4))]; up = (cy - y) / ry - .5 * (x - cx) / rx; S.dome(x, y, w, w * .66, 3.5, air(Mat(L[0], L[1], L[2], .3, (3, 3)), t), z=z + 2 * r.uniform(), seed=seed * 31 + i, rough=.65, k=.8 * up)
def poplar(S, x, y0, y1, w, t, seed):                   # 细高的杨树
    r = np.random.default_rng(seed); S.rod(x, y1, x, y0 + 14, 2, air(LOG, t), z=3, grain=False)
    for i, q in enumerate(np.linspace(0, 1, int((y1 - y0) / 3.2))): L = LEAF[int(r.integers(4))]; S.dome(x + r.normal() * w * .22, y0 + 3 + (y1 - y0 - 9) * q, w * .5 * (.35 + 1.1 * math.sin(math.pi * min(1, q * .8 + .1))), 4.2, 3, air(Mat(L[0], L[1], L[2]), t), z=6 + r.uniform(), seed=seed * 17 + i, rough=.6, k=.5 - q)
# ---------------------------------------------------------------- 后二：隔着一道沟的半个镇子，一层一层叠上坡
HILL2 = [(-420, 420), (-300, 330), (-170, 250), (-70, 200), (10, 172), (90, 154), (190, 148), (280, 138), (360, 148), (450, 156), (560, 160), (650, 176), (740, 220), (800, 300)]
def back2_():
    u = U('后二'); x0, y0 = u - 420, 30; S = Relief(x0, y0, 1230, 360, base=400); X, Y = S.X, S.Y; t = .47; g = line_at([(a + u, b) for a, b in HILL2], X) + 2 * wave(X, 37, 601) + 1.1 * wave(X, 11, 602); D = Y - g; m = D > 0; S.put(2 + 2.2 * wn(X, Y, 43, 19, 603) + 1.1 * wn(X, Y, 13, 8, 604), m, air(Mat(.590, .062, 42, .5, (19, 8)), t), over=True)
    r = np.random.default_rng(77); G = lambda x: float(np.interp(x, [a for a, _ in HILL2], [b for _, b in HILL2]))
    [poplar(S, u + x, y, G(x) + 4, w, t - .02, s) for x, y, w, s in ((-6, 112, 13, 1), (3, 124, 11, 2), (236, 86, 14, 3), (246, 98, 12, 4), (352, 104, 13, 5), (608, 112, 13, 6), (618, 124, 11, 7))]
    H = [(-150, 26, 22, 0, 0), (-96, 30, 24, 1, 1), (-52, 24, 20, 0, 3), (-20, 32, 26, 1, 2), (24, 30, 30, 0, 1), (62, 34, 26, 1, 0), (104, 30, 34, 0, 3), (142, 38, 30, 1, 1), (188, 30, 36, 0, 0), (216, 34, 28, 1, 2), (258, 30, 40, 0, 1), (294, 38, 30, 1, 0), (334, 30, 26, 0, 3), (368, 36, 32, 1, 1), (408, 28, 38, 0, 0), (440, 38, 28, 1, 3), (486, 30, 34, 0, 1), (520, 40, 28, 1, 0), (566, 30, 26, 0, 2), (598, 34, 24, 1, 1), (642, 28, 20, 0, 0)]
    def one(x, w, h, kind, mi, dy, sd):
        a, b = u + x - w / 2, u + x + w / 2; yb = G(x) + 5 + dy; yt = yb - h; M = (LIM, ADB, PNK, OCH)[mi]; wall(S, a, b, yt, yb + 8, M, t, z=5 + dy * .3, seed=sd); 
        if kind: roof(S, a - 3, b + 3, yt - 8, yt + 2, 4, t, seed=sd, cw=4, rw=5, z=8 + dy * .3)
        else: flat(S, a, b, yt, t, M, seed=sd, h=3)
        for q in range(1 + int(w > 31)): hole(S, a + w * (.3 + .4 * q), yt + 7 + 2 * (sd % 2), 4, 5.5, t - .06, lint=False)
        if sd % 3 == 0: hole(S, b - 7, yb - 9, 6, 13, t - .06, arch=True)
    for i, (x, w, h, k, mi) in enumerate(H): one(x, w, h, k, mi, 0, 610 + i)
    for i, (x, w, h, k, mi) in enumerate(((-120, 28, 18, 0, 1), (-72, 26, 18, 1, 0), (6, 30, 20, 1, 0), (84, 28, 20, 0, 2), (166, 30, 20, 1, 3), (238, 32, 20, 0, 0), (276, 28, 20, 1, 2), (316, 32, 18, 0, 1), (390, 30, 20, 1, 0), (464, 32, 18, 0, 2), (544, 30, 18, 1, 1))): one(x, w, h, k, mi, 20, 650 + i)
    chim(S, u + 272, 70, 136, 9, t - .02, 5, False); chim(S, u + 496, 96, 130, 7, t, 6, False); chim(S, u + 120, 96, 122, 6, t, 7)
    [bush(S, u + x, G(x) + d, w, t - .04, s) for x, d, w, s in ((-190, 6, 12, 1), (-134, 26, 10, 2), (-40, 32, 12, 3), (44, 30, 9, 4), (210, 30, 10, 5), (360, 26, 11, 6), (430, 30, 9, 7), (510, 28, 11, 8), (664, 10, 11, 9), (-250, 10, 11, 10))]
    S.light(gain=.58, amb=0, T=14); msave(S.paint(None), x0, y0, '后二')
# ---------------------------------------------------------------- 后一：隔一条巷子的邻居
HILL1 = [(-420, 430), (-330, 340), (-240, 272), (-150, 226), (-70, 196), (0, 186), (700, 188), (760, 220), (820, 300)]
def back1_():
    u = U('后一'); x0, y0 = u - 420, 40; S = Relief(x0, y0, 1250, 380, base=420); X, Y = S.X, S.Y; t = .23; g = line_at([(a + u, b) for a, b in HILL1], X) + 1.7 * wave(X, 31, 701) + .9 * wave(X, 9, 702); S.put(2 + 2.4 * wn(X, Y, 37, 17, 703) + 1.2 * wn(X, Y, 12, 8, 704), Y > g, air(Mat(.560, .066, 40, .5, (17, 8)), t), over=True); G = lambda x: float(np.interp(x, [a for a, _ in HILL1], [b for _, b in HILL1]))
    BL_ = Mat(.52, .040, 262, .3, (4, 8)); OL = Mat(.56, .036, 96, .3, (4, 8))
    # 桑树：从左边那户院子里长出来
    S.rod(u + 40, 170, u + 36, 118, 6, air(LOG, t), z=4, w1=4, wob=1.4); S.rod(u + 36, 132, u + 14, 108, 3.4, air(LOG, t), z=4, w1=2); S.rod(u + 37, 126, u + 58, 104, 3.4, air(LOG, t), z=4, w1=2); crown(S, u + 34, 98, 34, 19, t - .02, 71, 40, z=6)
    # 左边：平顶两层，屋顶上晒着东西
    wall(S, u - 46, u + 30, 134, 200, OCH, t, seed=710); flat(S, u - 46, u + 30, 134, t, OCH, 711); hole(S, u - 26, 150, 9, 12, t - .05, shut=(4, BL_)); hole(S, u + 8, 150, 9, 12, t - .05, shut=(4, BL_))
    wall(S, u - 128, u - 52, 164, 216, LIM.new(L=.705), t, seed=712); roof(S, u - 134, u - 46, 148, 168, 7, t, 713); hole(S, u - 106, 178, 9, 11, t - .05); hole(S, u - 74, 185, 12, 24, t - .05, arch=True); chim(S, u - 112, 134, 156, 8, t, 714)
    wall(S, u - 224, u - 150, 204, 256, ADB, t, seed=715); flat(S, u - 224, u - 150, 204, t, ADB, 716); hole(S, u - 196, 220, 9, 11, t - .05, shut=(4, OL)); hole(S, u - 168, 224, 11, 26, t - .05)
    [S.dome(u + x, 131.5 - h, w, h, 4, air(M, t), z=9, seed=i) for i, (x, w, h, M) in enumerate(((-34, 5, 6, CLAY), (-24, 4, 4.4, BISQ), (22, 4.4, 5.4, CLAY)))]
    S.rod(u - 12, 131, u - 12, 108, 1.8, air(LOG, t), z=9, grain=False); S.rod(u - 40, 131, u - 40, 110, 1.8, air(LOG, t), z=9, grain=False)
    # 正中缺口后面：长长一道瓦顶，烟囱，老虎窗
    wall(S, u + 116, u + 214, 146, 200, PNK, t, seed=720); flat(S, u + 116, u + 214, 146, t, PNK, 721); hole(S, u + 196, 160, 9, 12, t - .05)
    wall(S, u + 206, u + 344, 154, 200, LIM, t, seed=722); roof(S, u + 200, u + 350, 126, 153, 10, t, 723, cw=5.5, rw=7, pal=[(.655, .062, 42), (.675, .058, 48), (.640, .060, 38), (.665, .056, 54)]); chim(S, u + 312, 104, 136, 10, t - .02, 724)
    S.slab(u + 238, 131, u + 254, 143, 4, air(LIM, t), z=14, seed=5); S.poly([(u + 235, 132), (u + 246, 123), (u + 257, 132)], 19, air(Mat(*TL[2]), t), .2, over=True); hole(S, u + 246, 134, 7, 8, t - .06, lint=False)
    wall(S, u + 352, u + 420, 142, 200, ADB, t, seed=725); flat(S, u + 352, u + 420, 142, t, ADB, 726); hole(S, u + 372, 156, 9, 12, t - .05, shut=(4, OL))
    # 鸽子楼：方的，往上收一点，三排洞，洞口伸出落脚的小棍
    a, b, yt = 436, 478, 88; lx = lambda Y: u + a + 3 * (180 - Y) / 92 * -0 + 0 * Y; m = wall(S, u + a, u + b, yt, 200, LIM, t - .02, z=8, seed=730); flat(S, u + a, u + b, yt, t - .02, LIM, 731, beams=False); S.slab(u + a - 2, 128, u + b + 2, 131.5, 3, air(ADB, t), z=9, seed=4)
    for j, y in enumerate((97, 107, 117)):
        for i in range(4): x = u + a + 6.5 + 9.6 * i + (j % 2) * 1.2; q = np.hypot(X - x, np.minimum(Y - y - 2, 0)) < 2.5; S.dig(q & (Y < y + 4.4) & (np.abs(X - x) < 2.5), 6, air(HOL, t - .04), 0); S.rod(x - 2.6, y + 5.4, x + 3, y + 5.4, 1.4, air(LOG, t), z=10, grain=False)
    [(S.dome(u + a + q, 84.5, 3, 2.3, 2.5, air(Mat(.60, .016, 250), t), z=13, seed=q), S.dome(u + a + q + f * 2.6, 81.6, 1.5, 1.5, 2, air(Mat(.56, .02, 240), t), z=14, seed=q)) for q, f in ((10, 1), (33, -1))]
    [S.poly([(u + x - 5, 85), (u + x, 77), (u + x + 5, 85)], 11, air(LIM.new(L=.70), t - .02), .2, over=True) for x in (a + 1, (a + b) / 2, b - 1)]; hole(S, u + 456, 142, 9, 12, t - .05)
    wall(S, u + 484, u + 566, 158, 200, PNK, t, seed=732); roof(S, u + 478, u + 572, 138, 159, 8, t, 733); chim(S, u + 552, 122, 146, 8, t, 734); wall(S, u + 572, u + 640, 150, 200, OCH, t, seed=735); flat(S, u + 572, u + 640, 150, t, OCH, 736); hole(S, u + 598, 163, 9, 12, t - .05); wall(S, u + 640, u + 706, 164, 200, ADB, t, seed=737); flat(S, u + 640, u + 706, 164, t, ADB, 738, beams=False)
    S.rod(u + 610, 190, u + 612, 128, 5, air(LOG, t), z=5, w1=3); crown(S, u + 612, 122, 26, 15, t - .02, 74, 28, z=6)
    [bush(S, u + x, G(x) + d, w, t - .03, s) for x, d, w, s in ((-250, 10, 15, 21), (-136, 12, 13, 22), (-60, 14, 12, 23), (-300, 14, 13, 24))]
    # 坡上的土盖住墙脚，长着草
    for xa, xb, yy in ((-160, -14, 210), (-262, -118, 248)): e_ = np.abs((X - u - (xa + xb) / 2) / ((xb - xa) / 2)); q = (e_ < 1) & (Y > yy + 16 * e_ ** 3 + 2.2 * wave(X, 17, 760) + 1.2 * wave(X, 6, 761)) & (Y < yy + 34 - 22 * e_ ** 2 + 4 * bnoise(X, Y, 15, 9, 763)); S.put(np.minimum(14, np.maximum(S.Z, 0) + 1.5) - 1.2 * np.clip((Y - yy) / 6, 0, 8) + 1.5 * wn(X, Y, 19, 9, 762), q, air(Mat(.560, .066, 40, .5, (17, 8)), t), over=True)
    [S.grass(u + x, G(x) * 0 + y, h, 8, air(DRYG if x % 2 else GR, t), x + 400, z=18) for x, y, h in ((-121, 213, 9), (-96, 213, 7), (-58, 212, 10), (-214, 251, 9), (-182, 252, 8), (-150, 250, 10))]
    S.light(gain=.75, amb=0, T=18); msave(S.paint(None), x0, y0, '后一')
# ---------------------------------------------------------------- 街后：和街一起动。塌了一段的土墙、晾衣杆
def topline(X, pts, seed): return line_at(pts, X) + 1.3 * wave(X, 13, seed) + .8 * wave(X, 5, seed + 1) + .4 * wave(X, 2.4, seed + 2)
def rammed(S, xa, xb, pts, seed, M=None, cap=()):       # 夯土墙：一板一板的层，顶上雨淋圆了，墙脚返潮掏进去一道
    M = M or RAMM; X, Y = S.X, S.Y; top = topline(X, pts, seed); d = Y - top; m = (X > xa + .8 * wave(Y, 7, seed)) & (X < xb + .8 * wave(Y, 9, seed + 3)) & (d > 0) & (Y < 181); ly = (Y + 1.4 * wave(X, 41, seed + 4)) / 9.; j = np.floor(ly); f = ly - j; S.put(5 + 1.5 * wn(X, Y, 23, 11, seed + 5) + 1.1 * np.clip(f * 5, 0, 1) - 2.2 * np.clip((Y - 172) / 7, 0, 1) - 1.6 * np.clip(1 - d / 3, 0, 1) ** 2, m, M, (cellrand(j, 3, seed) - .5) * .8, over=True)
    S.stain(m & (Y > 171 - 3 * wave(X, 17, seed + 6)), M.new(L=M.L - .03, C=M.C + .010, h=42), 0); n = bnoise(X, Y, 27, 13, seed + 7) + .3 * bnoise(X, Y, 7, 5, seed + 8); p = m & (n > .52) & (d > 3); S.put(S.Z + 1.3, p, LIM.new(L=.715, C=.040), .2, over=True); S.stain(m & ~p & (bnoise(X, Y, 9, 7, seed + 9) > .72), ADB.new(L=.66), .3); r = np.random.default_rng(seed)
    for _ in range(int((xb - xa) / 4)): x, y = r.uniform(xa + 2, xb - 2), r.uniform(150, 178); S.dome(x, y, r.uniform(1, 2.2), r.uniform(.8, 1.5), 1.2, ROCKG, seed=int(x * 7), k=.2) if y > float(topline(np.array(x), pts, seed)) + 4 else 0
    for x0, x1 in cap: y = float(np.mean(topline(np.linspace(x0, x1, 9), pts, seed))); roof(S, x0 - 2, x1 + 2, y - 3.4, y + 3, 1.5, 0, seed + 5, cw=5, rw=5, z=9, pal=TL[:3] + TL[4:5], sag=.25)
    return m
WG = [(404, 149), (446, 151), (452, 156), (456, 165), (463, 171), (471, 171), (476, 163), (480, 158), (490, 157)]; WR = [(588, 150), (612, 151), (640, 153), (646, 159), (652, 161), (676, 162)]; WL = [(186, 166), (198, 158), (224, 156), (250, 157)]
POLE = (463.5, 74)
def behind():
    x0, y0 = 180, 40; S = Relief(x0, y0, 500, 146, base=181); X, Y = S.X, S.Y
    rammed(S, 402, 488, WG, 801, cap=((405, 443),)); rammed(S, 586, 678, WR, 821, cap=((590, 640),)); rammed(S, 192, 250, WL, 841, RAMM.new(L=.655, C=.044, h=56), cap=((204, 248),))
    # 塌下来的那一堆：土疙瘩和碎瓦顺着缺口滚下来
    [S.dome(x, y, w, w * .62, 4, RAMM.new(L=.60 + .02 * (i % 3), h=(44, 38, 52)[i % 3]), z=7 + .2 * i, seed=850 + i, rough=.4) for i, (x, y, w) in enumerate(((461, 178, 6), (470, 179, 5), (478, 179, 4.4), (453, 180, 3.4), (466, 174, 3.6)))]
    [S.poly([(x - w, y), (x - w * .7, y - w * .5), (x + w * .8, y - w * .62), (x + w, y - .2), (x + w * .5, y + w * .3)], 12, Mat(*TL[i % 6], .2, (3, 3)), .3) for i, (x, y, w) in enumerate(((457, 176, 3.4), (473, 175, 3), (482, 178, 3.4)))]
    S.rod(POLE[0], 180, POLE[0] - 1, POLE[1], 3.4, LOG.new(L=.50), z=13, w1=2.4, wob=.6, seed=5); S.rod(POLE[0] - 8, POLE[1] + 7, POLE[0] + 7, POLE[1] + 5.4, 2.2, LOG.new(L=.53), z=15, grain=False); S.rope([(POLE[0] - 2, POLE[1] + 4), (POLE[0] + 1.5, POLE[1] + 8.4)], 0, 1.8, HEMP, z=17)
    # 墙头长出来的、墙脚钻出来的
    [S.grass(x, y, h, n, M, s, z=14) for x, y, h, n, M, s in ((446, 152, 6, 6, DRYG, 1), (479, 161, 7, 7, DRYG, 2), (200, 159, 6, 6, DRYG, 3), (644, 159, 7, 7, DRYG, 4), (409, 181, 7, 7, GR, 5), (484, 181, 6, 6, GR, 6), (598, 181, 7, 6, GR, 7), (662, 181, 9, 9, GR, 8), (199, 181, 9, 8, DRYG, 9), (239, 181, 7, 7, GR, 10))]
    # 银行右边：院墙里翻出来的一蓬藤，开着杏子色的花
    r = np.random.default_rng(880)
    for i in range(40): q = r.uniform(); x = 655 + 17 * r.normal() * (1 - .4 * q); y = 154 + 20 * q ** 1.3; L = LEAF[int(r.integers(4))]; S.dome(x, y, r.uniform(3, 5), r.uniform(2.2, 3.6), 3, Mat(L[0], L[1], L[2], .3, (3, 3)), z=10 + 2 * r.uniform() - q, seed=900 + i, rough=.6, k=.4 - .8 * q) if 634 < x < 676 else 0
    for i in range(15): q = r.uniform(); x = 654 + 13 * r.normal(); y = 153 + 17 * q; S.dome(x, y, 1.9, 1.7, 2, Mat(.735, .080, 44), z=15, seed=950 + i, rough=.3) if 636 < x < 674 else 0
    # 太阳从左上来：阳台那栋把墙的左头盖在影子里，银行盖住右边墙的左头
    S.lift = -1.9 * ((X > 400) & (X < 417 + .55 * (Y - 150) + 1.2 * wave(Y, 7, 861))) - 1.9 * ((X > 586) & (X < 601 + .55 * (Y - 150) + 1.2 * wave(Y, 7, 862))); S.light(gain=.95, amb=.1, T=18); msave(S.paint(None), x0, y0, '街后')
# ---------------------------------------------------------------- 晾着的：一根绳、几件衣服，单件
def cloths():
    A, B = (398.6, 63.), (POLE[0] - 3, POLE[1] + 6.); sag = 8.; L = lambda x: A[1] + (B[1] - A[1]) * (x - A[0]) / (B[0] - A[0]) + sag * 4 * ((x - A[0]) / (B[0] - A[0])) * (1 - (x - A[0]) / (B[0] - A[0]))
    S = Relief(395, 50, 80, 60, base=181); S.rope([A, B], sag, 1.5, HEMP.new(L=.56), z=3); S.light(gain=.7, T=4); isave(Image.fromarray(S.paint(None)), 395, 50, '晾绳', '影下', '两头：阳台右边柱子、墙后的木杆')
    [isave(prop_png(房.bird(flip=f))[0], x - 7, y - prop_png(房.bird(flip=f))[0].height, n, '人后', '鸽子，脚踩在 y=%d' % y) for n, x, y, f in (('鸽子_屋脊一', 322, 19, 1), ('鸽子_屋脊二', 337, 19, -1), ('鸽子_木杆', 466, 80, 1))]
    def one(n, xa, xb, ln, M, st=None, notch=None, seed=0):
        S = Relief(395, 50, 80, 90, base=181); X, Y = S.X, S.Y; yl = np.array([[L(x) for x in X[0]]]); v = Y - yl; u = (X - xa) / (xb - xa); m = (u > 0 + .03 * wave(Y, 9, seed)) & (u < 1 + .03 * wave(Y, 7, seed + 1)) & (v > -1.4) & (v < ln + 1.2 * wave(X, 6, seed + 2)); m = m & notch(u, v) if notch else m
        S.put(4 + 1.3 * wave(X + .16 * v, 4.6, seed + 3) * np.clip(.25 + v / ln, 0, 1), m, M, 0, over=True); S.stain(m & (v < 1.4), None, .5); [S.stain(m & (np.abs(v - a - .5 * wave(X, 7, seed)) < w), N, 0) for a, w, N in (st or [])]; S.light(gain=.8, amb=.15, T=5); isave(Image.fromarray(S.paint(None)), 395, 50, n, '影下', '挂在晾绳上')
    one('晾_条纹单子', 411, 430, 27, LINEN.new(L=.775), [(19, 1.5, Mat(.62, .085, 30, .3)), (23, 1.2, Mat(.62, .085, 30, .3)), (5, .9, Mat(.62, .085, 30, .3))], seed=11)
    one('晾_小褂', 434, 447, 16, Mat(.70, .088, 74, .3, (6, 6)), None, lambda u, v: ((u > .2) & (u < .8)) | (v < 6.4 - 0 * u), 12); one('晾_袜子', 450, 456, 9, Mat(.60, .050, 210, .3), None, lambda u, v: (u < .55) | (v > 6), 13)
# ---------------------------------------------------------------- 墙根：洗衣水、门槛、泥渍、草。湿和影子是半透明的一层
def foots():
    x0, y0 = 180, 100; Y, X = np.mgrid[0:170, 0:500].astype(float); X += x0 + .5; Y += y0 + .5; im = np.zeros((170, 500, 4), np.uint8); a = np.zeros((170, 500))
    def lay(m, c, al): im[m] = (*from_lch(*c)[:3], al)
    W1 = (.40, .040, 32)
    # 洗衣盆漏出来的水：贴着街面流到草帘右边，沿崖往下淌，越往下越细
    fl = (Y > 180.4 + .5 * wave(X, 9, 1001)) & (Y < 184.6 + .7 * wave(X, 7, 1002)) & (X > 338) & (X < 402); lay(fl, W1, 74)
    for i, (xc, w, yb) in enumerate(((373, 6.5, 262), (384, 3.2, 226), (394, 2.4, 204), (364, 2.2, 211))): q = np.abs(X - xc - 2.6 * wave(Y, 31, 1010 + i) - 1. * wave(Y, 9, 1020 + i)) / (w * (.55 + .5 * np.clip((Y - 180) / 40, 0, 1)) * np.clip((yb - Y) / 26, 0, 1) + .01 + 1.0 * bnoise(X, Y, 5, 9, 1030 + i) * (Y < yb - 8)); m = (q < 1) & (Y > 182) & (Y < yb); lay(m, W1, 74); lay(m & (q < .5) & (Y > 188), W1, 104)
    # 墙脚：雨点溅上来的红土（银行），贴地一道影子
    sp = lambda xa, xb, h, s: (X > xa) & (X < xb) & (Y < 180) & (Y > 180 - h - .8 * h * wave(X, 9, s) - 1.4 * wave(X, 3.6, s + 1)); lay(sp(487, 554, 4.2, 1041), (.60, .072, 40), 118); lay(sp(487, 554, 1.8, 1043), (.52, .070, 36), 140)
    [lay((X > a) & (X < b) & (Y > 180) & (Y < 181.7 + .5 * wave(X, 9, 1050)), (.30, .05, 350), 96) for a, b in ((248, 262), (291, 342), (375, 404), (486, 556), (585, 594))]
    # 二楼影子落在粉墙上，靠近椽子那截：晒不到的地方颜色还深，晒得到的褪了
    S = Relief(x0, y0, 500, 170, base=181); [S.grass(x, y, h, n, M, s, z=5) for x, y, h, n, M, s in ((250, 181, 6, 6, GR, 21), (297, 181, 5, 5, DRYG, 22), (334, 181, 8, 8, GR, 23), (378, 181.4, 9, 9, GR, 24), (386, 181.6, 6, 6, GR, 25), (398, 181, 7, 7, GR, 26), (490, 181, 6, 6, DRYG, 27), (552, 181, 5, 5, DRYG, 28), (589, 181, 6, 6, GR, 29))]
    [S.hang(x, 183.5, h, n, GR.new(L=.53, C=.045, h=108), s, z=5) for x, h, n, s in ((374, 16, 8, 31), (382, 10, 6, 32), (394, 7, 5, 34))]; S.light(gain=.9, T=4); g = S.paint(None); m = g[..., 3] > 0; im[m] = g[m]
    # 门槛磨出来的亮：脚天天踩的那一截
    d = (X > 262) & (X < 288) & (Y > 179) & (Y < 182.2 - 1.2 * np.abs((X - 275) / 13) ** 3); lay(d, (.79, .034, 72), 150); lay((X > 558) & (X < 584) & (Y > 180.4) & (Y < 182.4), (.80, .026, 78), 130); msave(im, x0, y0, '墙根')
# ---------------------------------------------------------------- 最前：左上一角破瓦檐和辣椒；右下一摞瓦、枯枝
def leaf(S, x, y, ln, an, M, z, k=0, w=.42):            # 一片叶子：一头尖，中间一道折，左上那半亮
    c, d = math.cos(an), math.sin(an); f = lambda a, b: (x + a * c - b * d, y + a * d + b * c); P = [(0, 0), (.22, w * .8), (.55, w), (.8, w * .5), (1, 0), (.8, -w * .5), (.55, -w), (.22, -w * .8)]; S.poly([f(a * ln, b * ln) for a, b in P], z, M, k); S.poly([f(a * ln, b * ln) for a, b in P[4:] + P[:1]], z + .3, M, k + (.8 if d * .6 - c * .8 < 0 else -.5))
def strand(S, x, y, ln, seed, M, z=10, sway=0., lf=10.):      # 一条垂下来的藤：叶子疏密不匀，挨着的几片会叠在一起，尖上剩一根卷须
    r = np.random.default_rng(seed); P = [(x + sway * t * t + 2 * math.sin(t * 4 + seed), y + ln * t) for t in np.linspace(0, 1, max(4, int(ln / 3)))]; t = 0.
    [S.rod(*p, *q, 1.5, DK(.26), z=z - 1, grain=False) for p, q in zip(P, P[1:])]
    while t < .93: a, b = P[int(t * (len(P) - 1))]; e = 1 if r.uniform() < .5 else -1; leaf(S, a, b, lf * (1.05 - .45 * t) * r.uniform(.6, 1.15), math.pi / 2 - e * r.uniform(.15, 1.25), M.new(L=M.L + .02 * r.normal()), z + r.uniform(0, 2), r.uniform(-.3, .5), r.uniform(.34, .5)); t += r.choice([.03, .05, .09, .2]) * 40 / (ln + 12)
def front_():
    u = CX + off('最前', CX); x0, y0 = u - 170, -40; S = Relief(x0, y0, 820, 350, base=300); X, Y = S.X, S.Y; VD = DK(.315, .038, 112)
    # 左上：从画面上沿垂下来的葡萄藤，粗枝在画外
    S.rod(u - 40, -9, u + 58, 0, 4.4, DK(.27), z=9, wob=1.4, seed=3); S.rod(u + 52, -1, u + 78, 5, 2.6, DK(.27), z=9, w1=1.4, grain=False)
    for x, ln, s, sw in ((63, 15, 1, 4), (54, 22, 2, 3), (41, 52, 4, 5), (36, 27, 5, -2), (22, 17, 6, 2), (12, 36, 7, -3), (4, 20, 8, 2), (-14, 26, 9, 2), (-24, 12, 10, -3), (72, 10, 11, 3)): strand(S, u + x, 4, ln, s, VD, 12 + s % 3, sw)
    r = np.random.default_rng(42); [leaf(S, u + r.uniform(-26, 66), r.uniform(-6, 10), r.uniform(6, 9), r.uniform(.3, 2.8), VD.new(L=.31 + .03 * r.normal()), 15 + r.uniform(0, 2), r.uniform(-.2, .5)) for _ in range(44)]
    # 右下：裂口的大缸、枯枝、草
    b = u + 424; pr = [(0, 21), (4, 21), (6.5, 18), (14, 20), (28, 29), (50, 33), (80, 30)]; jar(S, b + 18, 244, pr, DK(.325, .040, 28), 4, 5, lambda p, q: q < 15 - 1.9 * np.abs(p + 5 + .16 * q) + 1.6 * wave(p, 4, 3), DK(.22, .03, 10), 1, .5, 4)
    for P, w in (([(b - 22, 312), (b - 27, 270), (b - 38, 240), (b - 41, 217)], 2.8), ([(b - 29, 262), (b - 18, 242), (b - 16, 228)], 1.9), ([(b - 37, 242), (b - 50, 228), (b - 54, 214)], 1.8), ([(b - 20, 246), (b - 10, 236)], 1.5), ([(b - 40, 226), (b - 32, 212)], 1.5), ([(b - 48, 230), (b - 60, 228)], 1.4)): [S.rod(*p, *q, w, DK(.27), z=12, w1=max(1.3, w * .75), grain=False) for p, q in zip(P, P[1:])]
    [S.grass(b + x, 300, h, 10, DK(.31, .034, 70), s, z=14) for x, h, s in ((-32, 40, 1), (-44, 32, 2), (52, 58, 3), (62, 46, 4), (4, 34, 5), (30, 38, 6))]
    S.light(gain=.55, amb=-.1, T=8); msave(S.paint(None), x0, y0, '最前_上街')
if __name__ == '__main__':
    for k in sys.argv[1:]: dict(后二=back2_, 后一=back1_, 街后=behind, 晾=cloths, 墙根=foots, 前=front_)[k]()
