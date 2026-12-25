"""碎瓦坡标杆：后面四层。标杆.py 远一 | 远二 | 后二 | 后一。坐标 = 本地坐标（世界减 1960,460）；慢层的 x 是镜头在 CAM0 时的位置。"""
from 镇 import *
BG = OUT / '标杆_碎瓦坡'; BL = BG / '_层'; BL.mkdir(parents=True, exist_ok=True); (BG / '件').mkdir(exist_ok=True); CAM0 = 2590; FOOT = (200, 203)
SPEED = dict(后二=.60, 后一=.82, 最前=1.35)
FADE = dict(最前=(220, 248))                             # 镜头 y 从几开始淡、到几淡完：再往下大缸的平底和草根会悬在半空
def seen(n, cy):                                         # 这一层还剩多少不透明；算法和 标杆_镇里/_层/说明.json 的「淡」一样
    if n not in FADE: return 1.
    a, b = FADE[n]; t = min(1., max(0., (b - cy) / (b - a))); return t * t * (3 - 2 * t)
HZ = 146.
def bsave(img, x0, y0, n): im = Image.fromarray(img) if not isinstance(img, Image.Image) else img; im.save(BL / f'{n}.png'); (BL / f'{n}.json').write_text(json.dumps([x0, y0]))
def air(M, t, L=.800, C=.036, h=48):                    # 隔着空气：越远越往地平线的颜色靠
    a = np.array([M.C * math.cos(math.radians(M.h)), M.C * math.sin(math.radians(M.h))]) * (1 - t) + np.array([C * math.cos(math.radians(h)), C * math.sin(math.radians(h))]) * t; return M.new(L=M.L * (1 - t) + L * t, C=float(np.hypot(*a)), h=float(np.degrees(np.arctan2(a[1], a[0])) % 360), hue=0)
ROCK = Mat(.600, .060, 38, .5, (15, 9)); HARDR = Mat(.690, .044, 58, .4, (17, 5)); SHADR = Mat(.520, .060, 26, .4, (9, 13)); DUST = Mat(.655, .050, 46, .5, (21, 7)); SAGE = Mat(.600, .050, 100, .3); BRICKO = Mat(.590, .070, 40, .5, (7, 5)); WOODO = Mat(.560, .036, 58, .4, (9, 5))
def mesa(S, xa, xb, yt, yb, tal, t, seed, z=0, bands=((.0, .10), (.36, .44)), rib=11, cliff=.5):      # 平顶山：上半截是崖，下半截是塌下来的坡
    X, Y = S.X, S.Y; d = (Y - yt - 1.4 * wave(X, 23, seed) - .7 * wave(X, 7, seed + 1)) / (yb - yt); u = np.clip((d - cliff) / (1 - cliff), 0, 1) ** .85; e = 2.2 * wave(Y, 9, seed + 2) + 1.2 * wave(Y, 4, seed + 3); xl, xr = xa - tal * u - e, xb + tal * u * 1.15 + 1.8 * wave(Y, 8, seed + 4); m = (d > 0) & (d < 1.05) & (X > xl) & (X < xr)
    f = wave(X + 3 * wave(Y, 21, seed + 5), rib, seed + 6) + .5 * wave(X, rib * .45, seed + 7); k = np.clip(np.minimum(X - xl, xr - X) / 9, 0, 1); zz = z + 5 * np.sqrt(k) + 1.1 * f * (d < cliff + .12) + 1.3 * fnoise(X, Y, rib * 1.7, 9, seed + 8); S.put(zz, m, air(ROCK, t), over=True); S.stain(m & (d > cliff + .04 * f), air(DUST, t), 0)
    for a, b in bands: S.stain(m & (d > a + .015 * f) & (d < b + .02 * f), air(HARDR, t), .3)
    cr = np.abs(wave(X + 2.4 * wave(Y, 13, seed + 9), rib * 1.7, seed + 10)) < .07 + .05 * d; S.stain(m & (d < cliff * (.6 + .5 * bnoise(X, Y, 9, 60, seed + 11))) & cr & (d > .05), air(SHADR, t), 0); return m
