"""镇子后头那两面坡（标杆_镇里 的 后二、后一）：房子是 坡上房.py 画的土墙平顶屋，后一那两棵树从 标杆_镇里/上街.py 拆出来；底下的土坡在这儿重画。
坡分好几道山梁，前后错开，朝左的一面亮、转过去的一面暗；有硬层挑出来的岩檐、冲沟、崩下来的碎土；坡脚拖成一片矮土，和河沟接上。
尺寸、左上角都没变。  桥西坡.py [--交]（不带 --交 只写草稿）"""
import sys, math, types, importlib.util; from pathlib import Path; import numpy as np; from PIL import Image
H0 = Path(__file__).resolve().parent; sys.path[:0] = [str(H0), str(H0.parent / '标杆_镇里')]
import 新土 as XT; from 新土 import *; from 渠形 import at, sm
SC = Path('/private/tmp/claude-501/s/078176767025/scratchpad'); CL = H0.parents[2]; ST_ = CL / 'art/sand_town'
def houses(n):                                          # 只画房子和树：第一笔土坡、后头「坡上的土盖住墙脚」都跳过
    sp = importlib.util.spec_from_file_location('镇里上街', H0.parent / '标杆_镇里/上街.py'); M = importlib.util.module_from_spec(sp); sp.loader.exec_module(M); got = {}; M.msave = lambda im, x0, y0, k: got.update(a=np.array(im), at=(x0, y0)); R = M.Relief; put = R.put; c = [0]
    def put_(s, z, m, mat, *a, **k):
        c[0] += 1; big = np.asarray(m).sum() > 0 and getattr(mat, 'L', 0) and abs(mat.L - PUT[0]) < 1e-9 and abs(mat.C - PUT[1]) < 1e-9
        if c[0] == 1: PUT[:] = [mat.L, mat.C]; return
        if big: return
        return put(s, z, m, mat, *a, **k)
    PUT = [0, 0]; R.put = put_
    try: (M.back2_ if n == '后二' else M.back1_)()
    finally: R.put = put
    return got['a'], got['at']
