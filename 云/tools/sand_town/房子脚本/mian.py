import os, sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from 房库 import *
"""面铺：蒸姨。前头一个大窗口卖面，灶在窗口左边，烟囱就在灶顶上；右边一扇挂布帘的门，后间睡觉。206 × 78 + 38，一层。
屋顶缺一片，太阳漏下来照着小职员的脸（单独一张 漏光.png；补上的瓦是 补瓦.png）。"""
FIX = os.environ.get('FIX'); W, WH, RH = 206, 78, 38; b = Home('mian', '面铺', W, WH, RH)
LIME_ = Mat(.790, .032, 76, .6, (17, 12), stain(t_lime(.66, 0, 4), soot(66, 52, 40, 22))); BRK = Mat(.655, .062, 44, .6, (9, 7), lambda u, v, s: t_brick(u, v, s, 9, 4.6)); IN_ = Mat(.715, .036, 72, .7, (15, 11), stain(t_lime(.96, 0, 9), soot(46, 24, 22, 50), soot(98, 36, 30, 30))); TIL = Mat(.700, .072, 47, 0)
lo, _ = b.shell_(CUT, IN_)
b.froof(tile(TIL, gone=() if FIX else [(118, 36.5, 11, 7.5)], fresh=[(178, 14, 12, 8)] + ([(118, 36.5, 11, 7.5)] if FIX else []), row=8.4, old=.05, mudmat=Mat(.40, .040, 30, 0)), seed=1, ridge=T_NEW)
# 粗烟囱，坐在灶的正上方：砖砌，抹过半截泥，口上熏黑，盖两片瓦挡风
CH = Mat(.665, .062, 42, .6, (8, 7), stain(lambda u, v, s: t_brick(u, v, s, 9, 4.6), lambda u, v, s: (spots(u, v, s + 5, 15, 13, .12 + .012 * v), Mat(.725, .045, 62, 0), .5 * wave(u, 6, s)), lambda u, v, s: (np.clip((v - 34 + 3 * wave(u, 5, s)) / 9, 0, 1), -2.2)))
b.bbox(34, 57, 100, 151, 30, 50, CH, b=1.8, sides='lr'); b.bbox(31.6, 59.4, 146, 151, 28, 52, CH.new(L=.60, **NT), b=1.4); b.bbox(32.6, 58.4, 112, 115, 29, 51, CH.new(L=.61, **NT), b=1., sides='lrtb'); [b.bbox(x, x + 3, 151, 156, 34, 46, OLD_.new(L=.55, C=.05, h=40)) for x in (35, 53)]; p = Pad(34, 10); [(p.poly([(17 - sg * 1, 5.4), (17 - sg * 1, 9), (17 + sg * 14, 4), (17 + sg * 14, .4)], m, k)) for sg, m, k in ((1, T_OLD, -.6), (-1, T_NEW, 1.))]; b.sprite(45.5, 153, 36, p.spr())
with b.on('facade'):
    f = b.wallf(0, W, 0, WH - 3, Z0, Z0 + 7, LIME_); b.rafters(WH - 7.4, seed=4)
    # 大窗口：窗台齐腰，抹布擦得发亮；下面半截砖墙
    b.bbox(4, 126, 0, 22, Z0 - 1.4, Z0 + 3, BRK, b=1.2, sides='lrt'); b.hole(f, 13, 22, 104, 33, b=2.6); b.bbox(6, 124, 55, 61, Z0 - 2.4, Z0 + 4, OAK.new(L=.50), b=1.3); b.bbox(8, 122, 21, 24.6, Z0 - 7, Z0 + 5, OLDW.new(L=.68, tex=lambda u, v, s: .6 * wave(u, 13, s)), b=1.); [b.bbox(x, x + 3.4, 14, 21, Z0 - 5, Z0, OK_) for x in (17, 66, 109)]
    b.bbox(14, 17, 24, 55, Z0 + 1, Z0 + 4, OK_, sides='lr'); b.bbox(113, 116, 24, 55, Z0 + 1, Z0 + 4, OK_, sides='lr')
    # 窗台上：摞着的碗、插筷子的罐、一碟葱
    for x, n, r in ((104, 5, 5), (93, 3, 5)):
        p = Pad(14, 26); [p.lathe(7, i * 2.7, pr(P_BOWL, r, 4.4), [T_BUFF, LINEN.new(L=.74), BISQ][(i + n) % 3].new(**NT), dk=.2, seed=i) for i in range(n)]; b.sprite(x, 24.6, Z0 - 5, p.spr())
    p = Pad(16, 22); [p.bar(6 + i * 1.3, 6, 3.5 + i * 2.4, 17 + (i * 5 % 3), 1.2, MUST.new(L=.70, C=.06), .3 * (i % 2)) for i in range(5)]; p.lathe(8, 0, pr(P_POT, 4, 8.6), CLAY.new(L=.63, **NT)); b.sprite(22, 24.6, Z0 - 5, p.spr())
    # 门：挂布帘，上半截遮着，底下看得见屋里
    b.hole(f, 130, 1.2, 28, 56.8, b=2.4); b.lintel(f, 130, 58, 28, over=5, h=5); p = Pad(32, 46); cloth(p, 2, 14, 43, 32, Mat(.640, .072, 60, .3), 13, sag=.4); cloth(p, 14.6, 28, 43, 34, Mat(.640, .072, 60, .3), 21, sag=.4); p.put((p.I >= 0) & (np.hypot((p.X - 14.6) / 5., (p.Y - 28) / 5.) < 1) & (np.hypot((p.X - 14.6) / 3., (p.Y - 28) / 3.) > .72), LINEN, p.K + .2); p.bar(0, 43.4, 31, 43.4, 1.9, OK_); b.sprite(144, 13.6, Z0 + 1.6, p.spr())
    # 后间的小窗，一扇木板支着
    b.hole(f, 172, 34, 20, 19); b.lintel(f, 172, 53, 20, over=4, h=4); b.grille(f, 172, 34, 20, 19, 2, 4, bar=1.7); b.bbox(168, 196, 30.6, 34, Z0 - 4, Z0 + 1, OLD_.new(L=.62)); b.sprite(188, 34, Z0 - 3, jar(3.4, 6, CLAY.new(**NT), P_POT)); b.tuft(188, 39, Z0 - 2.6, 6, 4)
    b.skirt(127, W, Z0, 8, 3, BRK.new(L=.63), 3, gaps=((127, 162),))
