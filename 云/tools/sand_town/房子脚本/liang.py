import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from 房库 import *
"""粮水铺：全镇存粮存水的大棚子，没人住。石头墙脚防潮，上面钉竖木板，板子晒成灰褐色；屋脊上骑着一个小气楼透气；两扇大门白天一直敞着。
158 × 78 + 44，山墙朝前，一层。粮袋、三堆货、水缸都是小物件。"""
W, WH, RH = 158, 78, 44; b = Home('liang', '粮水铺', W, WH, RH); HW, PK = 75, 42.4; M = W / 2; IR = Mat(.50, .014, 260, 0)
def planks(u, v, s): i = np.floor(u / 7.4 + .3 * wave(u, 23, s)); g = u / 7.4 + .3 * wave(u, 23, s) - i; r = cellrand(i, 1, s); return (r - .5) * 2.1 + .5 * wave(v, 13 + 9 * r, s) - 1. * ((g < .13) & (r > .12)) - .8 * np.clip((v - 46) / 14, 0, 1), [((r > .84), Mat(.665, .040, 66, 0), (r - .5) * 1.4 + .4 * wave(v, 15, s) - .8 * (g < .13)), ((r < .13) & (v < 40), Mat(.560, .030, 40, 0), .4 * wave(v, 12, s))]
BD = Mat(.590, .030, 56, .6, (9, 16), planks); STN = Mat(.665, .030, 62, .5, (9, 7), t_rubble(12, 8, (Mat(.70, .034, 74, 0), Mat(.62, .034, 38, 0)))); TI = [Mat(.655, .040, 30, 0), Mat(.635, .034, 18, 0), Mat(.675, .040, 44, 0), T_BURN]; INP = Mat(.545, .036, 54, .7, (12, 16), planks)
for x0, x1 in ((0, 7), (W - 7, W)): b.box(x0, x1, 0, 21, Z0, ZB, STN); b.box(x0, x1, 21, HW, Z0, ZB, OAK.new(L=.52))
lo = b.wallf(0, W, 0, HW, ZB, ZB + 6, INP, PK, 0, 0); b.room_wall(lo.F, INP); b.bbox(-1, W + 1, -1, 1.2, Z0 - 3, ZB, Mat(.68, .040, 60, .9, (9, 4)), sides='lrt')
Y_ = b.verge2(HW, PK, 9, 11, TI, 4, board=8, bm=OAK.new(L=.50), th=5.4); FZ = Z0 - 11
for x in (M, 27, W - 27, 53, W - 53, 2, W - 2): b.beamend(x, Y_(x) - 11., Z0 - 8, Z0 + 2, 2.8)
# 小气楼：骑在脊上，三面百叶，自己有个小尖顶
CX = 118.4; b.wallf(M - 13, M + 13, CX - 4, CX + 13, 24, 30, OLDW.new(L=.60), 8.4, .8, .8); [b.bbox(M - 10 + i * 0, M + 10, CX + 1.6 + i * 3.6, CX + 4. + i * 3.6, 22.6, 24.4, OLD_.new(L=.68 - .03 * (i % 2)), b=.9, sides='tb') for i in range(3)]; [b.bbox(M + a, M + a + 3, CX - 3, CX + 14, 21.8, 24, OK_, b=.7, sides='lr') for a in (-13.4, 10.4)]
for sg in (-1, 1):
    a, c = (M, CX + 24.6), (M + sg * 18, CX + 12.4); b.quad([(*a, 19), (*c, 19), (c[0], c[1] - 4.6, 19), (a[0], a[1] - 5.6, 19)], OAK.new(L=.51, **NT), (0, 0, -1), U=(1, 0, 0))
    for i in range(4): t0, t1 = i / 4, (i + 1.15) / 4; P = lambda t, h: (c[0] + (a[0] - c[0]) * t, c[1] + (a[1] - c[1]) * t + h); b.quad([(*P(t0, -1), 18 - i * .02), (*P(min(t1, 1), -1), 18 - i * .02), (*P(min(t1, 1), 2.8), 18 - i * .02), (*P(t0, 4), 18 - i * .02)], TI[(i + (sg > 0)) % 4], (0, 0, -1), U=(1, 0, 0), dk=.8 if sg < 0 else -.6)
