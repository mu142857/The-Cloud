"""打磨第一轮：第 9 件（断头、悬着的柱子、水头直边）和第 2 件（地底下大片实土）。
在画好的成品上改：各块拼成整张，改完切回去，尺寸不变。改之前的图存在 art/sand_town/地面_新/打磨前/，每次都从那儿读，跑几遍都一样，想退就把那儿的拷回来。
走的线、碰撞一处不动：洞只往顶上抬，脚下不碰。
  磨土.py 镇|渠        改好写回 逆光/，再把同样的几张拷进 cloud_steam/art/newlook（拍屏读的是那边）
  磨土.py 退           全部退回打磨前"""
import shutil; from 镇 import *; from 新土 import *; import 新土; import 集桥; from 集桥 import L, STONE, timber, lift
import 埋物; from 埋物 import *; import 崖面
from PIL import ImageFilter
新土.FAULT[:] = []; LIT = CLOUD / 'art/sand_town/逆光'; OLD = CLOUD / 'art/sand_town/地面_新/打磨前'; GAME = CLOUD.parent / 'cloud_steam/art/newlook/areas'
镇块 = {'槐树下': ('sand_huaishu', 0, 0), **{f'陶瓦镇/{b}': (b, x, y) for b, x, y in (('sand_zhenxi', -1960, 0), ('sand_yaopo', 1440, -270), ('sand_tukeng', 3100, 220), ('sand_tu_zhong', 0, 540), ('sand_tu_dong', 1440, 680), ('sand_tu_xi', -1960, 680))}}
渠块 = {f'暗渠/sand_qu_{r}{i}': (f'sand_qu_{r}{i}', (i - 1) * 1200, 0 if r == 's' else 560) for r in 'sx' for i in (1, 2, 3, 4)}
class Whole:
    """几块拼成一整张。"""
    def __init__(s, blocks, layer, box):
        s.B = Board(box[0], box[1], box[2] - box[0], box[3] - box[1]); s.parts = []
        for d, (b, x, y) in blocks.items():
            f = LIT / d / f'{layer}.png'
            if not f.exists(): continue
            o = OLD / d / f'{layer}.png'
            if not o.exists(): o.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, o)
            a = np.array(Image.open(o).convert('RGBA')); s.parts.append((f, b, x - box[0], y - box[1], a)); s.B.a[y - box[1]:y - box[1] + a.shape[0], x - box[0]:x - box[0] + a.shape[1]] = a
        s.layer = layer; s.was = s.B.a.copy()
    def save(s):
        for f, b, x, y, a in s.parts:
            n = s.B.a[y:y + a.shape[0], x:x + a.shape[1]].copy(); n[n[..., 3] == 0] = 0; a = a.copy(); a[a[..., 3] == 0] = 0; now = np.array(Image.open(f).convert('RGBA')); now[now[..., 3] == 0] = 0; assert set(np.unique(n[..., 3])) <= {0, 255}
            if not np.array_equal(n, now): Image.fromarray(n).save(f); print('改了', f.relative_to(LIT), int((n != a).any(-1).sum()), '格和打磨前不一样')
            g = GAME / b / f.name
            if g.exists() and s.layer != '近岸': assert Image.open(g).size == Image.open(f).size, g; g.write_bytes(f.read_bytes())
def unbrick(B, x0, x1, top, y1, red=9.):
    """悬在实土里的砖拿掉：只抠砖，拿同一层土里旁边的像素补上。"""
    lab = KG.rgb2lab(B.a[..., :3]); o = B.a[..., 3] > 0; e_ = 12 * bn(B.X * .2, B.Y, 9, 13, 1409) + 4 * bn(B.X * .2, B.Y, 9, 5, 1410); q = o & (B.X > x0 + e_) & (B.X < x1 + e_) & (B.Y > top) & (B.Y < y1) & ((lab[..., 0] > .255) & (lab[..., 1] > .042) if red > 1 else lab[..., 1] > red); m = np.array(Image.fromarray(q.astype(np.uint8) * 255).filter(ImageFilter.MinFilter(3 if red > 1 else 1)).filter(ImageFilter.MaxFilter(15 if red > 1 else 7))) > 0; m &= o & (B.Y > top - 1)
    c0, c1 = int(x0 - 40 - B.x0), int(x1 + 60 - B.x0); med = np.zeros((B.h, 4), np.uint8); has = np.zeros(B.h, bool)
    for r in np.nonzero(m.any(1))[0]:
        for w in range(r - 8, r + 9):
            k = (o & ~m)[w, c0:c1]
            if k.sum() > 30 and not has[w]: v, n = np.unique(B.a[w, c0:c1][k], axis=0, return_counts=True); med[w] = v[n.argmax()]; has[w] = True      # 这一行土里最多的那个颜色
    jj, ii = np.nonzero(m); w = np.clip(np.round(jj + 5 * bn(B.X, B.Y, 46, 7, 1407)[m]).astype(int), 0, B.h - 1); g = has[w]; B.a[jj[g], ii[g]] = med[w[g]]
