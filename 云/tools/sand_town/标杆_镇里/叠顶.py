"""叠顶：贴着崖一层压一层的小人家。一处在面铺屋顶后面，一处在上街尾巴上方。高处往下看，屋顶一级一级退上去。"""
from 过日子 import *; from 地_通铺 import beam
def hut(S, x0, x1, y, yb, M, z, seed, kind='瓦', win=(), door=None, sh=None):      # y = 檐底；瓦：坡顶在上面；平：平顶
    wall(S, x0, x1, y, yb, M, 0, z=z, seed=seed)
    for wx, wy, ww, wh in win: hole(S, wx + ww / 2, wy, ww, wh, 0); sh and [S.slab(wx + (-4.4 if e < 0 else ww + .6), wy, wx + (-.6 if e < 0 else ww + 4.4), wy + wh, 1.6, sh, z=z + 3, seed=seed + e) for e in (-1, 1)]; S.slab(wx - 1.5, wy + wh, wx + ww + 1.5, wy + wh + 1.8, 3, LIM.new(L=.70), z=z + 4, seed=seed)
    if door: dx, dt = door; S.slab(dx, dt, dx + 10, yb, 2, OLDP.new(L=.53), z=z + 3, seed=seed + 5); [S.stain((np.abs(S.X - dx - q) < .5) & (S.Y > dt) & (S.Y < yb), None, -.8) for q in (3.3, 6.6)]
    if kind == '瓦': roof(S, x0 - 4, x1 + 4, y - 12, y + 2, 3, 0, seed, cw=5, rw=5, z=z + 8, pal=TL[seed % 2:seed % 2 + 4], sag=.6)
    else: flat(S, x0 - 1, x1 + 1, y, 0, M, z + 8); [S.rod(x, y + 6, x, y + 8.4, 2, WD.new(L=.46), z=z + 5, seed=int(x)) for x in np.arange(x0 + 6, x1 - 3, 9)]
def plants(S, xs, y, z=30): [(pot(S, x, y, 2.8, 5, CLAY, z=z, seed=int(x)), [S.dome(x + d, y - 6.4 - (d == 0), 2, 1.7, 2, GR.new(L=.56), z=z + 2, seed=int(x + d), rough=.5) for d in (-2, 0, 2)]) for x in xs]
def low():
    S = board(190, 190, 262, 116)
    SHB = Mat(.55, .036, 262, .3, (4, 8)); SHG = Mat(.57, .040, 96, .3, (4, 8))
    # 最后一排
    hut(S, 212, 256, 220, 296, ADB, 3, 401, '瓦', win=((222, 229, 8, 9),), sh=SHB); hut(S, 296, 346, 214, 296, OCH.new(L=.67), 3, 402, '平', win=((306, 226, 8, 10), (328, 226, 8, 10)), sh=SHG); hut(S, 374, 424, 224, 296, PNK, 3, 403, '瓦', win=((398, 233, 9, 10),), door=(380, 234))
    # 中间一排，矮一截，压着后一排的墙脚
    hut(S, 198, 242, 256, 304, PNK.new(L=.70), 16, 405, '瓦', win=((206, 264, 8, 9),), sh=SHG); hut(S, 318, 364, 254, 304, LIM.new(L=.72), 16, 406, '平', win=((326, 264, 9, 10),), sh=SHB); hut(S, 392, 442, 262, 304, ADB, 16, 407, '瓦', win=((404, 270, 8, 9),))
    # 屋顶上的日子：晾绳、花盆、小烟囱、席子、梯子
    for x, y, w in ((304, 208, 5), (418, 246, 5)): S.slab(x, y - 8, x + w, y + 4, 4, Mat(.60, .062, 42, .5, (5, 5)), z=28, seed=x); S.slab(x - 1, y - 9.6, x + w + 1, y - 7.6, 5, Mat(.60, .062, 42, .5, (5, 5)), z=29, seed=x)
    for x, y in ((322, 200), (342, 200)): S.rod(x, y, x, 214, 1.6, BAMB, z=22)
    line(S, (322, 201), (342, 201), 2, [(324, 330, 10, LIN, [], None), (333, 339, 9, RED, [], SHIRT)], z=22); plants(S, (311, 316), 214); plants(S, (324, 330, 357), 254, 34)
    line(S, (258, 226), (296, 220), 5, [(265, 272, 12, BLU, [], None), (276, 284, 11, YEL.new(L=.70), [], SHIRT)], z=14)
    [S.rod(x, 254, x + 2, 226, 1.5, WD, z=30, seed=int(x)) for x in (349, 355)]; [S.rod(349.6 + (254 - y) * .07, y, 355.6 + (254 - y) * .07, y, 1.2, WD, z=31, grain=False) for y in range(230, 254, 5)]
    return S
