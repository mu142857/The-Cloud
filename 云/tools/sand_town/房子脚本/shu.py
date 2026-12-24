import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from 房库 import *
"""赶鸟人家：数哥替晒场赶鸟，家里却养了一窝鸽子。毛石头墙，平瓦顶，屋脊上骑着一间鸽子房，瓦上一道道白的是鸽粪；门边靠着赶鸟的长杆。
134 × 72 + 34，一层。鸽食桶、桌子是小物件。"""
W, WH, RH = 134, 72, 34; b = Home('shu', '赶鸟人家', W, WH, RH); g = np.random.default_rng(3)
STN = Mat(.725, .026, 82, .5, (10, 8), t_rubble(15, 10, (Mat(.76, .028, 88, 0), Mat(.69, .034, 54, 0), Mat(.70, .016, 120, 0)))); RUST = Mat(.680, .080, 50, 0); INR = Mat(.715, .034, 82, .7, (15, 11), t_lime(.96, 0, 23)); GUANO = Mat(.84, .012, 90, 0); WD = OLDW.new(L=.70, C=.040, h=74)
b.shell_(STN, INR)
def roof(u, v, s): d, ov = t_shingle(7, 9)(u, v, s); return d, ov + [((np.abs(u - c - .8 * wave(v, 9, i)) < w * np.clip((ln - v) / 3, 0, 1) ** .5 * (1 + .35 * wave(v, 4, i + 9))) & (v < ln), GUANO, .3 * wave(v, 6, i) - .6 * (np.mod(v, 7) > 6)) for i, (c, w, ln) in enumerate(((69, 2., 24), (73.4, 1.1, 17), (89, 1.2, 14), (93, 1.9, 21)))] + [(spots(u, v, s + 4, 15, 7, .60), Mat(.69, .048, 112, 0), .3)]
b.froof(RUST.new(tex=roof, amp=.3, cell=(17, 12)), e0=-8, e1=W + 8, r0=-3, r1=W + 3, seed=3, eave=False, ridge=T_BURN.new(L=.655), verge=False, rr=2.2)
for a, sg in ((-3, -1), (W + 3, 1)): b.stay((a, WH + RH - 2, 40), (a + sg * 5, WH - 1.4, 11), 3.4, WD.new(L=.62, **NT))      # 两头的封边木板
# 鸽子房：木板钉的，八个圆口，前面两条落脚的横木，自己一个小坡顶
X0, X1, Y0 = 57, 97, 101; b.bbox(X0, X1, Y0 - 5, Y0 + 21, 24, 46, Mat(.725, .034, 76, .5, (7, 12), lambda u, v, s: t_wood(u, v, s, 7)), b=1.3, sides='lr')
for j in range(2):
    for i in range(4):
        x, y = X0 + 5.6 + i * 9.6, Y0 + 2 + j * 9.4; p = Pad(9, 9); p.put((np.abs(p.X - 4.5) < 2.7) & (p.Y < 3.6 + 2.7 * np.sqrt(np.clip(1 - ((p.X - 4.5) / 2.7) ** 2, 0, 1))) & (p.Y > .6), SOOT.new(L=.42, C=.03), .7 * (p.X > 6)); b.sprite(x, y, 23.6, p.spr())
    b.bbox(X0 - 2, X1 + 2, Y0 + .4 + j * 9.4, Y0 + 2.2 + j * 9.4, 18, 24, WD.new(L=.67, **NT), b=.7)
b.quad([(X0 - 4, Y0 + 20.4, 17), (X1 + 4, Y0 + 20.4, 17), (X1 + 1, Y0 + 30, 36), (X0 - 1, Y0 + 30, 36)], RUST.new(L=.66, C=.06, h=40, tex=t_shingle(5, 8)), (0, 1, -1), U=(1, 0, 0)); b.bbox(X0 - 4, X1 + 4, Y0 + 18.4, Y0 + 20.6, 16.6, 19, WD.new(L=.62, **NT), b=.7); b.bbox(X0 - 2, X1 + 2, Y0 + 29.4, Y0 + 32, 33, 38, WD.new(L=.66, **NT), b=.8)
G1, G2, W1 = Mat(.64, .018, 250, 0), Mat(.74, .012, 230, 0), Mat(.85, .010, 90, 0)
for x, y, z, m, wg, fl, pk in ((64, Y0 + 32, 30, G1, G2, 1, 0), (74, Y0 + 32, 30, W1, G2, -1, 0), (92.6, Y0 + 32, 30, G1, G2, -1, 0), (103, WH + RH - .4, 26, G2, G1, 1, 0), (113, WH + RH - .4, 26, G1, G2, 1, 1), (45, WH + RH - .4, 26, W1, G2, 1, 0), (71, Y0 + 11.6, 17, G1, G2, 1, 0)): b.sprite(x, y, z, bird(m, wg, fl, pk))
with b.on('facade'):
    f = b.wallf(0, W, 0, WH - 3, Z0, Z0 + 7, STN); b.rafters(WH - 7., x0=5, seed=9, r=1.8, lo=11, hi=15, m=WD.new(L=.55))
    b.hole(f, 16, 1.2, 28, 56.8, b=2.6); b.bbox(11, 49, 58, 63, Z0 - 1.6, Z0 + 2, Mat(.755, .024, 84, .5, (12, 4)), b=1.1); D_ = Mat(.625, .058, 112, .5, (6, 14), t_wood); b.leaf(f, 16, 0, 28, 58, D_, split=0, bands=(.08, .44, .84)); b.disc(40, 28, Z0 + .6, 1.6, SOOT.new(L=.44))
    # 两扇窗，石头窗套；一扇里头挂着小孩似的风筝尾巴
    for u, k in ((66, 0), (104, 1)): b.hole(f, u, 32, 17, 19, b=2.2); b.bbox(u - 3, u + 20, 51, 55, Z0 - 1.4, Z0 + 1, Mat(.755, .024, 84, .5, (12, 4)), b=1.); b.bbox(u - 3, u + 20, 28.6, 32, Z0 - 3.4, Z0 + 1, Mat(.76, .024, 84, .5, (12, 4)), b=1.); b.grille(f, u, 32, 17, 19, 1, 4, bar=1.8); b.bbox(u, u + 17, 41, 42.8, Z0 + 3.4, Z0 + 5, OK_, b=.5, sides='tb')
    b.shutter(f, 86, 32, 9, 19, D_); b.sprite(110, 32, Z0 - 2.6, bird(G1, G2, -1, 0))
    # 赶鸟的长杆：竹竿，头上绑一把布条；靠在檐上
    b.stay((51.6, 0, Z0 - 9), (54.4, 136, 6), 2.4, Mat(.72, .062, 88, 0)); p = Pad(24, 26)
    for i, (dx, ln, m) in enumerate(((-8, 18, ROSE.new(L=.66)), (-4.4, 21, LINEN.new(L=.82)), (4, 20, MUST.new(L=.72)), (8, 16, ROSE.new(L=.70)))): p.put((np.abs(p.X - 12 - dx * np.clip((24 - p.Y) / ln, 0, 1) ** .7 - .8 * np.sin(p.Y / 2.6 + i)) < 1.7) & (p.Y < 24) & (p.Y > 24 - ln), m.new(**NT), .8 * np.sin(p.Y / 2.6 + i) + .2)
    p.bar(12, 21.6, 12, 25, 4, ROPE); b.sprite(54.4, 112, 5, p.spr()); b.skirt(48, W, Z0, 6, 3, Mat(.66, .055, 52, .4), 3)