# ================================================================ 镇子
def town():
    box = (-1960, -270, 4040, 780); M, C = Whole(镇块, 'main', box), Whole(镇块, 'cliff', box); B, K = M.B, C.B; X, Y = B.X, B.Y; xs = B.xs
    # —— 第 9 件
    slope(B, X, Y, xs, K)
    # 平街到窑坡：街面那层晒硬的壳顺着坡往上收薄，不再竖着断
    g = np.round(surf(xs)).astype(int); src = B.a.copy(); i0 = 1770 + 1960
    for i in range(i0 - 1, i0 + 96):
        k = (i - i0) / 96; s = 2 * i0 - i - 3; th = 21 * (1 - k) ** .75 + 2.4 * wave(np.array(float(xs[i])), 13, 1401) + 1.3 * wave(np.array(float(xs[i])), 5, 1402)
        for d in range(5, int(th)): B.a[g[i] + d - B.y0, i] = src[g[s] + d - B.y0, s]
    # 地窖和土洞的木柱：落到地上，脚下垫一块扁石头
    F = np.round(cavef(xs)).astype(int)
    for x in (598, 760, 969, 1122, 1450, 1955, 2137, 2563, 2806, 3052, 3236):
        i = x + 1960; r = F[i] - K.y0; ref = KG.rgb2lab(K.a[r - 12, i - 14:i + 15, :3].astype(np.uint8))[:, 0]; c = np.nonzero(ref < (.30 if x in (2137, 2806, 3236) else .235))[0]; c = c[np.abs(c - 14) < 8]
        if not len(c): print('没找到柱子', x); continue
        a, b = c.min() + i - 14, c.max() + i - 14
        if b - a > 14: print('柱子太宽', x, b - a); continue
        for y in range(r - 11, r + 2): K.a[y, a:b + 1] = K.a[r - 12 - (y - r + 11) % 5, a:b + 1]
        q = (np.abs(X - (a + b) / 2 + 1960) < (b - a) / 2 + 4) & (Y >= F[None] - 3) & (Y < F[None] + 1) & ~((np.abs(X - (a + b) / 2 + 1960) > (b - a) / 2 + 2) & (Y == F[None] - 3)); L(K, q, .235 + .035 * (Y == F[None] - 3), EARTH, 0)
    # —— 第 2 件：洞抬高
    unbrick(B, 1614, 1782, g[None] + 21, 474)
    unbrick(B, 1650, 1800, np.maximum(g[None] + 21, 427), 462, .0515)      # 剩下的几粒砖渣
    G1, G2, G3 = (1670, 552), (2360, 598), (2716, 613)      # 三盏灯
    hole, r0 = dig(M, C, (prof([1612, 1640, 1690, 1730, 1768, 1792], [0, 26, 42, 54, 34, 0]), prof([2182, 2200, 2240, 2292, 2346, 2374, 2384, 2430, 2486, 2520], [0, 24, 58, 78, 74, 64, 30, 27, 13, 0]), lean(2662, 86, 88, .62)), cavef, 1500, 3000, .245, (G1, G2, G3)); ok = (hole | grow(hole, 9) & (B.a[..., 3] == 0)) & (K.a[..., 3] > 0); air = B.a[..., 3] == 0; ty = lambda x: float(B.Y[np.argmax(hole[:, x + 1960]), 0])
    mouth(K, ok, 2254, 541, 40, 36, 1340, G2); mouth(K, ok, 2672, 546, 30, 27, 1350, G3); prop(K, 2306, ty(2306) + 1, float(cavef(2306)) + 1, 1361); prop(K, 2412, 590, float(cavef(2412)) + 1, 1365, snap=True)
    for x in (2346, 2362): q = (np.abs(X - x - .7 * wave(Y, 40, x)) < .8) & (Y > ty(x)) & (Y < 549); L(K, q, .36, WOOD, 0)      # 吊灯那根横木，拿两根绳子接到新的洞顶上
    for x, y, w, h, sd in ((2494, 612, 44, 30, 1371), (2468, 618, 26, 18, 1373), (2520, 620, 30, 17, 1375), (2446, 622, 14, 9, 1377)): rock(K, air & (Y < np.round(cavef(xs))[None]), x, y, w, h, sd, G2, .30, 1.1, 2, False, .2, False)      # 右半边塌下来的，堆在墙根
    # —— 第 2 件：实土里埋大东西。一屏只留一样好的
    solid = erode(B.a[..., 3] > 0, 6); solid &= Y > surf(xs)[None] + 26
    q = (B.a[..., 3] > 0) & (X > -470) & (X < 3300) & (Y > surf(xs)[None] + 16); lift(B, q, .218, .35)
    wall(B, solid, 2836, 2962, 440, 512, 1420, G3); wall(B, solid, 40, 164, 542, 598, 1430); wall(B, solid, 1090, 1210, 540, 596, 1440)
    hang = solid | (hole | B.a[..., 3] > 0) & (Y > 440) & (Y < 580)      # 两块从洞顶探出来半截的
    for x, y, w, h, sd, g, c, t, f in ((2326, 318, 108, 60, 1501, None, solid, -.35, 1), (2152, 492, 118, 62, 1503, G2, hang, .30, -1), (2566, 530, 74, 66, 1507, G2, hang, -.5, 1), (846, 578, 128, 46, 1517, None, solid, .12, -1), (-44, 598, 104, 44, 1533, None, solid, -.2, 1)): rock(B, c, x, y, w, h, sd, g, tilt=t, flip=f)
    cell(B, solid, 640, 592, 132, 42, 1541); cell(B, solid, 2740, 694, 124, 44, 1551, G3)
    for x, d, a, n, w, sd, kd in ((1716, 20, 1.75, 46, 5, 1391, 2), (1731, 12, 1.35, 22, 3, 1393, 0), (1764, 16, 1.8, 31, 4, 1395, 1)): root(B, solid | (B.a[..., 3] > 0) & (Y > 440), x, float(B.Y[np.argmax(hole[:, x + 1960]), 0]) - d, a, n, w, sd, .285, kd, K, air)      # 窑坡底下那个洞：顶上垂着根
    root(B, solid, 1962, 392, 1.35, 46, 8, 1581)
    # —— 第 3 件：晒场往东那面崖
    崖面.west(K); 崖面.east(K); 崖面.pit(K)
    unbrick(B, 2526, 2662, 0 * xs[None] + 198, 242)      # 第 10 件：窑坡尽头土里悬着的砖
    # —— 第一轮的尾巴：街面白边、镇42 的白带子
    崖面.street(B, np.round(surf(xs)).astype(int)); 崖面.shaft(B, K)
    M.save(); C.save()
