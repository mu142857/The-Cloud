import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from 房库 import *
"""拉坯铺：满姨、焦叔、豆子。楼下三间全敞开干活，楼上睡觉吃饭，平顶晾坯。236 × 128，两层。
满姨午睡的长凳画在屋里；转盘、坯架、揉泥台、楼上的柜子是单独的小物件（小物件.py）。"""
b = Home('pi', '拉坯铺', 236, 128, 0)
W, FY, RY = 236, 64, 128                                     # 宽、二楼地面、屋顶（都是脚踩的线）
Z0, ZB = 22, 58                                              # 前墙面、后墙面
BRK = Mat(.665, .060, 50, .6, (9, 7), lambda u, v, s: t_brick(u, v, s, 8, 4.4)); PLA = Mat(.735, .054, 74, .6, (17, 12), t_lime(.60, 0)); INW = Mat(.70, .042, 70, .6, (15, 11), t_lime(9, 0, 20)); INL = Mat(.635, .056, 58, .7, (13, 9), t_rammed)
CUT = ADOBE.new(L=.66, C=.058, h=58, tex=t_brick_adobe, amp=.4); BLU = Mat(.60, .034, 250, .5, (6, 14), t_wood); NOTEX = dict(tex=None); OK_ = OAK.new(**NOTEX); OLD_ = OLDW.new(**NOTEX)
# ================ 屋身：两头的墙、后墙、楼板、平顶
for x0, x1 in ((0, 8), (W - 8, W)): b.box(x0, x1, 0, FY - 4, Z0, ZB, BRK); b.box(x0, x1, FY - 4, RY - 6, Z0, ZB, CUT)
lo = b.box(0, W, 0, FY - 4, ZB, ZB + 6, INL); up = b.box(0, W, FY - 4, RY - 5, ZB, ZB + 6, INW); b.room_wall(lo.F, INL); b.room_wall(up.F, INW)
for x0, x1 in ((8, 204), (221, W - 8)):      # 楼板，右边留一个上楼的口：上面一层板，底下一根通长的边梁
    b.bbox(x0, x1, FY - 1.8, FY, Z0 + 2, ZB, OLDW.new(L=.66, tex=lambda u, v, s: 2.4 - 1.2 * (np.mod(u + 7 * wave(u, 40, 3), 27) < 1)), b=.7, sides='t', dk=1.4); b.bbox(x0, x1, FY - 6, FY - 1.8, Z0 + 2.6, ZB, OAK.new(L=.53), b=.9, sides='tb', dk=1.7)
[b.bbox(x0, x1, -1, 1.2, Z0 - 3, ZB, Mat(.68, .040, 60, .9, (9, 4)), sides='lrt') for x0, x1 in ((-1, 199), (213, W + 1))]      # 石头门槛一线，断开的那段是下泥窖的口
b.box(-3.4, W + 3.4, RY - 7, RY - .3, Z0 - 2.4, ZB, Mat(.735, .058, 66, .8, (11, 5)))
# 屋顶西头的遮阴棚：四根竹竿撑一块旧帆布，怕刚做的坯晒裂；棚下铺一张席子。都在脚踩的线后面，不挡路
for x, h, z in ((9, 27, 46), (63, 34, 46), (11, 28, 34), (61, 35, 34)): b.stay((x, RY - 1, z), (x + .8, RY + h, z), 2.6, Mat(.66, .058, 84, 0))
CAN = Mat(.800, .034, 78, .3, (9, 12)); xs = np.linspace(4, 68, 17); tp = 29 + 8 * (xs - 4) / 64 - 3.4 * np.sin(np.pi * (xs - 4) / 64); f = b.add(Face((4, RY, 32), (1, 0, 0), (0, 1, 0), [(0, tp[0] - 7), (64, tp[-1] - 7)] + [(a - 4, h + 4) for a, h in zip(xs[::-1], tp[::-1])], CAN.new(tex=lambda u, v, s: (1.1 * wave(u + .5 * v, 6, s) + 1.3 * (v > 3.4 + 29 + 8 * u / 64 - 3.4 * np.sin(np.pi * u / 64) - 1.4) - .3, [((u > 38) & (u < 49 + .5 * wave(v, 3, s)), Mat(.725, .060, 46, 0), .8 * wave(u, 4, s))])), (0, 0, -1), mask=lambda u, v: v > 29 + 8 * u / 64 - 3.4 * np.sin(np.pi * u / 64) - 4.4 - 1.5 * np.abs(np.sin(u / 7.)) - .6 * wave(u, 4, 3)))
q = Pad(44, 9); q.put((q.X > 2) & (q.X < 41) & (q.Y < 2.6 + .3 * wave(q.X, 6, 2)), STRAW_, .8 * wave(q.X, 3, 4) + .4); q.put(np.hypot(q.X - 38, q.Y - 4) < 3.6, STRAW_.new(L=.74), .8 - 1.5 * (q.X > 39) - .9 * (np.hypot(q.X - 38, q.Y - 4) < 1.6)); q.put((np.hypot((q.X - 9) / 6, (q.Y - 4.2) / 3) < 1), LINEN.new(L=.80), .8 - 1.4 * (q.X > 11)); b.sprite(35, RY - .4, 38, q.spr())
g = np.random.default_rng(3); xs = np.arange(-4, W + 4.1, 6.); hh = .5 * wave(xs, 19, 4)      # 屋顶边：一条抹圆的厚泥，坐在梁头上
MUD = Mat(.735, .058, 66, .8, (11, 5), lambda u, v, s: -.8 * (np.abs(fnoise(u, v * 3, 23, 9, s)) < .05))
for x0, x1, h0, h1 in zip(xs, xs[1:], hh, hh[1:]):
    prof = lambda h: ((RY, Z0 + 2), (RY, Z0 - 3), (RY - 1.8, Z0 - 6), (RY - 5 + h, Z0 - 6.6), (RY - 7.2 + h, Z0 - 5), (RY - 7.6 + h, Z0 + 1)); A, B = prof(h0), prof(h1)
    for i in range(5): n = (0, A[i + 1][1] - A[i][1], 0); f = b.quad([(x0, A[i + 1][0], A[i + 1][1]), (x1, B[i + 1][0], B[i + 1][1]), (x1, B[i][0], B[i][1]), (x0, A[i][0], A[i][1])], MUD, (0, 1 if i < 2 else -.2 if i == 2 else -1, -1), U=(1, 0, 0)); f.seed = 91; f.uo = (x0, i * 4)
