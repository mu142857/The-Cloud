"""龙窑：窑背上搭着一级一级的瓦棚，遮雨也遮人；棚下码着匣钵；崖上钉的架子摆着出窑的大罐，用滑轮吊；投柴口边随手靠着柴。"""
from 过日子 import *; from 地_通铺 import beam
PY_ = lambda x: 392 - (x - 1778) * .353                 # 窑前那条坡
def shed(S, x0, x1, y, foot, seed):                     # 一级棚：前檐一根梁，几根柱，斜撑
    for i, x in enumerate(np.linspace(x0 + 9, x1 - 9, 3)): post(S, float(x), y + 20, foot, 4, WD.new(L=.53), z=6); S.rod(x, y + 36, x + 11, y + 23, 2.4, WD, z=6, seed=i)
    S.rod(x0 + 1, y + 23, x1 - 1, y + 23, 3.4, WD.new(L=.55), z=9, seed=seed); roof(S, x0, x1, y, y + 21, 4, 0, seed, cw=5.4, rw=6, z=14, pal=TL[:5], sag=.8)
def saggar(S, x, y, n, r, seed):                        # 一摞匣钵：厚陶筒，一只压一只，高低错一点
    g = np.random.default_rng(seed)
    for k in range(n): dx = g.uniform(-1, 1); yk = y - k * 8.4; X, Y = S.X, S.Y; m = (np.abs(X - x - dx) < r) & (Y > yk - 8.2) & (Y < yk); S.put(8 + .7 * np.sqrt(np.clip(r * r - (X - x - dx) ** 2, 0, None)), m, Mat(.585 + .03 * g.normal(), .055, 38 + 7 * g.normal(), .6, (5, 4)), 0, over=True); S.stain(m & (Y > yk - 1.5), None, -.9); S.stain(m & (Y < yk - 7), None, .6)
def back_():
    S = board(1730, 90, 520, 260); X, Y = S.X, S.Y
    shed(S, 1878, 1956, 199, 300, 1); shed(S, 1950, 2076, 150, 270, 2); shed(S, 2070, 2206, 103, 230, 3)
    for i, (x, y, n, r) in enumerate(((1898, 268, 3, 6), (1912, 268, 4, 6), (1966, 246, 4, 6.4), (1981, 246, 5, 6.4), (1995, 246, 3, 6.4), (2037, 224, 3, 6), (2051, 224, 4, 6), (2090, 198, 4, 6.4), (2105, 198, 5, 6.4), (2151, 178, 3, 6), (2165, 178, 2, 6))): saggar(S, x, y, n, r, 30 + i)
    # 棚下挂的：灯、手套和汗巾
    for x, y in ((2016, 173), (2130, 126)): S.rod(x, y, x, y + 9, 1.2, HEMP, z=8, grain=False); S.dome(x, y + 14, 4, 4.8, 4, YEL.new(L=.76), z=9, seed=int(x), sq=2.6); S.slab(x - 4, y + 8.4, x + 4, y + 10.2, 2, CLAY.new(L=.50), z=13); S.slab(x - 3.6, y + 18, x + 3.6, y + 19.8, 2, CLAY.new(L=.50), z=13)
    [drape(S, a, b, lambda x, y=y: y, l, M, st, z=11, seed=a) for a, b, y, l, M, st in ((1922, 1929, 223, 15, LIN, [(10, 1., RED)]), (2060, 2067, 174, 17, BLU, []), (2178, 2188, 127, 15, ROSEC, [(4, .9, LIN)]))]
    # 崖上成品架：木托、三层板、大小罐；顶上一根挑梁和滑轮吊着筐
    for y in (214, 248, 284):
        S.slab(1744, y, 1812, y + 3.4, 5, OLDP.new(L=.59), z=8, seed=y); [S.rod(x, y + 3, x - 4, y + 11, 2.2, WD, z=5, seed=x) for x in (1752, 1778, 1804)]
    for i, (x, y, r, h, M) in enumerate(((1754, 214, 7, 18, CLAY), (1770, 214, 5.4, 13, BISQ), (1784, 214, 7, 21, CLAY.new(L=.54)), (1801, 214, 5.6, 12, CLAY), (1753, 248, 6, 13, BISQ), (1768, 248, 7.4, 21, CLAY), (1786, 248, 5, 11, CLAY.new(L=.56)), (1800, 248, 6.4, 18, BISQ), (1756, 284, 8, 23, CLAY.new(L=.56)), (1775, 284, 6, 14, CLAY), (1791, 284, 7, 19, BISQ), (1806, 284, 4.4, 10, CLAY))): pot(S, x, y, r, h, M, z=11, seed=70 + i)
    beam(S, 1788, 170, 40, 9); S.rod(1796, 184, 1816, 170, 2.2, WD, z=5); S.dome(1826, 173, 3.2, 3.2, 3, ROCKG.new(L=.50), z=9); S.rod(1826, 175, 1826, 226, 1.3, HEMP, z=7, grain=False); [S.rod(1826, 226, 1826 + d, 235, 1.2, HEMP, z=7, grain=False) for d in (-6, 6)]; bask(S, 1826, 245, 7.5, 10, z=9, seed=4, fill=BISQ)
    done(S, '龙窑_后', T=18); f = ML / '龙窑_后.png'; a = np.array(Image.open(f)); q = np.array(Image.open(TOWN / 'sand_yaopo' / 'lower.png').convert('RGBA'))[..., 3] > 0; R = RECT['sand_yaopo']; k = q[90 - R[1]:350 - R[1], 1730 - R[0]:2250 - R[0]]; print('窑背', k.mean().round(3)); a[:k.shape[0], :k.shape[1]][k] = 0; Image.fromarray(a).save(f)
