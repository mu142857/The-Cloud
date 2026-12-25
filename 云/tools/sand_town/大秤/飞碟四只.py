"""另外四台飞碟的身子（赶集路那台是 飞碟.py，不动）。同一家造的：黑漆旧铁、铆钉、补过的锈皮、同一只黄眼，眼的大小和位置跟 飞碟.py 一模一样，灯口还在格子里 (62,56)。
  窑 = 陶瓦镇，倒扣的胖窑；望 = 西街，长脖子弯过来看；虫 = 东街，细腰窄翅；壳 = 粮行街，合着的谷壳，两半壳就是眼皮。
  python3 -B 飞碟四只.py 剪影 | 看 | 交"""
from 飞碟 import *; from 底 import _blur
出 = CLOUD / 'art/sand_town/飞碟四只'; 试 = Path('/private/tmp/claude-501/s/990803214708/scratchpad/四只'); 试.mkdir(parents=True, exist_ok=True)
Q = lambda L: [(CY + y, CX + x) for y, x in L]; P = lambda L: [(CX + x, CY + y) for x, y in L]
def 眼睑(s, 睁, 斜=.12, 眉=1.):
    """眼座、眼皮、眉骨，数照 飞碟.py"""
    X, Y = s.X - CX, s.Y - CY; 眼座(s, CX, CY, 15.6, 40); d = np.hypot(X, Y); 皮 = -12.4 + 25 * (1 - 睁) * .92 + 斜 * X; q = (d < 13) & (Y < 皮); s.put(q, 52 + 5 * np.sqrt(np.clip(1 - (d / 13) ** 2, 0, 1)), 漆, .04); s.put(q & (Y > 皮 - 1.8), 59, 漆, .13)
    if 眉: e = np.hypot(X / 18.4, (Y + 1) / 17); q = (e < 1) & (e > .86) & (Y < -6); s.put(q, 62, 漆, .08); s.tint(shift(q, 0, 1, False) & ~q, -.12)
def 环纹(s, m, L, 隔, 深=.13):
    """软管上一节一节的箍：沿着这条线每隔几像素一道"""
    L = spline(P(L)); d = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]; k = np.hypot(s.X[..., None] - L[:, 0], s.Y[..., None] - L[:, 1]).argmin(-1); v = np.mod(d[k], 隔); s.Z[m & (v < 1.1)] -= 1.6; s.tint(m & (v < 1.1), -深); s.tint(m & (v > 1.1) & (v < 2.2), 深 * .8)
