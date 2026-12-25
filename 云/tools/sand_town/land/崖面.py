"""打磨第一轮第 3 件：晒场往东那面大崖。原来只有平铺的横纹加几道裂缝。
现在：横纹并成几条宽的；前头鼓出来几大块崖，左边受光、右边背光，影子往右落在后头那层上；凹进去的地方是从前挖的屋子，栈道塌得只剩梁头；崖脚一堆塌下来的石头。
只改 cliff 层 x 1448 往东、坡沿六格以下；台阶、坡沿、走的线不碰。"""
from 埋物 import *; from 铺崖 import topb, sm
from 铺崖 import ground
STONE_ = 集桥.STONE
BIG = seq(211, ((9, 14), (26, 40), (48, 72)), -700, p=(.32, .34, 0., .24, .10, 0.)); BIG[1][BIG[1] == 2] = 4
def put_rock(K, m, x, y, w, h, sd, l=.40, k=1.35, tilt=0., flip=1, lobes=3, cast=.55, sink=.05):
    """露在外面的石头：影子先往右下落在后头，再画石头。"""
    t = Board(int(x - w - 6), int(y - h - 6), int(2 * w + 12), int(2 * h + 12)); t.a[...] = 255; z = np.zeros(t.X.shape, bool); full = np.ones(t.X.shape, bool); r = rock(t, full, x, y, w, h, sd, (x - 70, y - 90), l, k, lobes, False, .0, False, sink, tilt, flip)
    q = np.zeros(K.X.shape, bool); i0 = t.x0 - K.x0; j0 = t.y0 - K.y0; W, _ = win(t, full, x - max(w, h) * .80 - 16, y - max(w, h) * .80 - 16, x + max(w, h) * .80 + 16, y + max(w, h) * .80 + 16); a0, b0 = int(W.x0 - K.x0), int(W.y0 - K.y0); q[b0:b0 + r.shape[0], a0:a0 + r.shape[1]] = r; s = np.zeros_like(q)
    for n in range(2, int(h * cast), 2): s |= np.roll(np.roll(q, n, 1), n // 2, 0)
    dim(K, s & ~q & m, .075); q &= m; K.a[q] = 0; sub = K.a[b0:b0 + r.shape[0], a0:a0 + r.shape[1]]; k = q[b0:b0 + r.shape[0], a0:a0 + r.shape[1]]; sub[k] = W.a[k]; return q
def cave(K, m, x, yb, w, h, sd, kind='窗', jars=(), soot=0):
    """崖上挖的洞：边磨圆了，有一圈厚度。顶和左边背光，右边和窗台接着一点光。"""
    W, m = win(K, m, x - w, yb - h - 34, x + w, yb + 26); X, Y = W.X, W.Y; u = (X - x + 1.0 * wave(Y, 17, sd)) / (w / 2); v = (yb - Y) / h; R = (np.abs(u) ** 2.6 + np.clip((v - .42) / .58, 0, 9) ** 2.2) + .10 * bn(X, Y, 9, 7, sd + 1); o = m & (R < 1) & (Y < yb + .8 * wave(X, 11, sd + 2)); T = max(2, w * .085)
    if soot: q = m & ~o & (Y < yb - h * .7) & (np.abs(X - x - 3 * wave(Y, 23, sd + 3)) < w * .36 * (1 + .25 * bn(X, Y, 13, 7, sd + 4))) & (Y > yb - h - soot + 9 * bn(X, 0 * Y, 9, 9, sd + 5)); dim(W, q, .045)
    L(W, o, .30, EARTH, 0); inn = o & np.roll(o, int(T), 1) & np.roll(o, int(T) + 1, 0) & np.roll(o, -int(T), 1); L(W, o & ~inn & (X > x) & (v < .75), .43, EARTH, 0); L(W, o & ~inn & (X <= x), .285, EARTH, 0); L(W, o & ~inn & (v >= .75), .255, EARTH, 0)
    q = .232 + .022 * (u > .1) * (v < .55) - .022 * (v > .62) + .012 * (bn(X, Y, 13, 7, sd + 6) > .25); L(W, inn, np.maximum(q, .205), EARTH, 1)
    if kind == '门':                                      # 里头还有一间：再暗一层的门洞
        z = inn & (np.abs(X - x - w * .12) < w * .15) & (v < .58) & (v > .02); L(W, z, .205, EARTH, 0); L(W, inn & (np.abs(X - x - w * .12 - w * .15) < 1) & (v < .58), .275, EARTH, 0); L(W, inn & (Y > yb - 2), .33, EARTH, 0)
    for f, jw, jh in jars: jar(W, inn | o & (Y > yb - 6), x + f * w / 2, yb - 1, jw, jh, sd, -1, .30)
    s = m & ~o & (np.abs(X - x) < w / 2 + 2.5 + 1.5 * wave(X, 9, sd + 7)) & (Y >= yb - 1) & (Y < yb + 3); L(W, s, .50 - .10 * (Y > yb + .5), EARTH, 0); dim(W, m & ~o & ~s & (np.abs(X - x - 2) < w / 2 + 2) & (Y >= yb + 3) & (Y < yb + 6 + 2 * bn(X, 0 * Y, 9, 9, sd + 8)), .06)
    return o
def bulge(X, Y, x0, x1, top, bot, fl, sd):
    """鼓在前头的一大块：上头收着肩，往下越来越宽。返回哪些像素、在块里靠左还是靠右（-1..1）。"""
    t = np.clip((Y - top) / (bot - top), 0, 1); n = 5 * bn(X * .3, Y, 37, 31, sd) + 2.4 * bn(X * .3, Y, 11, 9, sd + 1); a, b = x0 - fl * t + n, x1 + fl * .8 * t + 4.5 * bn(X * .3, Y, 29, 23, sd + 2) + 2 * bn(X * .3, Y, 9, 8, sd + 3); u = (2 * X - a - b) / np.maximum(b - a, 1); sh = top + 20 * np.clip(np.abs(u + .25) - .45, 0, 1) ** 1.3 * 2 + 3 * wave(X, 31, sd + 4) + 1.5 * wave(X, 9, sd + 5); return (X > a) & (X < b) & (Y > sh), u, Y - sh
def east(K):
    whole = K; o_ = K.a[..., 3] > 0; K, o = win(K, o_, 1430, -20, 2540, 420); X, Y = K.X, K.Y; xs = K.xs; tp = np.round(topb(xs + .5))[None]; g = ground(xs + .5)[None]; d = Y - tp; st = np.interp(X, [1600, 1778], [180, 392]); fis = 1455 + 4 * wave(Y, 47, 2001) + 1.6 * wave(Y, 9, 2002)
    m = o & (d >= 6) & (X > fis) & (Y < g + 3) & (Y < np.where(X < 1600, 178, np.where(X < 1790, st - 7, 999))); old = K.a.copy()
    base = .59 - .0012 * np.clip(d, 0, 170) + .05 * wave(X, 210, 413) - .20 * np.exp(-np.maximum(d - 5, 0) / 4.) - .22 * sm(1420, 1700, X) * sm(60, 330, Y)
    B1 = ((1470, 1556, 17, 182, 8, 2011, 3), (1722, 1846, 42, 330, 26, 2021, 9), (1948, 2050, 34, 300, 22, 2031, -8))
    f = bn(X, Y, 90, 70, 2003); v = base + .035 * (f > .25) - .03 * (f < -.3)                # 后头那层：几大片明暗，不是一条一条
    cast = np.zeros(X.shape, bool); M_ = []
    for x0, x1, a, b, fl, sd, sh in B1:
        q, u, dt = bulge(X, Y, x0, x1, a, b, fl, sd); q = q & m; M_.append((q, u, dt, sd, sh)); L_ = 24 + (x1 - x0) * .12 + 7 * bn(X * .2, Y, 9, 13, sd + 6)
        for n in range(3, 40, 3): cast |= np.roll(np.roll(q, n, 1), int(n * .45), 0) & (n < L_)
    v = v - .19 * cast; face(K, m, v, BIG, cm=.84, dark=.20, warm=1.2, rough=.75, gain=.13, crack=False)
    for q, u, dt, sd, sh in M_:
        T = Board.__new__(Board); T.x0, T.y0, T.w, T.h, T.X, T.Y, T.xs, T.flat = K.x0, K.y0, K.w, K.h, X, Y + sh + 5 * u ** 2, xs, K.flat; T.a = np.zeros_like(K.a); e1 = -.42 + .30 * bn(X * .3, Y, 9, 27, sd + 7) + .10 * bn(X, Y, 11, 7, sd + 8); e2 = .40 + .30 * bn(X * .3, Y, 9, 53, sd + 9) + .06 * bn(X, Y, 9, 7, sd + 10)
        w = base + .055 + .055 * (u < e1) - .165 * (u > e2) - .05 * (u > e2 + .33) - .10 * (np.abs(u - e2) < .012) + .10 * np.exp(-np.maximum(dt, 0) / 3.) * (u < e2) * (bn(X, Y, 27, 9, sd + 11) > -.2); face(T, q, w, BIG, cm=.84, dark=.20, warm=1.2, rough=.75, gain=.13, crack=False); K.a[q] = T.a[q]
        e = q & ~np.roll(q, 1, 1) & (bn(X, Y, 9, 21, sd + 12) > .22) & (dt > 4); lab = KG.rgb2lab(K.a[e][:, :3]); lab[:, 0] += .045; K.a[e, :3] = KG.lab2rgb(lab)
    # 最左边一道深缝，把新旧两种横纹隔开
    z = o & (d >= 5) & (Y < 179) & (np.abs(X - fis - 1) < .5 + 1.7 * np.clip(d / 150, 0, 1) + 1.5 * bn(X * .2, Y, 9, 31, 2004)); L(K, z, .225 + .03 * (X > fis + 2), EARTH, 0); dim(K, o & ~z & (d >= 6) & (Y < 179) & (X > fis) & (X < fis + 13 + 4 * bn(X, Y, 9, 13, 2005)), .05)
    # 凹进去那一段：从前挖的屋子
    cave(K, m, 1634, 112, 38, 46, 2101, '门', ((-.52, 9, 14), (-.12, 7, 9)), 22); cave(K, m, 1598, 92, 15, 17, 2111); cave(K, m, 1676, 88, 19, 21, 2121, jars=((.1, 8, 11),)); cave(K, m, 1652, 47, 13, 13, 2131)
    cave(K, m, 1902, 74, 24, 24, 2141, jars=((-.3, 9, 13),)); cave(K, m, 1874, 58, 11, 12, 2151); cave(K, m, 2104, 92, 34, 34, 2161, '门', soot=16); cave(K, m, 2146, 84, 13, 14, 2171)
    # 栈道：塌得只剩插在崖里的梁头，和一块吊着的板子
    for i, (x, n) in enumerate(((1594, 5), (1611, 13), (1629, 15), (1647, 7), (1664, 14), (1682, 4), (1699, 11))):
        y = 119 + 1.2 * math.sin(i * 2.1); h = m & (np.abs(X - x) < 3.2) & (np.abs(Y - y) < 3.2); L(K, h, .225, EARTH, 0); q = m & (np.abs(X - x - .4 * (n < 8)) < 2.1) & (np.abs(Y - y) < 2.1); L(K, q, .47 - .13 * (Y > y + .5) - .06 * (X > x + 1), WOOD, 0)
        if n > 6: dim(K, m & (np.abs(X - x - (Y - y) * .8) < 2.2) & (Y > y + 2) & (Y < y + n), .085)
    for x0, y0, x1, y1 in ((1607, 115.5, 1636, 114.5), (1663, 116, 1674, 134)):
        t = np.clip(((X - x0) * (x1 - x0) + (Y - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1); r = np.hypot(X - x0 - t * (x1 - x0), Y - y0 - t * (y1 - y0)); q = m & (r < 1.7); dim(K, m & np.roll(np.roll(q, 3, 0), 3, 1) & ~q, .08); L(K, q, .46, WOOD, 0); L(K, q & ~np.roll(q, 1, 0), .60, WOOD, 0)
    # 塌下来的石头：崖脚一堆，坡上半埋着两块
    foot = m | o & (X > 1462) & (X < 1600) & (Y < 179)
    for a in ((1566, 160, 46, 40, 2201, .43, 1.35, .3, 1), (1534, 171, 26, 20, 2203, .42, 1.35, -.2, -1), (1590, 172, 22, 16, 2205, .40, 1.35, .1, 1), (1552, 176, 15, 9, 2207, .42)): put_rock(K, foot, *a)
    sky = K.Y < tp + 1                                  # 坡上半埋着的两块：背着太阳，朝天那圈亮
    for x, up, w, h, sd, t in ((2224, 5, 58, 40, 2211, -.35), (2184, 1, 24, 17, 2213, .3), (2262, 1, 18, 12, 2215, .1)):
        i = int(x - K.x0); q = put_rock(K, sky, x, float(tp[0, i]) - up, w, h, sd, .385, 1.2, t); e = q & ~np.roll(np.roll(q, 1, 0), 0, 1); L(K, e & (bn(X, Y, 11, 9, sd + 1) > -.4), .74, STONE_, 0)
    return whole
def calm(K, half=.5):
    """第 4 件要的：老崖面（上街背后、下街背后）几条细横纹并成大块。单子是 sand-houses 给的，力度只用一半。黑下去的地方不往上抬。"""
    X, Y = K.X, K.Y; a = K.a.copy(); m = (a[..., 3] > 0) & (X > 170) & (Y > 16) & (Y < 404) & ((X < 1455) | (Y > 183) & (X < np.interp(Y, [180, 392], [1590, 1768]))); P = __import__('主次压'); b = P.压(a, 合=22, 块=3, 拢=.62, 留=.42, 顶=.04, 底=.055, 亮=0., 彩=.98, 杂=.6, 只=m); l0, l1 = P.lab(a[m][:, :3]), P.lab(b[m][:, :3]); n = l0 * (1 - half) + l1 * half; n[:, 0] = np.round(np.where(l0[:, 0] < .27, np.minimum(n[:, 0], l0[:, 0] + .012), n[:, 0]) * 80) / 80; K.a[m, :3] = P.rgb(n)

def pit(K):
    """第 10 件：土坑崖上悬着的一片砖拿掉，补上右边同几层的崖；留在坑中间量深浅的土柱，白条子收暗，不跟人抢。"""
    X, Y = K.X, K.Y; q = grow((np.abs(X - 3606) < 48) & (np.abs(Y - 460) < 19) & (K.a[..., 3] > 0), 1) & (bn(X, Y, 13, 9, 2301) + np.minimum(50 - np.abs(X - 3606), 21 - np.abs(Y - 460)) * .35 > .0); jj, ii = np.nonzero(q); src = K.a.copy(); sj = np.round(jj - 8 * 1.).astype(int); si = ii + 104; ok = src[sj, si, 3] > 0; K.a[jj[ok], ii[ok]] = src[sj[ok], si[ok]]
    m = (K.a[..., 3] > 0) & (Y > 380) & (Y < 790) & (X > np.interp(Y, [380, 560, 640, 780], [3434, 3429, 3425, 3421])) & (X < np.interp(Y, [380, 560, 640, 780], [3470, 3471, 3475, 3478])); lab = KG.rgb2lab(K.a[m][:, :3]); l = lab[:, 0]; mid = np.array([np.median(lab[:, 1]), np.median(lab[:, 2])]); lab[:, 1:] = mid + (lab[:, 1:] - mid) * .5; lab[:, 0] = np.round(np.where(l > .40, .40 + (l - .40) * .38, l) / .0125) * .0125; K.a[m, :3] = KG.lab2rgb(lab)
def mat(K):
    """上街沿下晾着的草席：镇18 里它最亮。照单子压，用一半。"""
    P = __import__('主次压'); a = K.a.copy(); m = a[..., 3] > 0; b = P.压(a, 合=9, 块=2, 拢=.30, 留=.30, 顶=.03, 底=.04, 彩=.9, 杂=.3); n = P.lab(a[m][:, :3]) * .5 + P.lab(b[m][:, :3]) * .5; n[:, 0] = np.round(n[:, 0] * 80) / 80; K.a[m, :3] = P.rgb(n)