def face_():
    S = board(1820, 200, 380, 184); X, Y = S.X, S.Y
    # 投柴口旁边靠着的细柴；崖脚一把长铁钩；挂着的湿布和水罐
    for x0, n in ((1903, 7), (2056, 6), (2124, 7)): r = np.random.default_rng(x0); [S.rod(x0 + i * 2.7, PY_(x0 + i * 2.7) - .5, x0 + i * 2.7 + r.uniform(1, 5), PY_(x0 + i * 2.7) - r.uniform(19, 27), 2.6, LOG.new(L=.53 + .035 * r.normal()), z=8 + r.uniform(), seed=i) for i in range(n)]
    S.rod(1950, PY_(1950), 1957, PY_(1950) - 33, 1.4, ROCKG.new(L=.46), z=8); pot(S, 1894, PY_(1894), 5, 11, CLAY, z=12, seed=5); pot(S, 2146, PY_(2146), 5, 11, BISQ, z=12, seed=6)
    r = np.random.default_rng(12); [S.dome(x, PY_(x) - .6, r.uniform(1.4, 2.8), 1.4, 1.6, Mat(*TL[int(x) % 6], .2, (3, 3)), z=9, seed=int(x)) for x in np.r_[r.uniform(1960, 2010, 9), r.uniform(2074, 2116, 8)]]
    done(S, '龙窑_墙', T=7)
def shadow_():
    M = np.zeros((230, 500), bool); f_ = TOWN / 'sand_yaopo' / 'main.png'; q = np.array(Image.open(f_).convert('RGBA'))[..., 3] > 0; x0, y0 = 1730 - RECT['sand_yaopo'][0], 100 - RECT['sand_yaopo'][1]; k = q[y0:y0 + 230, x0:x0 + 500]; M[:k.shape[0], :k.shape[1]] = k; b = np.array(mload('龙窑_后')[0])[..., 3]
    def f(X, Y):
        lv = np.zeros(X.shape)
        for a, c, y, d in ((1878, 1956, 199, 96), (1950, 2076, 150, 104), (2070, 2206, 103, 104)): k = (X > a + 5 + .28 * (Y - y - 20)) & (X < c + 5 + .28 * (Y - y - 20)) & (Y > y + 21); lv[k & (Y < y + d)] = 1; lv[k & (Y < y + 40 + 2 * wave(X, 17, a))] = 2
        for y in (214, 248, 284): lv[(X > 1746 + .7 * (Y - y)) & (X < 1811 + .7 * (Y - y)) & (Y > y + 3) & (Y < y + 11 + 1.3 * wave(X, 9, y))] = 1
        return lv
    a = shade(1730, 100, 500, 230, f, (0, 46, 82)); a[M] = 0
    for n in ('屋身', '前墙'):
        q = np.array(Image.open(OUT / 'yao' / f'{n}.png').convert('RGBA'))[..., 3]; ys, xs = np.nonzero(q); xs = xs + 370 + RECT['sand_yaopo'][0] - 1730; ys = ys + 350 + RECT['sand_yaopo'][1] - 100; ok = (ys >= 0) & (ys < 230) & (xs >= 0) & (xs < 500); a[ys[ok], xs[ok]] = 0
    Y = np.mgrid[0:230, 0:500][0] + 100; rf = (b[10:240, :500] > 0) & np.any([(Y < y + 24) & (Y > y - 8) & (np.mgrid[0:230, 0:500][1] + 1730 > x0) & (np.mgrid[0:230, 0:500][1] + 1730 < x1) for x0, x1, y in ((1874, 1960, 199), (1946, 2080, 150), (2066, 2210, 103))], axis=0); a[rf] = 0; msave(a, 1730, 100, '龙窑_影')
def front_(): S = board(1830, 200, 370, 184); [S.grass(x, PY_(x) + 2.4, h, 7, M, x, z=5) for x, h, M in ((1868, 6, DRYG), (1938, 7, DRYG), (2014, 5, GR), (2068, 6, DRYG), (2140, 7, GR))]; done(S, '龙窑_前', T=4)
if __name__ == '__main__': back_(); face_(); shadow_(); front_()