with b.on('front'):                                     # 布棚：几块旧面口袋和褪色的粗布拼的，挡在人前面
    A0, A1 = 5, 124; WARM = Mat(.735, .058, 48, .3, (9, 12)); CR = Mat(.835, .030, 82, .3, (9, 12), lo=-6, hi=4); ed = [0, 17, 27, 49, 58, 84, 93, 106, 119]
    def awn(u, v, s): d = .4 - 1.1 * (wave(u + .3 * v, 6.4, 3) > .35) * np.clip(v / 12, 0, 1) + .7 * wave(u, 11, 5) - .5; m = sum(((u >= a) & (u < c)) for a, c in zip(ed[1::2], ed[2::2])).astype(bool); return d, [(m, WARM, d + .1), ((np.hypot((u - 72) / 6, (v - 9) / 4.6) < 1 + .1 * wave(u, 3, 2)), CR.new(L=.78, C=.045, h=70), d + .3)]
    Pq = [(WH - 5.5, Z0 - 6), (WH - 9.6, Z0 - 13), (WH - 14.4, Z0 - 20)]; o = 0
    for (y0, z0), (y1, z1) in zip(Pq, Pq[1:]): q = b.quad([(A0, y0, z0), (A1, y0, z0), (A1 + 1, y1, z1), (A0 - 1, y1, z1)], CR.new(tex=lambda u, v, s, o=o: awn(u, v + o, 7)), (0, 1, -1), cull=False); q.seed = 77; o += 8
    q = b.add(Face((A0 - 1, WH - 14.4, Z0 - 20.2), (1, 0, 0), (0, 1, 0), [(0, -9), (A1 - A0 + 2, -9), (A1 - A0 + 2, .6), (0, .6)], CR.new(tex=lambda u, v, s: (lambda d, ov: (d - .5, [(m, M, k - .5) for m, M, k in ov]))(*awn(u, v * 0 + 16, 7))), (0, 0, -1), mask=lambda u, v: v > -4.6 - 2.4 * np.abs(np.sin(u / 9.3 + .4)) - .6 * wave(u, 5, 3))); q.seed = 77
    [b.stay((x, WH - 15, Z0 - 19.6), (x, WH - 27, Z0 - 1), 1.8, OK_) for x in (A0 + 1, A1 - 1)]
