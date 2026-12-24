import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from 房库 import *
"""漂姐家：漂姐和弟弟大个。楼下洗衣、烫衣，刷过淡粉的灰；楼上是木板墙，一条木阳台晾着衣服，最大的那条裤子是大个的。150 × 128 + 34，两层。
屋顶本来不漏，檐哥天天来补，补得一块新一块旧，爬顶的小梯子和没用完的瓦都搁在上头。"""
W, WH, RH, FY = 150, 128, 34, 64; b = Home('piao', '漂姐家', W, WH, RH)
PINK = Mat(.770, .040, 34, .6, (17, 12), t_lime(.70, 14, 3)); BOARD = Mat(.610, .036, 58, .5, (14, 6), t_woodh); UPW = Mat(.665, .034, 64, .5, (14, 6), lambda u, v, s: .8 * t_woodh(u, v, s, 9)); OCH = Mat(.750, .078, 78, 0); DOOR = Mat(.640, .050, 74, .5, (6, 14), t_wood); INR = Mat(.735, .030, 40, .7, (15, 11), t_lime(.74, 0, 5))
b.shell_(CUT, INR, FY, side2=OAK.new(L=.52, tex=lambda u, v, s: -.8 * (np.mod(v, 8) < 1)), inner2=UPW, gap=(129, 143))
FR = [(23, 9, 9, 7), (47, 27, 11, 6), (71, 12, 10, 8), (103, 30, 9, 6), (128, 13, 11, 7), (88, 23, 6, 5)]
f = b.froof(tile(OCH, fresh=FR, row=8.4, old=-.1), e0=-9, e1=W + 9, r0=8, r1=W - 8, seed=2, ridge=T_BUFF, dep=.95)
# 檐哥留下的：挂在屋脊上的小梯子，一小摞没用完的瓦
b.stay((92, 159, 25), (88, 137, 6), 2.2, OLD_); b.stay((101, 159, 25), (99, 137, 6), 2.2, OLD_); [b.stay((x0, y, z - .4), (x0 + 10, y + .3, z - .4), 2., OLD_) for x0, y, z in ((90.6, 153, 19), (89.8, 147, 14), (89, 141, 9))]; p = Pad(20, 16); tilepile(p, 7, 1, 3, [T_NEW, T_BURN], 9, 2); tilepile(p, 14, 1, 2, [T_NEW], 8, 5); b.sprite(117, 139.6, 7, p.spr())
with b.on('facade'):
    f = b.wallf(0, W, 0, FY - 4, Z0, Z0 + 7, PINK); t = b.wallf(0, W, FY - 4, WH - 3, Z0 - 4, Z0 + 5, BOARD, 0, 1.5, 1.5); b.bbox(-2, W + 2, FY - 6, FY - .4, Z0 - 6, Z0 + 5, OAK.new(L=.49), b=1.2); b.rafters(WH - 7.2, seed=8, lo=16, hi=23, z=Z0 - 9)
    for x0 in (0, W - 5): b.bbox(x0, x0 + 5, FY, WH - 3, Z0 - 6, Z0, OAK.new(L=.50), b=1., sides='lr')
    # 楼下：关着的门，两扇小窗，晾衣的竹夹子筐挂在墙上
    b.hole(f, 14, 1.2, 28, 56.8, b=2.4); b.leaf(f, 14, 0, 28, 58, DOOR, split=0, bands=(.12, .46, .80)); b.disc(38, 27, Z0 + .6, 1.5, SOOT.new(L=.46)); b.bbox(11, 45, -.5, 2.4, Z0 - 5, Z0 + 1, Mat(.72, .024, 70, .7, (7, 3)), b=1.)
    for u, m_ in ((56, 2), (116, 2)): b.hole(f, u, 28, 20, 20); b.grille(f, u, 28, 20, 20, 1, 4, bar=1.7); b.bbox(u - 3, u + 23, 24.8, 28, Z0 - 4, Z0 + 1, OLD_.new(L=.66), b=.9)
    p = Pad(18, 12); p.put((np.abs(p.X - 8) < 5.6 - .1 * p.Y) & (p.Y < 4), LINEN.new(L=.84), .9 - 1.5 * (p.X > 9)); p.put((np.abs(p.X - 7.6) < 4.6) & (p.Y >= 4) & (p.Y < 7.4), Mat(.70, .05, 330, 0), .8 - 1.4 * (p.X > 9)); b.sprite(66, 28, Z0 - 2.6, p.spr())      # 窗台上叠好的手巾
    p = basket(6.4, 9, 6); b.sprite(94, 30, Z0 - 6, p); b.stay((88, 38, Z0 - 6.2), (94, 46, Z0 - 2), 1.2, ROPE); b.stay((100, 38, Z0 - 6.2), (94, 46, Z0 - 2), 1.2, ROPE); b.beamend(94, 46, Z0 - 3, Z0, 1.6)
    b.skirt(0, W, Z0, 7, 3, PINK.new(L=.68, C=.05, tex=None), 5, gaps=((11, 45),))
    # 楼上：通阳台的双开门，一扇窗
    b.hole(t, 52, 5, 26, 44); b.leaf(t, 52, 5, 9, 43, DOOR.new(L=.60, h=60), z=4.5); b.hole(t, 106, 20, 22, 24); b.grille(t, 106, 20, 22, 24, 1, 4, bar=1.7); b.shutter(t, 95, 20, 10, 24, DOOR.new(L=.67, C=.045, h=84)); b.shutter(t, 129, 20, 10, 24, DOOR.new(L=.67, C=.045, h=84)); [b.bbox(x0, x1, y, y + 4, Z0 - 6, Z0 - 3, OAK.new(L=.50), b=.9) for x0, x1, y in ((48, 82, 109), (103, 131, 104), (103, 131, 76.6))]
    # 木阳台：挑出来的梁头、板子、栏杆，栏杆条宽窄不匀
    X0, X1, ZF = 34, W + 5, Z0 - 21
    for x in (39, 74, 109, 147): b.beamend(x, FY - 5.6, ZF + 1, Z0, 2.5); b.quad([(x - 1.6, FY - 8, ZF + 6), (x + 1.8, FY - 8, ZF + 6), (x + 1.8, FY - 23, Z0), (x - 1.6, FY - 23, Z0)], OK_, (0, -1, -1), cull=False, U=(1, 0, 0))
    b.bbox(X0, X1, FY - 2.6, FY + .4, ZF, Z0 - 4, OLDW.new(L=.68, tex=lambda u, v, s: .5 * wave(u, 13, s)), b=1.); g = np.random.default_rng(4); x = X0 + 7
    while x < X1 - 6: w = g.choice([2, 2, 3, 5]); b.bbox(x, x + w, FY, FY + 15, ZF + 2, ZF + 3.2, OLD_.new(L=.60 + g.uniform(-.02, .03)), b=.6, sides='lr'); x += w + g.uniform(3.4, 6.6)
    b.bbox(X0 + .5, X1 - .5, FY + 15, FY + 18, ZF + .6, ZF + 4, OLDW.new(L=.69, tex=lambda u, v, s: .5 * wave(u, 17, s)), b=.9); [b.bbox(x, x + 3.6, FY, FY + 20, ZF + .2, ZF + 4, OAK.new(L=.53, **NT), b=.8) for x in (X0, 92, X1 - 3.6)]; [b.bbox(x, x + 3, FY + 18, WH - 1.6, ZF + 1, ZF + 4, OAK.new(L=.53, **NT), b=.8, sides='lr') for x in (X0 + .3, X1 - 3.3)]
    # 檐下拉一根绳，晾着：大个的裤子（最大）、床单、漂姐的紫衣裳
    yl = 121; b.rope([(X0 + 2, yl, ZF + 2), (X1 - 2, yl - 1, ZF + 2)], sag=1.2, w=1.3)
    NAVY = Mat(.505, .034, 282, .3); p = Pad(34, 46); x = p.X; y = p.Y; q = (y < 43 + .3 * wave(x, 4, 2)) & (y > 3 + 1.2 * wave(x, 5, 3)) & (((x > 3.4 - .03 * (y - 43)) & (x < 14.6 + .05 * (43 - y) * 0)) | ((x > 17.4) & (x < 28.6 + .03 * (43 - y))) | ((y > 27) & (x > 3.6) & (x < 28.4))); p.put(q, NAVY, np.round(1.3 * wave(x + .1 * y, 4.4, 5) - .9 * ((x > 12.6) & (x < 15)) - 1. * (x > 26.6) + .8 * (y > 39))); p.put(q & (np.abs(x - 9) < 3.4) & (np.abs(y - 13) < 3.4), Mat(.62, .040, 250, 0), .3); b.sprite(63, yl - 45, ZF + 1, p.spr())
    p = Pad(32, 32); cloth(p, 2, 28, 29, 24, LINEN.new(L=.845, C=.022), 3, sag=.3); b.sprite(101, yl - 31, ZF + 1.4, p.spr())
    p = Pad(26, 32); cloth(p, 6, 19, 29, 23, Mat(.655, .058, 322, .3), 8, taper=-.07, sag=.3); p.put((np.abs(p.X - 12.5) < 11) & (p.Y > 23.4 - .1 * np.abs(p.X - 12.5)) & (p.Y < 28.4 - .12 * np.abs(p.X - 12.5)), Mat(.655, .058, 322, .3), 1. - 1.5 * (p.X > 14)); b.sprite(134, yl - 31.4, ZF + 1, p.spr())
    p = Pad(26, 18); cloth(p, 2, 22, 16, 13, Mat(.79, .055, 84, .3), 6, sag=.2, stripe=(ROSE.new(L=.70), 6, 1.8)); b.sprite(121, FY + 3.6, ZF - .4, p.spr())      # 搭在栏杆上的小毯子