@lru_cache(None)
def 窑(睁=.7, 相=0., 歪=0):
    s = 板(71); X, Y = s.X - CX, s.Y - CY
    for w in (-1, 1):      # 两只耳朵：横着的风筒，托着它飞
        s.tube(P([(w * 26, -20), (w * 36, -17)]), 6, 5, 锈铁, 14, .02); m = s.tube(P([(w * 39.4, -26), (w * 40.4, -20), (w * 41, -12), (w * 41, -2)]), 8, 17, 漆, 16, .02, pw=.8); s.stone(CX + w * 39.2, CY - 27, 3.4, 2.6, 3, 锈铁, 18, .08, 2.4, 0)
        for y in (-18, -6): 弯 = Y - y + .02 * (X - w * 41) ** 2; s.Z[m & (np.abs(弯) < 1.6)] += 1.4; s.tint(m & (np.abs(弯 + .6) < .7), .10); s.tint(m & (np.abs(弯 - 1.8) < .7), -.13)
        叶 = np.mod((X - w * 41) / 5 + (Y + 13) / 14 - 相, 1); q = s.stone(CX + w * 41, CY - 1.6, 6.6, 3, 2, 黑洞, 25, .06, 2, 0); s.put(q & (叶 < .34), 29, 白铁, -.05)
    m, u = 壳(s, Q([(-42, -9), (-39, -19), (-31, -28), (-18, -34), (-5, -35), (5, -30), (10, -22)]), Q([(-42, 13), (-39, 21), (-31, 28), (-18, 33), (-5, 34), (5, 30), (10, 22)]), CY - 42.6, CY + 9, 24, 8); a = np.arcsin(np.clip(u, -1, 1)); s.Z += np.where(m, 1.4 * s.nz(18, 12, 4), 0)
    for y, dt in ((-29, .12), (-3, .16)): 环 = y + 2.6 * u ** 2; q = m & (np.abs(Y - 环) < 2.3); s.Z[q] += 1.8; s.tint(q & (Y < 环 - .6), dt); s.tint(m & (np.abs(Y - 环 - 2.9) < .7), -.14); [铆(s, CX + 33 * math.sin(k) * (1 if y > -9 else .82), CY + y + 2.6 * math.sin(k) ** 2 + .3, t=.15, r=.9) for k in np.linspace(-1.2, 1.2, 9)]
    for k in (-.95, -.2, .55): 缝(s, m & (Y > -26) & (Y < -6), (a - k) * 32)
    掉漆(s, m, .5, 3); 补丁(s, m, P([(13, -25), (28, -23), (30, -9), (15, -8)]), 锈铁, .03); [铆(s, CX + x, CY + y, t=.16) for x, y in ((15, -23), (26, -21.6), (28, -11), (17, -10.4))]
    s.tube(P([(10, -39), (11, -43.4), (13, -47)]), 13, 11.5, 漆, 20, .04); s.stone(CX + 14, CY - 50, 9, 2.8, 3, 漆, 30, .10, 3, 0); s.stone(CX + 14.4, CY - 51.2, 6, 1.2, 1, 黑洞, 34, 0, 2, 0); s.tube(P([(-13, -37), (-14, -44)]), 6, None, 锈铁, 18, .04); s.stone(CX - 14, CY - 44.6, 4.4, 1.7, 2, 漆, 24, .12, 3, 0)
    界 = -20 - .55 * (X + 6) + 9 * s.nz(20, 60, 21) + 3 * s.nz(6, 30, 23); 灰 = m & (Y < 界) & (X < 14); 灰 = _blur(灰 * 1., 1) > .5; s.put(灰 & m, s.Z + .5, 沙土, -.16); s.tint(灰 & (Y > 界 - 1.6), -.07); s.tint(灰 & (s.nz(9, 5, 24) > .12), .07)
    for x, y, l in ((-27, -7, 9), (-17, -13, 13), (-6, -18, 7), (3, -24, 8)): q = m & (np.abs(X - x) < 1.5 - .5 * (Y > y + l * .6)) & (Y > y - 6) & (Y < y + l); s.put(q, s.Z + .5, 沙土, -.20)
    眼睑(s, 睁, .06); return 收(s, 歪, 1.)
@lru_cache(None)
def 望(睁=.7, 相=0., 歪=0):
    s = 板(72); X, Y = s.X - CX, s.Y - CY; bx, by = 19 + 歪 * 1.4, -41 - abs(歪) * .3
    脖 = [(0, -14), (-13, -20), (-20, -31), (min(-13, bx - 30), -42), (bx - 24, by - 2), (bx - 14, by)]
    # 身子：横着的一只长桶，尾巴一片铁舵，肚子底下一圈叶子
    叶座 = s.poly(P([(bx - 9, by + 6), (bx + 11, by + 6), (bx + 6, by + 13), (bx - 4, by + 13)]), 14, 漆, -.04); 叶 = np.mod((X - bx) / 6 + (Y - by) / 16 - 相, 1); s.tint(叶座 & (叶 > .6), .18); s.tint(叶座 & (叶 < .25), -.15)
    舵 = s.poly(P([(bx + 13, by - 3), (bx + 25, by - 9.6), (bx + 31, by - 8), (bx + 28, by + 5), (bx + 15, by + 4)]), 12, 锈铁, .02); s.Z[舵] += (2 * np.cos((X - bx) / 4))[舵]; 缝(s, 舵, X - bx - 22 + (Y - by) * .5)
    m = s.stone(CX + bx, CY + by, 19, 8.4, 11, 漆, 18, .03, 2.8, 0); s.Z += np.where(m, 1.2 * s.nz(12, 9, 4), 0)
    for x in (-10, 9): q = m & (np.abs(X - bx - x) < 1.7); s.Z[q] += 1.8; s.tint(q, .07); s.tint(m & (np.abs(X - bx - x - 2.4) < .7), -.13); [铆(s, CX + bx + x, CY + by + y, t=.15, r=.9) for y in (-5, 0, 5)]
    掉漆(s, m, .5, 4); 补丁(s, m, P([(bx - 7, by - 6), (bx + 5, by - 6.6), (bx + 5.4, by + 2), (bx - 6, by + 2.4)]), 锈铁, .03); [铆(s, CX + bx + x, CY + by + y, t=.16, r=.9) for x, y in ((-5.4, -4.6), (3.6, -5), (4, .6), (-4.6, 1))]
    s.tube(P([(bx + 3, by - 7), (bx + 4, by - 9.6)]), 3, None, 漆, 20, .1)
    n = s.tube(P(脖), 9.4, 8, 漆, 26, .03); 环纹(s, n, 脖, 4.2); s.stone(CX + bx - 15, CY + by - .5, 4, 7, 4, 锈铁, 30, .05, 3, 0)
    # 头：一顶斜盖着的小铁帽，两边伸出一点
    h = s.stone(CX, CY - 11, 19, 10, 10, 漆, 28, .03, 2.6, 0); 掉漆(s, h, .4, 5); s.tube(P([(17, -7), (24, -9)]), 5, 4, 锈铁, 26, .06); s.stone(CX + 24.6, CY - 9.2, 2.4, 3.4, 2, 漆, 30, .10, 3, 0)
    眼睑(s, 睁, -.16); return 收(s, 0, .5)
