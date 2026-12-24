"""背景各层 → art/sand_town/背景/；再把房子和人摆进去 → _preview/ 的 定调图、街景、街景_前墙淡掉、平移.gif。
拼景.py          全画      拼景.py 摆   背景不动，只重新摆      拼景.py 摆 gif   连 GIF 一起出
每层一张长图，从左端对齐。镜头往右走 cam 像素，这一层往左挪 cam × 速度。"""
import sys; from 镇库 import *; from 看 import put, draw
BG = OUT / '背景'; BG.mkdir(exist_ok=True); VW, H, GL, W = 480, 270, 216, 960      # GL：路面第一行，人脚踩在它上面；W：主层多长
HX = dict(pi=236, yan=528); RACK = 664; TREE = 122      # 主层上东西的左边（树是树干中间）
SPEED = {'天': 0., '云': .06, '远原': .14, '远镇': .24, '后街': .52, '主': 1., '前景': 1.4}
wide = lambda n: 990 if n == '后街' else int((W - VW) * SPEED[n] + VW + 8)      # 后街画足一整条，街景长图也用得上
AIR = np.array(from_lch(.885, .030, 66)[:3], float)
def new(n): w = wide(n); Y, X = np.mgrid[0:H, 0:w].astype(float); return np.zeros((H, w, 4), np.uint8), X, Y
def fill(im, m, c): im[m] = (*c, 255)
def save(a, n): (a if isinstance(a, Image.Image) else Image.fromarray(a)).save(BG / f'{n}.png')
def far(c, t): return tuple((np.array(c, float) * (1 - t) + AIR * t).round().astype(int))
def fog(im, t): a = np.array(im); q = a[..., 3] > 0; a[q, :3] = (a[q, :3] * (1 - t) + AIR * t).round(); return Image.fromarray(a)
def sky():
    im, X, Y = new('天'); t = Y / 190 + .020 * fnoise(X, Y * 3, 130, 60, 5); R = [(.800, .042, 236), (.822, .040, 232), (.843, .037, 226), (.864, .028, 222), (.882, .018, 220), (.898, .012, 60), (.910, .026, 72), (.918, .038, 80), (.915, .044, 74)]; lv = np.clip(np.floor(t * len(R)), 0, len(R) - 1).astype(int)
    for i, c in enumerate(R): fill(im, lv == i, from_lch(*c)[:3])
    save(im, '天'); im, X, Y = new('云')
    for cx, cy, w, h in ((60, 44, 92, 11), (116, 51, 60, 7), (250, 30, 80, 8), (330, 66, 110, 12), (400, 72, 60, 7), (480, 36, 70, 9), (190, 92, 70, 5), (30, 104, 60, 4), (440, 108, 80, 5)):
        dx = (X - cx) / w; top = h * np.clip(1 - np.abs(dx) ** 2.2, 0, 1) * (.72 + .30 * wave(X + cx, 13, 3) + .18 * wave(X + cx, 5, 4)); bot = 1.8 * np.clip(1 - dx ** 2, 0, 1) + .8 * wave(X, 11, 6); d = cy - Y; m = (np.abs(dx) < 1) & (d < top) & (d > -bot) & (top > 1); f = np.clip((cy - 60) / 60, 0, 1); body = d + 2.2 * wave(X + d * 2, 10, 8) > top * .34
        fill(im, m, from_lch(.872 + .012 * f, .022, 330 + 60 * f)[:3]); fill(im, m & body, from_lch(.912, .018, 60)[:3]); fill(im, m & body & (d > top - 2.4 - .8 * wave(X, 6, 9)), from_lch(.945, .020, 82)[:3])
    save(im, '云')
