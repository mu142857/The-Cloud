import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from 房库 import *
"""车马店：店嫂开的。楼下一大半敞着，牛车进来卸了套就拴在里面；楼上三张客床，睡过的人把东西落在这儿。墙上挂一只旧车轮，老远就认得。
214 × 128 + 36，两层，镇上最宽的两层楼。大敞门：局部 86～196。拴的牛是人物图 sand_niu，这里只画槽和草。"""
W, WH, RH, FY = 214, 128, 36, 64; b = Home('che', '车马店', W, WH, RH); b.topm = 10
RUB = Mat(.640, .036, 56, .5, (9, 7), t_rubble(13, 9, (Mat(.68, .044, 68, 0), Mat(.61, .040, 40, 0)))); LIME = Mat(.735, .048, 66, .6, (17, 12), t_lime(.60, 0, 8)); BOARD = Mat(.600, .044, 52, .5, (14, 6), lambda u, v, s: .9 * t_woodh(u, v, s, 8)); OCH = Mat(.735, .076, 74, 0); INR = Mat(.655, .046, 58, .7, (15, 11), stain(t_lime(.70, 0, 6), soot(196, 74, 9, 40))); UPW = Mat(.650, .040, 60, .5, (14, 6), lambda u, v, s: .8 * t_woodh(u, v, s, 9)); DOOR = Mat(.585, .050, 50, .5, (6, 14), t_wood); IR = Mat(.50, .014, 260, 0); HAY = Mat(.74, .080, 86, .6, (4, 3))
b.shell_(RUB, INR, FY, side2=OAK.new(L=.52), inner2=UPW, gap=(59, 74))
b.froof(tile(OCH, fresh=[(150, 14, 13, 8)], row=8.6, old=.05), e0=-7, e1=W + 7, r0=2, r1=W - 2, seed=9, ridge=T_BUFF, dep=.95)
# 烟囱：灶在楼下右头，一根粗砖管，口上扣两片瓦
b.bbox(181, 195, 132, 169, 30, 42, ADOBE.new(L=.60, C=.07, h=42, tex=lambda u, v, s: t_brick_adobe(u, v, s, 9, 5)), b=1.4); b.bbox(179, 197, 166, 169.6, 28, 44, T_BURN, b=1.)
with b.on('facade'):
    f = b.wallf(0, W, 0, FY - 4, Z0, Z0 + 7, LIME);
    t = b.wallf(0, W, FY - 4, WH - 3, Z0 - 3, Z0 + 5, BOARD, 0, 1.5, 1.5); b.bbox(-2, W + 2, FY - 7, FY - .6, Z0 - 6, Z0 + 5, OAK.new(L=.49), b=1.3); b.rafters(WH - 7.2, seed=3, lo=16, hi=24, z=Z0 - 9)
    for x0 in (0, 68, 138, W - 5): b.bbox(x0, x0 + 5, FY, WH - 3, Z0 - 5.4, Z0, OAK.new(L=.50, tex=lambda u, v, s: t_beam(v, u, s)), b=1., sides='lr')
    for x0, x1 in ((-1, 22), (54.4, 82), (201, W + 1)): b.wallp(x0, x1, -.6, Z0 - 3.4, Z0 + 1, RUB, [(0, 21), ((x1 - x0) * .4, 23), (x1 - x0, 20)], 1.6)
    # 大敞门：石墩上立粗柱，压一道最粗的梁；柱上钉着拴牲口的铁环
    b.hole(f, 86, 1.2, 110, 51, b=2.2); [b.bbox(x, x + 7, 7, 53, Z0 - 4, Z0 + 3, OAK.new(L=.53, tex=lambda u, v, s: t_beam(v, u, s)), b=1.5, sides='lr') for x in (80, 195)]; [b.bbox(x - 2, x + 9, -.6, 8, Z0 - 6, Z0 + 3, Mat(.68, .036, 60, .5, (5, 4)), b=2.) for x in (80, 195)]; b.bbox(74, 208, 51.4, 58, Z0 - 5.4, Z0 + 3, OAK.new(L=.545), b=1.6); [b.stay((x, 41, Z0 - 3), (x + d * 9, 52, Z0 - 3), 3.6, OAK.new(L=.50, **NT)) for x, d in ((87, 1), (195, -1))]
    p = Pad(9, 10); q = np.hypot(p.X - 4.5, p.Y - 4) ; p.put((q < 3.4) & (q > 2), IR, .9 - 1.4 * (p.X > 5)); p.put((np.abs(p.X - 4.5) < 1.2) & (p.Y > 6.4) & (p.Y < 9), IR, .4); b.sprite(83.4, 26, Z0 - 5, p.spr()); b.sprite(198.4, 24, Z0 - 5, p.spr())
    # 人走的门；门上一盏灯
    b.hole(f, 24, 1.2, 28, 55.6, b=2.4); b.leaf(f, 24, 0, 28, 57, DOOR, bands=(.12, .46, .80)); b.disc(47, 27, Z0 + .6, 1.5, SOOT.new(L=.42)); b.bbox(20, 56, -.5, 2.4, Z0 - 6, Z0 + 1, Mat(.70, .030, 62, .7, (7, 3)), b=1.)
    b.stay((13, 50, Z0 - 1), (13, 50.1, Z0 - 7), 1.8, IR); p = Pad(12, 18); p.bar(6, 13, 6, 18, 1.2, IR); p.put((np.abs(p.X - 6) < 4.4 - .5 * np.abs(p.Y - 12)) & (p.Y > 10.6) & (p.Y < 14), IR.new(L=.46), .4); p.put((np.abs(p.X - 6) < 3.2) & (p.Y > 3) & (p.Y <= 10.6), Mat(.80, .060, 80, 0), .6 - 1.4 * (p.X > 7.4)); p.put((np.abs(p.X - 6) < 4) & (p.Y > 1.4) & (p.Y <= 3.4), IR.new(L=.46), .2); [p.put((np.abs(p.X - x) < .55) & (p.Y > 3) & (p.Y < 11), IR.new(L=.46), 0) for x in (2.8, 9.2)]; b.sprite(13, 34, Z0 - 6, p.spr())
    # 旧车轮挂在两个门中间，少一根辐条
    R0 = 12.6; p = Pad(30, 30); x, y = p.X - 15, p.Y - 15; q = np.hypot(x, y)
    for i in range(8):
        if i == 2: continue
        a = i * math.pi / 4 + .2; p.put((np.abs(-x * math.sin(a) + y * math.cos(a)) < 1.15) & (x * math.cos(a) + y * math.sin(a) > 0) & (q < 11), OLD_.new(L=.60), .7 - 1.4 * (math.sin(a) < -.1))
    p.put((q < R0 + .4) & (q > R0 - 2.8), OAK.new(L=.50, **NT), 1.4 * (y - x) / R0 + .1); p.put((q < R0 + .4) & (q > R0 - .7), IR, 1.2 * (y - x) / R0); p.put(q < 3.6, OAK.new(L=.54, **NT), .8 - 1.5 * (x - y > 1.6)); p.put(q < 1.4, SOOT, 0); b.sprite(67.4, 27, Z0 - 5, p.spr())
    # 楼上四扇窗：一扇搭着被子，一扇窗台上晾着靴子，一扇关着
    WD = DOOR.new(L=.665, C=.050, h=74)
    for i, u in enumerate((27, 92, 113, 172)):
        w = 18; b.hole(t, u, 22, w, 24); b.bbox(u - 4, u + w + 4, 60 + 46.4, 60 + 50, Z0 - 6, Z0 - 2, OAK.new(L=.50), b=.9); b.bbox(u - 3, u + w + 3, 60 + 18.6, 60 + 22, Z0 - 7, Z0 - 2, OLD_.new(L=.66), b=.9)
        if i == 3: b.leaf(t, u, 22, w, 24, WD, z=3.4, split=w / 2, bands=(.14, .70)); continue
        b.grille(t, u, 22, w, 24, 1, 4, bar=1.7)
        if i != 2: b.shutter(t, u - 11, 22, 10, 24, WD)
        if i != 1: b.shutter(t, u + w + 1, 22, 10, 24, WD)
    p = Pad(26, 26); cloth(p, 3, 21, 24, 20, ROSE.new(L=.66, C=.066, h=30), 7, sag=.3, stripe=(LINEN.new(L=.80), 6, 2)); b.sprite(36, FY - 4 + 1, Z0 - 8.4, p.spr())
    p = Pad(18, 13); [(p.put((np.abs(p.X - x) < 2.2) & (p.Y > 1) & (p.Y < 11 - .4 * (x > 8)), Mat(.50, .055, 46, 0), .8 - 1.5 * (p.X > x + .6) + .6 * (p.Y > 9)), p.put((p.X > x - 2.2) & (p.X < x + 4) & (p.Y < 3.4), Mat(.50, .055, 46, 0), .3 - .9 * (p.Y < 1.2))) for x in (4, 11)]; b.sprite(122, FY + 18, Z0 - 6, p.spr())
    b.skirt(0, 84, Z0 - 3, 5, 2, LIME.new(L=.66, C=.056, h=50, tex=None), 5, gaps=((18, 58),))