@lru_cache(None)
def 虫(睁=.7, 相=0., 歪=0):
    s = 板(73); X, Y = s.X - CX, s.Y - CY; 扇 = (0, 9, 2, -7)[int(round(相 * 4)) % 4]
    for w in (-1, 1):
        for a, l, z in ((38 + 扇, 37, 8), (12 - 扇 * .8, 29, 6)):      # 两对窄翅：铁皮剪的，来回扇
            r = math.radians(a); ux, uy = w * math.cos(r), -math.sin(r); nx, ny = uy * w, -ux * w; bx, by = w * 5, -23; e = lambda d, h: (bx + ux * d + nx * h, by + uy * d + ny * h)
            q = s.poly(P([e(0, 1.2), e(l * .55, 3.6), e(l * .92, 3), e(l, .2), e(l * .8, -2.4), e(l * .3, -1.8)]), z, 白铁, -.10); s.tint(q & (np.abs((X - bx) * nx + (Y - by) * ny) < .6), .12)
        for i, (k, f) in enumerate((((25, -17), (30, 9)), ((24, -3), (20, 24)))):      # 弯着的腿，膝盖朝外
            s.tube(P([(w * 13, -8 + i * 9), (w * k[0], k[1]), (w * (f[0] + (0 if i else -.6)), f[1] - 9), (w * (f[0] - 1.6), f[1])]), 3.4, 2.5, 漆, 15 - i, .10)
            s.stone(CX + w * k[0], CY + k[1], 2.3, 2.3, 2, 锈铁, 18, .12, 2, 0)
    肚 = [(1, -24), (7, -32), (8, -42), (2, -50), (-6, -53)]; n = s.tube(P(肚), 13, 4, 漆, 17, .03, pw=1.2); 环纹(s, n, 肚, 5.); s.tube(P([(-5, -53), (-11, -52)]), 2, 1, 白铁, 19, .06)
    m = s.stone(CX, CY - 20, 11, 7.5, 9, 漆, 24, .04, 2.4, 0); 掉漆(s, m, .5, 6); 补丁(s, m, P([(-7, -25), (1, -26), (1, -18), (-6, -18)]), 锈铁, .04); [铆(s, CX + x, CY + y, t=.16, r=.9) for x, y in ((-5.4, -23.4), (-.4, -24), (-.6, -19.6))]
    眼睑(s, 睁, 0); return 收(s, 歪, 1.4)