def rock1(B, clip, cx, cy, w, h, seed, l=.268, tilt=0., cut=3, lay=False, lip=0, sink=True):
    """一块大石头，上半截露得清楚，下半截慢慢化进土里。cut：削几个角；lay：一层一层的（硬土层顶出来的一截）。"""
    r_ = max(w, h) * .8 + 12; B, clip = win(B, clip, cx - r_, cy - r_, cx + r_, cy + r_); X, Y = B.X - cx, B.Y - cy; u = X * math.cos(tilt) + Y * math.sin(tilt); v = -X * math.sin(tilt) + Y * math.cos(tilt); r = np.random.default_rng(seed); a, b = w / 2, h / 2; d = (np.abs(u / a) ** 2.5 + np.abs(v / b) ** 2.2) ** .42 + .15 * bn(B.X, B.Y, 34, 23, seed) + .06 * bn(B.X, B.Y, 9, 7, seed + 1)
    for q in range(cut): t = r.uniform(-3.1, .1); d = np.maximum(d, (u / a * math.cos(t) + v / b * math.sin(t)) * r.uniform(1.05, 1.5))
    m = (d < 1) & clip; top = -b * (.25 + .30 * wave(u, w * .5, seed + 2) + .07 * wave(u, 9, seed + 3)); side = u > r.uniform(-.4, .4) * a + r.uniform(-.2, .7) * v + 5 * wave(v, 19, seed + 4)
    q = l + .040 * (v < top) - .030 * (side & (v >= top)) + .012 * (bn(B.X, B.Y, 31, 8, seed + 5) > .3)
    if lay: k = np.floor((v + 2 * wave(u, 40, seed + 6)) / 11); q = l + .026 * (np.mod(v + 2 * wave(u, 40, seed + 6), 11) < 3) + (cellrand(k, 1, seed) - .5) * .035 - .020 * side
    c = r.uniform(-.5, .5) * a; sl = r.uniform(-.7, .7); q = q - .035 * ((np.abs(u - c - sl * v - 3 * wave(v, 17, seed + 7)) < .75) & (v > top + 2) & (v < b * r.uniform(.2, .7)))
    f = np.clip((v / b - .05 + .35 * bn(B.X, B.Y, 24, 8, seed + 8)) / .75, 0, 1); f = np.floor(f * 4) / 4 * (B.a[..., 3] > 0) * sink; g = m & (f < .75); soil = KG.rgb2lab(B.a[..., :3])[..., 0]
    if not g.any(): return m
    q = q + (np.minimum(soil, q) - q) * f; dim(B, clip & ~m & np.roll(m, 3, 0) & (f < .75), .012); L(B, g, q, EARTH, 1)
    if lip: L(B, m & ~np.roll(m, 1, 0) & (bn(B.X, 0 * B.Y, 9, 9, seed + 5) > -.1), l + lip, EARTH, 0)
    return m