def pillar(S, cx, yb, h, w, t, seed, z=2):              # 风蚀的石柱：硬层挺出来，软层细下去；层厚不一，帽子歪的
    X, Y = S.X, S.Y; r = np.random.default_rng(seed + 500); d = (yb - Y) / h; ks = np.cumsum(np.r_[0, r.uniform(.5, 1.6, 6)]); ks = ks / ks[-1]; ws = np.r_[1.25, .95, r.uniform(.62, .8), r.uniform(.72, .9), r.uniform(.46, .58), r.uniform(.8, 1.05), .62]; R = w * np.interp(d, ks, ws) + .7 * wave(Y, 5, seed + 1) + .4 * wave(Y, 2.4, seed + 3); q = X - cx - w * .3 * np.clip(d - .75, 0, 1) * (1 if seed % 2 else -1) * 3 - 1.2 * wave(Y, 17, seed + 2)
    m = (d > -.02) & (d < 1 + .03 * wave(X, 5, seed)) & (np.abs(q) < R); S.put(z + .55 * np.sqrt(np.clip(R * R - q * q, 0, None)) + .8 * wave(X, 5, seed + 5), m, air(ROCK, t), 0, over=True); [S.stain(m & (np.abs(d - k_ - .02 * wave(X, 7, seed)) < .035), air(HARDR, t), .2) for k_ in (ks[2], ks[4])]; S.stain(m & (d > .87), air(HARDR, t), .1)
def bush(S, x, y, w, t, seed, tall=1.):                 # 矮树：一根斜干顶几团叶子
    r = np.random.default_rng(seed); S.rod(x, y + 1, x + w * .15, y - w * .75 * tall, max(1.2, w * .11), air(LOG, t), z=6, grain=False); [S.dome(x + w * .12 + r.uniform(-.55, .55) * w, y - w * (.85 + r.uniform(0, .35)) * tall, w * r.uniform(.3, .46), w * r.uniform(.17, .27), 3, air(SAGE.new(L=.60 + .03 * r.normal()), t), z=7, seed=seed + i, rough=.35) for i in range(6)]
def far1():
    x0, y0 = 2400, 70; S = Relief(x0, y0, 920, 84, base=HZ); t = .74
    for a in ((2470, 2552, 122, 26, 11), (2608, 2650, 131, 16, 12), (2716, 2838, 112, 34, 13), (2900, 2926, 126, 14, 14), (2990, 3090, 118, 30, 15), (3176, 3204, 124, 18, 16)): mesa(S, a[0], a[1], a[2], HZ + 3, a[3], t + .05, a[4], rib=7)
    for a in ((2538, 2590, 129, 22, 21), (2668, 2712, 133, 20, 22), (2850, 2876, 121, 20, 23), (2946, 2990, 132, 26, 24), (3104, 3170, 127, 26, 25)): mesa(S, a[0], a[1], a[2], HZ + 4, a[3], t - .07, a[4], z=6, rib=6)
    S.light(gain=.42, amb=-.1, T=7); bsave(S.paint(None), x0, y0, '远一')