开 = {1.: None, .84: 47, .7: 38, .55: 28, .4: 17, .06: 0}
@lru_cache(None)
def 壳子(睁=.7, 相=0., 歪=0):
    s = 板(74); X, Y = s.X - CX, s.Y - CY; 长 = (25, 17, 5, 17)[int(round(相 * 4)) % 4]
    s.tube(P([(0, -36), (0, -47)]), 4, 3, 漆, 14, .06); s.tube(P([(-长, -46.4 - 长 * .05), (0, -46), (长, -47.4 + 长 * .02)]), 3.2, None, 白铁, 18, -.02); s.stone(CX, CY - 47, 3, 2.6, 2, 黄铜, 22, .08, 2, 0)      # 顶上一根转着的桨
    s.stone(CX, CY - 11, 17, 25, 9, 漆, 12, -.08, 2.4, 0); [s.tint((np.abs(Y + y) < .8) & (np.abs(X) < 15) & (Y < -14), -.12) for y in (20, 25, 30)]
    for w in (-1, 1): s.tube(P([(w * 13, 0), (w * 21, 5)]), 3.4, 2.6, 锈铁, 14, .06)
    眼睑(s, 1., 0, 0); 角 = 开[睁]
    if 角 is not None:
        for w in (-1, 1):      # 两半壳：从顶上的铰链往外掀
            r = math.radians(角); dx, dy = X - w * 2, Y + 34; x = w * (dx * math.cos(r) + w * dy * -math.sin(r)) ; y = w * dx * math.sin(r) + dy * math.cos(r); 宽_ = np.interp(y, [-2, 3, 9, 17, 26, 36, 45, 53, 60], [5, 12, 19.5, 25, 27, 25.4, 20.5, 13, 3.5]); 里 = np.interp(y, [-2, 50, 60], [-2.4, -2.4, 3]); q = (x > 里) & (x < 宽_) & (y > -2) & (y < 60)
            v = np.clip(x / np.maximum(宽_, 1), 0, 1); s.put(q, 44 + 19 * np.sqrt(np.clip(1 - v * v, 0, 1)) * np.minimum(宽_ / 20, 1) - .10 * np.clip(y - 26, 0, 40), 漆, .03); 棱 = q & (np.abs(x - 宽_ * .52) < 1.5); s.Z[棱] += 1.6; s.tint(棱, .10); s.tint(q & (np.abs(x - 宽_ * .52 + 2.2) < .7), -.10); k = 9 * v ** 1.6
            for h_ in (10, 21, 32, 43): 沿 = y - h_ - 5 * v ** 2; s.Z[q & (沿 > 0)] -= .8; s.tint(q & (沿 > -1.6) & (沿 < 0), .10); s.tint(q & (沿 >= 0) & (沿 < 1.2), -.13)      # 一瓣压一瓣
            s.E[q & (x < 4)] = 0; s.tint(q & (x < (.6 if w < 0 else -.9)), .12); s.tint(q, .10 * np.clip(-(dy - 14) / 26, -.6, 1) + (.07 if w > 0 else -.02)); 掉漆(s, q & (y > 6) & (np.abs(x - 宽_ * .52) > 3) & (v > .2), .22, 8 + w); s.put(q & (y > 47) & (s.nz(5, 4, 33 + w) > -.12), s.Z, 锈铁, -.02)
            if w > 0: 补丁(s, q & (y > 14) & (y < 31), P([(CXY[0] , CXY[1]) for CXY in 四角(角)]), 锈铁, .03)
    s.stone(CX, CY - 35, 7.5, 4.6, 5, 漆, 66, .06, 3, 0); [铆(s, CX + x, CY - 35, t=.18) for x in (-4, 4)]
    return 收(s, 歪, 1.)
def 四角(角):
    r = math.radians(角); return [(2 + x * math.cos(r) + y * math.sin(r), -34 - x * math.sin(r) + y * math.cos(r)) for x, y in ((6, 13), (19, 15), (21, 29), (8, 31))]
def 收(s, 歪, 倍):
    """歪过去、打光、挖掉眼窝（和 飞碟.py 的 身图 一样）"""
    g = 转(s, 歪 * 倍, (CX, CY - 16), (0, 0)) if 歪 else 转(s); a = 照(g); e = (np.hypot(s.X - CX, s.Y - CY) < 11.6) & (s.Z < 40); a[转图(np.stack([e * 255] * 4, -1).astype(np.uint8), 歪 * 倍, (CX, CY - 16), (0, 0))[..., 3] > 0] = 0; return a