x = 9
while x < W - 4:
    with b.on('facade'): b.beamend(x, RY - 11.2, Z0 - 9, Z0 + 2, 2.7)
    x += g.uniform(17, 22)
# ================ 前墙
with b.on('facade'):
    # 楼下：四根窑砖垛子，上头替木托着一根大梁
    for x0, x1 in ((0, 10), (105, 113), (177, 185), (W - 10, W)):
        b.bbox(x0, x1, 0, 50, Z0, Z0 + 9, BRK, b=1.6, sides='lr'); b.bbox(x0 - 1.6, x1 + 1.6, 0, 8, Z0 - 2, Z0 + 9, BRK.new(L=.62), b=1.4, sides='lrt'); b.bbox(x0 - 5, x1 + 5, 50, 54, Z0 + .5, Z0 + 8, OAK, b=1.2)
    b.bbox(-2, W + 2, 54, 60, Z0 - 1, Z0 + 9, OAK.new(L=.49), b=1.3)
    x = 6
    while x < W - 2: b.beamend(x, 62, Z0 - 7, Z0 + 2, 2.3); x += g.uniform(13, 17)
    # 楼上：黄泥墙，往外挑一点
    f = b.wallf(0, W, FY, RY - 5, Z0 - 4, Z0 + 4, PLA); wy = 13
    for i, (u, w, h) in enumerate(((26, 22, 25), (100, 22, 25), (196, 18, 25))):
        b.hole(f, u, wy, w, h); b.lintel(f, u, wy + h, w, over=5, h=4.4); b.bbox(u - 4, u + w + 4, FY + wy - 3.4, FY + wy, Z0 - 8, Z0 - 3, OLDW.new(tex=None, L=.62), sides='lrtb')
    b.shutter(f, 11, wy, 12, 25, BLU); b.shutter(f, 51, wy, 12, 25, BLU); b.shutter(f, 85, wy, 12, 25, BLU.new(L=.57)); b.shutter(f, 125, wy, 12, 25, BLU); b.shutter(f, 216, wy, 11, 25, BLU); b.grille(f, 196, wy, 18, 25, 2, 4, bar=1.8)
    p = Pad(32, 20); cloth(p, 3, 28, 17.5, 14, ROSE.new(L=.68, C=.060), 11, sag=0); st = (np.mod(p.X + .25 * p.Y, 7) < 2.4) & (p.I >= 0); p.put(st, LINEN, p.K); p.put((p.I >= 0) & (p.Y < 5.4), MUST.new(L=.76, C=.06), p.K - .2); b.sprite(37, FY + wy - 14, Z0 - 9.4, p.spr())      # 搭在窗台上晒的被子
    COW = ['C.C........', 'AAA........', 'AAAAAAAAA..', '.AAAAAAAAB.', '..AAAAAAB.B', '..ABBBBBB..', '..A.B..A.B.', '..A.B..A.B.']
    # 中间窗台：豆子捏的一排小东西，都没烧
    for x, s_ in ((103, 0), (111, 1), (119, 2)): b.sprite(x, FY + wy, Z0 - 6.6, (pic(COW, dict(A=(CLAY.new(**NOTEX), .9), B=(CLAY.new(**NOTEX), -.6), C=(LINEN, 0))) if s_ == 1 else jar(2.6, (6, 0, 5)[s_], (CLAY, 0, WET)[s_].new(**NOTEX), (P_JAR, 0, P_POT)[s_])))
    # 落水的陶管，从屋顶边一直接到地
    b.pipe_(181, 2, RY - 7, Z0 - 7.4, 3.1); [b.bbox(176.6, 185.4, y, y + 1.8, Z0 - 11, Z0 - 4, SOOT.new(L=.50, C=.03, h=40), b=.6) for y in (76, 104)]
    # 两窗之间拉一根竿子晾衣服
    b.stay((62, FY + 41, Z0 - 13), (86, FY + 40, Z0 - 13), 1.7, OK_)
    p = Pad(26, 34); cloth(p, 2, 12, 31, 22, Mat(.79, .030, 60, .3), 3, sag=.3); cloth(p, 14, 23, 31, 16, MUST, 7, sag=.3); p.I[(p.Y < 23) & (np.abs(p.X - 18.5) < 1.) & (p.X > 13)] = -1; b.sprite(74, FY + 9, Z0 - 13.5, p.spr())
    [b.sprite(x, FY + 45 - h_, Z0 - 10, q) for x, h_, q in ((152, 27, (lambda p: ([(p.put(np.hypot((p.X - 5 - (1.3 if i % 2 else -1.3)) / 2.5, (p.Y - 3 - i * 4.3) / 2.5) < 1, Mat(.70, .085, 62, 0), 1.1 - 1.7 * ((p.X - 5) * .6 - (p.Y - 3 - i * 4.3) * .5 > .8))) for i in range(5)], p.bar(5, 23, 5, 28, 1.4, STRAW_), p.spr())[-1])(Pad(10, 29))),)]
    # 棚：晒得发白的麻布，整条街最亮的一块。两根竿子撑出来
    A0, A1 = 5, 80; CLO = Mat(.845, .026, 84, .3, (9, 12), lo=-6, hi=4)
    def awn(u, v, s): t = np.mod(u + 4.5 * wave(u, 31, 6) + .5 * wave(v, 9, 6), 18.5) / 18.5; d = .5 - 1.5 * (t > .80) * np.clip(v / 13, 0, 1.4) - .8 * (t > .55) * np.clip(v / 11, 0, 1) + .9 * wave(u + .4 * v, 5.2, 8) * np.clip(v / 9, 0, 1); return d - .9, [((np.abs(u - 53) < 5.5 + .6 * wave(v, 4, 3)) & (np.abs(v - 11) < 4), Mat(.78, .050, 66, 0), d + .4 - .8 * ((np.abs(u - 53) > 4.6) | (np.abs(v - 11) > 3.1)))]
    P_ = [(FY + .6, Z0 - 7.6), (FY - 2.6, Z0 - 13), (FY - 6.4, Z0 - 18), (FY - 10.5, Z0 - 22)]
    for i, ((y0, z0), (y1, z1)) in enumerate(zip(P_, P_[1:])): q = b.quad([(A0, y0, z0), (A1, y0, z0), (A1, y1, z1), (A0, y1, z1)], CLO.new(tex=lambda u, v, s, o=i * 7.: awn(u, v + o, 7)), (0, 1, -1), cull=False); q.seed = 77
    q = b.add(Face((A0, FY - 10.5, Z0 - 22.2), (1, 0, 0), (0, 1, 0), [(0, -9), (A1 - A0, -9), (A1 - A0, .6), (0, .6)], CLO.new(tex=lambda u, v, s: (awn(u, v * 0 + 7, 7)[0] + .1, [(v < -3.6 - 2.2 * np.abs(np.sin(u / 7.9 + .6)) ** .8, Mat(.68, .072, 38, 0), awn(u, v * 0 + 6, 7)[0] + .3)])), (0, 0, -1), mask=lambda u, v: v > -4.2 - 3.6 * np.abs(np.sin(u / 7.9 + .6)) ** .8 - .4 * wave(u, 5, 3))); q.seed = 77
    [b.stay((x, FY - 9.6, Z0 - 21.6), (x, FY - 21, Z0 - 1), 1.8, OK_) for x in (A0 + 1, A1 - 1)]