with b.on('room'):
    b.light(88, 194, 1, 52); b.skirt(7, W - 7, ZB, 9, 3, INR.new(L=.60, **NT), 5)
    # 楼下左边：上楼的梯子；墙上挂着牛轭、绳套、铃铛
    b.sprite(66, 1.2, 46, ladder(76, 12, 0, 3))
    p = Pad(44, 26); y0 = lambda x: 15 + 5 * np.abs(np.sin((x - 4) / 32 * 2 * np.pi)) ** .8; p.put((p.X > 4) & (p.X < 38) & (np.abs(p.Y - y0(p.X)) < 2.5), OAK.new(L=.53, **NT), .9 - 1.6 * (p.Y < y0(p.X) - .4)); [p.bar(x, 12, x, 3, 1.4, ROPE) for x in (8, 16, 26, 34)]; [p.bar(a, 3.4, c, 3.4, 1.6, ROPE) for a, c in ((8, 16), (26, 34))]; b.sprite(33, 31, ZB - 2, p.spr())
    # 右边：食槽、拴牛的横杆和立柱、垛起来的草、墙上的马具和木叉
    ST = OLDW.new(L=.555); b.bbox(98, 124, 8, 17, 41, 52, ST, b=1.4); p = Pad(30, 9); p.put((np.abs(p.X - 15) < 12.4 - .2 * p.Y) & (p.Y < 5 + 1.2 * wave(p.X, 5, 2) + .6 * wave(p.X, 1.8, 3)), HAY, np.round(1.2 * wave(p.X + .6 * p.Y, 2.1, 4) + .8 * (p.Y > 4))); b.sprite(111, 16.4, 43, p.spr()); [b.bbox(x, x + 3.4, 0, 9, 42, 50, OK_, b=.8) for x in (101, 118)]
    b.bbox(127, 131, 0, 40, 46, 50, OK_, sides='lr'); b.bbox(96, 193, 30, 33.4, 47, 50, OAK.new(L=.52), b=1.); b.bbox(188, 192, 0, 34, 46, 50, OK_, sides='lr')
    p = Pad(60, 48); q = lambda c, w, h, y0: (np.abs(p.X - c) / w) ** 3 + (np.clip(p.Y - y0, 0, 99) / h) ** 2.4 < 1 + .10 * wave(p.X + p.Y, 3, 5)
    for c, w, h, y0, k in ((30, 25, 20, 0, -.3), (31, 21, 14, 16, .1), (29, 14, 10, 28, .5)): m = q(c, w, h, y0) & (p.Y >= y0); p.put(m, HAY.new(tex=None), np.round(k + 1.1 * wave(p.X + .7 * p.Y, 2.3, 6 + int(c)) + .8 * (p.Y > y0 + h * .72) - 1.1 * (p.Y < y0 + 3) - .7 * (p.X > c + w * .55)))
    b.sprite(166, 1, 53, p.spr())
    p = Pad(18, 58); p.bar(8, 2, 10, 44, 1.8, OLD_, .3); [p.bar(10 + d * .4, 43, 10 + d, 54, 1.4, OLD_, .4) for d in (-5, 0, 5)]; b.sprite(140, 1, 51, p.spr()); shelf(b, 146, 184, 47, [(P_JAR, 4, 8, T_BURN), (P_POT, 4, 6.4, OLD_.new(L=.60), 4), (P_JUG, 3.4, 8, CLAY, 2)])
    # 楼上：三张客床，一人一根钩子；中间那位把行李捆好了，右头那张空着，褥子卷起来
    for u in (27, 92, 113): b.light(u, u + 18, 82, 106)
    bed(b, 10, 48, FY, Mat(.60, .060, 24, .3), LINEN.new(L=.80), z=43, head=16, st=12); bed(b, 88, 126, FY, Mat(.57, .034, 262, .3), z=43, head=16); bed(b, 134, 172, FY, Mat(.67, .046, 80, .3), z=43, head=16, thick=4) 
    p = Pad(22, 14); r_ = np.hypot((p.X - 11) / 8.6, (p.Y - 6.4) / 5.8); p.put(r_ < 1, LINEN.new(L=.77), 1. - 1.9 * (p.X - p.Y > 6) + .5 * wave(p.X, 3, 2)); [p.put((np.abs(p.X - x) < .8) & (r_ < 1), ROPE, 0) for x in (7, 15)]; b.sprite(156, FY + 12, 42, p.spr())
    b.bbox(46, 96, FY + 48.6, FY + 51.4, ZB - 4, ZB, OK_, b=.7)
    b.sprite(56, FY + 20, ZB - 2, coat(Mat(.55, .062, 40, .3), 17, 28, 3).spr()); b.sprite(84, FY + 22, ZB - 2, coat(Mat(.56, .030, 262, .3), 15, 24, 5).spr())
    p = Pad(20, 12); p.put((np.abs(p.X - 10) < 8.6) & (np.abs(p.Y - 4 - .02 * (p.X - 10) ** 2) < 1.4), STRAW_, .5 - 1. * (p.X > 13)); p.put((np.abs(p.X - 10) < 4.6) & (p.Y > 4) & (p.Y < 9.6 - .12 * (p.X - 10) ** 2), STRAW_, .9 - 1.5 * (p.X > 12)); b.sprite(148, FY + 38, ZB - 2, p.spr())
    b.bbox(174, 208, FY + 41, FY + 43.6, ZB - 9, ZB, OLDW, b=.8); b.sprite(184, FY + 43.6, 50, jar(4.4, 9, CLAY.new(**NT), P_JUG)); b.sprite(196, FY + 43.6, 50, jar(5, 4.6, LINEN.new(L=.78, **NT), P_BOWL)); paper(b, 105, FY + 31, 9, 11, Mat(.80, .036, 78, 0), seed=4, draw=lambda X, Y: [((np.abs(Y - 4) < .7) & (X > 1) & (X < 8), T_BURN.new(L=.60), 0), ((np.hypot(X - 4.4, Y - 7) < 2), T_BURN.new(L=.60), 0)])
b.see = [(88, 194, 0, 50)]
if __name__ == '__main__': b.export2()