def 串(s, 点, 歪, 总, w=1.9, mat=绳, z=20, t=.05, twist=3):
    """一根吊着的绳：点 = [(x, y) …] 平时的样子，越往下给风甩得越远。返回绳头在哪"""
    y0 = 点[0][1]; L = [(x + 歪 * ((y - y0) / 总) ** 1.5, y) for x, y in 点]; s.tube(P(L), w, None, mat, z, t, twist=twist); return lambda x, y: (CX + x + 歪 * (max(y - y0, 0) / 总) ** 1.5, CY + y)
def 吊窑(歪):      # 西：一串倒扣的小陶碗；东：扒灰的铁耙
    s = 板(81); g = 串(s, [(-29, 0), (-29.4, 10), (-29, 22)], 歪, 24)
    for y, r in ((3, 3.4), (9.6, 3.8), (16.4, 4.2)): x, y_ = g(-29, y); s.pot(x, y_, [(0, 1.6), (1.6, r - .8), (4.4, r)], 陶, 22 + y * .1, .12, 0, dark=False); s.put((np.abs(s.X - x) < r) & (np.abs(s.Y - y_ - 4.8) < .7), 30, 黑洞, .1)
    g = 串(s, [(30, 0), (30.4, 6), (30, 11)], 歪 * .8, 24); a, b, c = g(30, 10), g(30.4, 19), g(26, 21); s.tube([a, b], 2.4, None, 木, 21, .10); x, y = b; s.tube([(x - 6, y + .4), (x + 6, y - .2)], 2.4, None, 白铁, 23, 0); [s.tube([(x + k, y), (x + k + .4, y + 4.4)], 1.8, None, 白铁, 22, -.02) for k in (-5, 0, 5)]; return 照(s, 边=.7)
def 吊望(歪):      # 从身子底下垂下来的：一把扣东西用的铁锁，一串没收来的陶片
    s = 板(82); g = 串(s, [(9, -36), (9.2, -33), (9, -30.5)], 歪 * .5, 14); x, y = g(9, -29.6); s.tube([(x - 2.4, y + 3), (x - 2.2, y - .6), (x, y - 2), (x + 2.2, y - .6), (x + 2.4, y + 3)], 1.8, None, 白铁, 21, .10); s.stone(x, y + 5, 3.8, 3, 3, 黄铜, 23, -.06, 3.4, 0); s.stone(x, y + 5, .9, 1.3, 1, 黑洞, 28, 0, 2, 0)
    g = 串(s, [(33, -37), (33.6, -27), (33, -15), (33.4, -7)], 歪, 32)
    for y, w, t in ((-31, 3.0, .10), (-25.4, 3.6, .02), (-19.6, 3.2, .14), (-13.4, 3.8, .06), (-7, 3.2, .10)): x, y_ = g(33.3, y); s.stone(x, y_, w, 2.4, 1.8, 陶, 23, t, 3, .3)
    return 照(s, 边=.7)
def 吊虫(歪):      # 尾巴尖上钓着三只小铃
    s = 板(83); g = 串(s, [(-11, -52), (-13, -47), (-13.4, -41), (-14, -36)], 歪 * .6, 18, 1.8, 酒, 20, .10)
    for i, (y, d) in enumerate(((-49, -4.6), (-43, 3.6), (-36.6, -2.4))): x, y_ = g(-13.2 + d, y); a = g(-13.2, y - 2); s.tube([a, (x, y_)], 1.7, None, 酒, 20, .06); s.pot(x, y_ - .6, [(0, 1.2), (1.4, 2.2), (4, 2.9), (5, 3.3)], 黄铜, 22, -.04, 0, dark=False); s.stone(x, y_ + 5, 1, 1.1, 1, 黑洞, 21, .1, 2, 0)
    return 照(s, 边=.5)
