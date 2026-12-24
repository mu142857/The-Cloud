import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from 房库 import *
"""坯棚：晒场上放没干透的坯、躲太阳的棚子。数哥白天在这儿歇脚。几根竹竿绑起来，糊草帘，顶上一面坡，铺席子和破板，拿瓦和石头压着，风大。
112 × 64 + 20，一层，左高右低。门洞 12～82 一直敞着。"""
W, WH, RH = 112, 64, 20; b = Home('peng', '坯棚', W, WH, RH); b.topm = 10; TOP = lambda x: 80 - 14. * x / W - 1.2 * np.sin(np.pi * np.clip(x / W, 0, 1))
def t_mat(u, v, s):                                     # 草帘：竖的草杆，横着编了几道
    k = 1.1 * wave(u, 2.4, s) + .6 * wave(u + .4 * v, 7, s + 1); r = np.mod(v + .9 * wave(u, 19, s + 2), 15); return k - .9 * (r < 1.2) + .4 * ((r > 1.2) & (r < 2.4)) + .8 * bnoise(u, v, 19, 13, s + 3), [(spots(u, v, s + 7, 21, 15, .62), Mat(.66, .046, 66, 0), k - .3)]
MT = Mat(.715, .062, 80, .4, (9, 9), t_mat); MTI = Mat(.625, .052, 74, .4, (9, 9), t_mat); BB = Mat(.69, .064, 82, .3, (5, 9), lambda u, v, s: .8 * wave(v, 6, s) - .9 * (np.mod(v + 3, 17) < 1.1)); BH = Mat(.69, .064, 82, .3, (9, 5)); PL = OLDW.new(L=.64, tex=lambda u, v, s: .8 * wave(u, 15, s) - .6 * (np.abs(v - 1.6 - .5 * wave(u, 9, s)) < .4))
[b.bbox(x, x + 4, 0, float(TOP(x)) - 2, Z0 + 1, Z0 + 5, BB, b=1.2, sides='lr') for x in (.5, W - 4.5)]; lo = b.wallp(0, W, 0, ZB, ZB + 6, MTI, [(0, 78), (W, 64)], 0); b.room_wall(lo.F, MTI); b.bbox(-1, W + 1, -1, 1.2, Z0 - 3, ZB, Mat(.68, .040, 60, .9, (9, 4)), sides='lrt')
# 顶：竹竿一排头朝外，上面两层席子一层破板，压着旧瓦和石头
E0, E1, ZF = -7, W + 7, Z0 - 10; b.quad([(E0, TOP(E0) - 2, ZF + 2), (E1, TOP(E1) - 2, ZF + 2), (E1, TOP(E1) - 2, ZB + 8), (E0, TOP(E0) - 2, ZB + 8)], OAK, (0, -1, 0)); sl = -14. / W; g = np.random.default_rng(4)
x = 1.
while x < W: b.beamend(x, float(TOP(x)) - 3.4, ZF + 3, Z0 + 2, 1.9 + g.uniform(0, .5), BB.new(tex=None)); x += g.uniform(11, 18)
L_ = E1 - E0; b.add(Face((E0, float(TOP(E0)) - 5, ZF), (1, 0, 0), (0, 1, 0), [(0, 0), (L_, sl * L_), (L_, sl * L_ + 12), (0, 12)], STRAW_.new(L=.69, C=.060, tex=lambda u, v, s: (lambda h: 1.1 * wave(u, 2.2, s) + .8 * (h > 5.4) - 1. * (h < 2 + .8 * wave(u, 5, s)) - .8 * (np.abs(h - 4.8 - .5 * wave(u, 23, s)) < .6))(v - sl * u)), (0, .3, -1), mask=lambda u, v: (v - sl * u > .9 + 1.4 * wave(u, 2.7, 3) + .9 * wave(u, 11, 5)) & (v - sl * u < 8.6)))
for x0, x1, m in ((-6, 41, PL), (38, 79, PL.new(L=.60)), (76, 118, PL.new(L=.665))): y0, y1 = float(TOP(x0)) + 2.6, float(TOP(x1)) + 2.6 + .8; b.quad([(x0, y0, ZF - 1), (x1, y1, ZF - 1), (x1, y1 + 3.6, ZF - 1), (x0, y0 + 3.6, ZF - 1)], m, (0, .3, -1), U=(1, 0, 0))
yt = lambda x: float(TOP(x)) + 6
for x, w, h, k in ((8, 10, 6, 1), (55, 9, 5.6, 2), (101, 11, 6, 3)): b.sprite(x, yt(x) - 1., ZF - 2, rock(w, h, Mat(.655, .030, 60, 0) if k % 2 else Mat(.63, .034, 40, 0), k))
for x, n, m in ((31, 3, T_OLD), (78, 2, T_NEW)): p = Pad(16, 14); tilepile(p, 8, 1, n, [m, T_BURN], 9.5, int(x)); b.sprite(x, yt(x) - 1.4, ZF - 1.6, p.spr())
with b.on('facade'):
    # 右边一片草帘墙；门洞两边两根粗竹竿，横着绑一根；帘子卷在门楣上
    b.wallp(82, W, 0, Z0 + 1, Z0 + 5, MT, [(0, float(TOP(82)) - 3), (30, float(TOP(W)) - 3)], .8); b.wallp(0, 12, 0, Z0 + 1, Z0 + 5, MT.new(L=.69), [(0, float(TOP(0)) - 3), (12, float(TOP(12)) - 3)], .8)
    [b.bbox(x, x + 4, -.4, float(TOP(x)) - 3, Z0 - 3, Z0 + 1, BB, b=1.2, sides='lr') for x in (10, 80.6, W - 4)]; [b.bbox(x0, x1, y, y + 3.2, Z0 - 5, Z0 - 2, BH, b=1.) for x0, x1, y in ((-3, W + 3, 55.4), (78, W + 2, 22))]
    p = Pad(76, 14); p.put((p.X > 3) & (p.X < 71) & (np.abs(p.Y - 6 - .7 * wave(p.X, 30, 2)) < 3.8), MT.new(tex=None), np.round(1. - 2.2 * (p.Y < 5) + .9 * wave(p.X, 2.2, 3) - .6 * (p.Y > 8.8))); [p.bar(x, 1.6, x + .4, 11.6, 1.3, ROPE.new(L=.52)) for x in (13, 36, 60)]; b.sprite(47, 57.6, Z0 - 4, p.spr())
    [(b.stay((x - 2, y - 2, Z0 - 6), (x + 5, y + 4.6, Z0 - 6), 1.3, ROPE.new(L=.52)), b.stay((x + 5, y - 2, Z0 - 6), (x - 2, y + 4.6, Z0 - 6), 1.3, ROPE.new(L=.52))) for x, y in ((10.6, 55.6), (81.2, 55.6), (81.2, 22.2), (W - 3.6, 22.2))]
    # 帘子墙上插着一把扫坯的扫帚
    p = Pad(14, 40); p.bar(7, 14, 8, 38, 1.7, BH); p.put((np.abs(p.X - 7) < 1.8 + .26 * (14 - p.Y)) & (p.Y < 14) & (p.Y > .4 + .8 * wave(p.X, 2, 2)), STRAW_.new(L=.66), 1. * wave(p.X * 1.3, 2.6, 3) - .7 * (p.Y > 12)); b.sprite(97, .6, Z0 - 5, p.spr())