# ================ 楼下室内
with b.on('room'):
    b.skirt(8, W - 8, ZB, 7, 3, INL, 5)
    # 左间：转盘在前面（小件）。后墙一条长搁板，挂着刮泥的家伙；地上一桶泥浆
    b.board(16, 70, 33, ZB - 9, ZB); x = 19
    for i, (P, r, h, m) in enumerate(((P_JAR, 5, 12, BISQ), (P_BOWL, 5, 5, BISQ), (P_BOWL, 4, 4, CLAY), (P_POT, 4.4, 8, CLAY), (P_JAR, 4, 10, BISQ))): b.sprite(x + r, 33, ZB - 6, jar(r, h, m.new(**NOTEX), P, seed=i)); x += 2 * r + 1. + 5 * (i == 1)
    for x in (22, 62): b.bbox(x, x + 2.4, 27, 31, ZB - 7, ZB, OK_, b=.7)
    p = Pad(40, 16); p.bar(1, 13.5, 38, 13.5, 1.8, OK_); [p.bar(x, 13, x, 13 - l, 1.6, m) for x, l, m in ((6, 8, OLD_), (24, 9, OLD_))]; p.put(np.hypot((p.X - 6) / 2.4, (p.Y - 4) / 2.4) < 1, OLD_, .8); p.put((np.abs(p.X - 24) < 2.4) & (p.Y > 2) & (p.Y < 6), T_BUFF, .9 - 1.5 * (p.X > 25)); p.put(np.abs(np.hypot((p.X - 15) / 3.6, (p.Y - 8.6) / 4.2) - .86) < .2, OLD_, .3); p.put((np.abs(p.X - 33) < 2.6 + .4 * np.sin(p.Y)) & (p.Y > 3) & (p.Y < 13), LINEN, .9 * wave(p.X, 3, 1)); b.sprite(42, 12, ZB - 1.5, p.spr())
    b.sprite(22, 1.2, ZB - 10, jar(7, 13, OLDW.new(L=.52, **NOTEX), [(0, .86), (1, 1.)], paint=lambda y, t, q: band(.2, .28, SOOT)(y, t, q) + band(.72, .80, SOOT)(y, t, q) + band(.93, 1.1, BISQ)(y, t, q)))
    # 中间：两层搁板在小件「晾坯架」上，拿走就是空墙
    # 右间：揉泥的台子，盖着湿布的泥，墙上一层碗；上楼的梯子
    # 右间的揉泥台是小物件。靠里一架上楼的梯子；地上的木盖子掀开靠着墙，下面就是泥窖
    b.sprite(212.5, 1.2, 50, ladder(84, 12, 0, 3)); b.bbox(190, 203, 1.2, 24, ZB - 5, ZB - 2, OLDW.new(L=.60), b=1.); [b.bbox(191, 202, y, y + 3, ZB - 6.4, ZB - 5, OAK.new(L=.50, **NOTEX), b=.8) for y in (5, 17)]
    b.bbox(196.5, 199, 0, 2.6, 30, ZB - 8, OAK.new(**NOTEX), b=.8); b.bbox(213, 215.5, 0, 2.6, 30, ZB - 8, OAK.new(**NOTEX), b=.8)
    # 满姨睡午觉的长凳
    b.bbox(56, 104, 7.4, 10, 34, 46, OLDW.new(L=.62, tex=lambda u, v, s: .6 * wave(u, 11, s)), b=.9); [b.bbox(x, x + 3, 1.2, 7.4, 36, 39, OK_, b=.7) for x in (60, 97)]
    b.board(170, 203, 39, ZB - 9, ZB); x = 172
    for i, (P, r, h, m) in enumerate(((P_BOWL, 5, 4.6, T_BUFF), (P_BOWL, 4.6, 4.4, CLAY), (P_POT, 4.4, 7, T_OLD))): b.sprite(x + r, 39, ZB - 6, jar(r, h, m.new(**NOTEX), P, seed=i)); x += 2 * r + 1.2
    [b.sprite(x, 1.2, 50, jar(r, h, m.new(**NOTEX), P, seed=int(x))) for x, r, h, m, P in ((219.5, 4, 8, T_BURN, P_JAR),)]