def high():
    S = board(1420, 50, 390, 132); SHB = Mat(.55, .036, 262, .3, (4, 8)); SHG = Mat(.57, .040, 96, .3, (4, 8))
    # 三排挤在一起，后排的墙一直落到前排屋顶后面；最右边一间挑出去，底下斜撑
    hut(S, 1452, 1500, 80, 150, LIM.new(L=.73), 3, 411, '瓦', win=((1460, 90, 8, 10), (1482, 90, 8, 10)), sh=SHB); hut(S, 1510, 1562, 72, 150, OCH.new(L=.67), 3, 412, '平', win=((1520, 83, 8, 10), (1541, 83, 8, 10)), sh=SHG); hut(S, 1574, 1624, 92, 150, PNK, 3, 413, '瓦', win=((1600, 101, 9, 10),), door=(1582, 102))
    hut(S, 1432, 1480, 112, 181, PNK.new(L=.69), 16, 417, '瓦', win=((1440, 121, 8, 9),), sh=SHG); hut(S, 1492, 1548, 110, 181, ADB, 16, 418, '平', win=((1500, 121, 9, 10), (1530, 121, 8, 10)), sh=SHB); hut(S, 1560, 1606, 126, 181, LIM.new(L=.72), 16, 419, '瓦', win=((1570, 134, 8, 10),), sh=SHB); hut(S, 1614, 1654, 128, 158, ADB.new(L=.66), 14, 414, '瓦', win=((1630, 137, 9, 10),))
    hut(S, 1444, 1500, 140, 181, ADB.new(L=.66), 26, 415, '平', win=((1482, 151, 9, 11),), door=(1454, 154), sh=SHG); hut(S, 1510, 1560, 150, 181, LIM.new(L=.72), 26, 416, '瓦', win=((1542, 160, 9, 10),), door=(1518, 162), sh=SHB)
    S.slab(1610, 157, 1658, 162, 5, OLDP, z=24, seed=7); [S.rod(x, 161, x - 12, 180, 2.8, WD, z=23, seed=x) for x in (1624, 1650)]
    # 屋顶上：葡萄架、晾布、花、缸、烟囱
    for x in (1450, 1494): post(S, x, 123, 140, 2, BAMB, z=36)
    S.rod(1446, 124, 1498, 123, 2, BAMB, z=37); [crown(S, x, 124 + (i % 2), 9, 4.6, 0, 420 + i, 9, z=38, sz=(2.6, 4)) for i, x in enumerate(range(1452, 1498, 9))]; pot(S, 1489, 137, 4.6, 9, CLAY, z=40, seed=3)
    for x in (1516, 1556): post(S, x, 55, 70, 1.8, BAMB, z=20)
    line(S, (1516, 56), (1556, 56), 2.4, [(1520, 1527, 11, RED, [], None), (1531, 1538, 10, LIN, [], None), (1543, 1550, 11, BLU, [], SHIRT)], z=20); plants(S, (1514, 1534), 69); plants(S, (1498, 1504, 1544), 107, 34)
    line(S, (1484, 104), (1452 + 40, 104), 1, [], z=2)
    for x, y in ((1488, 70), (1610, 82), (1548, 142)): S.slab(x, y - 8, x + 5, y + 4, 4, Mat(.60, .062, 42, .5, (5, 5)), z=40, seed=x); S.slab(x - 1, y - 9.6, x + 6, y - 7.6, 5, Mat(.60, .062, 42, .5, (5, 5)), z=41, seed=x)
    S.poly([(1622, 118), (1644, 118), (1647, 126), (1619, 126)], 32, MATW, 0, over=True); r = np.random.default_rng(5); [S.dome(x, y, 2, 1.4, 2, YEL.new(L=.70), z=34, seed=i) for i, (x, y) in enumerate(zip(r.uniform(1623, 1644, 22), r.uniform(119.5, 125, 22)))]
    line(S, (1562, 96), (1578, 98), 2, [(1566, 1573, 10, YEL.new(L=.70), [], None)], z=12)
    [S.grass(x, y, 7, 7, M, x, z=44) for x, y, M in ((1440, 181, GR), (1505, 181, DRYG), (1566, 181, GR))]
    return S
