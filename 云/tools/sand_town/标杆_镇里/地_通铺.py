"""通铺和窑棚：烧窑的人轮班睡在这儿。身后的崖上住着几户窑洞人家，伸出晾杆；通铺门口一排刷泥的鞋、洗脸架、屋檐下的铺盖。"""
from 过日子 import *
def cave(S, x, y, w, h, seed, door=False, shut=None, frame=LIM.new(L=.675)):      # 崖上挖出来的一户：一圈抹过灰的边，里面黑
    X, Y = S.X, S.Y; e = 1.4 * wave(X, 9, seed) + .9 * wave(Y, 7, seed + 1); q = np.maximum(np.abs(X - x) - w / 2, 0); top = y + w * .42 * (1 - np.sqrt(np.clip(1 - ((X - x) / (w / 2 + 6)) ** 2, 0, 1))); m = (np.abs(X - x) < w / 2 + 6 + e) & (Y > top - 6 + e) & (Y < y + h + 3 + .7 * wave(X, 11, seed + 2)); S.put(3 + 1. * wn(X, Y, 13, 9, seed + 3), m, frame, .2, over=True); S.stain(m & (bnoise(X, Y, 15, 11, seed + 4) > .52), ADB.new(L=.61), 0)
    i = (np.abs(X - x) < w / 2) & (Y > y + w * .5 * (1 - np.sqrt(np.clip(1 - ((X - x) / (w / 2)) ** 2, 0, 1)))) & (Y < y + h); S.dig(i, 7, HOL.new(L=.33), 0)
    if door: S.slab(x - w / 2 + 1, y + h * .34, x + w * .16, y + h, 2, OLDP.new(L=.53), z=-1, seed=seed); [S.stain(i & (np.abs(X - x + w * a) < .5) & (S.Z > -1.5), None, -.9) for a in (.30, .12)]
    if shut: S.slab(x - w / 2 - 5, y + 3, x - w / 2 + .5, y + h, 1.6, shut, z=5, seed=seed); S.slab(x + w / 2 - .5, y + 3, x + w / 2 + 5, y + h, 1.6, shut, z=5, seed=seed + 1)
    if not door: S.slab(x - w / 2 - 3, y + h, x + w / 2 + 3, y + h + 3, 4, LIM.new(L=.70), z=4, seed=seed + 2)
def beam(S, x, y, ln, seed):                            # 崖上伸出来的木头，底下一道影
    S.rod(x, y, x + ln, y - 1, 2.6, WD, z=6, seed=seed); S.dome(x, y, 2.4, 2.4, 2, WD.new(L=.46), z=7)
def back_():
    S = board(1390, 188, 420, 214); X, Y = S.X, S.Y
    # 三户窑洞，高低错开；中间一户有个木头小阳台
    cave(S, 1452, 226, 20, 26, 3, shut=Mat(.55, .036, 262, .3, (4, 8))); cave(S, 1520, 216, 24, 40, 5, door=True); cave(S, 1574, 253, 17, 19, 7, shut=Mat(.57, .040, 96, .3, (4, 8))); cave(S, 1484, 262, 12, 12, 9)
    S.slab(1497, 256, 1550, 260, 6, OLDP, z=8, seed=2); [S.rod(x, 260, x + 5, 270, 2.6, WD, z=5, seed=x) for x in (1501, 1522, 1541)]; S.rod(1497, 243, 1550, 242.4, 2, WD, z=14, seed=8); [S.rod(x, 242, x, 257, 1.8, WD, z=13, seed=x) for x in (1498, 1511, 1524, 1537, 1549)]
    pot(S, 1504, 256, 4.6, 10, CLAY, z=10, seed=3); [S.dome(1504 + d, 245 - abs(d) * .4, 3.6, 3, 3, GR.new(L=.56), z=12, seed=int(d + 9), rough=.5) for d in (-4, 0, 4)]; bask(S, 1542, 256, 5, 8, z=9, seed=2)
    drape(S, 1513, 1534, lambda x: 243., 16, ROSEC, [(4, 1.1, LIN), (11, 1.1, LIN)], z=16, seed=9)
    # 跨过去的晾绳：从左边那户拉到阳台，又拉到右边那户
    beam(S, 1463, 224, 9, 1); line(S, (1470, 224), (1500, 243), 5, [(1474, 1483, 13, LIN, [], None), (1486, 1496, 14, YEL.new(L=.68, C=.07), [], SHIRT)], z=8); beam(S, 1590, 251, 9, 2); line(S, (1550, 243), (1597, 250), 4, [(1553, 1562, 17, BLU, [], PANTS), (1586, 1594, 9, LIN, [], None)], z=8)
    # 屋顶上：烟囱、压着的瓦、铺盖、晒的枣
    [S.grass(x, y, h, 7, M, x, z=8) for x, y, h, M in ((1436, 256, 8, DRYG), (1600, 262, 8, GR), (1478, 277, 6, DRYG))]; done(S, '通铺_后', T=16)
