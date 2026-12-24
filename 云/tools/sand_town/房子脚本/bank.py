import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from 房库 import *
"""银行：外乡人照外乡样子盖的一间窄高铺面，灰泥抹得平平整整，线脚拿尺子量过，跟旁边的土房合不来。楼下一道柜台，楼上住着小职员，箱子到现在没全打开。
104 × 128，两层平顶。柜台、门口的花缸是小物件。"""
W, WH, FY = 104, 128, 64; b = Home('bank', '银行', W, WH, 0)
PL = Mat(.765, .014, 96, .6, (19, 14), stain(None, lambda u, v, s: (np.clip(1 - v / 9 + .3 * wave(u, 9, s), 0, 1), -1.2), lambda u, v, s: (spots(u, v, s + 3, 30, 22, .42), .8), lambda u, v, s: (spots(u, v, s + 8, 24, 17, .56), -.8))); ST = Mat(.715, .016, 84, .5, (9, 7), lambda u, v, s: (cellrand(np.floor(v / 8), 1, s) - .5) * 1.6 - .8 * (np.mod(v, 8) < .9)); TR = Mat(.795, .018, 92, .4); IRON = Mat(.47, .014, 250, 0); DR = Mat(.560, .040, 172, .5, (7, 14)); WALL = Mat(.715, .022, 110, .6, (17, 12), lambda u, v, s: (spots(u, v, s, 26, 20, .4) * .8 - .7 * spots(u, v, s + 5, 22, 18, .5), [(v < 20, Mat(.625, .020, 130, .2), .3 * wave(u, 9, s) + 1. * (v > 18.6))])); UP = Mat(.735, .026, 84, .7, (15, 11), t_lime(.80, 0, 7))
b.shell_(ST, WALL, FY, inner2=UP, gap=(83, 97))
# 屋顶：一圈女儿墙，中间高一截；铁皮烟管；旗杆
b.bbox(-3, W + 3, 117, 121, Z0 - 5, ZB + 4, TR, b=1.2, sides='lrtb'); b.bbox(-1.4, W + 1.4, 121, 128, Z0 - 2.4, Z0 + 5, PL.new(L=.755), b=1., sides='lrt'); b.bbox(30, 74, 128, 133.4, Z0 - 2.4, Z0 + 5, PL.new(L=.76), b=1.2, sides='lrt'); b.bbox(27.6, 76.4, 132.6, 136, Z0 - 4.4, Z0 + 6, TR, b=1., sides='lrtb'); [b.bbox(a, c, 126.6, 129, Z0 - 4, Z0 + 6, TR, b=.8) for a, c in ((-3, 30), (74, W + 3))]
b.cyl(14, 34, 2.6, 128, 146, IRON.new(L=.55), 10, r1=2.6); b.bbox(9.4, 18.6, 146.6, 149, 30, 38, IRON.new(L=.52), b=.9); b.bbox(12.8, 15.2, 145, 147, 33, 35, IRON, b=.5)
b.bbox(93.8, 96.4, 128, 172, 30, 33, OLD_.new(L=.62), b=.8, sides='lr'); p = Pad(24, 20); x, y = p.X, p.Y + 1.1 * np.sin(p.X / 3.6 + .6) + .10 * p.X; p.put((x > 1) & (x < 18) & (y > 4) & (y < 17), Mat(.63, .045, 168, 0), np.round(1.3 * np.cos(p.X / 3.6 + .6))); b.sprite(107.6, 153, 31, p.spr())
with b.on('facade'):
    f = b.wallf(0, W, 0, FY - 1, Z0, Z0 + 7, PL, 0, 1.5, 1.5); t = b.wallf(0, W, FY - 1, 118, Z0, Z0 + 7, PL, 0, 1.5, 1.5)
    # 隅石：两边墙角一长一短的方石；底下一截石脚；楼板处一道线脚
    for i in range(12):
        if 58 < 11 + i * 9 < 70: continue
        w = 9 if i % 2 else 6; [b.bbox(a, c, 9.6 + i * 9, 18 + i * 9, Z0 - 1.4, Z0 + 1, ST.new(L=.735 - .015 * (i % 3), **NT), b=.9) for a, c in ((-.6, w), (W - w, W + .6)) if not (a > 50 and 9.6 + i * 9 < 60 and w > 5.9)]
    b.bbox(-1, 67, -.6, 9, Z0 - 2.6, Z0 + 1, ST, b=1.2, sides='lrt'); b.bbox(101, W + 1, -.6, 9, Z0 - 2.6, Z0 + 1, ST, b=1., sides='lrt'); b.bbox(-1.6, W + 1.6, 63, 67, Z0 - 3.6, Z0 + 1, TR, b=1.2)
    # 楼下：一整面铁栏大窗，细竖栏加两道横梁；窗里挂着半截布帘
    b.hole(f, 12, 19, 50, 33, b=2.2); b.bbox(8, 66, 15, 19, Z0 - 4, Z0 + 1, TR, b=1.); b.bbox(9, 65, 52, 55.6, Z0 - 3, Z0 + 1, TR, b=1.); p = Pad(56, 22); cloth(p, 3, 53, 20, 13, Mat(.655, .040, 168, .3), 5, sag=.3); p.bar(0, 20.4, 55, 20.4, 1.5, OK_); b.sprite(37, 32, Z0 + 5, p.spr())
    for x in (18.6, 26, 33.4, 40.6, 48, 55.4): b.bbox(x - .9, x + .9, 18, 53, Z0 + .6, Z0 + 2, IRON.new(L=.50), b=.5, sides='lr')
    for y in (26, 45): b.bbox(12, 62, y, y + 1.8, Z0 + .2, Z0 + 1.4, IRON.new(L=.52), b=.5, sides='tb')
    # 门：灰青绿，上半截镶了一小块毛玻璃，铜把手；上面一盏灯
    b.hole(f, 70, 1.2, 28, 56.8, b=2.2); b.leaf(f, 70, 0, 28, 58, DR, bands=(.06, .40)); b.bbox(76, 92, 32, 51, Z0 + 1.6, Z0 + 3, DR.new(L=.50), b=.9); b.bbox(78, 90, 34, 49, Z0 + 1.2, Z0 + 2.4, Mat(.77, .022, 190, .5, (6, 9)), b=.7); b.disc(94.6, 27, Z0 + 1, 1.6, Mat(.72, .075, 80, 0)); b.bbox(67, 101, -.6, 2.4, Z0 - 6, Z0 + 1, ST.new(L=.74), b=1.)
    # 楼上两窗，都带白窗套；左边窗台一盆花，右边半拉着帘子
    for u in (17, 64): b.hole(t, u, 14, 22, 28, b=2.); b.bbox(u - 4, u + 26, 73.4, 77, Z0 - 4, Z0 + 1, TR, b=1.); b.bbox(u - 4, u + 26, 105, 109, Z0 - 3.4, Z0 + 1, TR, b=1.); [b.bbox(a, a + 3, 77, 105, Z0 - 1.6, Z0 + 1, TR.new(L=.785), b=.8, sides='lr') for a in (u - 3, u + 22)]; b.bbox(u + 10, u + 12, 77, 105, Z0 + 3, Z0 + 5, DR, b=.6, sides='lr'); b.bbox(u, u + 22, 92, 94, Z0 + 3, Z0 + 5, DR, b=.6, sides='tb')
    p = Pad(16, 30); cloth(p, 2, 13, 28, 24, LINEN.new(L=.82, C=.02), 7, sag=.3); b.sprite(81, 77, Z0 + 6, p.spr())
    p = Pad(26, 20); g = np.random.default_rng(3); [p.bar(13 + a * .3, 6, 13 + a, 9 + h, 1.4, GRASS, .3) for a, h in ((-5, 3), (-2, 6), (2, 5), (5, 3))]; [p.put(np.hypot((p.X - 13 - a) / 3, (p.Y - h) / 2.4) < 1, Mat(.61, .070, 124, 0), .7 - 1.3 * (p.X - 13 > a)) for a, h in ((-5, 9), (0, 9.4), (5, 9), (-2.6, 12), (3, 12))]; [p.put(np.hypot(p.X - 13 - a, p.Y - h) < 1.9, Mat(.72, .095, 32, 0), .8 - 1.4 * (p.X - 13 > a + .5)) for a, h in ((-4, 14), (1, 15.4), (5.4, 13))]; p.lathe(13, 0, [(0, 4), (6, 5.6)], T_NEW.new(L=.67)); b.sprite(28, 77, Z0 - 3, p.spr())