def slope(B, X, Y, xs, K):
    """桥西头下沟的坡：走的线不动，坡面不再是尺子画的。白边断成几截，中间露出几块石头；这条坡章鱼能走，边一格不动，后头那层（崖）贴着坡放几块滚下来的石头，把直线打断。"""
    o = B.a[..., 3] > 0; q = (X > -486) & (X < -352) & (Y > 398) & (Y < 566)
    ed = o & q & ~(np.roll(o, -1, 1) & np.roll(o, -2, 1) & np.roll(o, 1, 0) & np.roll(o, 2, 0)); lab = KG.rgb2lab(B.a[..., :3]); hot = ed & (lab[..., 0] > .52); keep = bn(X + Y, 0 * Y, 17, 9, 1601) > .32; L(B, hot & ~keep, .40 + .03 * bn(X, Y, 7, 7, 1602), STONE, 0); L(B, hot & keep, .74, STONE, 0)
    o2 = o
    cl = o2 & q | o2 & (X > -560) & (X <= -486) & (Y > 414)
    for cx, cy, w, h, s, l in ((-482, 446, 62, 42, 1611, .30), (-424, 500, 42, 30, 1613, .30), (-446, 548, 70, 34, 1615, .275), (-398, 540, 30, 22, 1617, .31)):
        rock1(B, cl, cx, cy, w, h, s, l, .25, lip=.12)
    back = ~o & (K.a[..., 3] > 0) & (X > -486) & (X < -300)
    for x, w, h, sd in ((-458, 19, 15, 1631), (-446, 11, 8, 1633), (-419, 24, 20, 1635), (-403, 13, 10, 1637), (-392, 9, 7, 1639), (-375, 17, 11, 1641)): i = int(x + 1960); y = B.y0 + int(np.argmax(o[668:, i])) + 668; rock1(K, back, x + 4, y - 2, w * 1.5, h * 1.5, sd, .315, .6, lip=.24, sink=False)