def face_():
    S = board(1410, 288, 400, 116); X, Y = S.X, S.Y; yg = lambda x: float(ground(np.array([float(x)]))[0])
    # 屋顶：两床铺盖搭在瓦上透风，一席枣，一截陶管烟囱
    drape(S, 1463, 1488, lambda x: 306., 16, LIN, [(3, 1., BLU), (7, 1., BLU), (12, 1., BLU)], z=8, seed=3); drape(S, 1493, 1512, lambda x: 306.4, 13, Mat(.60, .060, 24, .3, (6, 6)), [(6, 2.4, YEL)], z=8, seed=4)
    S.poly([(1560, 309), (1590, 309), (1596, 319), (1556, 319)], 8, MATW, 0, over=True); r = np.random.default_rng(18); [S.dome(x, y, 2, 1.6, 2, Mat(.50, .075, 28 + 9 * r.normal(), .3), z=10, seed=int(x * 3)) for x, y in zip(r.uniform(1562, 1590, 40), r.uniform(310.5, 317.5, 40))]
    S.put(9 + .7 * np.sqrt(np.clip(20 - (X - 1532) ** 2, 0, None)), (np.abs(X - 1532) < 4.4 + .6 * (Y < 291.5)) & (Y > 288) & (Y < 309), Mat(.60, .062, 42, .5, (5, 5)), 0, over=True); S.stain((np.abs(X - 1532) < 5) & (Y < 295 + 2 * wave(X, 5, 2)) & (S.Z > 9), SOOT.new(L=.47), 0)
    # 墙上：两扇门中间钉一排木橛子，挂着围裙、手巾、草帽；屋檐下吊一串蒜
    S.rod(1499, 349, 1526, 349.4, 1.6, WD, z=6, seed=3) if False else None
    string_(S, 1468, 342, 5, LIN, z=8, seed=2)
    # 门口：一排沾泥的鞋，大小不一；洗脸架、盆、手巾；长凳
    for i, x in enumerate((1489, 1496.5, 1508, 1515)): S.dome(x, yg(x) - 1.4, 3.4, 2, 2.4, (LOG.new(L=.45), WET.new(L=.52))[i % 2], z=8, seed=i); S.dome(x - 1.8, yg(x) - 3.2, 1.7, 2.2, 2, (LOG.new(L=.45), WET.new(L=.52))[i % 2], z=8.4, seed=i + 9)
    g = yg(1597); [S.rod(1597 + a, g - 25, 1597 + a * 1.35, g + 1, 1.9, WD, z=9, seed=i) for i, a in enumerate((-6, 6))]; S.rod(1589, g - 24, 1605, g - 24, 2, WD, z=11); S.dome(1597, g - 16, 8, 3.4, 4, Mat(.66, .030, 210, .3), z=10, seed=4, sq=3); drape(S, 1600, 1606, lambda x: g - 24, 12, LIN, [(8, .8, RED)], z=13, seed=6)
    [S.grass(x, yg(x) + 1, h, 7, M, x, z=12) for x, h, M in ((1430, 7, GR), (1484, 5, DRYG), (1612, 7, DRYG), (1654, 6, GR), (1791, 8, DRYG))]; done(S, '通铺_墙', T=7)
def shadow_():
    g = ground(np.arange(1390, 1820) + .5)
    def f(X, Y):
        lv = np.zeros(X.shape); x0, x1 = 1428, 1616; e = 1.8 * np.abs(np.sin((X - 1424) * math.pi / 5.4)); lv[(X > x0) & (X < x1) & (Y > 336) & (Y < 348 + e + 1.4 * wave(X, 23, 1))] = 1; m = (X > 1632) & (X < 1789) & (Y > 338) & (Y < 392 - .13 * (X - 1632) + 2 * wave(X, 19, 3)); lv[m] = 1; lv[(X > 1636) & (X < 1786) & (Y > 338) & (Y < 354 + 3 * wave(X, 15, 4))] = 2; return lv
    a = shade(1390, 300, 430, 104, f); a[(np.mgrid[0:104, 0:430][0] + 300.5) > g[None, :] - .5] = 0
    st = strip(False).crop((1390 + T.X0, 300 + T.Y0, 1820 + T.X0, 404 + T.Y0)); a[np.array(st)[..., 3] == 0] = 0; msave(a, 1390, 300, '通铺_影')
def front_(): S = board(1390, 380, 420, 24); g = lambda x: float(ground(np.array([float(x)]))[0]); [S.grass(x, g(x) + 2, h, 7, M, x, z=5) for x, h, M in ((1444, 6, DRYG), (1536, 7, GR), (1622, 7, DRYG), (1700, 6, GR))]; done(S, '通铺_前', T=4)
if __name__ == '__main__': back_(); face_(); shadow_(); front_()
