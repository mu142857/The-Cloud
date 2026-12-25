"""打磨第一轮：第 9 件（断头、悬着的柱子、水头直边）和第 2 件（地底下大片实土）。
在画好的成品上改：各块拼成整张，改完切回去，尺寸不变。改之前的图存在 art/sand_town/地面_新/打磨前/，每次都从那儿读，跑几遍都一样，想退就把那儿的拷回来。
走的线、碰撞一处不动：洞只往顶上抬，脚下不碰。
  磨土.py 镇|渠|赶     改好写回 逆光/。后面加 进游戏，再把同样的几张拷进 cloud_steam/art/newlook（拍屏读的是那边）；近岸 的框变了要重跑 jing_make.py
  跑完要接着跑 ../小东西/补地面.py，不然 sand-things 改的两处会被盖掉
  磨土.py 退           全部退回打磨前"""
import shutil; from 镇 import *; from 新土 import *; import 新土; import 集桥; from 集桥 import L, STONE, timber, lift
import 埋物; from 埋物 import *; import 崖面, 崖石, 旧物, 水边; from 旧物 import 埋
from PIL import ImageFilter
新土.FAULT[:] = []; LIT = CLOUD / 'art/sand_town/逆光'; OLD = CLOUD / 'art/sand_town/地面_新/打磨前'; GAME = CLOUD.parent / 'cloud_steam/art/newlook/areas'; 进 = '进游戏' in sys.argv      # 默认只写 云/，要顺手拷进 cloud_steam 才加这个字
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
            if 进 and g.exists() and s.layer != '近岸': assert Image.open(g).size == Image.open(f).size, g; g.write_bytes(f.read_bytes())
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
    崖石.干沟(K); slope(B, X, Y, xs, K)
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
    hole, r0 = dig(M, C, (prof([1612, 1640, 1690, 1730, 1768, 1792], [0, 26, 42, 54, 34, 0]), prof([2182, 2200, 2240, 2292, 2346, 2374, 2384, 2430, 2486, 2520], [0, 24, 58, 78, 74, 64, 30, 27, 13, 0]), prof([2588, 2604, 2630, 2660, 2686, 2712, 2734, 2752], [0, 26, 58, 70, 60, 66, 30, 0])), cavef, 1500, 3000, .245, (G1, G2, G3)); ok = (hole | grow(hole, 9) & (B.a[..., 3] == 0)) & (K.a[..., 3] > 0); air = B.a[..., 3] == 0; ty = lambda x: float(B.Y[np.argmax(hole[:, x + 1960]), 0])
    mouth(K, ok, 2254, 541, 40, 36, 1340, G2); prop(K, 2306, ty(2306) + 1, float(cavef(2306)) + 1, 1361); prop(K, 2412, 590, float(cavef(2412)) + 1, 1365, snap=True)
    for x in (2346, 2362): q = (np.abs(X - x - .7 * wave(Y, 40, x)) < .8) & (Y > ty(x)) & (Y < 549); L(K, q, .36, WOOD, 0)      # 吊灯那根横木，拿两根绳子接到新的洞顶上
    for x, y, w, h, sd in ((2494, 612, 44, 30, 1371), (2468, 618, 26, 18, 1373), (2520, 620, 30, 17, 1375), (2446, 622, 14, 9, 1377)): rock(K, air & (Y < np.round(cavef(xs))[None]), x, y, w, h, sd, G2, .30, 1.1, 2, False, .2, False)      # 右半边塌下来的，堆在墙根
    # —— 第 2 件：实土里埋大东西。一屏只留一样好的
    solid = erode(B.a[..., 3] > 0, 6); solid &= Y > surf(xs)[None] + 26
    q = (B.a[..., 3] > 0) & (X > -470) & (X < 3300) & (Y > surf(xs)[None] + 16); lift(B, q, .218, .35)
    wall(B, solid, 2836, 2962, 440, 512, 1420, G3); wall(B, solid, 1090, 1210, 540, 596, 1440)
    hang = solid | (hole | B.a[..., 3] > 0) & (Y > 440) & (Y < 580)      # 两块从洞顶探出来半截的
    for x, y, w, h, sd, g, c, t, f in ((2326, 318, 108, 60, 1501, None, solid, -.35, 1), (846, 578, 128, 46, 1517, None, solid, .12, -1), (-44, 598, 104, 44, 1533, None, solid, -.2, 1)): rock(B, c, x, y, w, h, sd, g, tilt=t, flip=f)
    cell(B, solid, 640, 592, 132, 42, 1541)
    unbrick(B, 2526, 2662, 0 * xs[None] + 198, 242)      # 第 10 件：窑坡尽头土里悬着的砖
    # 打磨第二轮第 3 件：一个地方埋一样，看得出是什么
    below = (B.a[..., 3] > 0) & (Y > surf(xs)[None] + 20)
    for f, x, y, sd, t, e, k in ((旧物.缸, 2430, 204, 5101, -.80, .12, .82), (旧物.碗摞, 2606, 218, 5103, .12, .05, 1.), (旧物.烟囱, 1938, 368, 5105, -.24, .45, 1.), (旧物.船, 206, 570, 5107, -.06, .18, .92), (旧物.锚, 2640, 680, 5109, 1.15, .12, 1.), (旧物.车, 3640, 684, 5111, .10, .08, 1.)): 实 = f in (旧物.船, 旧物.锚, 旧物.车); 埋(B, below, f, x, y, sd, t, e, scale=k, up=.050 if 实 else .028, sink=.03, 实=1. if 实 else 0.)
    埋(B, hang, 旧物.箱, 2560, 528, 5113, -.32, .30, scale=1.1, up=.03); rock1(B, hang, 2156, 500, 150, 44, 5115, .285, .10, 2, True, .03)      # 洞顶上：半只木箱、一条硬土层
    root(B, solid, 1962, 392, 1.35, 46, 8, 1581)
    # —— 第 3 件：晒场往东那面崖
    oo = K.a[..., 3] > 0; 崖面.west(K); 崖面.east(K); __import__('土层').痕(K, oo); 崖面.pit(K)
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
    # 第三轮：顺着坡那条「白线加黑边」的镶边整条换成坡身的土，只动颜色
    ln_ = np.interp(xs, [-460, -360], [400, 550])[None]; dl_ = Y - ln_; band = o & (X > -466) & (X < -352) & (dl_ > -8) & (dl_ < 15 + 5 * bn(X, Y, 13, 9, 1604)) & (Y > 403) & (Y < 548); t_ = bn(X, Y, 27, 11, 1605); L(B, band, .268 + .020 * (t_ > .2) - .022 * (t_ < -.25), EARTH, 1)
    o2 = o
    cl = o2 & q | o2 & (X > -560) & (X <= -486) & (Y > 414)
    # 坡身：三块大石头露在土里；坡背后贴着坡堆的塌石有大有小，边线让它们一截一截打断
    for x, yb, w, h, sd, f in ((-470, 486, 84, 46, 1611, 1), (-424, 548, 74, 50, 1613, -1), (-506, 566, 70, 40, 1615, 1)): 崖石.块(B, cl, x, yb, w, h, sd, .285, .55, EARTH, f)
    # 第三轮：亮边整条去掉，坡后头堆一整堆塌下来的土和石头，和坡身一个颜色。看得见的边是石堆的轮廓，走的线藏在同一块颜色里
    xi = xs; back = ~o & (K.a[..., 3] > 0) & (X > -520) & (X < -316)
    hh = np.interp(xi, [-470, -458, -440, -424, -408, -392, -374, -360, -344, -326], [0, 12, 34, 25, 47, 40, 25, 31, 15, 0]) + 3.5 * wave(xi, 11, 1651) + 1.5 * wave(xi, 4, 1652); line_ = np.interp(xi, [-460, -360, -316], [400, 550, 551]); d = Y - (line_ - hh)[None]; heap = back & (d >= 0) & (Y > 404) & (Y < 556) & (xi > -470) & (xi < -326); q2 = bn(X, Y, 34, 15, 1653); L(K, heap, .275 + .022 * (q2 > .2) - .018 * (q2 < -.3) + .09 * (d < 1.6) * (bn(X, 0 * Y, 9, 9, 1654) > -.2), EARTH, 1)
    for x, up_, w, h, sd, f, l_ in ((-446, 8, 38, 30, 1631, 1, .335), (-402, 22, 46, 36, 1635, -1, .345), (-424, 2, 30, 22, 1633, 1, .30), (-384, 4, 40, 27, 1637, 1, .315), (-362, 10, 32, 25, 1639, -1, .340), (-344, 0, 24, 16, 1641, 1, .315), (-412, -6, 24, 16, 1643, -1, .285), (-372, -8, 26, 15, 1645, 1, .29)): 崖石.块(K, back & (Y < 556), x, float(np.interp(x, [-460, -360, -316], [400, 550, 551])) - up_ + 6, w, h, sd, l_, .95, EARTH, f)