with b.on('room'):
    b.skirt(7, W - 7, ZB, 6, 3, INR.new(L=.66, **NT), 5)
    # 楼下：烫衣的长台，压着叠好的衣服和一只炭熨斗；墙上搁着肥皂和刷子；一根竿子上挂着刚烫好的
    table(b, 47, 91, 0, h=20, z=40, dep=15); p = Pad(46, 18); p.put((p.X > 3) & (p.X < 32) & (p.Y < 3 + .4 * wave(p.X, 6, 2)), LINEN.new(L=.82), .6 * wave(p.X, 5, 3)); q = (p.Y >= 3) & (p.Y < 8.6) & (p.X > 15) & (p.X < 27 + .7 * (8 - p.Y)); p.put(q, SOOT.new(L=.45), .9 - 1.4 * (p.X > 23)); p.put((np.hypot((p.X - 20) / 4.4, (p.Y - 9) / 3.4) < 1) & (np.hypot((p.X - 20) / 3, (p.Y - 9) / 2.) > 1) & (p.Y > 8.6), OK_, .6)
    for i, (m, w) in enumerate(((LINEN, 9), (Mat(.655, .058, 322, 0), 8.4), (LINEN.new(L=.80), 9), (MUST, 8))): p.put((np.abs(p.X - 39) < w / 2 + .5) & (p.Y >= i * 3) & (p.Y < i * 3 + 3), m, .8 - 1.5 * (p.X > 41) - .7 * (p.Y < i * 3 + .9))
    b.sprite(70, 20, 44, p.spr()); b.bbox(50, 88, 5, 7.4, 42, 53, OLD_, b=.7); [b.sprite(x, 7.4, 46, jar(4, 5, m.new(**NT), P_POT)) for x, m in ((58, CLAY), (70, BISQ))]
    shelf(b, 47, 78, 38, [(P_POT, 3.4, 6, T_BUFF), (P_BOWL, 4, 3.6, LINEN), (P_BOWL, 4, 3.6, LINEN), (P_JAR, 3.4, 8, CLAY)])
    b.stay((84, 53, ZB - 8), (130, 53, ZB - 8), 1.8, OK_)
    for x, w, ln, m, s_ in ((92, 13, 25, LINEN.new(L=.82), 2), (106, 11, 22, MUST.new(L=.74, C=.07), 4), (119, 12, 26, Mat(.67, .045, 322, .3), 6)): p = Pad(w + 6, ln + 6); cloth(p, 2, 2 + w, ln + 3, ln, m, s_, taper=-.03, sag=.3); b.sprite(x, 52 - ln - 2, ZB - 9, p.spr())
    b.sprite(136, 1.2, 50, ladder(76, 11, 0, 3))
    # 楼上：姐姐一张整齐的小床；弟弟的床不够长，床尾接了一只箱子搁脚
    b.light(52, 78, 69, 113); b.light(106, 128, 84, 108); bed(b, 10, 47, FY, Mat(.655, .058, 322, .3), LINEN, z=42, head=17, st=11); bed(b, 62, 108, FY, NAVY.new(L=.56), Mat(.66, .03, 270, 0), z=41, head=21, thick=13, st=14, foot=12)
    b.bbox(109, 125, FY, FY + 11, 41, 54, Mat(.60, .055, 50, .5, (6, 10), t_woodh), b=1.2); p = Pad(20, 8); p.put((np.abs(p.X - 9) < 7.4) & (p.Y < 4.6 + .6 * wave(p.X, 5, 2)), NAVY.new(L=.56), .9 * wave(p.X, 4, 3) + .8 * (p.Y > 3)); b.sprite(117, FY + 11, 43, p.spr())
    b.bbox(48, 58, FY, FY + 12, 46, 56, OLDW, b=.9); b.sprite(53, FY + 12, 49, jar(3.2, 8, CLAY.new(**NT), P_JUG)); p = Pad(10, 12); [p.bar(5, 0, 5 + d, 9, 1.2, GRASS, .3) for d in (-2, 1, 3)]; [p.put(np.hypot(p.X - 5 - dx, p.Y - y) < 1.7, Mat(.80, .075, 70, 0), .5) for dx, y in ((-2, 9), (3, 9.6), (.8, 7))]; b.sprite(53, FY + 19, 50, p.spr())
    # 弟弟的大棉袄挂在墙上，姐姐的镜子
    p = Pad(34, 36); x, y = p.X, p.Y; q = (np.abs(x - 16) < 9 + .10 * (30 - y)) & (y < 31 - .25 * np.abs(x - 16)) & (y > 5 + 1.1 * wave(x, 5, 3)); q |= (np.abs(np.abs(x - 16) - 11.5) < 3.2) & (y < 26) & (y > 9); p.put(q, NAVY, np.round(1.2 * wave(x, 4.6, 2) + .8 * (y > 27) - .9 * (np.abs(x - 16) < .8) - .7 * (x > 25))); p.put((np.abs(x - 16) < 5) & (y > 28.6) & (y < 32.4), LINEN, .5 * wave(x, 2, 2)); b.sprite(88, FY + 25, ZB - 2, p.spr())
    p = Pad(14, 16); q = np.hypot((p.X - 6.5) / 5, (p.Y - 7) / 6.4); p.put(q < 1, OK_, .6 - 1.4 * (p.X > 7)); p.put(q < .74, Mat(.80, .018, 220, 0), 1. * (p.X + p.Y > 12) * (p.X + p.Y < 16) - .4); b.sprite(28, FY + 32, ZB - 2, p.spr())
    b.sprite(18, FY + 34, ZB - 3, (lambda p: (cloth(p, 2, 9, 17, 14, LINEN, 4, sag=.2), p.spr())[1])(Pad(12, 20)))
if __name__ == '__main__': b.export2()