def far2():
    x0, y0 = 2400, 60; S = Relief(x0, y0, 1060, 380, base=300); X, Y = S.X, S.Y; t = .50; gd = 259 + 5 * wave(X, 83, 701) + 1.5 * wave(X, 19, 702) + 190 * (1 - sm(2520, 2700, X)) + 190 * sm(3300, 3440, X); S.put(1 + 1.2 * wn(X, Y, 61, 11, 703), Y > gd, air(DUST.new(L=.63, C=.062, h=44), t - .12), over=True)
    # 靠近地平线：大缸、鼓楼、石柱
    q = np.abs(X - 2604); w = np.interp(Y, [128, 131, 134, 139, 145, 153, 158], [5, 5, 4.4, 8, 9.2, 8, 6]); S.put(3 + .7 * np.sqrt(np.clip(w * w - q * q, 0, None)), (q < w) & (Y > 128) & (Y < 158), air(BRICKO, t), 0, over=True); [S.rod(a, 128, a, 158, 1.2, air(WOODO, t - .1), z=2, grain=False) for a in (2616, 2620)]; S.rod(2596, 128, 2621, 128, 1.2, air(WOODO, t - .1), z=9, grain=False)
    for a, h, w_, s in ((2676, 34, 6.5, 1), (2692, 22, 5, 2), (2703, 13, 4, 3), (2978, 40, 7.5, 5), (2999, 25, 5, 6)): pillar(S, a, 164 + s % 3, h, w_, t + .04, s)
    b = air(BRICKO.new(L=.62), t); x = 2886; S.slab(x - 14, 138, x + 14, 160, 3, b, z=2, seed=3, rough=.4); S.put(1, (np.abs(X - x) < 3.4) & (Y > 148) & (Y < 160), air(SHADR, t - .15), -1, over=True)      # 集市的鼓楼
    for y, w_, h in ((133, 13, 5), (125, 9, 5)): S.slab(x - w_ * .62, y, x + w_ * .62, y + 6, 3, air(WOODO.new(L=.60), t), z=3, seed=y); S.poly([(x - w_ - 3, y + .6), (x - w_ * .5, y - h), (x + w_ * .5, y - h), (x + w_ + 3, y + .6)], 8, air(Mat(.50, .034, 60), t - .1), 0, over=True)
    for i, (a, w_, h) in enumerate(((2862, 9, 7), (2870, 7, 9), (2904, 8, 8), (2913, 12, 6), (2925, 7, 9), (2852, 7, 5))): S.slab(a, 160 - h, a + w_, 161, 2, air(BRICKO.new(L=.64 + .02 * (i % 3)), t + .04), z=1 + i % 2, seed=i, rough=.3); S.rod(a - 1, 160 - h, a + w_ + 1, 160 - h, 1.6, air(Mat(.52, .05, 40), t), z=5, grain=False)
    # 往近来：两道台地，一道比一道深
    mesa(S, 2744, 2960, 206, 262, 60, t - .06, 31, z=4, rib=17, cliff=.42); mesa(S, 3030, 3230, 186, 268, 54, t - .08, 33, z=5, rib=19, cliff=.46); mesa(S, 2880, 3090, 262, 352, 90, t - .18, 37, z=8, rib=21, cliff=.36)
    for a, y, h, w_, s in ((2990, 262, 52, 9, 8), (2716, 246, 40, 8, 9), (3006, 264, 27, 6, 10)): pillar(S, a, y, h, w_, t - .14, s, z=12)
    for a, y, w_, s in ((2800, 207, 9, 1), (2816, 208, 6, 2), (2926, 208, 8, 3), (3110, 187, 9, 4), (2946, 263, 10, 5), (3052, 262, 8, 6), (2640, 178, 7, 7), (2770, 176, 6, 8), (3060, 172, 7, 9)): bush(S, a, y, w_, t - .12, s)
    S.light(gain=.55, amb=-.05, T=12); img = S.paint(None)
    # 扬起来的沙：几缕贴着地走，头上散开
    for i, (cx, cy, ln, h) in enumerate(((2742, 172, 58, 9), (3130, 160, 44, 7), (2900, 196, 70, 6))): u = (X - cx) / ln; m = (np.abs(u) < 1) & (np.abs(Y - cy + 5 * u + 1.6 * wave(X, 13, 60 + i)) < h * (1 - u * u) * (.35 + .4 * (u + 1) / 2 + .3 * bnoise(X, Y, 11, 5, 63 + i))); img[m] = (*from_lch(.835, .036, 62)[:3], 255); lo = m & (Y - cy + 5 * u > h * .12); img[lo] = (*from_lch(.805, .042, 54)[:3], 255)
    bsave(img, x0, y0, '远二')