b.bbox(M - 1.6, M + 1.6, CX + 26, CX + 35, 26, 29, OK_, b=.8); b.bbox(M - 3, M + 3, CX + 25, CX + 28, 18, 28, TI[2], b=.9)
with b.on('facade'):
    f = b.wallf(0, W, 0, HW, Z0, Z0 + 7, BD, PK); b.bbox(-1, 51, -.6, 19, Z0 - 3, Z0 + 1, STN, b=1.6, sides='lrt'); b.bbox(105, W + 1, -.6, 19, Z0 - 3, Z0 + 1, STN, b=1.6, sides='lrt'); b.bbox(-2, W + 2, 71.4, 76, Z0 - 3.4, Z0 + 1, OAK.new(L=.50), b=1.2)
    # 大门洞：两根粗门柱，一道粗梁；门扇往外敞开，平贴在两边墙上，斜着钉一根撑
    b.hole(f, 56, 1.2, 44, 57, b=2.2); [b.bbox(a, a + 5, 0, 60, Z0 - 3, Z0 + 2, OAK.new(L=.52, tex=lambda u, v, s: t_beam(v, u, s)), b=1.2, sides='lr') for a in (51, 100)]; b.bbox(46, 110, 58.6, 65, Z0 - 4.4, Z0 + 2, OAK.new(L=.53), b=1.3)
    DR = Mat(.650, .042, 70, .5, (6, 14), t_wood)
    for x0, sg in ((28.6, 1), (105, -1)):
        x1 = x0 + 22; b.bbox(x0, x1, 3, 58, Z0 - 6.4, Z0 - 3.4, DR, b=1.); [b.bbox(x0 + .8, x1 - .8, y, y + 4, Z0 - 8, Z0 - 6.4, DR.new(L=.615, **NT), b=.8) for y in (7, 28, 50)]; p0, p1 = ((x0 + 2.4, 11), (x1 - 2.4, 28)) if sg > 0 else ((x1 - 2.4, 11), (x0 + 2.4, 28)); b.stay((*p0, Z0 - 7.4), (*p1, Z0 - 7.4), 3., DR.new(L=.60, **NT)); [b.bbox(*((x1 - 1, x1 + 3) if sg > 0 else (x0 - 3, x0 + 1)), y + .8, y + 3, Z0 - 8.4, Z0 - 6.6, IR, b=.5) for y in (7, 50)]
    # 山尖一个装货的小门，关着；旁边一窝泥燕子窝
    b.bbox(66, 92, 82, 101, Z0 - 1.6, Z0 + 1, DR.new(L=.63), b=1.); [b.bbox(67, 91, y, y + 3, Z0 - 3, Z0 - 1.6, DR.new(L=.60, **NT), b=.7) for y in (85, 95)]; b.bbox(62, 96, 78.6, 82, Z0 - 6, Z0 + 1, OLD_.new(L=.64), b=.9); b.bbox(78.4, 79.8, 82, 101, Z0 - 2, Z0 - 1.4, OK_, b=.3); b.bbox(77, 82, 90, 92.4, Z0 - 4, Z0 - 2, IR, b=.6)
    for x, s_ in ((113, 1),): p = Pad(12, 9); p.put((np.hypot((p.X - 6) / 4.6, (p.Y - 7) / 6) < 1) & (p.Y < 7.6), Mat(.68, .045, 58, .0), .7 - 1.5 * (p.X > 7) + .6 * wave(p.X + p.Y, 3, s_)); p.put(np.hypot(p.X - 6, p.Y - 6.4) < 1.7, SOOT.new(L=.42), 0); b.sprite(x, 82 - 7.4 * (s_ == 2) * 0, Z0 - 3, p.spr())
    # 墙上挂的筛子和木锨
    p = Pad(22, 22); q = np.hypot(p.X - 11, p.Y - 11) / 8.6; p.put(q < 1, OK_, .8 - 1.4 * (p.X > p.Y + 3)); p.put(q < .80, STRAW_.new(L=.74), .5 * wave(p.X + p.Y, 3, 2) + .5 * wave(p.X - p.Y, 3, 5) - .5); b.sprite(14, 41, Z0 - 2, p.spr())
    p = Pad(14, 54); p.bar(7, 14, 7, 52, 1.9, OLD_, .3); p.put((np.abs(p.X - 7) < 4.4 - .8 * (p.Y > 14)) & (p.Y > 2) & (p.Y < 17), OLD_.new(L=.68), .8 - 1.5 * (p.X > 8.6)); b.sprite(135, 14, Z0 - 5, p.spr())
