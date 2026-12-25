"""镇上大土崖面里的土层。压出来的软土：硬的一层凸出来一条檐，檐底下有影子；软的一层凹进去，被雨水冲出一道道竖沟；中间夹一层卵石。
只算明暗（加在 崖石.rocks 的大面上），对比压得低，有一半地方是安静的。坐标是槐树下的本地坐标，整面崖共用一套层，走到哪都接得上。"""
from 埋物 import *
def 层表(sd):
    r = np.random.default_rng(sd); e, k, y = [], [], -160.
    while y < 860:
        for kind, a, b in (('硬', 5, 11), ('软', 16, 40), ('硬', 3, 5), ('软', 9, 18), ('石' if r.uniform() < .55 else '硬', 8, 11), ('软', 22, 46)): e.append(y); k.append(' 硬软石'.index(kind)); y += r.uniform(a, b)
    return np.array(e), np.array(k), np.array(e[1:] + [y])
def 层(X, Y, sd=6100, off=0.):
    """返回 (明暗差, 土色偏几度)。"""
    E_, K_, N_ = 层表(sd); y = Y + .045 * X + 8 * wave(X, 211, sd) + 3.4 * wave(X, 67, sd + 1) + 1.3 * wave(X, 19, sd + 2) + .7 * wave(X, 7, sd + 3) + off
    i = np.clip(np.searchsorted(E_, y, side='right') - 1, 0, len(E_) - 1); t = y - E_[i]; h = N_[i] - E_[i]; k = K_[i]; up = K_[np.maximum(i - 1, 0)]; li = i * 97.
    安静 = .42 + .58 * np.clip(.5 + 1.5 * bn(X, Y, 150, 85, sd + 4), 0, 1); 在 = np.clip(.55 + 1.6 * bn(X, li, 71, 9, sd + 5), 0, 1); 上在 = np.clip(.55 + 1.6 * bn(X, li - 97., 71, 9, sd + 5), 0, 1)
    v = np.zeros(X.shape); 硬 = k != 2
    v = np.where(硬, .014 + .036 * (t < 1.3) * (在 > .35) - .016 * (h - t < 1.4), v)
    深 = (3 + 6 * np.clip(.5 + bn(X, li, 23, 9, sd + 6), 0, 1.4)) * 上在; 影 = (k == 2) & (up != 2) & (t < 深); v = np.where(k == 2, .012 * (t > h * .66) - .008 * (t < h * .4), v); v = v - 影 * (.036 + .022 * (t < 深 * .45))
    # 软土上一道一道冲出来的细沟，长短不一，都从檐底下开始
    n = bn(X + .1 * t, li, 6, 9, sd + 7); 长 = h * np.clip(.35 + .9 * bn(X, li, 17, 9, sd + 8), .1, .95); g = (k == 2) & (up != 2) & (h > 14) & (t < 长); v = v - .020 * (g & (n > .34)) + .015 * (g & (np.roll(n, 2, 1) > .34) & (n <= .34))
    # 卵石层：一颗一颗嵌在土里，疏密不匀
    ci = np.floor(X / 8); cj = i; cx = ci * 8 + 4 + 3 * (cellrand(ci, cj, sd + 9) - .5); ry = 1.5 + 1.6 * cellrand(ci, cj, sd + 10); rx = ry * (1.1 + .7 * cellrand(ci, cj, sd + 11)); cy = h * (.35 + .3 * cellrand(ci, cj, sd + 12)); r = np.hypot((X - cx) / rx, (t - cy) / ry); 有 = (k == 3) & (cellrand(ci, cj, sd + 13) < .30 + .5 * 在)
    v = np.where(有 & (r < 1), .030 + .028 * (t < cy - ry * .25) - .030 * (t > cy + ry * .4), v) - .034 * (有 & (r >= 1) & (r < 1.45) & (t > cy))
    return v * 安静, np.where(k == 1, 3.5, np.where(k == 3, 1.5, -1.5)) * 安静