# ================================================================ 暗渠（坐标 = 暗渠.json）
def canal():
    from 渠形 import MAIN, OLDF, JIAO, CHA, at
    box = (0, 0, 4800, 1120); M, C, N = (Whole(渠块, n, box) for n in ('main', 'cliff', '近岸')); B, K = M.B, C.B; X, Y = B.X, B.Y; xs = B.xs; fl = lambda x: at(OLDF, x)
    hole, r0 = dig(M, C, (prof([1576, 1596, 1636, 1676, 1690, 1726, 1760], [0, 24, 44, 40, 16, 11, 0]), lean(2134, 92, 58, -.9), prof([2454, 2486, 2520, 2562, 2606, 2650, 2690, 2718], [0, 13, 17, 44, 38, 14, 18, 0])), fl, 1530, 2790, .235, ((1822, 575), (2700, 575)), near=True); air = B.a[..., 3] == 0
    solid = erode(B.a[..., 3] > 0, 6) & (Y > 470); lift(B, (B.a[..., 3] > 0) & (Y > 470), .218, .35)
    wall(B, solid, 2700, 2790, 476, 536, 1760); wall(B, solid, 1540, 1660, 1010, 1060, 1750)
    for x, y, w, h, sd, t, f in ((1964, 512, 126, 60, 1801, .25, 1), (2372, 520, 112, 74, 1805, -.4, -1), (3390, 966, 136, 80, 1823, .4, 1), (1440, 1036, 110, 44, 1817, -.12, 1), (3080, 1010, 140, 48, 1825, .1, -1)): rock(B, solid, x, y, w, h, sd, tilt=t, flip=f)
    for x, n, sd in ((2568, 34, 1841), (2592, 26, 1843)): root(B, solid | (B.a[..., 3] > 0) & (Y > 470), x, float(r0[x]) - 70, 1.5, n, 5, sd, .272, 1, K, air)
    unbrick(B, 2915, 3075, 0 * B.xs[None] + 578, 668, .0585)      # 第 10 件：斜着悬在土里的一片砖
    # 水头：一道塌下来的土石坡，斜着没进水里，盖住直边和黑缺口
    P = N.B
    for x, s, k in ((1744, -1, 1901), (1984, 1, 1911), (3290, -1, 1921), (4010, 1, 1931)):
        y0 = float(at(MAIN, x)) + 8; u = s * (X - x); t = y0 + 2 + 44 * np.clip((u - 15) / 46, 0, 1) ** .9 + 3 * wave(X, 17, k) + 1.4 * wave(X, 5, k + 1); m = (u > -9) & (u < 72) & (Y > np.maximum(t, y0 + 1)) & (Y < y0 + 47 + 2 * wave(X, 21, k + 2)); d = Y - t; L(P, m, .245 + .022 * (bn(X, Y, 17, 8, k + 3) > .1) - .02 * (d > 16), STONE, 1); L(P, m & (d < 1.6), .335, STONE, 0)
        r = np.random.default_rng(k)
        for q in range(5): cx = x + s * r.uniform(6, 56); w = r.uniform(12, 24); cy = y0 + 4 + 44 * min(1, max(0, abs(cx - x) - 15) / 46) ** .9; rock1(P, (Y > y0 + 1) & (Y < y0 + 49) & (s * (X - x) > -8), cx, cy + 3, w, w * .62, k + 20 + 3 * q, .30)
        wet = (P.a[..., 3] > 0) & (np.abs(X - x) < 60) & (Y > y0 + 30 - 0 * X) & (d < 5) & (u > 26); L(P, wet & (d >= 0) & (d < 1), .40, STONE, 0)
    崖面.well(B, K)
    M.save(); C.save(); N.save(); jing(N)
def jing(N):                                            # 近岸在游戏里是裁紧的小图：框没变就直接换；变了要让 sand-build 重跑 jing_make.py
    G = CLOUD.parent / 'cloud_steam/art/jing/新/渠'
    for f, b, x, y, a in N.parts:
        g = G / f'近岸_{b[8:]}.png'; im = Image.open(f).convert('RGBA'); c = im.crop(im.getbbox())
        if not g.exists(): print('没有', g.name); continue
        if c.size == Image.open(g).size and im.getbbox() == Image.fromarray(a).getbbox(): c.save(g)
        else: print('框变了，要重跑 jing_make：', g.name, Image.open(g).size, c.size)
if __name__ == '__main__':
    A = sys.argv[1:]
    if '镇' in A: town()
    if '渠' in A: canal()
    if '退' in A:
        for o in OLD.rglob('*.png'): f = LIT / o.relative_to(OLD); f.write_bytes(o.read_bytes()); b = {**镇块, **渠块}[str(o.parent.relative_to(OLD))][0]; g = GAME / b / o.name; g.exists() and g.write_bytes(o.read_bytes())