YEARS = [(.66, .080, 44), (.62, .030, 60), (.70, .062, 70), (.55, .060, 28), (.645, .074, 36), (.72, .030, 84), (.585, .052, 20), (.665, .070, 58), (.53, .036, 40), (.61, .070, 40)]
def rotp(X, Y, cx, cy, deg): a = math.radians(deg); return (X - cx) * math.cos(a) + (Y - cy) * math.sin(a), -(X - cx) * math.sin(a) + (Y - cy) * math.cos(a)
def jar(S, cx, cy, prof, M, tilt=0, z=6, cut=None, inner=None, seed=0, bulge=.62, rim=3.):      # 罐子：prof = [(从口往下的距离, 半径)]；cut(u, v) 为真的地方碎掉了，露出里面
    H = prof[-1][0]; v_ = S.view(cx - H * 1.3, cy - H * 1.3, cx + H * 1.3, cy + H * 1.6); u, v = rotp(v_.X, v_.Y, cx, cy, tilt); R = np.interp(v, [p[0] for p in prof], [p[1] for p in prof]); m = (np.abs(u) < R) & (v > 0) & (v < H); zz = z + bulge * np.sqrt(np.clip(R * R - u * u, 0, None)); c = cut(u, v) if cut else np.zeros(m.shape, bool)
    if cut is not None and inner is not None: v_.put(z - 5 + .25 * np.abs(u), m & c & (v > rim * .5), inner, -1.2 - 1.1 * np.clip(1 - np.abs(u) / np.maximum(R, 1), 0, 1), over=True)
    v_.put(zz, m & ~c, M, 0, over=True); v_.put(zz + 1.2, m & ~c & (v < rim), M, .5, over=True); return v_, u, v, m & ~c
def shards(S, line, xa, xb, n, seed, t, deep=(1, 30), size=(2.4, 6), z=4, mats=YEARS, tilt=.24):      # 一层碎瓦：深处先放，后来的压在上面
    r = np.random.default_rng(seed)
    for x, u in sorted(((r.uniform(xa, xb), r.uniform() ** 1.3) for _ in range(n)), key=lambda q: -q[1]):
        y = float(line(np.array(x))) + deep[0] + u * deep[1]; g = float(line(np.array(x + 5)) - line(np.array(x - 5))) / 10; an = math.atan(g) + r.normal() * tilt; w = r.uniform(*size) * (1.25 - .5 * u); th = w * r.uniform(.30, .5); L, C, h = mats[int((u * 6 + 2.2 * float(wave(np.array(x), 47, seed)) + r.uniform(0, 2.2)) % len(mats))]; c_, s_ = math.cos(an), math.sin(an)
        q = [(-w, -th * .5), (-w * .65, -th), (w * r.uniform(.5, .95), -th), (w, -th * .3), (w * .75, th), (-w * .8, th)]; S.poly([(x + a * c_ - b * s_, y + a * s_ + b * c_) for a, b in q], z + r.uniform(0, 1.6), air(Mat(L, C, h, .2, (4, 3)), t), r.uniform(-.6, .5))