# ================ 楼上室内：左边睡觉，右边吃饭，中间一道布帘
def bed(x0, x1, y, z, m, stripe, head=17):
    b.bbox(x0, x0 + 3, y, y + head, z, z + 16, OK_); b.bbox(x1 - 3, x1, y, y + 10, z, z + 16, OK_); b.bbox(x0 + 3, x1 - 3, y + 5, y + 8.4, z + 1, z + 15, OAK); w = x1 - x0 - 6; h = 15
    p = Pad(int(w) + 4, h + 2); X = p.X - 2; top = 9 + 2.2 * np.exp(-((X - w * .62) / (w * .26)) ** 2) + .7 * wave(X, 6, 3); p.put((X > 9) & (X < w) & (p.Y < top) & (p.Y > .5 + 1.2 * wave(X, 7, 5) * (X > 12)), m, np.round(1.2 * wave(X + p.Y * .4, 5.4, 2) + .9 * (p.Y > top - 2) - .9 * (p.Y < 3))); st = np.mod(X + .7 * p.Y, 9) < 2.6; p.put((p.I >= 0) & st, stripe, .8 * wave(X + p.Y * .4, 5.4, 2) + .8 * (p.Y > top - 2)); p.put(((X - 5.4) / 5.4) ** 2 + ((p.Y - 7.6) / 3.) ** 2 < 1, LINEN, 1.2 - 1.6 * (X - 5 > p.Y - 5)); b.sprite((x0 + x1) / 2, y + 6, z - .6, p.spr())