def 吊壳(歪):      # 西：一把谷穗；东：量粮的木斗
    s = 板(84); g = 串(s, [(-20, 4), (-20.4, 9), (-20, 12)], 歪 * .8, 26)
    for d, l, z in ((-4.6, 24, 20), (4.2, 23, 20), (-1.6, 28, 22), (1.8, 27, 21)): a, b, c = g(-20, 11), g(-20 + d * .6, 17), g(-20 + d, l); s.tube([a, b], 1.6, None, 席, z, .04); s.tube([b, c], 3.2, 1.8, 席, z + 1, .12, twist=2.2)
    g = 串(s, [(20, 4), (20.4, 10), (20, 14)], 歪 * .8, 26); x, y = g(20, 14); s.tube([(x - 4, y + 3), (x, y - .6), (x + 4, y + 3)], 1.6, None, 绳, 21, .06); s.poly([(x - 5.4, y + 3), (x + 5.4, y + 3), (x + 4, y + 11), (x - 4, y + 11)], 22, 木, .08); s.Z += np.where(np.abs(s.X - x) < 5.4, 1.4 * np.sqrt(np.clip(1 - ((s.X - x) / 5.4) ** 2, 0, 1)), 0) * (s.Z > 21.5); [s.tint((np.abs(s.Y - y - k) < .8) & (np.abs(s.X - x) < 5), -.14) for k in (5.6, 9)]; return 照(s, 边=.7)
吊 = dict(窑=吊窑, 望=吊望, 虫=吊虫, 壳=吊壳); 挂点 = dict(窑=((-29, 0), (30, 0)), 望=((9, -37), (33, -38)), 虫=((-11, -52), (62, -52)), 壳=((-20, 4), (20, 4))); 分 = dict(窑=0, 望=20, 虫=61, 壳=0)      # 分 = 从哪一列劈开，西边一样、东边一样；歪的时候各跟着自己挂的地方挪
def 位(n, x, y, 歪):
    """机身歪了，挂在机身上 (x, y) 那一点挪了几像素。和 drone.gd 的 _tip_of 一样，望的头不歪，身子平着挪"""
    if n == '望': return (0, 0) if y > -20 else (round(歪 * 1.4), -round(abs(歪) * .3))
    q = math.radians(歪 * dict(窑=1., 虫=1.4, 壳=1.)[n]); u, v = x, y + 16; return round(u * math.cos(q) - v * math.sin(q) - u), round(u * math.sin(q) + v * math.cos(q) - v)
def 吊图(n, 甩, 歪):
    a = 吊[n](甩); a = a if a.shape[0] == 高 else a; o = Image.new('RGBA', (124, 86)); q = Image.fromarray(a); q = q.crop((左 + 框[0], 上 + 框[1], 左 + 框[2], 上 + 框[3])) if a.shape[0] == 高 else q.crop(框); k = 62 + 分[n]
    for (x0, x1), (hx, hy) in zip(((0, k), (k, 124)), 挂点[n]): p = q.crop((x0, 0, x1, 86)); c = Image.new('RGBA', o.size); dx, dy = 位(n, hx, hy, 歪); c.paste(p, (x0 + dx, dy)); o.alpha_composite(c)
    return o
家 = dict(窑=窑, 望=望, 虫=虫, 壳=壳子)
def 接(q):
    """只靠角碰着的两格补一格，细腿细绳转歪了也边挨着边"""
    a = np.array(q); h = a[..., 3] > 0; A, B, C, D = h[:-1, :-1], h[:-1, 1:], h[1:, :-1], h[1:, 1:]
    for ys, xs, dy, dx, sy, sx in ((*np.where(A & D & ~B & ~C), 1, 0, 0, 0), (*np.where(B & C & ~A & ~D), 1, 1, 0, 1)): a[ys + dy, xs + dx] = a[ys + sy, xs + sx]
    return Image.fromarray(a)
剪 = lambda q: 接(Image.fromarray(q).crop((左 + 框[0], 上 + 框[1], 左 + 框[2], 上 + 框[3])))
def 整(n, 睁=.7, 相=0., 歪=0, 看=(0, .9), 甩=0., 缩=1., 红=0.):
    """整台，从后到前：吊的 → 眼 → 身"""
    if n == '甲': return 飞(睁, 相, 歪, 看, 缩, 红, 甩)
    o = 吊图(n, 甩, 歪); dx, dy = 位(n, 0, 0, 歪); e = 眼片(看, 缩, 红); c = Image.new('RGBA', o.size); c.paste(Image.fromarray(e).crop(框), (dx, dy)); o.alpha_composite(c); o.alpha_composite(剪(家[n](睁, 相, 歪))); return o