P2 = [(2400, 330), (2640, 262), (2730, 206), (2776, 184), (2858, 187), (2890, 199), (2930, 186), (2990, 151), (3022, 146), (3050, 155), (3132, 246), (3180, 300), (3222, 345), (3262, 372), (3330, 388), (3400, 401), (3430, 412)]
def p2(x): return line_at(P2, x) + 2.2 * wave(x, 41, 301) + 1.3 * wave(x, 13, 302) + .6 * wave(x, 5, 303)
def back2():                                            # 坡后二：更早的一座碎瓦山，早就没人倒了，长了草；顶上是塌掉的老窑
    x0, y0 = 2400, 70; S = Relief(x0, y0, 1030, 370, base=400); X, Y = S.X, S.Y; t = .47; g = p2(X); D = Y - g; m = D > 0; earth = air(Mat(.585, .064, 42, .5, (19, 9)), t); S.put(2 + 2.4 * wn(X, Y, 47, 23, 310) + 1.2 * wn(X, Y, 15, 9, 311), m, earth, over=True)
    # 老窑剩下的墙：高高低低，一个塌了半边的窑门，旁边半截烟囱
    top = np.interp(X, [2756, 2768, 2770, 2788, 2790, 2806, 2822, 2830, 2843, 2846, 2872], [186, 160, 151, 149, 143, 146, 158, 161, 160, 171, 192]) + 1.4 * wave(X, 6, 320) + .8 * wave(X, 2.6, 321); w = (Y > top) & (Y < g + 5) & (X > 2757) & (X < 2872); S.put(6 + 1.5 * wn(X, Y, 9, 6, 322), w, air(BRICKO.new(L=.575, C=.062), t - .02), over=True); S.stain(w & (Y < top + 3.2), air(HARDR.new(L=.67), t), .2); S.stain(w & (bnoise(X, Y, 15, 9, 323) > .62), air(Mat(.64, .045, 56), t), 0)
    q = np.hypot((X - 2812) / 10, np.minimum(Y - 172, 0) / 13); S.put(-3, (q < 1) & (np.abs(X - 2812) < 10) & (Y > 158) & (Y < g + 5), air(SHADR.new(L=.40), t - .08), 0, over=True); S.put(8, (q >= 1) & (q < 1.34) & (np.abs(X - 2812) < 13.4) & (Y < g + 3) & (Y > 158) & (X < 2820), air(BRICKO.new(L=.62), t), over=True)
    st = (np.abs(X - 2782) < 6.4 - .5 * wave(Y, 9, 324)) & (Y > 118 + 5 * wave(X, 5, 325) + .7 * np.abs(X - 2779)) & (Y < 156); S.put(9 + .7 * np.sqrt(np.clip(45 - (X - 2782) ** 2, 0, None)), st, air(BRICKO.new(L=.60), t), over=True); S.stain(st & (np.abs(Y - 134) < 1.4), air(HARDR, t), 0)
    # 山的坡面：近山脊碎瓦密，往下慢慢被土和草盖住
    for lo, sz, n, sd in (((26, 90), (3, 7), 360, 331), ((3, 40), (2.6, 6), 520, 332)): shards(S, p2, 2880, 3215, n, sd, t, lo, sz, z=4.5)
    S.stain(m & (X > 2700) & (D > 34 + 16 * wave(X, 53, 333)) & (bnoise(X, Y, 23, 11, 334) > .50), earth, -.2)
    # 山腰一条走出来的小路：从右下绕上来，到老窑门口；路外沿垒了几块石头
    pw = np.interp(X, [2816, 2850, 2900, 2960, 3030, 3110, 3180, 3260], [190, 208, 240, 274, 300, 326, 352, 382]) + 3 * wave(X, 37, 340) + 1.2 * wave(X, 11, 344); wd = 2.0 + 1.6 * wave(X, 23, 341); pm = m & (np.abs(Y - pw) < wd) & (X > 2826) & (X < 3256); S.stain(pm, air(Mat(.645, .052, 48, .5, (13, 3)), t), .3); S.stain(m & (Y > pw + wd) & (Y < pw + wd + 1.4) & (X > 2826) & (X < 3256) & (wave(X, 17, 345) > -.1), None, -.7)
    for x, w_, s in ((2742, 13, 11), (2868, 8, 12), (2916, 9, 13), (3142, 15, 14), (3206, 10, 15), (3064, 8, 16), (3292, 14, 17), (3310, 8, 18)): bush(S, x, float(p2(np.array(float(x)))) + 1, w_, t - .06, s)
    for x, y, h in ((3000, 220, 8), (3012, 223, 6), (3088, 268, 8), (2960, 262, 7), (3162, 312, 8), (3040, 300, 9), (3052, 304, 7)): S.grass(x, y, h * .7, 11, air(SAGE.new(L=.56), t - .06), int(x), z=9)
    # 山顶插着一根歪杆，剩半面褪了色的布
    S.rod(3021, 150, 3026, 112, 1.8, air(LOG, t), z=8); S.poly([(3026, 114), (3043, 119), (3039, 124), (3044, 131), (3025, 127)], 9, air(Mat(.66, .055, 30), t), 0, over=True)
    S.light(gain=.62, amb=.0, T=18); bsave(S.paint(None), x0, y0, '后二')