with b.on('room'):
    bed(12, 58, FY, 40, ROSE, LINEN); bed(66, 96, FY, 42, INDIGO, LINEN, 13)
    # 豆子床头墙上的画：泥水画在碎布上，牛、窑、风筝
    for x, y, w, h, k in ((66, 89, 13, 11, 0), (82, 92, 11, 9, 1), (79, 80, 14, 9, 2)):
        p = Pad(w + 2, h + 2); p.put((p.X > 1) & (p.X < w + .4 * wave(p.Y, 3, k)) & (p.Y > 1 + .4 * wave(p.X, 4, k)) & (p.Y < h), Mat(.80, .030, 80, 0), .3 * wave(p.X, 4, k)); X, Y = p.X - 1, p.Y - 1; I = Mat(.56, .08, 36, 0)
        z = ((np.abs(X - 6) < 3) & (np.abs(Y - 5) < 1.6)) | ((np.abs(X - 9.5) < 1.2) & (np.abs(Y - 6.5) < 1.2)) | (((np.abs(X - 4) < .6) | (np.abs(X - 8) < .6)) & (Y > 1.4) & (Y < 5)) if k == 0 else (np.abs(X - 5) + np.abs(Y - 5) < 2.7) if k == 1 else (np.hypot((X - 6.5) / 4.2, (Y - 1.6) / 4.6) < 1) & (Y > 1.6) & ~(np.hypot((X - 6.5) / 1.4, (Y - 1.6) / 2.2) < 1); p.put(z & (p.I >= 0), I, .2); b.sprite(x + w / 2, FY + y - 60 - 0, ZB - 1.2, p.spr())
    p = Pad(20, 46); cloth(p, 2, 16, 44, 41, Mat(.70, .040, 40, .3), 9, sag=.3, hem=MUST); p.bar(0, 44, 19, 44, 1.8, OK_); b.sprite(105, FY + .5, 50, p.spr())
    b.hole(up, 160, 21, 20, 19, b=1.4, dep=3); b.grille(up, 160, 21, 20, 19, 1, 2, bar=1.5)
    b.bbox(152, 188, FY + 13, FY + 16, 40, 54, OLDW.new(tex=lambda u, v, s: .6 * wave(u, 9, s))); [b.bbox(x, x + 3, FY, FY + 13, 42, 45, OK_) for x in (155, 182)]
    [b.sprite(x, FY + 16, 46, jar(r, h, m.new(**NOTEX), P)) for x, r, h, m, P in ((159, 4, 4, T_BUFF, P_BOWL), (169, 3.6, 9, CLAY, P_JUG), (179, 4, 4, T_OLD, P_BOWL))]
    for x in (145, 189): b.bbox(x, x + 10, FY + 7, FY + 9.4, 38, 46, OLD_); [b.bbox(x + a, x + a + 2, FY, FY + 7, 39, 41, OK_, b=.6) for a in (1.4, 6.8)]
    b.sprite(212.5, FY, 48, ladder(20, 12, 0, 6))
b.see = [(9, 227, 0, 54)]
if __name__ == '__main__': b.export2()