def 冲沟(X, Y, L):
    """雨水从崖顶冲下来的竖沟：上头窄下头宽，左壁背光、右壁迎光，往下慢慢没了。"""
    v = np.zeros(X.shape)
    for x, y0, y1, w, sd in L:
        s = np.clip((Y - y0) / (y1 - y0), 0, 1); d = X - x - 7 * wave(Y, 83, sd) - 2.6 * wave(Y, 23, sd + 1) - .9 * wave(Y, 7, sd + 2); hw = w * (.35 + .65 * s) * (1 + .25 * bn(X * .2, Y, 9, 13, sd + 3)); k = np.clip(s * 9, 0, 1) * np.clip((1 - s) * 2.6, 0, 1) * (Y > y0)
        v += k * np.where((d > -hw) & (d < hw * .15), -.052, np.where((d >= hw * .15) & (d < hw), .026, 0)) - .018 * k * ((d > -hw * 1.9) & (d <= -hw))
    return v
沟 = {'上': ((1118, 12, 150, 5, 6201), (1420, 12, 90, 5, 6203), (1690, 12, 130, 7, 6205), (1902, 14, 96, 5, 6207), (2128, 34, 150, 6, 6209), (2362, 118, 250, 5, 6213)),
     '桥': ((7420, 905, 1120, 6, 6241), (7760, 900, 1060, 7, 6243), (8010, 900, 1090, 6, 6245), (11800, 905, 1080, 6, 6247), (12090, 900, 1120, 7, 6249), (12400, 905, 1100, 6, 6251)),
     '下': ((236, 184, 330, 6, 6221), (470, 184, 380, 6, 6223), (838, 184, 300, 7, 6225), (1010, 184, 370, 6, 6227), (1300, 184, 330, 5, 6229), (1548, 186, 330, 6, 6231))}
def 凹(X, Y, sd=6100):
    """这一点往里凹多少（0 硬层，往上是软层）。影子落在崖面上要跟着它拐。"""
    E_, K_, N_ = 层表(sd); y = Y + .045 * X + 8 * wave(X, 211, sd) + 3.4 * wave(X, 67, sd + 1); i = np.clip(np.searchsorted(E_, y, side='right') - 1, 0, len(E_) - 1); t = (y - E_[i]) / (N_[i] - E_[i]); return np.where(K_[i] == 2, np.round(4.5 * np.sin(np.pi * np.clip(t * .8 + .2, 0, 1))), -1.)
# ---------------------------------------------------------------- 人留下的痕迹：少，每样只在一处
GRASS = KG.ramp([(.24, .045, 118), (.36, .070, 118), (.48, .085, 114), (.60, .085, 106)], 9)
def 抹泥(B, m, x, y, w, h, sd):                         # 漏风的地方抹过的一块泥：平、浅一点，边上翘起来一线，掉了一角
    W, c = win(B, m, x - w, y - h, x + w, y + h); X, Y = W.X, W.Y; r = (np.abs(X - x) / (w / 2)) ** 3 + (np.abs(Y - y) / (h / 2)) ** 3 + .22 * bn(X, Y, 15, 11, sd); q = c & (r < 1) & ~(np.hypot((X - x - w * .36) / (w * .2), (Y - y + h * .3) / (h * .24)) + .3 * bn(X, Y, 5, 5, sd + 1) < 1); lab = KG.rgb2lab(W.a[q][:, :3]); md = np.median(lab[:, 0]); lab[:, 0] = np.round((md + .034 + .010 * (np.mod(np.hypot(X - x + w * .7, Y - y - h)[q] + 2 * wave(X[q], 23, sd + 2), 13) < 5)) / .0125) * .0125; lab[:, 1] *= .92; W.a[q, :3] = KG.lab2rgb(lab); 崖石_().调(W, q & ~np.roll(q, 1, 0), .028); 崖石_().调(W, c & ~q & np.roll(q, 1, 0), -.040); 崖石_().调(W, c & ~q & np.roll(q, 1, 1), -.030)