P1 = [(2480, 215), (2570, 176), (2650, 178), (2716, 203), (2772, 236), (2806, 262), (2830, 270), (2920, 277), (2950, 296), (2992, 334), (3030, 360), (3068, 378), (3110, 386), (3190, 391), (3290, 398), (3350, 412), (3420, 432)]
def p1(x): return line_at(P1, x) + 1.8 * wave(x, 29, 401) + 1.1 * wave(x, 9, 402) + .5 * wave(x, 4, 403)
def plank(S, x0, y0, x1, y1, w, M, z, seed, k=0): S.rod(x0, y0, x1, y1, w, M, z=z, seed=seed, k=k, flat=.12)
def back1():                                            # 坡后一：离得近的一道土肩：断了的滑槽、半埋的大缸、烧塌的罐子、吊土的三脚架
    x0, y0 = 2480, 50; S = Relief(x0, y0, 940, 390, base=400); X, Y = S.X, S.Y; t = .09; g = p1(X); D = Y - g; m = D > 0; S.put(2 + 2.6 * wn(X, Y, 33, 17, 410) + 1.3 * wn(X, Y, 11, 7, 411), m, air(Mat(.545, .068, 38, .5, (17, 8)), t), over=True); S.stain(m & (D < 2.6 + wave(X, 9, 412)), air(Mat(.66, .058, 46), t), .5)
    shards(S, p1, 2600, 2815, 210, 415, t, (1, 26), (2.6, 7), z=5); shards(S, p1, 2948, 3080, 170, 416, t, (1, 30), (2.6, 7), z=5)
    W = lambda k=0: air(LOG.new(L=.545 + .02 * k, C=.044, h=54 + 3 * k), t)
    # 倒瓦的滑槽：三节，第二节底板掉了几块，第三节断了头栽在坡上
    for x, y in ((2636, 127), (2676, 148), (2716, 168), (2752, 188)): b = float(p1(np.array(float(x)))) + 5; plank(S, x, y, x - 5, b, 2.8, W(-1), 4, x); plank(S, x + 3, y + 2, x + 9, b + 2, 2.4, W(-2), 3, x + 1)
    plank(S, 2637, 158, 2673, 176, 2., W(-2), 5, 3); plank(S, 2678, 180, 2712, 178, 2., W(-2), 5, 4)
    plank(S, 2606, 112, 2690, 154, 9, W(0), 10, 5); plank(S, 2688, 152, 2762, 190, 8.4, W(1), 9.5, 6); plank(S, 2604, 108.5, 2764, 188, 2.6, W(2), 15, 7); S.dig((X > 2754) & (X < 2770) & (X - 2757 + 3.2 * wave(Y, 3.4, 420) > (Y - 186) * -.6), 40, None); S.I[(S.Z < -20)] = -1; S.Z[S.I < 0] = EMPTY; S.put(2 + 0 * X, m & (S.I < 0), air(Mat(.545, .068, 38, .5, (17, 8)), t), over=True)
    for a, b in ((2640, 129), (2672, 145), (2706, 162), (2737, 178)): plank(S, a, b - 4, a - 4, b + 5, 3, W(-1), 16, a)      # 箍条
    r = np.random.default_rng(421)
    for x in (2622, 2629, 2634, 2659, 2664, 2697, 2701, 2725): y = 108.5 + (x - 2604) * .497; S.poly([(x - 5, y), (x - 3, y - r.uniform(3, 6)), (x + 4, y - r.uniform(1, 4)), (x + 6, y + 3)], 13, air(Mat(*YEARS[x % 10], .2, (4, 3)), t), .3)      # 卡在槽里没滑下去的瓦
    plank(S, 2784, 217, 2806, 266, 7.6, W(0), 9, 8); plank(S, 2790, 215, 2812, 262, 2.4, W(2), 14, 9); S.rod(2771, 256, 2800, 249, 2.6, W(1), z=12)
    # 半埋的大缸：斜着陷在土里，口沿缺了一大块
    M = air(Mat(.665, .046, 66, .5, (9, 5)), .04); gl = air(Mat(.50, .038, 118, .5, (7, 6)), .04); pr = [(0, 20), (4.5, 20), (6.5, 17), (12, 18), (24, 29), (42, 34), (58, 33), (70, 29), (79, 22), (85, 14), (88, 6)]; inn = air(Mat(.385, .045, 28, .4, (7, 5)), t); v_, u, v, ok = jar(S, 2922, 272, pr, M, 102, 4, lambda u, v: u < np.interp(v, [27, 29, 36, 41, 50, 54, 63, 65], [-40, -24, -19, -9, -12, -20, -23, -40]) + 1.2 * wave(v, 3.4, 430), inn, 1, .85, 5); v_.stain(ok & (v < 30 + 6 * wave(u, 9, 431) + 3 * wave(u, 4, 432)), gl, 0); v_.stain(ok & (np.abs(v - 58 - .6 * wave(u, 13, 431)) < 1.5), air(Mat(.58, .05, 40), t), .4); v_.stain(ok & (u > 12 + 4 * wave(v, 13, 433)), air(Mat(.53, .055, 42), t), -.3)
    hm = np.clip(1 - ((X - 2874) / 62) ** 2, 0, 1); S.put(2.5 + 9 * np.sqrt(hm) * np.clip(1 - (Y - g) / 70, 0, 1) + 1.5 * wn(X, Y, 13, 8, 434), (Y > g - 7 * hm + 1.5 * wave(X, 7, 435)) & (Y < g + 60 * hm + 5 * wave(X, 9, 436)) & (hm > 0), air(Mat(.575, .068, 40, .5, (13, 6)), t), over=True)
    for x, h in ((2832, 11), (2840, 8), (2930, 12), (2938, 8)): S.grass(x, float(p1(np.array(float(x)))) + 1, h, 8, air(DRYG if x % 2 else GR, t), x, z=13)
    # 烧塌的一窑罐子：软下来粘成一坨
    for i, (x, y, rx, ry, a) in enumerate(((3012, 340, 14, 17, 0), (3030, 347, 13, 15, 1), (3022, 328, 11, 11, 2), (3046, 361, 12, 12, 3), (3003, 352, 11, 11, 4), (3036, 333, 8, 9, 5))): S.dome(x, y, rx, ry, 9, air(Mat((.50, .57, .47, .54, .45, .60)[i], (.062, .058, .040, .034, .05, .06)[i], (30, 44, 18, 100, 26, 52)[i], .5, (7, 5)), t), z=6 + .8 * i, seed=440 + i, rough=.16, sq=2.5); S.stain((np.abs(X - x) < rx * .55) & (np.abs(Y - y + ry * .72) < 1.5 + .5 * wave(X, 5, i)) & (S.Z > 8), air(SHADR.new(L=.34), t), -.7)
    for x, y, l in ((3016, 346, 9), (3033, 352, 7), (3024, 336, 6)): S.rod(x, y, x + .8, y + l, 2.2, air(Mat(.60, .050, 104, .3), t), z=17, w1=1.)      # 淌下来凝住的釉
    # 坑沿上的三脚架：绳子还绷着（筐单独出图）
    for a, b, w_ in ((3126, 3150, 4.2), (3182, 3154, 4.2), (3160, 3152, 3.4)): S.rod(a, float(p1(np.array(float(a)))) + 2, b, 300, w_, W(0 if w_ > 4 else -2), z=8 if w_ > 4 else 5, w1=2.8, seed=a, wob=.5)
    S.rope([(3147, 306), (3158, 304)], 0, 2.6, air(HEMP, t), 14); S.rope([(3148, 303), (3157, 308)], 0, 2.2, air(HEMP, t), 14); S.dome(3152, 312, 3.6, 4, 3, W(-1), z=12)
    for x, s in ((3226, 9), (3238, 12), (3290, 8), (3104, 8), (3098, 11), (2964, 9), (2700, 8)): S.grass(x, float(p1(np.array(float(x)))) + 1, s, 7, air(GR if x % 4 else DRYG, t), x, z=9)
    S.light(gain=.85, amb=.0, T=22); bsave(S.paint(None), x0, y0, '后一')
if __name__ == '__main__': [dict(远一=far1, 远二=far2, 后二=back2, 后一=back1)[k]() for k in sys.argv[1:]]