with b.on('room'):
    b.light(66, 83, 32, 51); b.light(104, 121, 32, 51); b.skirt(7, W - 7, ZB, 5, 3, INR.new(L=.65, **NT), 5)
    bed(b, 11, 52, 0, Mat(.67, .060, 118, .2), LINEN, z=43, head=17, st=12)
    # 没收来的两只风筝，一只鱼一只方的；他嘴上说要烧掉
    p = Pad(34, 30); x, y = p.X - 15, p.Y - 15; q = np.abs(x + .3 * y) / 9.6 + np.abs(y - .3 * x) / 11.6; p.put(q < 1, ROSE.new(L=.70), .8 - 1.4 * (x > 0)); p.put((q < 1) & (y - .3 * x < 0) & (x + .3 * y > 0), MUST.new(L=.76), 0); p.put((q < 1) & (np.abs(x + .3 * y) < .7), OLD_, 0); p.put((np.abs(p.X - 11 - 2.2 * np.sin(p.Y / 2.4)) < 1.1) & (p.Y < 6), LINEN, .2); b.sprite(66, 38, ZB - 2, p.spr())
    p = Pad(36, 22); x, y = p.X - 15, p.Y - 11; FI = Mat(.70, .045, 215, 0); p.put((np.hypot(x / 11, y / 6.4) < 1), FI, .8 - 1.4 * (y < -1) + .7 * (np.mod(x + .4 * np.abs(y), 5) < 1.4) * (x > -6)); p.put((x > 8) & (x < 17) & (np.abs(y) < .8 * (x - 7.4)), FI.new(L=.66), .6 * (y > 0)); p.put(np.hypot(x + 6.6, y - 1) < 1.7, LINEN.new(L=.86), .4); p.put(np.hypot(x + 6.8, y - 1) < .8, SOOT, 0); b.sprite(91, 45, ZB - 2, p.spr())
    b.bbox(103, 119, WH - 4, WH, 40, ZB, OAK.new(L=.42, **NT), b=.8); b.sprite(111, 1.2, 50, ladder(72, 12, 0, 3)); shelf(b, 57, 80, 30, [(P_JUG, 3.4, 9, T_BURN), (P_BOWL, 4, 4, LINEN), (P_POT, 3, 5, CLAY)]) if 0 else None
    p = Pad(20, 16); X = np.abs(p.X - 9.5); p.put((X ** 2.4 / 8.4 ** 2.4 + (np.abs(p.Y - 4.6) / 6.) ** 2.6 < 1), Mat(.635, .056, 64, 0), np.round(.8 - 1.7 * (p.X > 12) + .9 * wave(p.X + .5 * p.Y, 4, 2) - .8 * (p.Y < 1.4))); p.put((X < 5.4 + .5 * wave(p.Y, 2, 3)) & (p.Y > 9) & (p.Y < 12), Mat(.76, .040, 78, 0), .7 - 1.4 * (p.X > 12)); p.put((X < 4.2) & (p.Y > 10.6) & (p.Y < 13.2 - .10 * X ** 2), Mat(.78, .085, 80, 0), .7 - 1.2 * (p.X > 11)); b.sprite(62, 1.2, 48, p.spr()); b.sprite(121, 1.2, 46, basket(5.4, 11, 4)); b.sprite(27, 17.6, 46, bird(W1, G2, 1, 0)) if 0 else None
    b.board(12, 40, 44, ZB - 8, ZB); [b.sprite(x, 44, ZB - 5, q) for x, q in ((18, jar(3.6, 8, T_BURN, P_JUG)), (27, jar(4, 4, T_BUFF, P_BOWL)), (35, bird(G1, G2, -1, 0)))]
if __name__ == '__main__': b.export2()