def sh_(X, Y):                                          # 檐下、层和层之间压一道；整片右半截沉一档
    lv = np.zeros(X.shape); e = 1.2 * np.abs(np.sin(X * math.pi / 5))
    for x0, x1, y, yb in HUTS: m = (X > x0) & (X < x1); lv[m & (Y > y + 2) & (Y < y + 8 + e)] = 1; n = m & (Y > yb - 13 + .8 * wave(X, 11, x0)) & (Y < yb); lv[n] = np.maximum(lv[n], 1); lv[(X > x1 - 9 + .4 * (yb - Y) * .3) & (X < x1) & (Y > y + 2) & (Y < yb)] = 1
    return lv
HUTS = ((212, 256, 220, 246), (296, 346, 218, 252), (374, 424, 224, 252), (198, 242, 256, 304), (318, 364, 258, 304), (392, 442, 262, 304), (1452, 1500, 80, 112), (1510, 1562, 76, 110), (1574, 1624, 92, 118), (1432, 1480, 112, 140), (1492, 1548, 114, 142), (1560, 1606, 126, 178), (1614, 1654, 128, 158), (1444, 1500, 144, 181), (1510, 1560, 150, 181))
if __name__ == '__main__':
    A = []
    for S in (low(), high()): S.light(gain=.85, amb=.05, T=14); a = S.paint(None); A.append((np.array(a), S.x0, S.y0))
    W, H = 1640, 270; o = np.zeros((H, W, 4), np.uint8)
    for a, x, y in A: h, w = a.shape[:2]; o[y - 45:y - 45 + h, x - 185:x - 185 + w][a[..., 3] > 0] = a[a[..., 3] > 0]
    msave(o, 185, 45, '叠顶'); s = shade(185, 45, W, H, sh_, (0, 54, 92, 128)); s[o[..., 3] == 0] = 0
    k = (o[..., 3] > 0) & (np.arange(H)[:, None] + 45 > 190) & (np.arange(W)[None, :] + 185 < 450); w = leafy(*np.meshgrid(np.arange(W) + 185., np.arange(H) + 45.), 431, 7, 3); q = k & (np.arange(W)[None, :] + 185 > 322 + (np.arange(H)[:, None] - 145) * .6 + w); s[q & (s[..., 3] > 0), 3] = 104; z = q & (s[..., 3] == 0); s[z] = (*SHC, 56); c = np.zeros((H, W), bool); b = o[..., 3] > 0; [np.logical_or(c, np.roll(b, (j, 2 * j), (0, 1)), out=c) for j in range(1, 8)]; c &= ~b & (s[..., 3] == 0) & ((np.arange(H)[:, None] + 45 < 181) | (np.arange(W)[None, :] + 185 < 436)); s[c] = (*SHC, 84); msave(s, 185, 45, '叠顶_沉')
