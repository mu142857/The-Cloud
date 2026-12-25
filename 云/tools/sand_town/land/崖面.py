"""打磨第一轮第 3 件：晒场往东那面大崖。原来只有平铺的横纹加几道裂缝。
现在：横纹并成几条宽的；前头鼓出来几大块崖，左边受光、右边背光，影子往右落在后头那层上；凹进去的地方是从前挖的屋子，栈道塌得只剩梁头；崖脚一堆塌下来的石头。
只改 cliff 层 x 1448 往东、坡沿六格以下；台阶、坡沿、走的线不碰。"""
from 埋物 import *; import 崖石; import 铺崖 as W_; from 铺崖 import topb, sm, ground
STONE_ = 集桥.STONE
BIG = seq(211, ((9, 14), (26, 40), (48, 72)), -700, p=(.32, .34, 0., .24, .10, 0.)); BIG[1][BIG[1] == 2] = 4
def put_rock(K, m, x, y, w, h, sd, l=.40, k=1.35, tilt=0., flip=1, lobes=3, cast=.55, sink=.05):
    """露在外面的石头：影子先往右下落在后头，再画石头。"""
    t = Board(int(x - w - 6), int(y - h - 6), int(2 * w + 12), int(2 * h + 12)); t.a[...] = 255; z = np.zeros(t.X.shape, bool); full = np.ones(t.X.shape, bool); r = rock(t, full, x, y, w, h, sd, (x - 70, y - 90), l, k, lobes, False, .0, False, sink, tilt, flip)
    q = np.zeros(K.X.shape, bool); i0 = t.x0 - K.x0; j0 = t.y0 - K.y0; W, _ = win(t, full, x - max(w, h) * .80 - 16, y - max(w, h) * .80 - 16, x + max(w, h) * .80 + 16, y + max(w, h) * .80 + 16); a0, b0 = int(W.x0 - K.x0), int(W.y0 - K.y0); q[b0:b0 + r.shape[0], a0:a0 + r.shape[1]] = r; s = np.zeros_like(q)
    for n in range(2, int(h * cast), 2): s |= np.roll(np.roll(q, n, 1), n // 2, 0)
    dim(K, s & ~q & m, .075); q &= m; K.a[q] = 0; sub = K.a[b0:b0 + r.shape[0], a0:a0 + r.shape[1]]; k = q[b0:b0 + r.shape[0], a0:a0 + r.shape[1]]; sub[k] = W.a[k]; return q
def 洞沿(W, m, o, x, yb, w, h, sd):
    """崖上凿出来的洞，外头先刨掉一圈：上头和左边是背光的斜面，右边迎光；刨得不齐，一镐一镐的。窗台底下常年进出、泼水，磨出一道发亮的浅槽。"""
    X, Y = W.X, W.Y; T = max(2, int(round(w * .09))); g = o.copy(); f = o.copy()
    for n in range(1, T + 2):
        s = np.roll(g, 1, 1) | np.roll(g, -1, 1) | np.roll(g, -1, 0); g = g | s & ((n <= T - 1) | (bn(X, Y, 6, 5, sd + 41) > .05)) & (Y < yb)
    e = g & ~f & m; rt = np.roll(f, T, 1) | np.roll(f, T + 1, 1) | np.roll(f, 1, 1); up = np.roll(f, -T, 0) | np.roll(f, -1, 0) | np.roll(f, -T - 1, 0); k = np.where(rt & ~up, .040, np.where(up, -.030, -.012)) + .016 * (np.mod(np.floor((Y + .6 * X) / 3.), 3) < 1); 崖石.调(W, e, k); o2 = m & ~g; 崖石.调(W, o2 & np.roll(g, -1, 0), .045); 崖石.调(W, o2 & np.roll(g, -1, 1), .030)
    v = (Y - yb - 3) / 16.; u = (X - x - w * .06 - 1.5 * wave(Y, 13, sd + 42)) / (w * .26 * (1 - .45 * np.clip(v, 0, 1))); q = m & ~o & (v > 0) & (v < 1) & (np.abs(u) < 1); 崖石.调(W, q, np.where(np.abs(u) < .55, .030, .014) * (1 - np.clip(v, 0, 1) ** 2))
def cave(K, m, x, yb, w, h, sd, kind='窗', jars=(), soot=0, 样='拱'):
    """崖上挖的洞：边磨圆了，有一圈厚度。顶和左边背光，右边和窗台接着一点光。"""
    W, m = win(K, m, x - w, yb - h - 34, x + w, yb + 26); X, Y = W.X, W.Y; u = (X - x + 1.0 * wave(Y, 17, sd)) / (w / 2); v = (yb - Y) / h; R = (np.abs(u) ** 2.6 + np.clip((v - .42) / .58, 0, 9) ** 2.2 if 样 != '方' else np.maximum(np.abs(u + .10 * (v - .5)), v + .06 * u) ** 6) + .10 * bn(X, Y, 9, 7, sd + 1); o = m & (R < 1) & (Y < yb + .8 * wave(X, 11, sd + 2)); T = max(2, w * .085)
    if soot: q = m & ~o & (Y < yb - h * .7) & (np.abs(X - x - 3 * wave(Y, 23, sd + 3)) < w * .36 * (1 + .25 * bn(X, Y, 13, 7, sd + 4))) & (Y > yb - h - soot + 9 * bn(X, 0 * Y, 9, 9, sd + 5)); dim(W, q, .045)
    洞沿(W, m, o, x, yb, w, h, sd); L(W, o, .30, EARTH, 0); inn = o & np.roll(o, int(T), 1) & np.roll(o, int(T) + 1, 0) & np.roll(o, -int(T), 1); L(W, o & ~inn & (X > x) & (v < .75), .43, EARTH, 0); L(W, o & ~inn & (X <= x), .285, EARTH, 0); L(W, o & ~inn & (v >= .75), .255, EARTH, 0)
    q = .232 + .022 * (u > .1) * (v < .55) - .022 * (v > .62) + .012 * (bn(X, Y, 13, 7, sd + 6) > .25); L(W, inn, np.maximum(q, .205), EARTH, 1)
    if kind == '门':                                      # 里头还有一间：再暗一层的门洞
        z = inn & (np.abs(X - x - w * .12) < w * .15) & (v < .58) & (v > .02); L(W, z, .205, EARTH, 0); L(W, inn & (np.abs(X - x - w * .12 - w * .15) < 1) & (v < .58), .275, EARTH, 0); L(W, inn & (Y > yb - 2), .33, EARTH, 0)
    for f, jw, jh in jars: jar(W, inn | o & (Y > yb - 6), x + f * w / 2, yb - 1, jw, jh, sd, -1, .30)
    if 样 == '方': q = m & (np.abs(X - x) < w / 2 + 4) & (np.abs(Y - yb + h + 1.5 - .05 * (X - x)) < 2.2); dim(W, m & np.roll(q, 3, 0) & ~q, .05); L(W, q, .40 - .07 * (Y > yb - h - 1), WOOD, 0); L(W, q & ~np.roll(q, 1, 0), .50, WOOD, 0)      # 门楣是一根木头
    if 样 == '堵':                                        # 后来拿土坯砌死的，缺一块，看得见里头是黑的
        j = np.floor((yb - Y) / 5.5); f = np.mod(yb - Y, 5.5); i = np.floor((X - x + 40 + 5 * np.mod(j, 2)) / 10); g = np.mod(X - x + 40 + 5 * np.mod(j, 2), 10); z = inn & ~((np.abs(X - x - w * .16) < 5) & (np.abs(Y - yb + h * .62) < 4 + bn(X, Y, 5, 5, sd))); L(W, z, .385 + (cellrand(i, j, sd) - .5) * .06 - .07 * ((f < 1) | (g < 1)) - .04 * (v > .75) - .03 * (u < -.5), EARTH, 0)
    if 样 == '帘':                                        # 挂着半截旧布，底边是破的
        q = inn & (v > .36 + .10 * wave(X, 5, sd) + .12 * u); fd = np.mod(X - x + 1.5 * wave(Y, 15, sd) + 20, 6); L(W, q, .43 + .05 * (fd < 2) - .05 * (fd > 4.4) - .05 * (v > .82), 集桥.STONE, 0); p = m & (np.abs(X - x) < w / 2 + 2) & (np.abs(Y - yb + h * .90) < 1.1); L(W, p, .52, WOOD, 0)
    if 样 == '塌':                                        # 右上角塌了，石头堵了半个洞
        q = m & (np.hypot((X - x - w * .42) / (w * .42), (Y - yb + h * .86) / (h * .42)) + .25 * bn(X, Y, 9, 7, sd + 31) < 1) & ~o; L(W, q, .30 - .05 * (Y > yb - h * .8), EARTH, 0)
        for a, b, c_, d_ in ((.34, 0, .62, .52), (-.12, 0, .36, .26), (.52, .34, .40, .30)): 崖石.块(W, m, x + a * w, yb - b * h + 1, max(9, c_ * w), max(7, d_ * h), sd + int(a * 90) + 200, .40, 1.)
    s = m & ~o & (np.abs(X - x) < w / 2 + 2.5 + 1.5 * wave(X, 9, sd + 7)) & (Y >= yb - 1) & (Y < yb + 3); L(W, s, .50 - .10 * (Y > yb + .5), EARTH, 0); dim(W, m & ~o & ~s & (np.abs(X - x - 2) < w / 2 + 2) & (Y >= yb + 3) & (Y < yb + 6 + 2 * bn(X, 0 * Y, 9, 9, sd + 8)), .06)
    return o
def bulge(X, Y, x0, x1, top, bot, fl, sd):
    """鼓在前头的一大块：上头收着肩，往下越来越宽。返回哪些像素、在块里靠左还是靠右（-1..1）。"""
    t = np.clip((Y - top) / (bot - top), 0, 1); n = 5 * bn(X * .3, Y, 37, 31, sd) + 2.4 * bn(X * .3, Y, 11, 9, sd + 1); a, b = x0 - fl * t + n, x1 + fl * .8 * t + 4.5 * bn(X * .3, Y, 29, 23, sd + 2) + 2 * bn(X * .3, Y, 9, 8, sd + 3); u = (2 * X - a - b) / np.maximum(b - a, 1); sh = top + 20 * np.clip(np.abs(u + .25) - .45, 0, 1) ** 1.3 * 2 + 3 * wave(X, 31, sd + 4) + 1.5 * wave(X, 9, sd + 5); return (X > a) & (X < b) & (Y > sh), u, Y - sh
LOW = seq(233, ((10, 15), (32, 46), (56, 78)), -700, p=(.34, .30, 0., .26, .10, 0.))
#      左   右   顶   底   往下宽多少  种子  横纹错几格
UP = ((1088, 1206, 20, 181, 10, 2051, 5), (1470, 1556, 17, 182, 8, 2011, 3), (1722, 1846, 42, 330, 26, 2021, 9), (1948, 2050, 34, 300, 22, 2031, -8))
DOWN = ((352, 436, 150, 402, 10, 2071, 5), (704, 818, 150, 402, 16, 2081, -7), (1052, 1172, 208, 402, 20, 2091, 8), (1484, 1562, 236, 402, 12, 2111, 6))
def slabs(B, m, v0, bands_, blocks, k, cm, dark, warm):
    """一面崖：后头一层宽横纹，前头鼓出几大块。鼓出来的左边受光、右边背光，影子往右落。k：明暗差的力度。"""
    X, Y, xs = B.X, B.Y, B.xs; f = bn(X, Y, 110, 80, 2003); v = v0 + .035 * (f > .25) - .03 * (f < -.3); cast = np.zeros(X.shape, bool); M_ = []; o = dict(cm=cm, dark=dark, warm=warm, rough=.7, gain=.12, crack=False)
    for x0, x1, a, b, fl, sd, sh in blocks:
        q, u, dt = bulge(X, Y, x0, x1, a, b, fl, sd); q = q & m; M_.append((q, u, dt, sd, sh)); L_ = 20 + (x1 - x0) * .12 + 7 * bn(X * .2, Y, 9, 13, sd + 6)
        for n in range(3, 40, 3): cast |= np.roll(np.roll(q, n, 1), int(n * .45), 0) & (n < L_)
    face(B, m, v - .19 * k * cast, bands_, **o)
    for q, u, dt, sd, sh in M_:
        T = Board.__new__(Board); T.x0, T.y0, T.w, T.h, T.X, T.Y, T.xs, T.flat = B.x0, B.y0, B.w, B.h, X, Y + sh + 5 * u ** 2, xs, B.flat; T.a = np.zeros_like(B.a); e1 = -.42 + .30 * bn(X * .3, Y, 9, 27, sd + 7) + .10 * bn(X, Y, 11, 7, sd + 8); e2 = .40 + .30 * bn(X * .3, Y, 9, 53, sd + 9) + .06 * bn(X, Y, 9, 7, sd + 10)
        w = v0 + k * (.055 + .055 * (u < e1) - .165 * (u > e2) - .05 * (u > e2 + .33) - .10 * (np.abs(u - e2) < .012) + .10 * np.exp(-np.maximum(dt, 0) / 3.) * (u < e2) * (bn(X, Y, 27, 9, sd + 11) > -.2)); face(T, q, w, bands_, **o); B.a[q] = T.a[q]
        e = q & ~np.roll(q, 1, 1) & (bn(X, Y, 9, 21, sd + 12) > .22) & (dt > 4); lab = KG.rgb2lab(B.a[e][:, :3]); lab[:, 0] += .045 * k; B.a[e, :3] = KG.lab2rgb(lab)
def west(K):
    """整面崖重来：和 铺崖.wall() 一样画，只把铺横纹那一步换成大块；台阶、窑口、草席、坡沿照旧盖在上头。上层一直画到坡尽头，新旧之间没有接头。"""
    o = K.a[..., 3] > 0; B = Board(170, 0, 2370, 440)
    def big(b, m, v0, bands_=None, **kw):
        up = bands_ is W_.SLOPE; X, Y = b.X, b.Y
        if up: d = Y - np.round(topb(b.xs + .5))[None]; return 崖石.rocks(b, m, .455 + .30 * W_.gentle(b, m, W_.left_edge2(Y)) - .10 * np.exp(-np.maximum(d - 5, 0) / 5.) - .085 * sm(1700, 2000, X) - .06 * sm(180, 330, Y), 崖石.UP, 土='上') or 崖石.细(b, m & (d > 9), '上')
        d = Y - 180; 崖石.rocks(b, m, .385 + .25 * W_.gentle(b, m, W_.left_edge(Y), 17, .24) - .10 * np.exp(-d / 6.) + .02 * sm(330, 400, Y), 崖石.DOWN, .92, 土='下'); 崖石.细(b, m & (d > 9), '下')
    keep = W_.face; W_.face = big
    try: W_.wall(B)
    finally: W_.face = keep
    W, c = win(K, o, 170, 0, 2540, 440); q = (B.a[..., 3] > 0) & c & (W.Y < 402); W.a[q] = B.a[q]
def east(K):
    whole = K; o_ = K.a[..., 3] > 0; K, o = win(K, o_, 1430, -20, 2540, 420); X, Y = K.X, K.Y; xs = K.xs; tp = np.round(topb(xs + .5))[None]; g = ground(xs + .5)[None]; d = Y - tp; st = np.interp(X, [1600, 1778], [180, 392])
    m = o & (d >= 6) & (X > 1455) & (Y < g + 3) & (Y < np.where(X < 1600, 178, np.where(X < 1790, st - 7, 999)))
    # 凹进去那一段：从前挖的屋子
    cave(K, m, 1634, 112, 38, 46, 2101, '门', ((-.52, 9, 14), (-.12, 7, 9)), 22); cave(K, m, 1598, 92, 17, 18, 2111, 样='堵'); cave(K, m, 1678, 88, 21, 23, 2121, 样='帘'); cave(K, m, 1656, 47, 15, 11, 2131, 样='方')
    cave(K, m, 1898, 78, 30, 27, 2141, jars=((-.5, 9, 13),), 样='塌'); cave(K, m, 2100, 94, 42, 30, 2161, '门', ((-.62, 8, 12),), 14, 样='方'); cave(K, m, 2150, 86, 17, 17, 2171, 样='堵')
    # 栈道：塌得只剩插在崖里的梁头，和一块吊着的板子
    for i, (x, n) in enumerate(((1594, 5), (1611, 13), (1629, 15), (1647, 7), (1664, 14), (1682, 4), (1699, 11))):
        y = 119 + 1.2 * math.sin(i * 2.1); h = m & (np.abs(X - x) < 3.2) & (np.abs(Y - y) < 3.2); L(K, h, .225, EARTH, 0); q = m & (np.abs(X - x - .4 * (n < 8)) < 2.1) & (np.abs(Y - y) < 2.1); L(K, q, .47 - .13 * (Y > y + .5) - .06 * (X > x + 1), WOOD, 0)
        if n > 6: dim(K, m & (np.abs(X - x - (Y - y) * .8) < 2.2) & (Y > y + 2) & (Y < y + n), .085)
    for x0, y0, x1, y1 in ((1607, 115.5, 1636, 114.5), (1663, 116, 1674, 134)):
        t = np.clip(((X - x0) * (x1 - x0) + (Y - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1); r = np.hypot(X - x0 - t * (x1 - x0), Y - y0 - t * (y1 - y0)); q = m & (r < 1.7); dim(K, m & np.roll(np.roll(q, 3, 0), 3, 1) & ~q, .08); L(K, q, .46, WOOD, 0); L(K, q & ~np.roll(q, 1, 0), .60, WOOD, 0)
    # 塌下来的石头：崖脚一堆，坡上半埋着两块
    foot = m | o & (X > 1462) & (X < 1600) & (Y < 179)
    for x, yb, w, h, sd, f in ((1584, 180, 44, 34, 2201, 1), (1540, 181, 34, 21, 2203, -1), (1561, 181, 24, 13, 2205, 1), (1518, 181, 15, 9, 2207, 1)): z = 崖石.块(K, foot, x, yb, w, h, sd, .485, 1.25, flip=f); full = np.zeros(K.X.shape, bool); a0, b0 = int(max(x - w - K.x0, 0)), int(max(yb - h * 1.3 - K.y0, 0)); full[b0:b0 + z.shape[0], a0:a0 + z.shape[1]] = z; dim(K, np.roll(np.roll(full, 7, 1), 2, 0) & ~full & foot, .05)
    sky = K.Y < tp + 1                                  # 坡上半埋着的两块：背着太阳，朝天那圈亮
    for x, up, w, h, sd, t in ((2224, 5, 58, 40, 2211, -.35), (2184, 1, 24, 17, 2213, .3), (2262, 1, 18, 12, 2215, .1)):
        i = int(x - K.x0); q = put_rock(K, sky, x, float(tp[0, i]) - up, w, h, sd, .385, 1.2, t); e = q & ~np.roll(np.roll(q, 1, 0), 0, 1); L(K, e & (bn(X, Y, 11, 9, sd + 1) > -.4), .74, STONE_, 0)
    return whole

def pit(K):
    """第 10 件：土坑崖上悬着的一片砖拿掉，补上右边同几层的崖；留在坑中间量深浅的土柱，白条子收暗，不跟人抢。"""
    X, Y = K.X, K.Y; q = grow((np.abs(X - 3606) < 48) & (np.abs(Y - 460) < 19) & (K.a[..., 3] > 0), 1) & (bn(X, Y, 13, 9, 2301) + np.minimum(50 - np.abs(X - 3606), 21 - np.abs(Y - 460)) * .35 > .0); jj, ii = np.nonzero(q); src = K.a.copy(); sj = np.round(jj - 8 * 1.).astype(int); si = ii + 104; ok = src[sj, si, 3] > 0; K.a[jj[ok], ii[ok]] = src[sj[ok], si[ok]]
    m = (K.a[..., 3] > 0) & (Y > 380) & (Y < 790) & (X > np.interp(Y, [380, 560, 640, 780], [3434, 3429, 3425, 3421])) & (X < np.interp(Y, [380, 560, 640, 780], [3470, 3471, 3475, 3478])); lab = KG.rgb2lab(K.a[m][:, :3]); l = lab[:, 0]; mid = np.array([np.median(lab[:, 1]), np.median(lab[:, 2])]); lab[:, 1:] = mid + (lab[:, 1:] - mid) * .5; lab[:, 0] = np.round(np.where(l > .40, .40 + (l - .40) * .38, l) / .0125) * .0125; K.a[m, :3] = KG.lab2rgb(lab)
def _set(B, m, f):
    m = m & (B.a[..., 3] > 0); lab = KG.rgb2lab(B.a[m][:, :3]); lab = f(lab, B.X[m], B.Y[m]); lab[:, 0] = np.round(lab[:, 0] / .0125) * .0125; B.a[m, :3] = KG.lab2rgb(lab)
def street(B, g):
    """大树右边街面那条平直的白边：晒得最亮的只留几小段，其余落回沙色，边沿高低不齐。走的线一格不动，只改颜色。"""
    X, Y = B.X, B.Y; n = bn(X, 0 * Y, 31, 9, 2401) + .5 * bn(X, 0 * Y, 9, 9, 2402) + .35 * bn(X, Y, 17, 3, 2403); d = Y - g[None]; e = np.clip((X - 470) / 30, 0, 1) * np.clip((760 - X) / 40, 0, 1); q = (e > 0) & (d > -3) & (d < 9)
    z = q & (B.a[..., 3] > 0); qn = np.quantile(n[z], .80); dep = 1.2 + 1.6 * bn(X, 0 * Y, 13, 9, 2404) + .8 * bn(X, 0 * Y, 5, 9, 2405)
    def f(lab, x, y):                                   # 沙的底色一块深一块浅，朝天那一线光断断续续
        hot = lab[:, 0] > .78; k = np.where(n[z] > qn, .25, 1.) * e[z] * hot; to = .735 + .045 * (bn(X, Y, 27, 4, 2406)[z] > .1) + .075 * (d[z] < dep[z]) * (bn(X, 0 * Y, 21, 9, 2407)[z] > -.15); lab[:, 0] += k * (np.minimum(to, lab[:, 0]) - lab[:, 0]); lab[:, 1] += k * .020; lab[:, 2] += k * .024; return lab
    _set(B, q, f)
def shaft(B, K):
    """第 5 条：土坑西边斜着的那道晒透的白土，压成背光的土，只右边留一条受光的边。光由 sand-light 从井口画下来。"""
    X, Y = B.X, B.Y; box = (X > 3044) & (X < 3150) & (Y > 404) & (Y < 510)
    for W in (B, K):
        lab = KG.rgb2lab(W.a[..., :3]); m = box & (W.a[..., 3] > 0) & (lab[..., 0] > .47) & (Y < 505); m &= (X > np.interp(Y, [400, 505], [3046, 3092])) & (X < np.interp(Y, [400, 505], [3104, 3146]))
        if not m.any(): continue
        a = W.a[..., 3] > 0; rt = m & ~(np.roll(m, -2, 1)) & (bn(X * .3, Y, 9, 17, 2411) > -.35)
        _set(W, m & ~rt, lambda l, x, y: np.stack([.295 + (l[:, 0] - .68) * .16 - .0002 * (y - 404), l[:, 1] * 0 + .058, l[:, 2] * 0 + .040], 1)); _set(W, rt, lambda l, x, y: np.stack([l[:, 0] * 0 + .47, l[:, 1] * 0 + .070, l[:, 2] * 0 + .064], 1))
def well(B, K):
    """渠18：竖井在走道这儿没有右壁，光落在后头浅色的地层上成了一块方亮斑。改成开进墙里的一个浅凹口：里头背光，只左边门沿和地上接着一点。"""
    X, Y = K.X, K.Y; a = K.a[..., 3] > 0; m = a & (X > 2809) & (X < 2836) & (Y > 552) & (Y < 634) & (B.a[..., 3] == 0); _set(K, m, lambda l, x, y: np.stack([.225 + np.clip((l[:, 0] - .30) * .22, -.02, .035) + .05 * np.clip((y - 622) / 8, 0, 1), l[:, 1] * 0 + .056, l[:, 2] * 0 + .027], 1))
    e = m & (X < 2812); _set(K, e, lambda l, x, y: np.stack([l[:, 0] * 0 + .36, l[:, 1] * 0 + .055, l[:, 2] * 0 + .045], 1))
def cart():
    """赶01：罐子的影子原来朝左，改成正下方一小滩、往右拖一点；柴堆和板车左头那条影子尾巴收短一半。改 sand_ganji 的 影.png。"""
    import shutil; from pathlib import Path; R_ = Path(__file__).resolve().parents[3] / 'art/sand_town'; f = R_ / '逆光/陶瓦镇/sand_ganji/影.png'; o = R_ / '地面_新/打磨前/陶瓦镇/sand_ganji/影.png'
    if not o.exists(): o.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, o)
    a = np.array(Image.open(o).convert('RGBA')); h, w = a.shape[:2]; Y, X = np.mgrid[0:h, 0:w].astype(float); dk = a[375, 95].copy(); a[374:390, 70:98] = 0
    u = (X - 90) / np.where(X < 90, 8, 15); q = (np.abs(u) ** 2 + ((Y - 375.5) / 2.6) ** 2 < 1 + .25 * bn(X, Y, 7, 3, 2421)) & (Y >= 374); a[q] = dk
    t = (X > 160) & (X < 206) & (Y > 362) & (Y < 379); tip = 196 - 3.6 * (Y - 368) + 5 * bn(X, Y, 11, 3, 2422); a[t & (X < np.maximum(tip, 178))] = 0; Image.fromarray(a).save(f); print('改了 sand_ganji/影.png')
if __name__ == '__main__': cart()