# ================================================================ 暗渠（坐标 = 暗渠.json）
def canal():
    from 渠形 import MAIN, OLDF, JIAO, CHA, at
    box = (0, 0, 4800, 1120); M, C, N = (Whole(渠块, n, box) for n in ('main', 'cliff', '近岸')); B, K = M.B, C.B; X, Y = B.X, B.Y; xs = B.xs; fl = lambda x: at(OLDF, x)
    hole, r0 = dig(M, C, (prof([1576, 1596, 1636, 1676, 1690, 1726, 1760], [0, 24, 44, 40, 16, 11, 0]), prof([2040, 2058, 2090, 2120, 2150, 2190, 2216, 2240], [0, 22, 46, 38, 52, 34, 16, 0]), prof([2454, 2486, 2520, 2562, 2606, 2650, 2690, 2718], [0, 13, 17, 44, 38, 14, 18, 0])), fl, 1530, 2790, .235, ((1822, 575), (2700, 575)), near=True); air = B.a[..., 3] == 0
    solid = erode(B.a[..., 3] > 0, 6) & (Y > 470); lift(B, (B.a[..., 3] > 0) & (Y > 470), .218, .35)
    wall(B, solid, 2700, 2790, 476, 536, 1760); rock1(B, solid, 1956, 506, 170, 46, 1801, .285, -.10, 2, True, .03); rock1(B, solid, 2384, 520, 96, 58, 1805, .285, .22, 4, False, .03)
    for f, x, y, sd, t, e, k in ((旧物.陶管, 1590, 694, 5201, .10, .30, .92), (旧物.贝, 1196, 1008, 5203, -.42, .25, .95), (旧物.水车, 1650, 1040, 5205, .05, .25, .84)): 埋(B, solid | (B.a[..., 3] > 0) & (Y > 640) & (Y < 760), f, x, y, sd, t, e, scale=k, up=.018)
    for x, y, w, h, sd, t, f in ((3390, 966, 136, 80, 1823, .4, 1), (1440, 1036, 110, 44, 1817, -.12, 1), (3080, 1010, 140, 48, 1825, .1, -1)): rock(B, solid, x, y, w, h, sd, tilt=t, flip=f)
    for x, n, sd in ((2568, 34, 1841), (2592, 26, 1843)): root(B, solid | (B.a[..., 3] > 0) & (Y > 470), x, float(r0[x]) - 70, 1.5, n, 5, sd, .272, 1, K, air)
    unbrick(B, 2915, 3075, 0 * B.xs[None] + 578, 668, .0585)      # 第 10 件：斜着悬在土里的一片砖
    # 水头：一道塌下来的土石坡，斜着没进水里，盖住直边和黑缺口
    P = N.B
    P.主 = B.a[..., 3] > 0; 水边.画(P, lambda x: at(MAIN, x))
    崖面.well(B, K)
    M.save(); C.save(); N.save(); 进 and jing(N)