if __name__ == '__main__':
    c = sys.argv[1]
    if c == '眼皮':
        o = Image.new('RGB', (128 * 6, 90 * 4), (214, 150, 112))
        for j, n in enumerate(家):
            for i, z in enumerate((.84, .7, .55, .4, .06)): q = 整(n, z, i % 4 / 4, (-6, 0, 2, -2, 0)[i], (.9, .35) if i == 3 else (0, .9), (i - 2) * 4); o.paste(q, (128 * i + 2, 90 * j + 2), q)
            g = 整(n, .7).convert('LA').convert('RGBA'); o.paste(g, (128 * 5 + 2, 90 * j + 2), g)
        大(o, 3).save(试 / '眼皮.png')
    if c == '交':
        出.mkdir(exist_ok=True); J = dict(_说明='飞碟四只.py 交 生成，别手改。每只一个夹：机身（行 = 歪 -6…6，列 = 会动的那一样转到第几格）、眼皮（行同机身，列 = 睁 .84 .7 .55 .4 .06；壳那只的眼皮就是两半壳）、断线（11 列，甩 -10…10；劈成东西两半，歪的时候各挪各的）。格 124×86、灯心 (62,56) 和赶集路那只一样，眼用同一张 眼.png。眼位、吊的「位」= 歪第几行的时候挪几像素')
        for n in 家:
            d = 出 / n; d.mkdir(exist_ok=True)
            def 表(名, 行们):
                o = Image.new('RGBA', (124 * len(行们[0]), 86 * len(行们))); [o.paste(q, (124 * i, 86 * j)) for j, L in enumerate(行们) for i, q in enumerate(L)]; o.save(d / f'{名}.png')
            def 皮(z, w):
                a, b = 家[n](z, 0., w), 家[n](1., 0., w); o = a.copy(); o[~(a != b).any(-1)] = 0; return 剪(o)
            表('机身', [[剪(家[n](1., p / 4, w)) for p in range(4)] for w in 歪们]); 表('眼皮', [[皮(z, w) for z in 睁们[1:]] for w in 歪们]); 表('断线', [[吊图(n, k, 0) for k in range(-10, 11, 2)]])
            b = Image.open(d / '机身.png').crop((0, 258, 124, 344)); q = Image.open(d / '眼皮.png').crop((372, 258, 496, 344)); b.alpha_composite(q); b = np.array(b); h = b[..., 3] > 0; 帧 = []      # 早上在窝里，太阳从顶上爬下来的那层亮，照 街影/飞碟的窝.py
            for f in range(12): y, x = np.mgrid[0:86, 0:124]; 线 = 4 + f * 6.8 + 1.6 * np.sin(x * .28) + 1.1 * np.sin(x * .11 + 2); L = b[..., :3].mean(-1) / 255; v = np.floor(np.clip((线 - y) / 9, 0, 1) * 4) / 4 * (.35 + 1.1 * L); v = (v + (np.abs(y - 线) < 1.3) * .25 * (L > .12)) * h; 帧.append(np.dstack([v * 92, v * 58, v * 30, np.full_like(v, 255)]))
            Image.fromarray(np.hstack(帧).astype(np.uint8)).save(d / '晒.png')
            k = 62 + 分[n]; J[n] = dict(眼位=[位(n, 0, 0, w) for w in 歪们], 吊=[dict(从=x0, 宽=w_, 位=[位(n, *h, w) for w in 歪们]) for x0, w_, h in ((0, k, 挂点[n][0]), (k, 124 - k, 挂点[n][1]))])
        (出 / '四只.json').write_text(json.dumps(J, ensure_ascii=False))
    if c in ('剪影', '看'):
        L = [('甲', .7), ('窑', .7), ('望', .7), ('虫', .7), ('壳', .06), ('壳', .7)]; o = Image.new('RGB', (128 * 6, 90 * 2), (214, 150, 112))
        for j, w in enumerate((0, 4)):
            for i, (n, z) in enumerate(L):
                q = 整(n, z, j / 4, w, 甩=6 * j); b = np.array(q)
                if c == '剪影': b[b[..., 3] > 0, :3] = (28, 18, 20); q = Image.fromarray(b)
                o.paste(q, (128 * i + 2, 90 * j + 2), q)
        大(o, 4 if c == '看' and len(sys.argv) > 2 else 3 if c == '看' else 2).save(试 / f'{c}.png')