with b.on('room'):
    b.light(12, 62, 19, 52); b.skirt(7, W - 7, ZB, 4, 2, OAK.new(L=.52, **NT), 5)
    # 柜台后面：一格格的文件架，卷着的地契和本子；高凳；墙上几张贴歪了的通知；帽子和雨伞
    b.bbox(12, 46.4, 32, 57, ZB - 7, ZB, OAK.new(L=.52), b=1.); g = np.random.default_rng(4)
    for r in range(2):
        for c in range(3):
            x, y = 14 + c * 10.6, 34.4 + r * 11.4; b.bbox(x, x + 9.4, y, y + 9.6, ZB - 7.6, ZB - 6.8, OAK.new(L=.42, **NT), b=.2, cast=False); p = Pad(11, 10); w = 1.
            while w < 8: q = g.uniform(1.6, 2.8); h = g.uniform(5, 8.4); (r + c) % 3 != 1 and p.put((p.X > w) & (p.X < min(w + q, 9)) & (p.Y < h), [LINEN.new(L=.78), Mat(.62, .045, 168, 0), T_BURN, MUST.new(L=.70, C=.05)][g.integers(0, 4)].new(**NT), .5 - .9 * (p.X > w + q - .8)); w += q
            if (r + c) % 3 == 1: [p.put(np.hypot(p.X - a, p.Y - e) < 1.7, LINEN.new(L=.77, **NT), .9 - 1.6 * (np.hypot(p.X - a, p.Y - e) < .8)) for a, e in ((2.6, 1.7), (6, 1.7), (4.4, 4.6))]
            b.sprite(x + 4.7, y, ZB - 8.4, p.spr())
    b.bbox(13, 23, 19, 21.6, 46, 56, OLD_, b=.8); [b.bbox(x, x + 2, 1.2, 19, 47, 49, OK_, b=.6) for x in (14, 20)]; b.bbox(14, 22, 8, 9.8, 46.6, 48, OK_, b=.5)
    paper(b, 49, 43, 9, 12, seed=2, draw=lambda X, Y: [((np.abs(Y - 8) < 1.2) & (X > 2) & (X < 7), T_BURN, -.6)]); paper(b, 50, 30, 8, 10, Mat(.76, .035, 130, 0), seed=5); paper(b, 60, 30, 9, 9, seed=8, draw=lambda X, Y: [((X > 2) & (X < 5) & (Y > 3) & (Y < 7), Mat(.63, .045, 168, 0), 0)])
    p = Pad(20, 40); p.bar(0, 34, 18, 34, 2, OK_); p.put(np.hypot((p.X - 5) / 5.4, (p.Y - 30) / 1.5) < 1, Mat(.60, .035, 168, 0), .2); p.put((np.abs(p.X - 5) < 3.4) & (p.Y > 30) & (p.Y < 34.6), Mat(.60, .035, 168, 0), .8 - 1.5 * (p.X > 6)); p.put((np.abs(p.X - 14) < .8 + .08 * np.clip(p.Y - 8, 0, 18)) & (p.Y > 6) & (p.Y < 28), Mat(.50, .02, 260, 0), .8 - 1.6 * (p.X > 14.6)); p.bar(14, 27, 14, 33, 1.4, OK_); b.sprite(72, 22, ZB - 3, p.spr())
    b.sprite(90, 1.2, 50, ladder(84, 12, 0, 3))
    # 楼上：床单拉得很平；箱子还捆着一只；窗下写信的桌子；一小幅海
    b.light(17, 39, 78, 105); b.light(64, 86, 78, 105); bed(b, 10, 46, FY, Mat(.66, .032, 168, .2), None, z=42, head=17, foot=11)
    for x0, x1, y, h, m in ((49, 63, FY, 9, Mat(.61, .050, 52, .5, (6, 9))), (50.4, 62, FY + 9, 7, Mat(.60, .030, 165, .5, (6, 9)))): b.bbox(x0, x1, y, y + h, 44, 55, m, b=1.1); [b.bbox(a, a + 1.6, y, y + h, 43.4, 44.4, OAK.new(L=.44, **NT), b=.4, sides='lr') for a in (x0 + 3, x1 - 4.6)]
    table(b, 65, 83, FY, h=17, z=44, dep=11); p = Pad(20, 12); p.put((np.abs(p.X - 8) < 5) & (p.Y < 1.6), LINEN.new(L=.84), .4); p.lathe(16, 0, pr(P_POT, 1.9, 4), SOOT.new(L=.45)); p.bar(16, 3.6, 18.4, 9.6, 1.1, LINEN.new(L=.84), 0); b.sprite(74, FY + 17, 47, p.spr())
    b.bbox(18, 38, FY + 30, FY + 44, ZB - 2, ZB, OAK.new(L=.55), b=1.); paper(b, 20, FY + 32, 16, 10, Mat(.79, .028, 220, 0), z=ZB - 3, draw=lambda X, Y: [((Y < 5 + .5 * np.sin(X / 2)), Mat(.64, .045, 232, 0), .8 * wave(X + 2 * Y, 4, 3)), ((Y < 1.8 + .12 * X) & (X > 8), Mat(.72, .040, 80, 0), 0)])
    p = Pad(18, 32); cloth(p, 3, 14, 29, 22, Mat(.62, .035, 168, .3), 5, taper=-.05, sag=.6); p.bar(6, 28, 8.6, 31, 1.3, OK_); p.bar(11, 28, 8.6, 31, 1.3, OK_); b.sprite(56, FY + 20, ZB - 2, p.spr())
if __name__ == '__main__': b.export2()
