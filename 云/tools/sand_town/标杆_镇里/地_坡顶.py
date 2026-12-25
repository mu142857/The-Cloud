"""坡顶的坯棚：数哥一个人看着晒坯。棚边搭了草帘的凉棚，下面揉泥；挡风的篱笆；一棵歪脖子树。"""
from 过日子 import *
G = lambda x: 10. + 0 * x
def back_():
    S = board(1430, -130, 460, 142); X, Y = S.X, S.Y
    fence(S, [1448, 1463, 1476, 1492, 1507, 1520, 1537, 1551, 1566], G, 20, 3)
    [S.poly([(x - 5, y), (x - 4.4, y - 7), (x + 4.6, y - 6.2), (x + 5, y + .6)], 12, Mat(*TL[i], .2, (4, 3)), .2) for i, (x, y) in enumerate(((1470, -2), (1481, -1), (1515, -3)))]      # 篱笆破的地方拿瓦补
    # 树：风从左边来，歪向右
    P = [(1786, 11), (1784, -14), (1778, -36), (1784, -56), (1797, -70)]; [S.rod(*p, *q, w, LOG.new(L=.50), z=6, w1=w - 1, wob=.8, seed=i) for i, (p, q, w) in enumerate(zip(P, P[1:], (8, 7, 6, 5)))]
    for p, q, w in (((1779, -38), (1760, -58), 3.6), ((1760, -58), (1748, -66), 2.6), ((1784, -56), (1778, -74), 3), ((1790, -62), (1816, -76), 3)): S.rod(*p, *q, w, LOG.new(L=.50), z=5, w1=w * .7)
    crown(S, 1754, -72, 25, 9, 0, 31, 24, z=8, sz=(4, 6.5)); crown(S, 1790, -85, 32, 12, 0, 32, 34, z=9, sz=(4, 7)); crown(S, 1828, -80, 21, 8, 0, 33, 20, z=8, sz=(4, 6))
    # 双层坯架：露天，粗木棍搭的，上面一排排还没干的瓦
    for x in (1806, 1838, 1868): post(S, x, -31, 11, 2.8, z=8)
    for y in (-27, -9): S.rod(1801, y, 1873, y - .6, 2.6, OLDP, z=11, seed=int(-y)); r = np.random.default_rng(int(-y)); [S.dome(x, y - 3.6, 3.7, 3.6, 3, (WET if y > -20 else BISQ).new(L=(.55 if y > -20 else .68) + .02 * r.normal()), z=9, seed=int(x), sq=2.6) for x in np.arange(1808, 1868, 7.6) if r.uniform() > .12]
    # 棚左边搭出来的凉棚：草帘、三根棍
    for x, y in ((1590, -36), (1624, -42)): post(S, x, y, 11, 3, BAMB, z=9)
    S.slab(1604, -20, 1650, 10, 2, MATW.new(L=.60), z=3, seed=4, rough=1.); [S.stain((np.abs(X - x) < .8) & (X > 1604) & (Y > -20) & (Y < 10) & (S.Z < 7), None, -.8) for x in (1613, 1622, 1633, 1642)]
    # 揉泥台、一坨泥、泥水缸、板凳
    S.slab(1597, -8, 1631, -4, 4, OLDP, z=12, seed=6); [post(S, x, -5, 11, 2.8, OLDP, z=11) for x in (1601, 1627)]; S.dome(1612, -11.5, 8, 5, 5, WET, z=14, seed=5, rough=.25); S.dome(1624, -10, 3.6, 2.8, 3, WET.new(L=.52), z=14, seed=6); pot(S, 1642, 11, 7.6, 17, CLAY.new(L=.56), z=13, seed=7)
    thatch(S, 1579, 1654, -34, -46, 8, STRW.new(L=.665, C=.058), z=20, seed=8); [S.dome(x, y, 4, 2.7, 3, ROCKG, z=24, seed=i, rough=.3) for i, (x, y) in enumerate(((1592, -37), (1622, -42)))]; S.rod(1578, -30, 1652, -42, 2, BAMB, z=18)
    # 歇着的手推车
    S.rod(1536, 0, 1572, -4, 3, OLDP, z=12); S.poly([(1540, -13), (1570, -15), (1565, -1), (1546, 0)], 13, OLDP.new(L=.55), 0, over=True); S.stain((np.abs(Y + 9) < .7) & (X > 1541) & (X < 1568) & (S.Z > 12), None, -.8); q = np.hypot(X - 1543, Y - 4.4); S.put(14, (q < 6.8) & (q > 4.6), WD.new(L=.44), 0, over=True); [S.rod(1543 - 5 * math.cos(a), 5 - 5 * math.sin(a), 1543 + 5 * math.cos(a), 5 + 5 * math.sin(a), 1.3, WD, z=14, grain=False) for a in (.3, 1.35, 2.4)]; S.rod(1566, -2, 1568, 11, 2.2, WD, z=11)
    [S.dome(1555 + d, -16 + abs(d) * .15, 5, 3.6, 4, EARTH.new(L=.60), z=11, seed=int(d + 20), rough=.4) for d in (-9, -2, 6)]
    [S.grass(x, 11, h, 7, DRYG if x % 2 else GR, x, z=16) for x, h in ((1452, 8), (1499, 6), (1531, 8), (1583, 6), (1778, 8), (1797, 9), (1874, 7))]
    S.lift = -1.5 * ((X > 1596) & (X < 1652) & (Y > -30 - .16 * (X - 1579)) & (Y < 4)); done(S, '坡顶_后', T=16)