def 崖石_(): import 崖石; return 崖石
def 烟口(B, m, x, y, n, sd):                             # 里头那间屋的烟口：一截陶管头，熏黑一直往上拖，越往上越淡越宽
    W, c = win(B, m, x - 22, y - n - 8, x + 22, y + 12); X, Y = W.X, W.Y; s = np.clip((y - Y) / n, 0, 1); d = np.abs(X - x - 3 * wave(Y, 31, sd) * s) / (4 + 9 * s); k = (1.1 - d) * (1 - s) ** .7 + .22 * bn(X, Y, 5, 13, sd + 1); 崖石_().调(W, c & (Y < y) & (d < 1.15), -.026 * np.clip(np.floor(k * 4), 0, 3)); r = np.hypot(X - x, (Y - y) * 1.05); L(W, c & (r < 5.2), .47 - .10 * (Y > y + 1.5) - .05 * (X > x + 2), 集桥.STONE, 0); L(W, c & (r < 5.2) & (r > 3.9) & (Y < y - 2) & (X < x + 1), .56, 集桥.STONE, 0); L(W, c & (r < 3.3), .205, EARTH, 0); 崖石_().调(W, c & (r >= 5.2) & (r < 7.5) & (Y > y), -.045)
def 桩眼(B, m, L_):                                       # 从前搭梯子栈道留下的眼：黑的，底下的沿接着一点光
    for x, y, w in L_: W, c = win(B, m, x - 8, y - 8, x + 8, y + 8); q = c & (np.abs(W.X - x) < w) & (np.abs(W.Y - y) < w * .85) & ~((np.abs(W.X - x) > w - 1) & (np.abs(W.Y - y) > w * .85 - 1)); L(W, q, .225, EARTH, 0); 崖石_().调(W, c & np.roll(q, 1, 0) & ~q, .055); 崖石_().调(W, c & np.roll(q, -1, 1) & ~q, -.03)
def 凿痕(B, m, x, y, w, h, n, sd):                        # 一镐一镐刨出来的斜道子：一小片，长短不一
    r = np.random.default_rng(sd); W, c = win(B, m, x - w, y - h, x + w, y + h)
    for _ in range(n):
        a, b, l = x + w * .5 * r.uniform(-1, 1), y + h * .5 * r.uniform(-1, 1), r.uniform(4, 9); t = (W.Y - b) / l; q = c & (t >= 0) & (t < 1) & (np.abs(W.X - a + .45 * (W.Y - b)) < .9); 崖石_().调(W, q, -.030); 崖石_().调(W, c & np.roll(q, 1, 1) & ~q, .020)
def 草根(B, m, L_, 平=None):                                       # 檐缝里钻出来的一小丛：几根弯的草，底下拖两根干根
    for x, y, n, sd in L_:
        y = 平(x, y) if 平 else 檐(x, y) + (5 if x in (972, 1986) else 0); r = np.random.default_rng(sd); W, c = win(B, m, x - 16, y - 14, x + 16, y + 26)
        for i in range(n):
            a, l = r.uniform(-1.25, 1.25), r.uniform(6, 11)
            for t in np.linspace(0, 1, int(l * 2)): q = c & (np.abs(W.X - x - a * l * t) < .6 + .3 * (t < .4)) & (np.abs(W.Y - y + l * t * (1.15 - .95 * abs(a) * t)) < .6); W.idx(q, .15 + .22 * (i % 3) + .35 * t, GRASS, 0)
        for i in range(2): [崖石_().调(W, c & (W.X == round(x + 3 * i - 1 + 1.6 * math.sin(t * .4 + i))) & (W.Y == y + 1 + t), -.05) for t in range(int(r.uniform(7, 16)))]
