import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from 房库 import *
"""驼叔家：全镇最小的一间。背了一辈子瓦，墙是他把碎瓦一趟趟背回来、一片片摞的；屋顶一面坡，铺茅草，拿石头和破瓦压着。
86 × 64 + 24，一层，左低右高。背筐都是小物件。"""
W, WH, RH = 86, 64, 24; b = Home('tuo', '驼叔家', W, WH, RH); g = np.random.default_rng(2); TOP = lambda x: 62 + 21. * x / W - 1.1 * np.sin(np.pi * np.clip(x / W, 0, 1)) * 1.4
WALL = Mat(.660, .056, 44, .6, (9, 6), t_course(h=3.3, mats=[(T_OLD.new(L=.675), 0, .16), (CLAY.new(L=.60, C=.078, **NT), .16, .32), (T_BUFF.new(L=.72), .32, .46), (T_BURN.new(L=.60), .46, .60), (Mat(.655, .022, 70, 0), .60, .74)])); INR = Mat(.675, .052, 60, .7, (14, 10), stain(t_lime(.95, 0, 21), soot(72, 22, 12, 40))); TH = Mat(.735, .066, 84, .3, (9, 9), t_thatch)
b.box(0, 7, 0, 62, Z0, ZB, WALL); b.box(W - 7, W, 0, 82, Z0, ZB, WALL); lo = b.wallp(0, W, 0, ZB, ZB + 6, INR, [(0, 62), (W, 83)], 0); b.room_wall(lo.F, INR); b.bbox(-1, W + 1, -1, 1.2, Z0 - 3, ZB, Mat(.68, .040, 60, .9, (9, 4)), sides='lrt')
# 屋顶：几根弯木头，上面厚厚一层茅草，草梢从檐口挂下来，长短不齐；拿石头、破瓦、一根绳压着
E0, E1, ZF = -9, W + 8, Z0 - 13; b.quad([(E0, TOP(E0) - 1, ZF + 2), (E1, TOP(E1) - 1, ZF + 2), (E1, TOP(E1) - 1, ZB + 8), (E0, TOP(E0) - 1, ZB + 8)], OAK, (0, -1, 0))
for x in (5, 24, 44, 62, 81): b.beamend(x, TOP(x) - 3.6, ZF + 4, Z0 + 2, 2.4 + .3 * (x % 2))
L = E1 - E0; sl = 21. / W; f = b.add(Face((E0, TOP(E0) - 6.4, ZF), (1, 0, 0), (0, 1, 0), [(0, 0), (L, sl * L), (L, sl * L + 17), (0, 14)], TH.new(tex=lambda u, v, s: (lambda h: t_thatch(u, -h, s) + 1.3 * np.clip((h - 6) / 5, 0, 1) - 1.3 * (h < 2.6 + .8 * wave(u, 6, s)) - .5 * (np.abs(h - 6.6 - .8 * wave(u, 19, s)) < .7))(v - sl * u)), (0, .3, -1), mask=lambda u, v: (v - sl * u > .8 + 1.5 * wave(u, 3.1, 3) + 1. * wave(u, 11, 5)) & (v - sl * u < 12.8 + .02 * u + 1.2 * wave(u, 9, 7) + .5 * wave(u, 2.7, 9) - 5 * np.clip((3 - u) / 3, 0, 1) ** 2 - 5 * np.clip((u - L + 3) / 3, 0, 1) ** 2)))
yt = lambda x: TOP(x) + 5.6 + .02 * x
for x, w, h, k in ((10, 11, 6, 1), (33, 9, 5.4, 2), (58, 12, 6.4, 3), (79, 9, 6, 4)): b.sprite(x, yt(x) - 1.6, ZF - 2, rock(w, h, Mat(.675, .024, 66, 0) if k % 2 else Mat(.64, .030, 40, 0), k))
for x, n, m in ((22, 2, T_OLD), (46, 3, T_BUFF), (69, 2, T_NEW)): p = Pad(16, 14); tilepile(p, 8, 1, n, [m, T_BURN], 9.5, int(x)); b.sprite(x, yt(x) - 1.6, ZF - 1.6, p.spr())
for x in (-4.6, W + 2): b.stay((x, yt(x) + .6, ZF - 1), (x + .6, TOP(x) - 12, ZF - 1), 1.4, ROPE.new(L=.50)); b.sprite(x + .6, TOP(x) - 17, ZF - 1.4, rock(7, 6, Mat(.65, .024, 60, 0), int(x) + 9))      # 檐两头各吊一块石头坠着
with b.on('facade'):
    f = b.wallp(0, W, 0, Z0, Z0 + 7, WALL, [(0, TOP(0)), (W / 2, TOP(W / 2)), (W, TOP(W))]); b.hole(f, 10, 1.2, 28, 56.6, b=2.4); b.bbox(5, 43, 57.4, 61.6, Z0 - 2, Z0 + 2, OLDW.new(L=.60), b=1.); D_ = Mat(.60, .044, 58, .5, (6, 14), t_wood); b.leaf(f, 10, 0, 28, 56, D_, bands=(.10, .70)); b.stay((13, 10, Z0 + 1), (35, 41, Z0 + 1), 3., D_.new(L=.56, **NT)); b.disc(34, 29, Z0 + .6, 1.5, SOOT.new(L=.46))
    # 门板上补过一块；门边墙里嵌了一只钩子，挂着水瓢和垫肩；一扇小窗，窗口塞着半截草帘
    b.bbox(26, 37, 13, 19, Z0 + 1.2, Z0 + 3, OLDW.new(L=.65, tex=lambda u, v, s: .8 * wave(u, 4, s) - 1.6 * ((np.abs(u - 1.6) < .7) | (np.abs(u - 9.4) < .7)) * (np.abs(v - 3) < .7)), b=.7); b.hole(f, 55, 38, 17, 15, b=2.); b.bbox(52, 75, 35, 38, Z0 - 3.4, Z0 + 1, OLD_.new(L=.66), b=.9); b.bbox(52, 75, 53, 56.4, Z0 - 2, Z0 + 1, OK_, b=.9); p = Pad(20, 10); p.put((np.abs(p.X - 10) < 8.6) & (p.Y > 1.4 + .8 * wave(p.X, 2.4, 3)) & (p.Y < 8), STRAW_, np.round(1.1 * wave(p.X, 2.8, 5)) - .5 * (np.abs(p.Y - 5) < .8)); b.sprite(63.5, 45.6, Z0 + 3, p.spr()); b.sprite(59, 38, Z0 - 2, jar(3, 5, T_BUFF, P_POT))
    p = Pad(12, 22); p.put((np.hypot((p.X - 6) / 4.4, (p.Y - 7) / 5) < 1), STRAW_.new(L=.74, C=.06, h=74), .8 - 1.5 * (p.X > 7.4)); p.bar(6, 11, 6, 20, 1.6, OLD_); b.sprite(47, 30, Z0 - 2, p.spr()); b.skirt(40, W, Z0, 5, 3, Mat(.63, .06, 48, .4), 3)