with b.on('room'):
    b.light(14, 80, 1, 55); b.skirt(4, W - 4, ZB, 5, 3, MTI.new(L=.56, **NT), 5); [b.bbox(x, x + 3, 0, float(TOP(x)) - 3, ZB - 4, ZB, BB.new(L=.60), b=.9, sides='lr') for x in (36, 74)]; b.bbox(3, W - 3, 43, 45.6, ZB - 5, ZB - 2, BH.new(L=.60), b=.9)
    # 横竿上挂着他的饭包、葫芦、草绳；一块木板划满了道道：数过的坯，五个一捆
    p = Pad(18, 24); p.put((np.abs(p.X - 9) < 6.4 - .2 * np.clip(3 - p.Y, 0, 3) ** 2) & (p.Y > .4) & (p.Y < 12 + .8 * wave(p.X, 4, 2)), Mat(.62, .045, 60, .3), np.round(1. * wave(p.X, 3.6, 3) + .7 * (p.Y > 10) - .9 * (p.X > 13))); p.bar(4.6, 11, 9, 23, 1.2, Mat(.54, .05, 50, 0)); p.bar(13.4, 11, 9, 23, 1.2, Mat(.54, .05, 50, 0)); b.sprite(53, 24, ZB - 6, p.spr())
    p = Pad(12, 20); p.put(np.hypot(p.X - 6, (p.Y - 5) * 1.02) < 4.6, Mat(.66, .075, 68, 0), .9 - 1.6 * (p.X > 7)); p.put(np.hypot(p.X - 6, p.Y - 11) < 2.7, Mat(.66, .075, 68, 0), .8 - 1.5 * (p.X > 7)); p.bar(6, 13, 6, 19, 1.2, ROPE); b.sprite(66, 27, ZB - 6, p.spr())
    p = Pad(32, 18); p.put((p.X > 1 + .4 * wave(p.Y, 4, 2)) & (p.X < 29) & (p.Y > 1) & (p.Y < 15 + .5 * wave(p.X, 7, 3)), OLD_.new(L=.60), .5 * wave(p.X * .4, 3, 2) - .7 * (p.Y < 2.4) + .6 * (p.Y > 14))
    for j, y in enumerate((9.6, 3.4)):
        for i in range(3 - j):
            for q in range(4 if (i, j) != (1, 1) else 2): p.dark((np.abs(p.X - 4.4 - i * 9 - q * 1.7) < .5) & (p.Y > y) & (p.Y < y + 4 + .4 * (q % 2)), -2.6)
    b.sprite(90, 26, ZB - 1.6, p.spr()); b.sprite(24, 45.6, ZB - 5, jar(4.4, 7, BISQ.new(L=.66, **NT), P_BOWL))
b.see = [(14, 80, 0, 55)]
if __name__ == '__main__': b.export2()