HILLB = seq(141, ((3, 6), (8, 15), (18, 30)), p=(.24, .20, .13, .17, .15, .11))
def hazy_(lab, k): A = KG.rgb2lab(np.array(lch(.84, .055, 58))[None])[0]; return lab * (1 - k) + A * k
def spur(B, pts, bot, sd, v0, air, LG=(), rib=70, dip=0., fan=.35, rim=1., gl=()):
    """一道山梁。pts 顶上那条线，bot 底。朝左的大面亮，朝右的暗；LG = 岩檐 (y, 厚, 从 x, 到 x)。"""
    X, Y = B.X, B.Y; x = B.xs; tp = at(pts, x) + 2.0 * wave(x, 41, sd + 1) + 1.3 * wave(x, 13, sd + 2) + .7 * wave(x, 5, sd + 3); m = (X >= pts[0][0]) & (X < pts[-1][0]) & (Y >= np.round(tp)[None]) & (Y < bot)
    if not m.any(): return
    d = Y - tp[None]; cx = (pts[0][0] + pts[-1][0]) / 2; yd = Y - dip * .7 * (X - cx) - 5 * wave(X, 71, sd + 40) - 2 * wave(X, 17, sd + 41); st = np.array([-999.] + [q[0] + dip * .7 * (cx - q[2]) for q in sorted(LG)]); tr = np.searchsorted(st, yd)      # 一层岩檐一级，每一级的棱角自己错开
    q = X + fan * d * wave(X, 230, sd + 4) + 5 * wave(Y, 47, sd + 5) + 2.2 * wave(Y, 13, sd + 6) + 83. * tr; w_ = lambda z: wave(z, rib, sd + 7) + .45 * wave(z, rib * .43, sd + 8); g = (w_(q + 2) - w_(q - 2)) * rib * .25; fc = np.where(g > .30, .11, np.where(g > -.12, .015, np.where(g > -.5, -.07, -.13))) * (.55 + .6 * cellrand(tr, sd, 9))
    fc = fc * sm(0, 20, d); fade = sm(0, 200, d); v = v0 + fc + .10 * np.exp(-d / 7.) - .05 * fade + .06 * bn(X, Y, 70, 40, sd + 8)
    T = Board(B.x0, B.y0, B.w, B.h); T.X = X + 170 * sd; T.Y = Y + (dip * 1.6 + .02) * (X - cx) + 37 * sd; face(T, m, v, HILLB, dark=.22, warm=1.2, rough=1.3, gain=.20, cm=.90, air=0, crack=False, gl=[(a + 170 * sd, b, c, e, f, h) for a, b, c, e, f, h in gl]); lab = KG.rgb2lab(T.a[..., :3])
    for i, (y0, th, xa, xb) in enumerate(LG):
        yy = y0 + dip * .7 * (X - xa) + 4 * wave(X, 57, sd + 20 + i) + 1.5 * wave(X, 13, sd + 21 + i); e_ = np.clip(np.minimum(X - xa, xb - X) / 26, 0, 1); t_ = Y - yy; h_ = th * e_ * (.65 + .5 * bn(X, 0 * Y, 19, 9, sd + 22 + i)) + .5; on = m & (e_ > .06) & (d > 5) & (bn(X, 0 * Y, 39, 9, sd + 23 + i) > -.1); lab[..., 0] -= .085 * (on & (t_ >= 0) & (t_ < h_)) + .05 * (on & (t_ >= 0) & (t_ < h_ * .5)); lab[..., 0] += .075 * (on & (t_ >= -2.2) & (t_ < 0)) * (1 + .5 * (t_ < -1.2))
        fr_ = on & (t_ >= h_) & (t_ < h_ + 11 * e_ + 3 * bn(X, Y, 11, 5, sd + 24)); lab[..., 0] += .025 * fr_      # 檐下滑下来的一片细土
    lab = hazy_(lab, air + .30 * np.clip((Y - bot + 120) / 120, 0, 1)[..., None] ** 1.4 * (1 - air)); B.a[m, :3] = KG.lab2rgb(np.clip(lab, [.1, -1, -1], [.95, 1, 1]))[m]; B.a[m, 3] = 255
    sl = np.gradient(tp)[None]; e = m & (d < 1) & (sl < .55); C1, C2 = KG.lab2rgb(hazy_(KG.rgb2lab(np.array([RIM, RIM2])[..., :3].astype(np.uint8)), air * .5)); on_ = bn(X, 0 * Y, 26, 9, sd + 30) + .5 * bn(X, 0 * Y, 8, 9, sd + 31) - .35 * (X > cx) ; s1 = np.convolve(np.pad(sl[0], 6, 'edge'), np.ones(13) / 13, 'valid'); on1 = np.convolve(np.pad(bn(x, 0 * x, 34, 9, sd + 30), 4, 'edge'), np.ones(9) / 9, 'valid'); go_ = (s1 < -.20) & (x < cx) & (on1 > .62); L_ = []
    for q in np.split(np.arange(len(x)), np.nonzero(np.diff(go_.astype(int)))[0] + 1):      # 只有朝太阳（左）的陡面接到光：一小段一小段，中间厚、两头收细，不连成线
        if not go_[q[0]] or len(q) < 7: continue
        q = q[:int(16 + 9 * cellrand(np.array(q[0]), sd, 32))]; u_ = (np.arange(len(q)) + .5) / len(q); w_ = np.abs(sl[0][q]) + .8 + 2.6 * np.sin(np.pi * u_) ** .8; dd = d[:, q]; M_ = np.zeros(m.shape, bool); M_[:, q] = m[:, q] & (dd < w_); B.put(M_, C2) if sd == 910 else M_.any() and B.a.__setitem__((M_, slice(0, 3)), KG.lab2rgb(KG.rgb2lab(B.a[M_][:, :3]) + np.array([.05, .002, .006]))); N_ = np.zeros(m.shape, bool); N_[:, q] = m[:, q] & (dd < w_ - 1.7) & (np.abs(u_ - .45) < .3); sd == 910 and B.put(N_, C1)      # 坡中间的山梁背着天，只比坡面亮 .05
def rubble(B, items, air, sd):                          # 崩下来的：几块大的带一片碎的，左上亮右下暗
    r = np.random.default_rng(sd); X, Y = B.X, B.Y
    for x, y, q0, n in items:
        for i in range(n):
            q = q0 * (1 if i == 0 else .12 + .5 * r.uniform() ** 2); cx, cy = (x, y) if i == 0 else (x + r.normal() * q0 * 2.4, y + r.uniform(-.2, 1.) * q0 * 1.1); k = int(r.integers(5, 8)); an = r.uniform(0, 6.28); P = [(cx + 1.35 * q * r.uniform(.75, 1.1) * math.cos(an + 6.283 * j / k), cy + .85 * q * r.uniform(.75, 1.1) * math.sin(an + 6.283 * j / k)) for j in range(k)]; M = np.zeros(X.shape, bool)
            for (ax, ay), (bx, by) in zip(P, P[1:] + P[:1]): M ^= ((ay > Y + .5) != (by > Y + .5)) & (X + .5 < (bx - ax) * (Y + .5 - ay) / (by - ay + 1e-9) + ax)
            M &= B.a[..., 3] > 0; u = (X - cx) / q * .6 + (Y - cy) / q * .8; L = np.where(u < -.28, .70, np.where(u < .30, .56, .43)); lab = np.stack([L, 0 * L + .050, 0 * L + .046], -1); B.a[M, :3] = KG.lab2rgb(hazy_(lab, air))[M]; sh = (B.a[..., 3] > 0) & ~M & np.roll(np.roll(M, 1, 0), 2, 1); l2 = KG.rgb2lab(B.a[sh][:, :3]); l2[:, 0] -= .08 * (1 - air); B.a[sh, :3] = KG.lab2rgb(l2)