with b.on('room'):
    b.light(13, 117, 22, 55); b.skirt(7, 164, ZB, 6, 3, INL, 5)
    # 灶：砖砌，抹了泥的台面，灶口里有火；大锅；后面的烟道通到烟囱
    b.bbox(36, 55, 24, WH, 50, ZB, BRK.new(L=.60), b=1.4, sides='lr'); b.bbox(30, 64, 1, 19, 38, 56, BRK.new(L=.63), b=1.5); b.bbox(28.6, 65.4, 18, 21, 36.6, 57, Mat(.70, .040, 66, .6, (7, 4)), b=1.)
    p = Pad(16, 14); q = (np.abs(p.X - 8) < 6) & (p.Y < 5 + 6 * np.sqrt(np.clip(1 - ((p.X - 8) / 6) ** 2, 0, 1))); p.put(q, SOOT.new(L=.32), 0); p.put(q & (p.Y < 4.4 + 2.2 * wave(p.X, 3, 4)), Mat(.66, .135, 48, 0), 0); p.put(q & (p.Y < 2.4 + 1.2 * wave(p.X, 2.4, 6)), Mat(.80, .12, 76, 0), 0); b.sprite(41, 1.2, 37, p.spr())
    p = Pad(32, 12); p.lathe(16, 0, [(0, 8), (3, 11.4), (5.6, 12), (7, 13)], SOOT.new(L=.44, C=.02), dk=.3); p.put((np.abs(p.X - 16) < 11) & (p.Y > 6.2) & (p.Y < 8.6 + .7 * wave(p.X, 3, 2)), LINEN.new(L=.82), .5 * wave(p.X, 4, 3)); b.sprite(47, 21, 44, p.spr())
    # 梁下两根竿子，晾着刚切的面
    for x0, x1, y, ln, sd_ in ((70, 96, 66, 26, 3), (98, 126, 70, 25, 9)):
        p = Pad(int(x1 - x0) + 6, 36); x = p.X - 3; bot = 33 - ln + 2.4 * wave(x, 4, sd_); g_ = wave(x, 3.4, sd_ + 1); p.put((x > 2) & (x < x1 - x0 - 2) & (p.Y < 33) & (p.Y > bot) & (g_ > -.62), Mat(.835, .050, 86, 0), np.round(1.8 * wave(x, 2.3, sd_ + 2) - .8 * (p.Y < bot + 3) + .2)); p.bar(0, 33.4, x1 - x0 + 5, 33.4, 2, OK_); b.sprite((x0 + x1) / 2, y - 34, ZB - 14, p.spr())
    shelf(b, 84, 114, 26, [(P_BOWL, 4.6, 4, T_BUFF), (P_POT, 4, 7, CLAY), (P_JAR, 4.4, 9, BISQ)])
    p = Pad(20, 24); p.bar(0, 21, 19, 21, 1.8, OK_); p.bar(4, 9, 4, 20, 1.4, OLD_); p.put(np.hypot((p.X - 4) / 3, (p.Y - 6.6) / 3) < 1, Mat(.68, .012, 60, 0), .9 - 1.6 * (p.X > 5)); p.bar(11, 8, 11, 20, 1.4, OLD_); p.put((np.abs(p.X - 11) < 2.6) & (p.Y > 3) & (p.Y < 8), STRAW_, .8 - 1.6 * (p.X > 12)); p.put((np.abs(p.X - 16.4) < 2) & (p.Y > 6) & (p.Y < 20), Mat(.70, .010, 70, 0), .5 * wave(p.X, 2, 2)); b.sprite(19, 32, ZB - 2, p.spr())
    p = Pad(12, 30); p.bar(6, 20, 6, 29, 1.2, STRAW_); [p.put(np.hypot((p.X - 6 - (2.2 if i % 2 else -2.2) - .3 * (p.Y - 4 - i * 2.6)) / 1.3, (p.Y - 5 - i * 2.6) / 3.) < 1, Mat(.60, .125, 34, 0), .9 - 1.6 * (i % 2)) for i in range(7)]; b.sprite(63, 40, ZB - 3, p.spr())
    # 小职员那一角：墙上空空的，一根木钉挂着他的布包
    p = Pad(16, 26); p.bar(3, 23, 12, 23, 2, OK_); p.bar(7.6, 23, 4, 11, 1.2, OLD_); p.bar(7.6, 23, 11, 11, 1.2, OLD_); p.put((np.abs(p.X - 7.5) < 5.4) & (p.Y > 1.6) & (p.Y < 11.6 + .4 * wave(p.X, 3, 2)), Mat(.62, .036, 168, 0), .8 - 1.5 * (p.X > 9.6)); p.dark((np.abs(p.X - 7.5) < 5.4) & (np.abs(p.Y - 7) < .6), -1.); b.sprite(154, 42, ZB - 3, p.spr())
    # 后间：一根柱子一道帘，窄床，床头一只小木箱，墙上挂着干净的围裙
    b.bbox(163, 167, 1, WH, 40, 46, OAK, b=1.); b.light(172, 192, 34, 53); bed(b, 170, 198, 0, ROSE.new(L=.66, C=.06), LINEN, z=44, head=15, foot=9)
    p = Pad(18, 34); cloth(p, 3, 15, 31, 24, LINEN.new(L=.80, C=.026), 5, taper=-.05, sag=.6); p.bar(7, 30, 9, 33, 1.3, LINEN); p.bar(11, 30, 9, 33, 1.3, LINEN); b.sprite(180, 32, ZB - 2, p.spr()); shelf(b, 187, 199, 38, [(P_JUG, 3, 8, CLAY)], brk=False)