def plain():                                           # 很远的平原：正面看就是几道叠着的低土坎，越远越淡
    im, X, Y = new('远原')
    for i, (y0, a, c, t) in enumerate(((172, 2.4, (.66, .070, 46), .74), (180, 3.4, (.64, .074, 42), .62), (189, 3., (.625, .078, 40), .50))):
        e = y0 + a * wave(X, 83, 3 + i) + a * .4 * wave(X, 21, 9 + i); m = Y > e; fill(im, m, far(from_lch(*c)[:3], t)); n = bnoise(X + 40 * i, (Y - e) * 3, 46, 11, 20 + i); fill(im, m & (n > .25), far(from_lch(c[0] + .035, c[1], c[2] + 5)[:3], t)); fill(im, m & (Y < e + 1.4 + .5 * wave(X, 17, 5)), far(from_lch(c[0] + .07, c[1] - .01, c[2] + 10)[:3], t))
        r = np.random.default_rng(i + 4)
        for _ in range(5): cx = r.uniform(0, X.shape[1]); w = r.uniform(5, 11); q = ((X - cx) / w) ** 2 + ((Y - e - .5) / (w * .42)) ** 2 + .3 * wave(X, 3, i) < 1; fill(im, q & (Y < e + 1), far(from_lch(.60, .045, 96)[:3], t))
    save(im, '远原')
def mini(seed, w, h, rk, wall, r_=14):                  # 背后远远的一栋：正面，几扇窗、一片瓦顶或平顶、一点影子就够
    b = Town(f'mini{seed}', X=w + 24, Y=h + r_ + 40, Z=30, left=14, right=14, front=0, wob=.5); g = np.random.default_rng(seed); f = b.wallf(0, w, 0, h, 12, 16, wall, r_ if rk == 'z' else 0, 1.5, 1.5); D = Mat(.47, .030, 30, .3)
    b.add(Face((0, 0, 22), (1, 0, 0), (0, 1, 0), [(0, 0), (w, 0), (w, h), (0, h)], D, (0, 0, -1))); dw = min(17, w * .24); dh = min(39, h * .74); du = g.uniform(.12, .5) * w; b.hole(f, du, 0, dw, dh, b=1.2, dep=2); u = [x for x in np.arange(8, w - 12, max(20, w / 3)) if x + 12 < du - 3 or x > du + dw + 4]
    if g.uniform() < .6: b.bbox(du, du + dw, 0, dh, 13, 14, Mat(.58, .055, 44, .5, (6, 9), t_wood), b=.6)
    for x in u: b.hole(f, x, h * .42, 10, 12, b=1.1, dep=2); b.bbox(x - 2, x + 12, h * .42 - 2, h * .42, 9.6, 12, OLDW.new(tex=None), b=.6)
    if h > 58:
        for x in np.arange(9, w - 14, 24): b.hole(f, x, h - 21, 10, 12, b=1.1, dep=2); 
        for x in np.arange(5, w - 3, 13): b.beamend(x, h * .60, 7, 12, 1.6)
    if rk == 'x': q = b.quad([(-4, h + r_, 20), (w + 4, h + r_, 20), (w + 5, h - 3, 3), (-5, h - 3, 3)], tile(cw=6., row=8, patchy=1), (0, 1, -1)); q.seed = seed + 60; b.eave((-5, h - 3, 2.8), (w + 5, h - 3, 2.8), q.seed, cw=6.); b.ridge(-4, w + 4, h + r_, 19, seed=seed, r=2.)
    elif rk == 'flat': b.bbox(-2.4, w + 2.4, h - 4, h + 1, 8, 16, wall.new(tex=None, L=wall.L + .03), b=1.4)
    else:
        for sg in (-1, 1):
            for i in range(6): a, c = (w / 2 + sg * (w / 2 + 5) * (1 - i / 6), h + r_ - (r_ + 5 * r_ * 2 / w) * (1 - i / 6)), (w / 2 + sg * (w / 2 + 5) * (1 - (i + 1.15) / 6), h + r_ - (r_ + 5 * r_ * 2 / w) * (1 - (i + 1.15) / 6)); b.quad([(a[0], a[1] - 2, 5), (c[0], c[1] - 2.6, 5), (c[0], c[1] + 3, 5), (a[0], a[1] + 4, 5)], [T_OLD, T_BUFF, T_BURN][g.integers(0, 3)].new(tex=None), (0, 0, -1), U=(1, 0, 0), dk=g.uniform(-.6, .4))
    return b