def jing(N):                                            # 近岸在游戏里是裁紧的小图：框没变就直接换；变了要让 sand-build 重跑 jing_make.py
    G = CLOUD.parent / 'cloud_steam/art/jing/新/渠'
    for f, b, x, y, a in N.parts:
        g = G / f'近岸_{b[8:]}.png'; im = Image.open(f).convert('RGBA'); c = im.crop(im.getbbox())
        if not g.exists(): print('没有', g.name); continue
        if c.size == Image.open(g).size and im.getbbox() == Image.fromarray(a).getbbox(): c.save(g)
        else: print('框变了，要重跑 jing_make：', g.name, Image.open(g).size, c.size)
def road():
    """赶集路东头屏底那团像黑毛山的坑口：抹平，接着西边同几层土折过去，土色和集市那头也接得上。走的线、路面那几层不动。"""
    f = LIT / '陶瓦镇/sand_ganji/main.png'; o = OLD / '陶瓦镇/sand_ganji/main.png'
    if not o.exists(): o.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, o)
    a = np.array(Image.open(o).convert('RGBA')); h, w = a.shape[:2]; Y, X = np.mgrid[0:h, 0:w].astype(float); top = np.argmax(a[..., 3] > 0, 0); out = a.copy(); x0 = 948
    m = (a[..., 3] > 0) & (X >= x0 + 6 * bn(X * .2, Y, 9, 13, 5301) + 3 * bn(X * .2, Y, 9, 5, 5302)); d = Y - top[None]; m &= d > 9 + 3 * bn(X, 0 * Y, 23, 9, 5303) + 1.5 * bn(X, 0 * Y, 7, 9, 5304); jj, ii = np.nonzero(m); si = 2 * x0 - ii; si = np.where(si < 770, 1540 - si, si); sj = np.clip(top[si] + d[m] + 3 * wave(X[m], 61, 5305), 0, h - 1).astype(int); sj = np.maximum(sj, top[si]); out[jj, ii] = a[sj, si]; assert (out[..., 3] == a[..., 3]).all(); Image.fromarray(out).save(f); print('改了 sand_ganji/main.png', int((out != a).any(-1).sum()))
    if 进: (GAME / 'sand_ganji/main.png').write_bytes(f.read_bytes())