def house(B, n, air, base):                             # 坡上的房子（坡上房.py）；后一留下两棵伞一样的树，叶子换成暖的
    import 坡上房 as PF; T1 = B.a.copy(); T0 = T1[..., 3]; X, Y = B.X, B.Y; top = np.where((T0 > 0).any(0), (T0 > 0).argmax(0), B.h)
    if n == '后一':
        a, _ = houses(n); z = (a[..., 3] > 127) & ((X >= 416) & (X < 492) & ((Y < 79) | (X > 453)) & (Y < 165) | (X >= 1000) & (X < 1066) & (Y < 107)); a = a.copy(); a[~z] = 0; b = backlit(np.pad(a, ((22, 0), (0, 0), (0, 0))), foot=252, bounce=1.1, base=base, reach=200)[22:]; lab = KG.rgb2lab(b[..., :3]); lab[..., 1:] *= .84; B.a[z, :3] = KG.lab2rgb(hazy_(lab, air))[z]; B.a[z, 3] = 255
    if n == '后一':                                      # 大树的树干原来停在半空，接到土里，根脚分开一点
        yb = 129; r0 = np.nonzero(z[yb - 1, 440:480])[0] + 440; a0, a1 = int(r0.min()), int(r0.max()) + 1; gy = int(top[a0:a1 + 6].max()) + 5
        for y in range(yb, gy):
            u = (y - yb) / (gy - yb); xl = a0 + round(2.5 * u - 3.5 * max(0, u - .82) / .18); xr = a1 + round(2.5 * u + 3 * max(0, u - .82) / .18); q = np.clip(np.round(np.linspace(a0, a1 - 1, xr - xl)).astype(int), a0, a1 - 1); c = B.a[yb - 3 - (y - yb) % 9, q]; k_ = c[:, 3] > 0; B.a[y, xl:xr][k_] = c[k_]
    P0 = B.a.copy(); PF.mud(B, PF.NEAR if n == '后一' else PF.far(lambda x: top[int(x)]), air, hazy_, 300 if n == '后一' else 900); m = (B.a != P0).any(-1); n_ = np.round(1.2 + 1.8 * np.clip(wave(X, 9, 71) + .5 * wave(X, 4, 72), -.6, 1.6)); bot_ = m & ~np.roll(m, -1, 0) & (T0 > 0)      # 墙脚让土埋住几格，边不齐
    for k in range(4): c = np.roll(bot_, -k, 0) & m & (k < n_); src = np.roll(T1, -(k + 3), 0); c &= src[..., 3] > 0; B.a[c] = src[c]
def tufts(B, L, air):
    r = np.random.default_rng(5)
    for x, y, n in L:
        for i in range(n):
            an = r.uniform(-1.1, 1.1); l = r.uniform(4, 9)
            for t in np.arange(0, l, .6):
                p, q = int(round(x + math.sin(an) * t + (i - n / 2) * .7)) - B.x0, int(round(y - math.cos(an) * t)) - B.y0
                if 0 <= p < B.w and 0 <= q < B.h: B.a[q, p] = (*KG.lab2rgb(hazy_(np.array([[.36 + .04 * (i % 3), .030, .040]]), air))[0], 255)