def face_():                                            # 挂在棚上的：草帽、水葫芦、数坯的木牌（一道一道划着）、赶鸟的碎陶片绳
    S = board(1640, -80, 190, 92); X, Y = S.X, S.Y
    line(S, (1762, -36), (1800, -60), 5, z=5); L = ln_((1762, -36), (1800, -60), 5); [S.rod(x, L(x), x, L(x) + 3, 1, HEMP, z=5, grain=False) and None if False else S.poly([(x - 2, L(x) + 2), (x + 2, L(x) + 2.4), (x + 1.4, L(x) + 6), (x - 1, L(x) + 6.6)], 7, Mat(*TL[i % 6], .2, (3, 3)), .3) for i, x in enumerate((1769, 1776, 1782, 1790, 1795))]
    S.slab(1737, -24, 1753, -6, 2.4, OLDP.new(L=.47), z=20, seed=2)
    [S.stain((np.abs(X - x) < .55) & (Y > y) & (Y < y + 3.4), LIN, 0) for y, k in ((-21.4, 4), (-16.4, 4), (-11.4, 2)) for x in (1741 + 3 * i for i in range(k))]; S.rod(1741, -27, 1745, -24, 1, HEMP, z=21, grain=False); S.rod(1749, -27, 1745, -24, 1, HEMP, z=21, grain=False)
    q = np.hypot((X - 1662) / 7.4, (Y + 20) / 6.6); S.put(18 + 3 * np.clip(1 - q, 0, 1), q < 1, STRW, .4 * np.cos(q * 9), over=True); S.stain((q < .52) & (q > .40), RED.new(L=.52), 0); done(S, '坡顶_墙', T=8)
def shadow_():
    def f(X, Y):
        lv = np.zeros(X.shape); lv[(X > 1650) & (X < 1762) & (Y > -40 + .10 * (X - 1650)) & (Y < -29 + .10 * (X - 1650) + 1.6 * wave(X, 5, 1))] = 1; w = leafy(X, Y, 3, 5, 2.4); lv[(X > 1650) & (X < 1766) & (Y < -26) & (Y > -62) & (X > 1728 + w)] = 1; return lv
    a = shade(1640, -70, 140, 82, f); h = np.array(Image.open(OUT / 'peng' / '前墙.png').convert('RGBA'))[..., 3]; b = np.array(Image.open(OUT / 'peng' / '屋身.png').convert('RGBA'))[..., 3]; M = np.zeros(a.shape[:2], bool); x0, y0 = 198 + RECT['sand_yaopo'][0] - 1640, 186 + RECT['sand_yaopo'][1] + 70
    for q in (h, b): H, W = q.shape; ys, xs = np.nonzero(q); ok = (ys + y0 >= 0) & (ys + y0 < 82) & (xs + x0 >= 0) & (xs + x0 < 140); M[ys[ok] + y0, xs[ok] + x0] = True
    a[~M] = 0; msave(a, 1640, -70, '坡顶_影')
def front_():
    S = board(1430, -20, 460, 40); [S.grass(x, 12.5, h, 8, M, x, z=5) for x, h, M in ((1646, 7, DRYG), (1700, 5, GR), (1768, 8, DRYG), (1486, 6, GR), (1604, 5, DRYG))]; r = np.random.default_rng(3); [S.dome(x, 11.4, r.uniform(1.4, 2.6), 1.4, 1.5, Mat(*TL[int(x) % 6], .2, (3, 3)), z=5, seed=int(x)) for x in r.uniform(1560, 1800, 16)]; done(S, '坡顶_前', T=4)
if __name__ == '__main__': back_(); face_(); shadow_(); front_()