def 碎陶(B, m, L_):                                       # 嵌在土层里的碎陶片：露一个角，上沿亮一线，底下一小道影
    for x, y, w, h, t, sd in L_:
        W, c = win(B, m, x - w - 4, y - w - 4, x + w + 4, y + w + 4); X, Y = W.X, W.Y; a, b = (X - x) * math.cos(t) + (Y - y) * math.sin(t), -(X - x) * math.sin(t) + (Y - y) * math.cos(t) + .10 * ((X - x) * math.cos(t)) ** 2 / w * 1.6; q = c & (np.abs(a) < w / 2 - .25 * (b + h / 2) * (a > 0)) & (np.abs(b) < h / 2); 崖石_().调(W, c & (np.roll(np.roll(q, 1, 0), 1, 1) | np.roll(q, 2, 0)) & ~q, -.045); L(W, q, .40 - .05 * (b > h * .1), BRICK_, 0); L(W, q & ~np.roll(q, 1, 0), .49, BRICK_, 0)
BRICK_ = KG.ramp([(.24, .070, 30), (.36, .095, 36), (.48, .100, 42), (.60, .085, 50), (.72, .066, 60)], 14)
def 橛子(B, m, L_):                                       # 钉在崖上的木橛子，挂着晒干的草把和一只小筐
    for x, y, 物, sd in L_:
        W, c = win(B, m, x - 14, y - 6, x + 18, y + 30); X, Y = W.X, W.Y; z = np.zeros(X.shape, bool)
        if 物 == '草把': w = 1.6 + 3.6 * np.clip((Y - y - 4) / 13, 0, 1) ** .8; z = c & (np.abs(X - x - .8 * wave(Y, 9, sd)) < w) & (Y > y + 1) & (Y < y + 17 + 2.5 * bn(X, 0 * Y, 3, 9, sd))
        if 物 == '筐': z = c & (np.abs(X - x) < 5.5 - .22 * (Y - y - 4)) & (Y >= y + 5) & (Y < y + 14)
        sh = np.zeros_like(z)
        for n in (2, 4): sh |= np.roll(np.roll(z, n, 1), n // 2, 0)
        崖石_().调(W, sh & ~z & c, -.045)
        if 物 == '草把': L(W, z, .47 + .06 * (np.mod(np.floor((X - x) * 1.3 + 40), 3) < 1) - .07 * (X > x + 1.5) - .05 * (Y > y + 13), 集桥.STONE, 0); L(W, z & (np.abs(Y - y - 5) < 1), .33, WOOD, 0)
        if 物 == '筐': L(W, z, .50 - .06 * (np.mod(np.floor(Y - y), 3) < 1) - .07 * (X > x + 1.5) + .07 * (Y < y + 6.5), WOOD, 0); L(W, c & (np.abs(np.hypot(X - x, (Y - y - 6) * .9) - 5.2) < .7) & (Y < y + 5), .40, WOOD, 0)
        L(W, c & (np.abs(Y - y - .4 * (X - x)) < 1.3) & (X > x - 2) & (X < x + 4), .50 - .12 * (Y > y + .4 * (X - x)), WOOD, 0)
def 檐(x, y, sd=6100):                                    # 离 y 最近的一条硬层，在 x 这儿的上沿
    Y = np.arange(y - 30., y + 31)[:, None]; X = np.full(Y.shape, float(x)); E_, K_, N_ = 层表(sd); u = Y + .045 * X + 8 * wave(X, 211, sd) + 3.4 * wave(X, 67, sd + 1) + 1.3 * wave(X, 19, sd + 2) + .7 * wave(X, 7, sd + 3); i = np.clip(np.searchsorted(E_, u, side='right') - 1, 0, len(E_) - 1); q = np.nonzero((K_[i] == 1)[1:, 0] & (K_[i] != 1)[:-1, 0])[0] + 1; return float(Y[q[np.argmin(np.abs(Y[q, 0] - y))], 0]) if len(q) else y
def 痕(K, o):
    """west、east 都画完以后再盖上去。"""
    X, Y = K.X, K.Y; m = o & (Y > np.round(__import__('铺崖').topb(K.xs + .5))[None] + 8)
    烟口(K, m, 2050, 98, 40, 6305)
    桩眼(K, m, ((1050, 40, 2.0), (1062, 84, 2.3), (1067, 118, 1.8))); [凿痕(K, m, *a) for a in ((1642, 128, 60, 22, 11, 6311), (1926, 88, 34, 26, 9, 6313), (2134, 74, 40, 20, 9, 6315), (978, 150, 40, 24, 8, 6317), (1050, 30, 40, 18, 7, 6319))]
    碎陶(K, m, ((1880, 126, 8, 4, -.1, 6343), (2012, 122, 9, 4.4, .2, 6344), (964, 112, 8, 4, .1, 6346))); 草根(K, m, ((972, 58, 6, 6321), (1556, 68, 7, 6323), (1868, 60, 6, 6325), (1986, 44, 6, 6327), (2176, 62, 7, 6329))); 橛子(K, m, ((1711, 78, '草把', 6331), (1722, 80, '草把', 6333), (1735, 77, '筐', 6335)))
# ---------------------------------------------------------------- 大面的边：一层一层各走各的
def 细表(sd):
    """把厚的软层再分成几小层；每小层记着往外伸（正）还是往里缩（负）多少。"""
    E_, K_, N_ = 层表(sd); r = np.random.default_rng(sd + 50); e, o = [], []
    for a, k, b in zip(E_, K_, N_):
        if k == 1: e.append(a); o.append(r.uniform(3, 11)); continue
        if k == 3: e.append(a); o.append(r.uniform(-3, 5)); continue
        y = a; first = True
        while first or b - y >= 5: e.append(y); o.append(-r.uniform(7, 14) if first else -r.uniform(16, 30) if r.uniform() < .16 else r.uniform(-9, 3)); first = False; y += r.uniform(6, 13)      # 剩下不到五格就并进去
    e = np.array(e); return e, np.r_[e[1:], e[-1] + 10], np.array(o), r.uniform(-7, 7, len(e))
def 错(X, Y, sd=6100):
    """每个像素去大面里查哪一点：横着按这一层伸缩多少，竖着取这一层的正中。返回 (伸缩, 摆动, 到层中间差几格)。"""
    e, n, o, w = 细表(sd); y = Y + .045 * X + 8 * wave(X, 211, sd) + 3.4 * wave(X, 67, sd + 1) + 1.3 * wave(X, 19, sd + 2) + .7 * wave(X, 7, sd + 3); i = np.clip(np.searchsorted(e, y, side='right') - 1, 0, len(e) - 1); h = n[i] - e[i]; u = np.clip((y - e[i]) / h, 0, 1); 圆 = (2 * u - 1) ** 2      # 硬的鼓出来、上下收圆；软的中间掏进去
    return o[i] - np.where(o[i] > 0, 5. * 圆, -4. * 圆) - np.where(o[i] > 0, 0, 3.), w[i] + 2.2 * wave(Y + 3 * o[i], 9, sd + 21) + 1.1 * wave(Y, 4, sd + 22), ((e[i] + n[i]) / 2 - y) * .62
def 面内(X, Y, C, P, xc):
    """P 是凿成折线的多边形；C 是 错() 的结果。"""
    z = [c for p, q in zip(P, P[1:] + P[:1]) for c in 崖石_().chip(p, q)[:-1]]; a = np.array(z); x0, y0 = np.floor(a.min(0)).astype(int) - 2; x1, y1 = np.ceil(a.max(0)).astype(int) + 3; im = Image.new('L', (x1 - x0, y1 - y0)); __import__('PIL.ImageDraw', fromlist=['x']).Draw(im).polygon([(p - x0, q - y0) for p, q in z], fill=255); M = np.array(im) > 0
    o, w, d = C; u = np.round(X - np.sign(X - xc) * o * np.clip(np.abs(X - xc) / 26, 0, 1) - w - x0).astype(int); v = np.round(Y + d - y0).astype(int); ok = (u >= 0) & (u < M.shape[1]) & (v >= 0) & (v < M.shape[0]); return ok & M[np.clip(v, 0, M.shape[0] - 1), np.clip(u, 0, M.shape[1] - 1)]