def lit_png(b): a = b.lit(); ys, xs = np.nonzero(a[..., 3]); return Image.fromarray(a[:b.H, :]), b.ox
def fartown():                                         # 远镇：坡上一小撮屋顶和一座窑，一缕烟
    im, X, Y = new('远镇'); out = Image.fromarray(im); e = 193 + 2. * wave(X, 60, 2) - 9 * np.exp(-((X - 330) / 90) ** 2); 
    for x, y, w, h, k, m, s_ in ((262, 190, 34, 22, 'x', PL[0], 1), (302, 187, 26, 30, 'z', PL[2], 2), (334, 187, 40, 21, 'flat', PL[1], 3), (380, 190, 30, 19, 'x', PL[0], 4), (24, 196, 36, 20, 'flat', PL[2], 5), (66, 197, 30, 24, 'z', PL[0], 6)):
        a, ox = lit_png(mini(s_, w * 1.6, h * 1.6, k, m, 13)); a = a.resize((round(a.width / 1.6), round(a.height / 1.6)), 0); put(out, fog(a, .56), x - ox / 1.6, y + 3 - a.height)
    A = np.array(out)                                   # 窑和烟
    q = (((X - 424) / 17) ** 2 + ((Y - 192) / 21) ** 2 < 1) & (Y < 193); fill(A, q, far(color(CLAY, 0, 0), .54)); fill(A, q & (X < 416 + .3 * (Y - 170)), far(color(CLAY, 2, 0), .54)); fill(A, q & (X > 432), far(color(CLAY, -2, 0), .54)); fill(A, (np.abs(X - 424) < 5) & (Y > 159) & (Y < 175), far(color(CLAY, 1, 0), .54)); fill(A, (X > 426) & (X < 429) & (Y > 159) & (Y < 175), far(color(CLAY, -2, 0), .54))
    for i in range(62): yy = 158 - i; xx = 424 + 5 * (i / 20) ** 1.6 + 1.6 * wave(i * 1., 9, 4); z = (np.abs(X - xx) < 1.8 + i * .13 + .5 * wave(X, 3, i % 5)) & (Y == yy) & (A[..., 3] == 0); A[z] = (*from_lch(.935, .014, 70)[:3], int(200 - i * 3) // 30 * 30)
    m = Y > e; fill(A, m, far(from_lch(.62, .078, 40)[:3], .44)); fill(A, m & (bnoise(X, (Y - e) * 3, 40, 12, 5) > .2), far(from_lch(.655, .076, 46)[:3], .44)); fill(A, m & (Y < e + 1.6 + .6 * wave(X, 13, 6)), far(from_lch(.70, .066, 54)[:3], .44)); save(A, '远镇')
PL = [Mat(.775, .034, 72, .7, (11, 9), t_lime(.7, 5)), Mat(.735, .052, 62, .7, (11, 9), t_lime(.6, 5)), Mat(.70, .058, 50, .7, (11, 9), t_lime(.7, 5))]
def backstreet():                                      # 后街（上街）：一道土台，台上一排别人家。站在台上，比我们高一截
    im, X, Y = new('后街'); out = Image.fromarray(im); top = 172; e = top + 1.2 * wave(X, 50, 4) + .5 * wave(X, 9, 5)
    for x, w, h, k, m, r_, s_ in ((10, 78, 62, 'x', PL[0], 20, 11), (112, 66, 44, 'flat', PL[2], 0, 12), (196, 84, 48, 'z', PL[1], 30, 13), (300, 60, 40, 'x', PL[2], 16, 14), (376, 92, 66, 'flat', PL[0], 0, 15), (492, 74, 44, 'x', PL[1], 19, 16), (590, 64, 60, 'z', PL[0], 22, 17), (674, 90, 46, 'x', PL[2], 18, 18), (796, 70, 40, 'flat', PL[1], 0, 19), (888, 84, 58, 'x', PL[0], 19, 20)):
        a, ox = lit_png(mini(s_, w, h, k, m, r_)); put(out, a, x - ox, top + 2 - a.height)
    for x, h, s_ in ((94, 58, 3), (284, 72, 8), (478, 50, 5), (782, 64, 9)): t = prop_png(tree(h, s_, Mat(.60, .046, 112, 0)))[0]; put(out, t, x - t.width // 2, top + 2 - t.height)
    A = np.array(out); m = Y > e; d = Y - e; k = np.round(.5 + .9 * bnoise(X, Y * 1.6, 34, 13, 6) + 1.2 * (d < 2.2 + .8 * wave(X, 11, 3)) - 1.1 * np.clip(d / 44, 0, 1) - .9 * (bnoise(X, Y * 2.4, 15, 7, 7) > .55)).astype(int)
    for q in np.unique(k[m]): fill(A, m & (k == q), color(EARTH.new(L=.635, C=.070, h=48), q, 0))
    for x in range(0, X.shape[1], 118): z = m & (np.abs(X - x - 40 - .08 * d) < 7 + .10 * d); fill(A, z, color(EARTH.new(L=.66, C=.058, h=52), 1, 0)); fill(A, z & (X > x + 43), color(EARTH.new(L=.62, C=.06, h=44), -1, 0))      # 撑土台的石垛
    save(fog(Image.fromarray(A), .34), '后街')
SOIL = [Mat(.600, .078, 40, 0), Mat(.555, .078, 37, 0), Mat(.510, .074, 33, 0), Mat(.465, .068, 29, 0), Mat(.425, .060, 24, 0)]
def ground():                                          # 主层的路和路底下：一层踩实的碎瓦石片，往下是一层层土。正面剖开看，没有往里退的地
    im, X, Y = new('主'); D = Y - GL; m = D >= 0; b_ = [4, 13, 25, 38]; lv = np.zeros(X.shape, int)
    for i, t in enumerate(b_): lv += D > t + (.6 if i == 0 else 3.4) * wave(X, 71 + 9 * i, 30 + i) + (.5 if i == 0 else 1.2) * wave(X, 17, 40 + i) + .4 * wave(X, 4, 50 + i)
    n = bnoise(X, Y * 1.9, 27, 11, 8) + .4 * bnoise(X, Y * 2, 8, 6, 9); k = np.round(1.1 * n).astype(int)
    for i in range(5):
        for q in range(-2, 3): fill(im, m & (lv == i) & (k == q), color(SOIL[i], q, 0))
    r = np.random.default_rng(6)
    def chunk(cx, cy, w, h, M, d=0., rot=0.):
        x, y = (X - cx) * math.cos(rot) + (Y - cy) * math.sin(rot), -(X - cx) * math.sin(rot) + (Y - cy) * math.cos(rot); q = (np.abs(x) / w) ** 3 + (np.abs(y) / h) ** 3 + .22 * wave(X * 1. + cy, 2.4, int(cx) % 9) < 1; q &= m; fill(im, q, color(M, d, 0)); fill(im, q & ((x < -w * .3) | (y < -h * .3)) & (x < w * .4), color(M, d + 1, 0)); fill(im, q & (y > h * .35), color(M, d - 1, 0))
    for _ in range(84): cy = GL + 8 + 46 * r.uniform() ** .8; w = r.uniform(1.4, 4.4) * (1 + .8 * (r.uniform() < .15)); chunk(r.uniform(0, X.shape[1]), cy, w, w * r.uniform(.5, .8), [T_BURN, ROCK_.new(C=.032, h=46), CLAY.new(C=.066), T_OLD][r.integers(0, 4)].new(L=.655 - .0046 * (cy - GL)), -1, r.uniform(-.4, .4))      # 土里埋着的碎瓦、石头
    x = 0.                                              # 路面：一片挨一片的碎瓦、扁石头，厚薄不一；踩得最多的地方只剩土
    while x < X.shape[1]:
        w = r.uniform(6, 15); h = r.uniform(2.6, 4.6)
        if r.uniform() < .84: M = [Mat(.735, .044, 62, 0), Mat(.70, .052, 52, 0), T_BUFF, Mat(.69, .030, 70, 0)][r.integers(0, 4)]; z = (X >= x) & (X < x + w - .8) & (D >= 0) & (D < h - .6 * (np.abs(X - x - w / 2) > w * .36)); d = r.uniform(-.7, .7); fill(im, z, color(M, round(d), 0)); fill(im, z & (D < 1), color(M, round(d + 1.2), 0)); fill(im, z & ((D >= h - 1.5) | (X > x + w - 2.2)) & (D >= 1), color(M, round(d - 1.4), 0))
        else: fill(im, (X >= x) & (X < x + w) & (D >= 0) & (D < 1.6), color(SOIL[0], 2, 0))
        x += w
    out = Image.fromarray(im)
    for i in range(17): t = prop_png(tuft(int(r.integers(5, 10)), i, GRASS.new(h=95 + r.uniform(-8, 6), C=.062, L=.60)))[0]; x_ = [30, 52, 66, 214, 222, 496, 504, 527, 668, 676, 700, 712, 806, 862, 878, 930, 944][i]; put(out, t, x_, GL - t.height + 1)
    save(out, '路')
ROCK_ = Mat(.60, .020, 60, 0)
def bigtree(h=176, seed=4):                             # 槐树：粗干分杈，几大团叶子摊得很宽，叶缝里漏天
    r = np.random.default_rng(seed); p = Pad(196, h + 6); c = 92; B = Mat(.545, .036, 50, 0); m = Mat(.605, .052, 114, 0)
    def limb(pts, w0, w1, k=0.):
        n = 60; P = np.array(pts, float); t = np.linspace(0, len(P) - 1, n); 
        for a in t: i = min(int(a), len(P) - 2); f = a - i; f = f * f * (3 - 2 * f); q = P[i] * (1 - f) + P[i + 1] * f; w = w0 + (w1 - w0) * a / (len(P) - 1); z = np.hypot((p.X - q[0]), (p.Y - q[1]) * .7) < w; dx = (p.X - q[0]) / w; p.put(z, B, k + np.round(1.6 - 3.2 * (dx + .75) / 1.6 + .8 * wave(p.X * 1.6 + 2 * wave(p.Y, 17, 2), 2.7, seed) * (w > 3)))
    limb([(c - 34, 124), (c - 20, 98), (c - 4, 72)], 2.4, 5.); limb([(c + 50, 120), (c + 26, 96), (c + 6, 66)], 2.2, 5.); limb([(c + 8, 150), (c + 2, 110), (c, 70)], 2.4, 5.4); limb([(c, 78), (c + 3, 40), (c - 2, 0)], 7, 9.6)
    for a, w in ((-11, 6), (10, 6)): limb([(c - 1 + a * .4, 15), (c - 1 + a, 3), (c + a * 1.9, 0)], 4.4, 2.2)
    for bx, by, rx, ry in ((30, 124, 26, 15), (150, 122, 30, 16), (66, 140, 32, 19), (122, 146, 34, 19), (94, 160, 34, 15), (22, 111, 18, 9), (92, 128, 27, 14), (166, 110, 20, 9), (56, 116, 20, 10), (128, 124, 22, 11)):
        dx, dy = (p.X - bx) / rx, (p.Y - by) / ry; n = .24 * bnoise(p.X, p.Y, 6, 5, seed + int(bx)) + .10 * bnoise(p.X, p.Y, 2.5, 2.3, seed + int(by)); q = np.hypot(dx, dy) + n * 1.3; z = q < 1; p.dark((np.hypot((p.X - bx - 2) / rx, (p.Y - by + 4) / ry) + n < 1.05) & ~z, -1.4); p.put(z, m, np.round(2.1 * (-dx * .55 + dy * .8) + 2.6 * n + .2)); hole = (bnoise(p.X, p.Y, 5, 4, seed + int(rx) + int(bx)) > .72) & (q > .55) & z; p.I[hole] = -1
    a = np.pad(p.I >= 0, 1); p.I[sum(np.roll(np.roll(a, i, 0), j, 1).astype(int) for i in (-1, 0, 1) for j in (-1, 0, 1))[1:-1, 1:-1] < 4] = -1; return p.spr()
def yardrack():                                        # 晾坯的竹架：上面能走。一排排瓦坯摊在板上，底下挂着挡太阳的草帘
    b = Town('zhujia', X=214, Y=170, Z=60, left=8, right=12, front=4, wob=.5); T = 128; BAM = Mat(.70, .062, 78, .4, (4, 11), lambda u, v, s: -1.2 * (np.mod(v + 7 * cellrand(0, int(s) % 60, 3), 17) < 1) + .5 * (np.mod(v + 7 * cellrand(0, int(s) % 60, 3), 17) > 15.6)); MATT = STRAW_.new(L=.74, tex=lambda u, v, s: .7 * wave(v, 2.4, s) - .8 * (np.mod(u + 2 * wave(v, 9, s), 11) < 1) * (wave(v, 7, s) > -.3))
    for x in (6, 74, 146, 208): b.post(x, 12, 0, T - 5, 4.2, BAM); b.post(x + 5, 40, 0, T - 5, 3.4, BAM.new(L=.62))
    for y, z in ((T - 5, 9), (62, 9)): b.bbox(0, 214, y - 3, y + .4, z, z + 3, BAM.new(tex=lambda u, v, s: -1.1 * (np.mod(u, 31) < 1)), b=1.)
    b.stay((8, 64, 11), (72, 120, 11), 2.6, BAM.new(tex=None)); b.stay((148, 120, 11), (206, 64, 11), 2.6, BAM.new(tex=None)); b.box(-2, 216, T - 7, T - 1, 13, 40, OAK.new(L=.50, tex=None)); b.bbox(-4, 218, T - 4.4, T, 4, 46, OLDW.new(L=.66, tex=lambda u, v, s: .5 * wave(u, 9, s) - 1.2 * (np.mod(u + 9 * wave(u, 60, 2), 43) < 1)), b=1., sides='lrt')
    for x in (7, 33, 73, 112, 131, 147, 188, 208): b.beamend(x, T - 7, 2, 30, 1.9, BAM.new(tex=None, L=.60))
    b.box(78, 143, 74, T - 6, 16, 17.4, MATT); b.bbox(76, 145, 72, 75, 15, 18.4, BAM.new(tex=None), b=.8); p = Pad(40, 44); cloth(p, 2, 37, 42, 36, LINEN.new(L=.80, C=.028), 21, stripe=(MUST, 60, 3), sag=2.4); b.sprite(180, T - 48, 14, p.spr())
    b.bbox(10, 142, 12, 15, 30, 42, OLDW.new(L=.60, tex=None)); [b.bbox(x, x + 3, 0, 12, 32, 36, OAK.new(tex=None)) for x in (14, 74, 136)]; [b.sprite(x, 15, 36, tiles_stack(n, r_, s_, .1)) for x, n, r_, s_ in ((36, 4, 3, 2), (72, 3, 2, 3), (110, 5, 3, 6))]; b.sprite(178, 0, 30, tiles_stack(6, 4, 8, .5))
    g = np.random.default_rng(9); x = 6                 # 架面上摊着的瓦坯和坯罐
    while x < 204:
        if g.uniform() < .55: n = int(g.integers(3, 6)); p = Pad(n * 7 + 6, 8); [p.put((np.hypot((p.X - 6 - i * 7) / 3.8, p.Y / 5.4) < 1), [WET.new(L=.60), BISQ, CLAY][(i + n) % 3].new(tex=None), 1.1 - 2.2 * (p.X - 6 - i * 7 > .8)) for i in range(n)]; b.sprite(x + n * 3.5, T, 20, p.spr()); x += n * 7 + 5
        else: r_ = g.uniform(4, 5.4); b.sprite(x + r_, T, 22, jar(r_, g.uniform(8, 14), [BISQ, CLAY, WET.new(L=.56)][g.integers(0, 3)].new(tex=None), [P_JAR, P_POT, P_JUG][g.integers(0, 3)])); x += 2 * r_ + g.uniform(3, 16)
    a, ox = lit_png(b); save(a, '竹架'); return ox
def foreground():                                      # 前景：贴着镜头的几样东西，在阴影里、少细节、只占边上
    im, X, Y = new('前景'); out = Image.fromarray(im); w = X.shape[1]; dim = Mat(.46, .056, 38, 0)
    for x, h, s_ in ((36, 22, 1), (58, 16, 2), (470, 19, 3), (488, 25, 4), (842, 20, 5), (1010, 24, 6), (1030, 16, 7)): t = prop_png(tuft(h, s_, Mat(.46, .042, 90, 0)))[0]; put(out, t, x, H + 3 - t.height)
    for x, r, h, P in ((300, 19, 44, P_JAR), (334, 13, 24, P_BOWL), (720, 22, 40, P_VAT), (1096, 18, 46, P_JAR)): t = prop_png(jar(r, h, dim.new(L=.45 + .02 * (r % 3)), P, paint=band(.60, .72, dim.new(L=.53, C=.045, h=60))))[0]; put(out, t, x, H + 17 - t.height)
    save(out, '前景')
CH = ROOT / 'art' / 'characters'; FR = dict(octo=(96, 80, 48, 60)); _sheet = {}
def folk(n, fr, flip=False):
    w, h, ax, ay = FR.get(n, (80, 68, 36, 63)); a = _sheet.setdefault(n, Image.open(CH / n / f'{n}.png').convert('RGBA')); c = a.width // w; q = a.crop((fr % c * w, fr // c * h, fr % c * w + w, fr // c * h + h)); ax = w - 1 - ax if flip else ax; return (q.transpose(Image.FLIP_LEFT_RIGHT) if flip else q), ax, ay
def person(im, n, x, y, fr=0, flip=False, sh=True):      # y：脚踩的那条线（第一行地面）
    q, ax, ay = folk(n, fr, flip); bb = q.getbbox()
    if sh: put(im, shadow(np.array(q.crop((bb[0], bb[1], bb[2], ay + 1)))), x - ax + bb[0], y)
    put(im, q, x - ax, y - ay)
def mainlayer(walls=True, folks=(), inside=()):
    im = Image.new('RGBA', (W, H)); t = Image.open(BG / '竹架.png'); put(im, t, RACK - 8, GL - t.height + 4); tr = Image.open(BG / '槐树.png'); road = Image.open(BG / '路.png'); im.alpha_composite(road.crop((0, 0, W, H))); JJ = {}
    put(im, tr, TREE - 92, GL - tr.height + 1)
    for id, hx in HX.items():
        J = json.loads((OUT / id / f'{id}.json').read_text()); JJ[id] = (J, hx - J['x0']); draw(im, id, hx - J['x0'], GL - J['base'], walls, mid=lambda: [person(im, n, hx + x, GL - y, fr, fl, False) for i, n, x, y, fr, fl in inside if i == id and not walls])
    p = Image.open(BG / '木板.png'); put(im, p, HX['pi'] + 232, GL - 112)      # 两家屋顶之间搭的板
    for n, x, y, *a in folks:
        if isinstance(y, tuple): J, ox = JJ[y[0]]; s = J['stand'][y[1]]; q = y[2]; x = round(ox + s[0][0] + (s[1][0] - s[0][0]) * q); y = round(GL - J['base'] + s[0][1] + (s[1][1] - s[0][1]) * q)
        person(im, n, x, y, *a)
    return im
def view(cam, main, w=VW):
    im = Image.new('RGBA', (w, H))
    for n in ('天', '云', '远原', '远镇', '后街'): a = LAY.setdefault(n, Image.open(BG / f'{n}.png')); put(im, a, -round(cam * SPEED[n]), 0)
    put(im, main, -cam, 0); put(im, LAY.setdefault('前景', Image.open(BG / '前景.png')), -round(cam * SPEED['前景']), 0); return im
LAY = {}
FOLK = lambda t=0: [('sand_kid', 498, GL, [0, 0, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12][t % 13] if t else 0), ('sand_counter', 178, GL, 0, True), ('octo', 0, ('pi', '屋顶', .52), t // 2 % 6, False, False), ('sand_pacer', 700 - round(t * 2.6) if t else 330, GL, 6 + t % 8 if t else 8, bool(t)), ('sand_porter', 650, GL, 0, True)]
def out(im, n, k): im.save(PRE / f'{n}.png'); im.resize((im.width * k, H * k), 0).save(PRE / f'{n}_{k}倍.png')
if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] != '摆':
        sky(); plain(); fartown(); backstreet(); ground(); yardrack(); foreground(); prop_png(bigtree())[0].save(BG / '槐树.png'); p = Pad(70, 6); p.put((p.X > 1) & (p.X < 68) & (p.Y > 1.2 + .4 * wave(p.X, 13, 2)) & (p.Y < 5), OLDW.new(tex=None), .4 + .6 * wave(p.X, 11, 3) + .9 * (p.Y > 4) - 1. * (p.Y < 2.4)); prop_png(p.spr())[0].save(BG / '木板.png')
    m = mainlayer(True, FOLK()); out(view(212, m), '定调图', 4)
    def strip(m):                                       # 街景：主层全长；后面几层按镜头在正中间的位置铺，两头不够就补远原的边
        im = Image.new('RGBA', (W, H))
        for n in ('天', '云', '远原', '远镇', '后街'):
            a = Image.open(BG / f'{n}.png'); x = -14 if n == '后街' else (W - a.width) // 2; f = a.transpose(Image.FLIP_LEFT_RIGHT); put(im, f, x - a.width, 0); put(im, f, x + a.width, 0); put(im, a, x, 0)
        im.alpha_composite(m); return im
    out(strip(m), '街景', 2); out(strip(mainlayer(False, [f for f in FOLK() if f[0] in ('sand_counter', 'sand_kid')], [('pi', 'octo', 92, 60, 1, False), ('yan', 'sand_porter', 62, 1, 0, True)])), '街景_前墙淡掉', 2)
    if 'gif' in sys.argv:
        N = 160; fs = []
        for i in range(N): t = i / (N - 1); e = t * t * (3 - 2 * t); fs.append(view(round((W - VW) * (.35 * t + .65 * e)), mainlayer(True, FOLK(i // 2 + 1))).convert('RGB').resize((VW * 2, H * 2), 0))
        pal = Image.new('RGB', (VW * 2, H * 2 * 4)); [pal.paste(fs[i], (0, H * 2 * j)) for j, i in enumerate((0, N // 3, 2 * N // 3, N - 1))]; pal = pal.quantize(256, method=Image.MEDIANCUT, dither=0); q = [f.quantize(palette=pal, dither=0) for f in fs]; q[0].save(PRE / '平移.gif', save_all=True, append_images=q[1:], duration=[700] + [50] * (N - 2) + [900], loop=0, optimize=False); print('gif', (PRE / '平移.gif').stat().st_size // 1024, 'KB')