with b.on('room'):
    b.light(56, 100, 1, 58); b.skirt(7, W - 7, ZB, 14, 4, STN.new(L=.60), 5)
    # 两根大柱子一架梁，梁上睡着一只猫
    [b.bbox(x, x + 5, 0, HW, 46, 51, OAK.new(L=.49, tex=lambda u, v, s: t_beam(v, u, s)), b=1.2, sides='lr') for x in (41, 106)]; b.bbox(4, W - 4, 73.6, 79.4, 45, 51, OAK.new(L=.51), b=1.2); b.bbox(M - 2.4, M + 2.4, 79, 114, 46, 50, OK_, sides='lr'); [b.stay((M + sg * 3, 82, 46), (M + sg * 36, Y_(M + 36) - 7, 46), 3.4, OK_) for sg in (-1, 1)]; [b.stay((x + 2.5 + d * 2, 58, 47), (x + 2.5 + d * 14, 73, 47), 3., OK_) for x, d in ((41, 1), (106, -1))]
    R_ = ['..B..B................', '..BB.BB....BSBBS......', '.BBBBBBB.BBBSBBSBBB...', '.BEBBEBBBBBBSBBSBBSB..', '.BBWWBBBBBBBBBBBBBSBB.', '..WWWWBBBBBBBBBBBBBBB.', '..DWWDBBBDDDDBBBBBBBBB', '...WWWWWDDDDDDDDDDSBB.', '..................BBS.', '...................BB.', '...................SB.', '..................BB..']; CAT = Mat(.715, .070, 64, 0); p = Pad(22, 12)
    for c, m, k in (('B', CAT, .3), ('S', CAT.new(L=.62), 0), ('W', Mat(.82, .020, 80, 0), 0), ('D', CAT, -1.2), ('E', SOOT.new(L=.44), 0)): p.put(np.array([[q == c for q in r] for r in R_]), m, k)
    b.sprite(98, 75.2, 43, p.spr())
    # 后墙：秤杆挂在墙上，量粮的斗一大一小，扫帚
    p = Pad(50, 30); p.bar(3, 24, 46, 26.5, 1.9, OK_); p.bar(12, 24, 12, 29, 1.2, ROPE); [p.bar(5.6, 24, 5.6 + d, 13, 1.1, ROPE) for d in (-4.4, 4.4)]; p.lathe(5.6, 9, [(0, 2.4), (2, 5), (3.4, 5.4)], Mat(.66, .06, 66, 0)); p.put((np.abs(p.X - 31) < 2.4) & (p.Y > 15) & (p.Y < 21), IR, .8 - 1.5 * (p.X > 32)); p.bar(31, 20.6, 31, 25.4, 1.1, ROPE); b.sprite(78, 36, ZB - 2, p.spr())
    shelf(b, 114, 149, 52, [(P_POT, 4.6, 8, OLD_.new(L=.60)), (P_JAR, 4.4, 10, T_BURN), (P_BOWL, 5, 4.4, OLD_.new(L=.66))]); b.bbox(11, 39, 48.6, 51, ZB - 9, ZB, OLDW, b=.8); [b.sprite(x, 51, ZB - 7, jar(r, h, m.new(**NT), P)) for x, r, h, m, P in ((17, 5, 9, STRAW_, P_POT), (30, 5.6, 7, OLD_, P_VAT))]
    p = Pad(14, 40); p.bar(7, 12, 8.6, 39, 1.6, OLD_); p.put((np.abs(p.X - 7) < 2 + .28 * (13 - p.Y)) & (p.Y < 13) & (p.Y > .4 + .8 * wave(p.X, 2, 2)), STRAW_, 1. * wave(p.X * 1.3, 2.6, 3) - .7 * (p.Y > 11)); b.sprite(88, 1.2, 50, p.spr())
b.see = [(56.6, 99.4, 0, 58)]
if __name__ == '__main__': b.export2()