def two():                                              # 后二，图里的坐标 1230×360。房子墙脚：左边 (257,225) 起，中间 y 142～170
    B = Board(0, 0, 1230, 360); R = [(38, 352), (64, 345), (84, 326), (92, 322), (116, 318), (124, 296), (136, 290), (166, 285), (176, 266), (196, 252), (214, 248), (222, 232), (240, 222), (312, 214), (330, 198), (368, 180), (380, 160), (412, 152), (426, 140), (470, 136), (560, 124), (640, 118), (760, 116), (860, 124), (980, 130), (1080, 146), (1092, 162), (1120, 168), (1130, 190), (1160, 202), (1170, 236), (1198, 246), (1206, 280), (1230, 290)]
    spur(B, R, 360, 910, .60, .40, ((206, 9, 250, 470), (240, 13, 330, 640), (186, 10, 560, 860), (226, 12, 800, 1120), (300, 10, 130, 330)), rib=88, dip=.03, gl=((410, 190, 380, 3, 26, 5), (620, 170, 380, 3, 34, 6), (930, 175, 380, 3, 30, 6)))
    spur(B, [(6, 358), (40, 350), (84, 344), (120, 330), (142, 326), (170, 306), (196, 298), (214, 280), (250, 268), (286, 270), (318, 262), (336, 276), (372, 284), (392, 306), (436, 318), (470, 344), (500, 358)], 360, 930, .56, .34, ((292, 10, 200, 360), (326, 9, 130, 420)), rib=54, dip=-.04)
    spur(B, [(500, 358), (530, 330), (566, 316), (580, 290), (622, 262), (650, 252), (700, 250), (724, 236), (772, 240), (792, 262), (830, 270), (846, 296), (896, 312), (930, 346), (950, 358)], 360, 950, .58, .34, ((268, 11, 610, 800), (304, 12, 560, 880)), rib=60, dip=.05)
    spur(B, [(900, 358), (950, 322), (984, 312), (1000, 284), (1050, 266), (1090, 262), (1112, 276), (1140, 282), (1160, 312), (1200, 326), (1230, 350)], 360, 970, .54, .34, ((290, 11, 990, 1150),), rib=50, dip=-.03)
    rubble(B, ((206, 254, 5, 9), (118, 324, 4, 9), (180, 312, 6, 14), (330, 284, 7, 16), (404, 316, 5, 12), (560, 326, 6, 14), (800, 276, 7, 16), (880, 316, 5, 10), (1106, 288, 6, 14), (70, 350, 4, 12)), .34, 21); house(B, '后二', .42, .24); tufts(B, ((103, 319, 6), (205, 249, 7), (300, 268, 6), (352, 279, 5), (600, 272, 6), (742, 238, 6), (1020, 276, 6), (1112, 166, 5)), .30); return B
def one():                                              # 后一，1250×380。房子墙脚：(196～270,216) (290～366,176) (374～450,160)，往右 y 160
    B = Board(0, 0, 1250, 380); R = [(4, 374), (26, 362), (44, 340), (70, 332), (80, 308), (92, 300), (120, 296), (130, 272), (146, 250), (160, 240), (184, 222), (196, 214), (272, 210), (284, 196), (292, 174), (366, 170), (376, 154), (450, 152), (462, 160), (500, 163), (526, 152), (850, 152), (870, 156), (1130, 152), (1146, 170), (1172, 174), (1184, 204), (1212, 214), (1222, 250), (1250, 262)]
    spur(B, R, 380, 1010, .60, .15, ((184, 11, 470, 880), (226, 13, 270, 560), (212, 12, 800, 1140), (264, 14, 560, 960), (262, 11, 120, 330), (316, 12, 70, 300)), rib=96, dip=-.02, gl=((440, 190, 400, 3, 30, 7), (700, 180, 400, 3, 40, 8), (1010, 185, 400, 3, 34, 7)))
    spur(B, [(60, 378), (92, 356), (112, 350), (130, 322), (160, 312), (176, 290), (214, 274), (262, 272), (290, 284), (304, 306), (352, 318), (374, 346), (410, 356), (440, 378)], 380, 1030, .56, .11, ((296, 11, 160, 330), (334, 12, 110, 380)), rib=48, dip=.05)
    spur(B, [(430, 378), (470, 344), (510, 334), (530, 300), (570, 288), (600, 270), (660, 262), (700, 272), (716, 292), (760, 300), (786, 332), (830, 344), (860, 378)], 380, 1050, .57, .11, ((290, 12, 550, 730), (330, 12, 490, 800)), rib=56, dip=-.04)
    spur(B, [(840, 378), (880, 340), (930, 326), (946, 296), (1000, 280), (1050, 284), (1076, 310), (1130, 322), (1160, 354), (1210, 366), (1230, 378)], 380, 1070, .54, .11, ((308, 12, 930, 1100),), rib=52, dip=.03)
    rubble(B, ((138, 262, 6, 12), (84, 312, 5, 10), (40, 354, 6, 14), (300, 312, 8, 18), (392, 352, 6, 14), (490, 342, 7, 16), (740, 304, 8, 18), (1090, 318, 8, 16), (282, 206, 5, 9), (1190, 214, 7, 12)), .12, 22); house(B, '后一', .22, .20); tufts(B, ((104, 297, 7), (158, 241, 7), (240, 273, 6), (338, 316, 6), (478, 162, 7), (560, 290, 7), (690, 268, 6), (980, 285, 7), (1158, 172, 6)), .1); return B
if __name__ == '__main__':
    for n, f in (('后二', two), ('后一', one)):
        a = f().a; old = np.array(Image.open(ST_ / f'标杆_镇里/_层/{n}.png').convert('RGBA')); assert a.shape == old.shape; a[a[..., 3] <= 127] = 0; Image.fromarray(a).save(SC / f'new/镇后/{n}.png')
        if '--交' in sys.argv: d = ST_ / '逆光/标杆_镇里/_层'; Image.fromarray(a).save(d / f'{n}.png')