with b.on('room'):
    b.light(55, 72, 38, 53); b.skirt(7, W - 7, ZB, 6, 3, INR.new(L=.62, **NT), 5)
    bed(b, 10, 48, 0, Mat(.62, .036, 66, .2), Mat(.71, .040, 78, 0), z=43, head=12, st=8, thick=7, foot=8)
    p = Pad(16, 8); [(p.put((np.abs(p.X - x) < 3.2) & (p.Y < 2.6), m, .6 - 1.2 * (p.X > x + 1)), p.put((np.abs(p.X - x + 1.4) < 1.6) & (p.Y >= 2.4) & (p.Y < 5), m, .2)) for x, m in ((4, OLD_.new(L=.50)), (11, OLD_.new(L=.54)))]; b.sprite(56, 1.2, 37, p.spr())      # 床前一双旧鞋
    # 墙上：背瓦的垫肩和背带，磨得发亮；搁板上一把壶、一只锔过的碗；一顶草帽
    p = Pad(26, 30); p.bar(0, 27, 25, 27, 1.8, OK_); q = np.hypot((p.X - 8) / 6.6, (p.Y - 17) / 9.6); p.put((q < 1) & (q > .56) & (p.Y > 9), Mat(.54, .055, 50, 0), .9 - 1.5 * (p.X > 9)); p.put((np.abs(p.X - 8) < 5.4 - .25 * np.abs(p.Y - 11)) & (p.Y > 7) & (p.Y < 14.6), Mat(.62, .040, 250, 0), .8 * wave(p.X, 3, 3) + .5 - 1.2 * (p.X > 10.6)); p.bar(8, 25, 8, 28, 1.6, Mat(.54, .055, 50, 0)); q = np.hypot(p.X - 19, p.Y - 18) / 6; p.put(q < 1, STRAW_, .8 - 1.2 * (p.X > 21) - .8 * (np.abs(q - .52) < .12)); b.sprite(25, 30, ZB - 2, p.spr())
    shelf(b, 48, 78, 40, [(P_JUG, 4, 10, CLAY), (P_BOWL, 5, 5, T_BUFF, 1), (P_POT, 3.4, 6, T_BURN)]); b.bbox(63, 65, 41.4, 43, 48, 49, Mat(.64, .012, 260, 0), b=.3); paper(b, 50, 56, 10, 9, Mat(.78, .035, 74, 0), seed=3, draw=lambda X, Y: [((np.hypot((X - 5) / 3, (Y - 3.4) / 1.8) < 1) | ((np.abs(X - 7.4) < 1) & (Y > 3) & (Y < 7)), T_BURN.new(L=.56), 0)])      # 不知谁家孩子画的骆驼
if __name__ == '__main__': b.export2()