b.see = [(10, 120, 23, 58), (126, 162, 0, 60)]
if __name__ == '__main__':
    if FIX: b.id = '_mian_fix'
    b.export2()
    if not FIX:                                         # 漏下来的那道光、补上的瓦：都是能盖上去的小图，和房子同一块画布
        import subprocess, shutil; from oscarkit.palette import srgb_to_oklab; subprocess.run([sys.executable, '-B', __file__], env={**os.environ, 'FIX': '1'}, check=True); d = OUT / 'mian'; a, c = (np.array(Image.open(OUT / q / '屋身.png')) for q in ('mian', '_mian_fix')); m = (a != c).any(-1); yy, xx = np.nonzero(m); print('补瓦 X', xx.min() - 12, xx.max() - 12, 'Y', a.shape[0] - yy.max(), a.shape[0] - yy.min())
        Image.fromarray(np.where(m[..., None], c, 0).astype(np.uint8)).save(d / '补瓦.png'); shutil.rmtree(OUT / '_mian_fix'); r = np.array(Image.open(d / '室内.png')); H_, W_ = r.shape[:2]; y, x = np.mgrid[0:H_, 0:W_]; X, Y = x + .5 - 12, H_ - y - .5
        t = (WH - Y) / WH; q = (X > 104 + 30 * t + .8 * wave(Y, 9, 2)) & (X < 119 + 40 * t + .8 * wave(Y, 7, 4)) & (Y < WH) & (Y > 1) & (r[..., 3] > 0); o = np.zeros_like(r); lab = srgb_to_oklab(r[..., :3]); Lc = lab[..., 0]; out = np.zeros((H_, W_, 3))
        for y_, x_ in zip(*np.nonzero(q)): l, aa, bb = lab[y_, x_]; o[y_, x_] = (*from_lch(min(.93, round((l + .10 + .02 * (t[y_, x_] < .4)) / .021) * .021), math.hypot(aa + .004, bb + .022), math.degrees(math.atan2(bb + .022, aa + .004)) % 360)[:3], 255)
        Image.fromarray(o).save(d / '漏光.png')