def 赶土():
    """赶集路底下，从土坑东边那条阶梯（镇 3650）一直到 5240：换成和集市、桥头同一套土层，走过去没有接缝。路面的沙、阶梯、破车、草不动；沙和土的分界照旧。先跑 赶，再跑这个。
    坐标换成集市的（x + 1960，y + 460），土层、大面都和 桥石.崖面 用同一把尺。"""
    import 土层, 桥石; P = {'陶瓦镇/sand_tukeng': (3100, 220), '陶瓦镇/sand_ganji': (4040, 40)}; x0, y0, x1, y1 = 3520, 380, 5240, 780; C = np.zeros((y1 - y0, x1 - x0, 4), np.uint8); im = {}
    for k, (px, py) in P.items():
        f = LIT / k / 'main.png'; o = OLD.parent / '赶土前' / k / 'main.png' if 'tukeng' in k else f
        if not o.exists(): o.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, o)
        a = np.array(Image.open(o).convert('RGBA')); im[k] = (f, a, px, py); h, w = a.shape[:2]; X0, Y0_, X1, Y1_ = max(px, x0), max(py, y0), min(px + w, x1), min(py + h, y1); C[Y0_ - y0:Y1_ - y0, X0 - x0:X1 - x0] = a[Y0_ - py:Y1_ - py, X0 - px:X1 - px]
    B = Board(x0 + 1960, y0 + 460, x1 - x0, y1 - y0); B.a[...] = C; X, Y = B.X, B.Y; xt = X - 1960; ok = C[..., 3] > 0; lab = KG.rgb2lab(C[..., :3]); top = np.where(ok.any(0), np.argmax(ok, 0), 0); d = Y - B.y0 - top[None]
    from PIL import ImageFilter; g = np.array(Image.fromarray(np.clip(lab[..., 0] * 255, 0, 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(9)).filter(ImageFilter.GaussianBlur(3))) / 255.
    # 沙到哪儿为止：从底下往上数，一直是暗的就是土；再顺着横里磨一磨
    dark = (g < .33) | ~ok; low = np.minimum.accumulate(dark[::-1], 0)[::-1]; lip = np.argmax(low, 0) - top; 坑 = (B.xs - 1960 > 4082) & (B.xs - 1960 < 4322); first = np.argmax((lab[..., 0] < .27) & (d > 7), 0) - top; lip = np.where(坑, np.minimum(lip, first), lip); lip = np.clip(lip, np.where(坑, 7, 16), 58).astype(float); raw = lip.copy(); k_ = np.ones(31) / 31; lip = np.convolve(np.pad(lip, 15, 'edge'), k_, 'valid') + 4 * wave(B.xs, 41, 5801) + 2 * wave(B.xs, 13, 5802) + 1.2 * wave(B.xs, 5, 5803); n_ = len(raw); lo_ = np.array([raw[max(0, i - 11):i + 12].min() for i in range(n_)]); lo_ = np.convolve(np.pad(lo_, 12, 'edge'), np.ones(25) / 25, 'valid') + 1.6 * wave(B.xs, 23, 5804) + .8 * wave(B.xs, 7, 5805); bl = np.clip(np.minimum(B.xs - 6030, 6294 - B.xs) / 24, 0, 1); lip = lip * (1 - bl) + np.minimum(lo_, lip) * bl
    b5 = np.clip((B.xs - 7100) / 92., 0, 1) ** 1.3; lip = lip * (1 - b5) + np.minimum(lip, 51 + 1.5 * wave(B.xs, 13, 5802)) * b5      # 5240 那头，沙的下沿顺到集市那边的高低
    # 阶梯：砖和踏步是暖的亮的，让开；阶梯背后那条影子留着
    石 = ok & ((lab[..., 0] > .335) | (lab[..., 1] > .062) & (lab[..., 0] > .30)) & (xt < 3800); near = np.array(Image.fromarray((石 * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(7))) > 0; 埋到 = 706 + 2 * wave(X, 19, 5806) + 1.5 * wave(X, 7, 5807) - .05 * (xt - 3620); 车 = ok & (xt > 3592) & (xt < 3746) & (Y - 460 > np.where(xt > 3684, 655, 648)) & (Y - 460 < 埋到) & (lab[..., 0] > .322); near |= np.array(Image.fromarray((车 * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) > 0; 坡 = np.interp(Y - 460, [400, 640, 652, 760], [3770, 3650, 3600, 3540]); m = ok & (d > lip[None]) & (xt > 坡 + 3) & ~(near & ((xt < 坡 + 16) | (Y - 460 > np.where(xt > 3684, 652, 640)) & (Y - 460 < 埋到) & (xt < 3746)))
    o, w, dd = 土层.错(X - 7900, Y - 780, 6150); base = .272 - .03 * np.exp(-np.maximum(d - lip[None], 0) / 7.) + 桥石.大面(X, Y, o, w, dd, 1) * .85 + (lambda t: np.where(t < 0, .55 * t, -.35 * t))(土层.层(X - 7900, Y - 780, 6150)[0]); keep = B.a.copy(); 崖石.rocks(B, m, base, (), .9, .040, 土='桥')
    q = KG.rgb2lab(B.a[m][:, :3]); q[:, 1] += (.052 - q[:, 1]) * .77; q[:, 2] += (.029 - q[:, 2]) * .77; q[:, 0] = np.maximum(桥石.P_(q[:, 0]), .22); B.a[m, :3] = KG.lab2rgb(q); e = m & ~np.roll(m, 1, 0) & (xt > 3790); 崖石.调(B, e & (bn(X, Y, 13, 9, 5671) > -.2), .040); 唇 = m & (xt > 3588) & (xt < 3664) & (Y - 460 >= 埋到) & (Y - 460 < 埋到 + 2); 崖石.调(B, 唇, .030); 崖石.调(B, m & (xt > 3588) & (xt < 3664) & (Y - 460 >= 埋到 + 2) & (Y - 460 < 埋到 + 6), -.022); up = ok & ~m & np.roll(m, -3, 0) & (d > 12) & (xt > 3790); dim(B, up, .03)
    # 5240 路面那层沙：集市的沙照着土层一条条伸过来
    S = np.concatenate([np.array(Image.open(LIT / f'集市/sand_ji_{t}/main.png').convert('RGBA')) for t in ('s1', 'x1')], 0)[:, :220]; tb = np.argmax(S[..., 3] > 0, 0); u = 7199 - X; di = d.astype(int); L_ = 70 + 7 * (土层.错(X - 40., d * 2.2, 6190)[0]) + 30 * bn(X * .3, d * 1., 60, 10, 6191); z = ok & ~m & (d > 5 + .07 * u + 1.5 * wave(X, 17, 6192)) & (u >= 0) & (u < np.clip(L_, 12, 210)); jj, ii = np.nonzero(z); uu = u[jj, ii].astype(int); B.a[jj, ii] = S[np.minimum(tb[uu] + di[jj, ii], S.shape[0] - 1), uu]
    平 = lambda x, y: 土层.檐(x - 7900, y - 780, 6150) + 780
    土层.草根(B, m, ((5846, 918, 6, 5811), (6668, 900, 6, 5815), (7050, 912, 6, 5817)), 平); assert (B.a[..., 3] == C[..., 3]).all()
    for k, (f, a, px, py) in im.items(): h, w_ = a.shape[:2]; X0, Y0_, X1, Y1_ = max(px, x0), max(py, y0), min(px + w_, x1), min(py + h, y1); a = a.copy(); s = a[Y0_ - py:Y1_ - py, X0 - px:X1 - px]; s[...] = np.where((s[..., 3] > 0)[..., None], B.a[Y0_ - y0:Y1_ - y0, X0 - x0:X1 - x0], s); Image.fromarray(a).save(f); 进 and (GAME / k.split('/')[1] / 'main.png').write_bytes(f.read_bytes())
    print('赶集路底下', int(m.sum()))
if __name__ == '__main__':
    A = sys.argv[1:]
    if '镇' in A: town()
    if '渠' in A: canal()
    if '赶' in A: road(); 赶土()
    if '退' in A:
        for o in OLD.rglob('*.png'): f = LIT / o.relative_to(OLD); f.write_bytes(o.read_bytes()); b = {**镇块, **渠块, '陶瓦镇/sand_ganji': ('sand_ganji', 0, 0)}[str(o.parent.relative_to(OLD))][0]; g = GAME / b / o.name; 进 and g.exists() and g.write_bytes(o.read_bytes())
