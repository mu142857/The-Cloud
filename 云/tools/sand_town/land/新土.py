"""定稿（大太阳、逆光）的地：晒裂的平地、切开的夹层、埋着的东西、地下的洞。颜色和夹层表都借 ../定调一屏/光.py。
坐标 = 本地坐标，噪声全按坐标取，所以分块画也接得上。Board 是一张图；face() 夹层，plane() 平地，relic() 埋着的东西。"""
from 镇 import *
sys.path.append(str(HERE_.parent / '定调一屏')); import 光 as KG
from 光 import table, backlit, RIM, RIM2, GLOW, lch
G = KG.ramp([(.165, .036, 352), (.205, .048, 8), (.26, .062, 18), (.335, .078, 27), (.43, .092, 35), (.54, .098, 44), (.66, .092, 54), (.78, .078, 66), (.88, .056, 78), (.945, .034, 88)], 19)      # 和 定稿.py 的地面同一条
clean, tone = KG.clean, KG.tone
def bn(x, y, a, b, s): return bnoise(x, y, a, b, s)                      # -1..1
def fb(x, y, a, b, s): return (bnoise(x, y, a, b, s) + .5 * bnoise(x, y, a / 2, b / 2, s + 1) + .25 * bnoise(x, y, a / 4, max(b / 4, 1.2), s + 2)) / 1.75
def ln(x, a, s): return (wave(x, a, s) + .5 * wave(x, a / 2.3, s + 1) + .25 * wave(x, a / 5.1, s + 2)) / 1.75
class Board:
    def __init__(s, x0, y0, w, h): s.x0, s.y0, s.w, s.h = x0, y0, w, h; s.Y, s.X = np.mgrid[y0:y0 + h, x0:x0 + w].astype(float); s.a = np.zeros((h, w, 4), np.uint8); s.xs = s.X[0]; s.flat = np.zeros((h, w), bool)
    def put(s, m, rgb): rgb = np.asarray(rgb); m = np.broadcast_to(m, s.X.shape); s.a[m, :3] = rgb if rgb.ndim == 1 else rgb[m]; s.a[m, 3] = 255
    def idx(s, m, v, pal, c=1): n = len(pal); s.put(m, np.asarray(pal)[clean(tone(np.clip(v, 0, .999), n), c, m)])
    def paste(s, im, x, y):                             # im 的左上角放在本地 (x, y)
        im = np.asarray(im); h, w = im.shape[:2]; x, y = int(round(x)) - s.x0, int(round(y)) - s.y0; a, b, c, d = max(x, 0), max(y, 0), min(x + w, s.w), min(y + h, s.h)
        if c > a and d > b: q = im[b - y:d - y, a - x:c - x]; m = q[..., 3] > 127; s.a[b:d, a:c][m] = q[m]; s.a[b:d, a:c, 3][m] = 255; s.flat[b:d, a:c][m] = False
# ---------------------------------------------------------------- 夹层
#        粉   橙   米   砖红  黄   灰玫瑰
HARD = np.array([.35, .30, 1., .05, .75, .12])
FAULT = [(-1752, 14, 7, -400, 900), (-1108, 18, 8, -400, 900), (-310, 20, 9, -400, 700), (398, -26, 11, -400, 586), (1010, -14, 6, -400, 470), (1690, -18, -11, -400, 900), (2140, 20, 8, 430, 900), (2770, 24, 10, -400, 592), (3330, 16, 9, -400, 900), (3905, 14, 8, -400, 900)]      # 错断：x、往右斜多少（每 100 像素）、错开几像素、从哪一行到哪一行。隔开五百像素以上，一屏最多一道
def seq(seed, kinds, y0=-600, y1=1100, p=(.21, .21, .18, .15, .15, .10)):
    r = np.random.default_rng(seed); e, k = [y0], []; last = -1
    while e[-1] < y1:
        n = int(r.choice(6, p=p))
        if n == last: continue
        lo, hi = kinds[int(r.choice(3, p=[.34, .42, .24]))]; e.append(e[-1] + r.uniform(lo, hi) * (.7 if n in (2, 3) else 1.05)); k.append(n); last = n
    return np.array(e), np.array(k + [0])
FACE, CAVEB = seq(31, ((1.6, 3.4), (4.5, 8.5), (10, 19))), seq(57, ((4, 7), (9, 15), (17, 27)))
QUIET = (.27, .30, .05, .18, .17, .03)      # 米和灰玫瑰少出，一屏三四道
SOLID = seq(64, ((5, 8), (14, 22), (26, 40)), p=QUIET)      # 实土：又宽又静
def geo(X, Y, warp=1.):                                 # 地层的坐标：整片慢慢起伏、错断、忽厚忽薄
    y = Y - 9 * wave(X, 690, 7) - 5 * wave(X, 233, 3) - 2 * wave(X, 71, 4); near = np.full(X.shape, 99.)
    for x, sl, t, y0, y1 in FAULT:                      # 断断续续：有的地方裂开一道口子，有的地方土只是弯下去，没有线
        sd = int(abs(x)); q = X - x - sl * (Y - 300) / 100 - (22 + .9 * abs(sl) - sl) * np.maximum(Y - 420, 0) / 100 - 5 * wave(Y, 61, sd) - 2.2 * wave(Y, 27, sd) - 1.1 * wave(Y, 7, sd + 1); on = np.clip((Y - y0) / 40, 0, 1) * np.clip((y1 - Y) / 40, 0, 1); op = np.clip(.45 + 1.5 * wave(Y, 47, sd + 2) + .5 * wave(Y, 13, sd + 3), 0, 1) * on
        y = y + t * on * np.clip(.5 + q / (1 + 34 * (1 - op)), 0, 1); near = np.minimum(near, np.abs(q) / np.maximum(.35 + 1.1 * op, .1) + 60 * (op < .22))
    return y + warp * (6.5 * bn(X, Y, 170, 27, 11) + 2.4 * bn(X, Y, 47, 12, 12) + .8 * bn(X, Y, 13, 6, 13)), near
def gul(X, Y, top, L):                                  # 冲沟：每道 (x, 顶, 底, 上宽, 下宽, 深)，尖尖的 V，越往下越宽
    z = np.zeros(X.shape); side = np.zeros(X.shape)
    for i, (x, y0, y1, a, b, d) in enumerate(L):
        t = np.clip((Y - y0) / (y1 - y0), 0, 1); c = x + 5 * wave(Y, 43, i + 60) + 1.6 * wave(Y, 11, i + 61); u = (X - c) / (a + (b - a) * t); q = np.clip(1 - np.abs(u), 0, 1) * (Y > y0) * np.clip((Y - y0) / 9, 0, 1) * np.clip((y1 - Y) / 12, 0, 1); z -= d * q; side = np.where(q > 0, np.sign(u) * (1 - .4 * np.abs(u)), side)
    return z, side
def ribs_(X, Y, a=34, seed=33):                         # 崖面上一道一道鼓出来的竖棱：宽窄不一，往下岔开。返回朝左还是朝右
    q = X + .20 * (Y - 300) * wave(X, 190, seed + 3) + 5 * wave(Y, 37, seed + 1) + 1.5 * wave(Y, 9, seed + 2); return np.clip((ln(q + 1.5, a, seed) - ln(q - 1.5, a, seed)) * a * .16, -1, 1) * np.clip(.45 + bn(X, Y, 120, 70, seed + 5), 0, 1)
def mute(T, k): lab = KG.rgb2lab(T.astype(np.uint8)); lab[..., 1:] *= k; return KG.lab2rgb(lab)      # 彩度乘 k
def face(B, m, v0, bands_=FACE, dark=.20, warm=1.5, gl=(), sun=1., rib=0., rough=1., air=0., crack=True, zadd=0, fold=.5, gain=.24, cm=1.):
    """切开的一面。v0：明暗的底（0..1，可以是整张）；硬层凸出来接一点光，软层凹进去，硬层底下压一道影子。"""
    X, Y = B.X, B.Y; gz, side = gul(X, Y, 0, gl) if gl else (0 * X, 0 * X); y, near = geo(X, Y); y = y + gz * fold; e, k = bands_; i = np.clip(np.searchsorted(e, y) - 1, 0, len(k) - 2); b = k[i]; th = e[i + 1] - e[i]; t = (y - e[i]) / th
    hd = HARD[b] * np.clip(.55 + .9 * bn(X, i * 9., 61, 9, 21), .1, 1.15)      # 硬层有的地方塌了，凸得少
    Z = 3.4 * hd * (1 - np.abs(2 * t - 1) ** 5) * np.clip(th / 6, .45, 1) + rough * (1.5 * bn(X, Y, 23, 9, 22) + .8 * bn(X, Y, 8, 5, 23)) + gz + zadd; P = np.pad(Z, 1, 'edge'); gy = (P[2:, 1:-1] - P[:-2, 1:-1]) / 2
    jw = 9 + 22 * cellrand(i, 7, 24); jx = X + 3 * wave(Y, 9, 25) + 40 * cellrand(i, 3, 26); j = np.floor(jx / jw); f = jx - j * jw; joint = (f < 1.1) & (hd > .45) & (th > 3.5) & (cellrand(j, i, 27) > .35)
    v = v0 + gain * np.clip(gy, -1.1, 1.1) + .10 * (hd - .35) + (cellrand(j, i, 28) - .5) * .10 * (hd > .4) + .07 * fb(X, Y, 31, 5, 29) + sun * side * .13 + (rib * ribs_(X, Y) if np.any(rib) else 0) - .10 * np.clip(-gz / 5, 0, 1)
    if crack: v = v - .20 * (near < .8) - .06 * (near < 2.6)
    v = v - .17 * joint; T = table(air, 1., dark, warm); T = T if cm == 1 else mute(T, cm); q = clean(tone(np.clip(v, 0, .999), KG.NV), 1, m); B.put(m, T[b, q]); B.b = b; B.Z = Z; return v
# ---------------------------------------------------------------- 平地
def plates(x, y, a, b, seed):                           # 一块块裂开的泥：返回（离缝多远，每块的随机数，这一点在块里偏上还是偏下）
    x = x + 3.2 * bn(x, y, 9, 4, seed + 1); y = y + 1.1 * bn(x, y, 9, 4, seed + 2); ix, iy = np.floor(x / a), np.floor(y / b); d1 = np.full(x.shape, 1e9); d2 = d1.copy(); v = np.zeros(x.shape); r = v.copy()
    for dj in (-1, 0, 1):
        for di in (-1, 0, 1):
            i, j = ix + di, iy + dj; cx = (i + .12 + .76 * cellrand(i, j, seed + 3)) * a; cy = (j + .12 + .76 * cellrand(i, j, seed + 4)) * b; d = np.hypot((x - cx) / a, (y - cy) / b) * a; c = d < d1; d2 = np.where(c, d1, np.minimum(d2, d)); v = np.where(c, cellrand(i, j, seed + 5), v); r = np.where(c, (y - cy) / b, r); d1 = np.where(c, d, d1)
    return d2 - d1, v, r
def plane(B, m, g, sun=None, ruts=((12, 3), (28, 4)), lift=0., stones_=1.):
    """太阳底下的平地，朝镜头铺下来，照 定稿.ground()：扁笔触顺着地走，裂缝稀稀几条细暗线，不勾亮边，越往下越暗。g：每一列的脚下。
    脚下 46 像素（脚底在屏幕 224）到 67 像素（203）之间沉到暗，所以两种镜头高度都有暗的底。"""
    X = B.X; d = B.Y - g[None]; p = 70 * np.log1p(np.maximum(d, 0) / 70); n = .72 * fb(X, p, 38, 4.4, 101) + .42 * fb(X, p, 120, 9, 104); hot = .21 + .08 * wave(X, 420, 102) if sun is None else .06 + .30 * np.exp(-np.abs(X - sun) / 210)
    q = .59 + hot + .25 * n - np.clip(d, 0, 34) * .0050 - np.clip(d - 34, 0, 34) * .0098 - np.clip(d - 68, 0, 60) * .002 + lift; rut_, lip_ = np.zeros(X.shape, bool), np.zeros(X.shape, bool)
    for o, sd in ruts:
        z = d - o - 5 * wave(X, 150, sd) - 2 * wave(X, 41, sd + 1); W = 3.2 + 1.5 * wave(X, 40, sd + 2); on = np.clip(.6 + wave(X, 93, sd + 3), 0, 1); q = q - np.where((z >= 0) & (z < W), .17 * on, 0) + np.where((z >= W) & (z < W + 1.6), .06 * on, 0); rut_ |= (z >= 0) & (z < W) & (on > .4); lip_ |= (z >= W) & (z < W + 1.6) & (on > .4)
    e, r, rel = plates(X, p, 41, 8.5, 110); z = (d > 6) & (np.abs(X - 250 * np.round(X / 250) - 90 * bn(np.round(X / 250) * 250, 0 * X, 97, 9, 125)) < 58 + 14 * bn(X, p, 23, 9, 126)) & (cellrand(np.round(X / 250), 3, 127) > .42) & (fb(X, p, 60, 11, 120) > -.10); q = np.where(z, q + (r - .5) * .06, q)      # 裂泥：一屏最多一小片
    ck = z & (e < 1.15 + .5 * bn(X, p, 21, 7, 121)) & (bn(X, p, 17, 5, 128) > -.35); q = np.where(ck, q - .22, q)
    q = np.where(np.abs(d - 1) < 2.4, q + .10, q); B.idx(m, np.clip(q, .02, .965), G, 2); B.flat |= m; B.q = np.clip(q, .02, .965); B.rel = dict(缝=ck, 块=np.where(z, r - .5, 0) * .6, 辙=rut_, 辙边=lip_); B.pm = m & (B.a[..., 3] > 0); B.n = n; B.hot = hot; B.bare = B.a.copy()      # 起伏交给 影子.py：影子的边要被它们打断
    if stones_:                                         # 稀稀几块土坷垃，暗的，不勾亮
        xs = B.xs
        for x in np.arange(math.floor(B.x0 / 31.) * 31, B.x0 + B.w + 31, 31):
            k = int(x // 31); c = lambda i: float(cellrand(k, i, 131))
            if c(5) > .5 * stones_: continue
            x_ = x + 28 * c(6); dy = 7 + 40 * c(7); y_ = float(np.interp(x_, xs, g)) + dy; w = 1.6 + 2.2 * c(8); u = np.abs((B.X - x_) / (w * 1.4)) ** 1.5 + np.abs((B.Y - y_ + (c(9) - .5) * .5 * (B.X - x_)) / (w * .62)) ** 1.5; o = (u < 1) & m; B.put(o, G[4 if dy > 28 else 6])
def hollow(xs, c, wl, wr, d0, seed=140, deep=74):       # 一处塌口，浅碗形：c 最靠里的地方，断在脚下 d0 像素；往左 wl、往右 wr 斜着没进画面底，一阶一阶的，左右不一样。没塌的列 = 999
    w = 6 * wave(xs, 29, seed + 3) + 3 * wave(xs, 9, seed + 4); u = np.where(xs < c, (c - xs + w) / wl, (xs - c + w) / wr); u = np.clip(np.abs(u), 0, 1.2); k = 7 + 2 * wave(xs, 61, seed + 6); u = np.minimum(u, 1); v = deep * u * u * (3 - 2 * u); st = np.floor(v / k + .45 * wave(xs, 17, seed + 5)) * k; e = d0 + .4 * v + .6 * np.maximum(st, 0) + 3.4 * wave(xs, 43, seed) + 1.8 * np.round(1.4 * wave(xs, 12, seed + 1)) + .8 * wave(xs, 4, seed + 2)
    return np.where((xs < c - wl * 1.06) | (xs > c + wr * 1.06), 999., np.maximum(np.round(e), d0 - 3))
def bank(B, g, lip, bot=None, v0=.36, fall=.0040, **k):
    """平地 + 塌口。lip：每列断在多深（hollow() 给的，几处取最小）。断口：上沿一层晒硬的壳，有厚度、边是碎的；壳底下掏空了，一道深影；再往里才是夹层，全落在暗里。"""
    d = B.Y - g[None]; L = lip[None]; X, Y = B.X, B.Y; m = (d >= 0) if bot is None else (d >= 0) & (Y < bot); fm = m & (d >= L); dp = d - L; L_ = np.convolve(np.pad(np.minimum(lip, 120.), 4, 'edge'), np.ones(9) / 9, 'valid'); dp = dp / np.sqrt(1 + np.gradient(L_) ** 2)[None]; th = np.round(4. + 1.5 * wave(B.xs, 23, 150) + 1.3 * wave(B.xs, 7, 151))[None]; plane(B, m & (d < L), g); q0 = B.q
    if fm.any():
        face(B, fm, np.maximum(v0 - np.clip(dp, 0, 200) * fall, .09) - .34 * np.exp(-np.maximum(dp - th, 0) / 6.5), dark=.165, warm=.8, gain=.17, **k)
        c = fm & (dp < th); jx = X + 2 * wave(Y, 5, 152); jw = 7 + 9 * cellrand(np.floor(X / 40), 3, 153); f = np.mod(jx, jw); B.idx(c, np.clip(q0 * .74 - .02 - .045 * dp + .10 * bn(X, Y, 9, 3, 154) - .16 * (f < 1.1), .12, .72), G, 1)      # 壳的厚度
        sag = m & (d < L) & (d > L - 3.4 - 2 * bn(X, Y, 11, 4, 155)); shade(B, sag, .10); hot = m & (d == L - 1) & (bn(X, 0 * Y, 6, 9, 156) > -.1); B.idx(hot, np.clip(B.q + .10, 0, .93), G)      # 边往下沉一点，沿上断断续续一线光
        for x in np.arange(math.floor(B.x0 / 17.) * 17, B.x0 + B.w, 17):      # 掉下去的壳：斜着卡在坑里，越掉越暗
            k_ = int(x // 17); r = lambda i: float(cellrand(k_, i, 157)); i = int(x + 12 * r(1)) - B.x0
            if not 0 <= i < B.w or lip[i] > 70 or r(2) > .55: continue
            y = g[i] + lip[i] + 7 + 13 * r(3) ** 1.4; w, h = 3 + 6 * r(4), 1.6 + 1.6 * r(5); a = (r(6) - .5) * 1.3; u = (X - B.xs[i]) * math.cos(a) + (Y - y) * math.sin(a); v = -(X - B.xs[i]) * math.sin(a) + (Y - y) * math.cos(a); o = (np.abs(u) < w) & (np.abs(v) < h + .8 * bn(X, Y, 4, 3, 158)) & fm & (dp > th); B.put(o, G[4]); t_ = o & ~KG.shift(o, 0, 1, False); B.put(t_, G[7 if r(3) < .5 else 6])
    B.flat &= ~fm; return fm, dp
# ---------------------------------------------------------------- 埋着的东西：用浮雕画形，这里换成逆光
def relic(B, fn, base=.34, up=.42, rim=None, fade=None, dark=.17, warm=.8, box_=None, amb=None, gain=1., clip=None):
    """fn(S) 在一张空的浮雕板上画。朝天的面亮，朝下的暗。rim：最上面那条边多亮的地方勾一道。amb：整张的明暗加减。"""
    x0, y0, w, h = box_ or (B.x0, B.y0, B.w, B.h); S = Relief(x0, y0, w, h, base=400); fn(S); m = S.I >= 0; Z = np.where(m, S.Z, S.Z[m].min() - 2 if m.any() else 0); P = np.pad(Z, 1, 'edge'); gx = np.clip((P[1:-1, 2:] - P[1:-1, :-2]) / 2, -2, 2); gy = np.clip((P[2:, 1:-1] - P[:-2, 1:-1]) / 2, -2, 2); n = np.sqrt(1 + gx * gx + gy * gy)
    v = base + up * gy / n + .05 * gain * S.K + (0 if amb is None else amb) + .05 * fb(S.X, S.Y, 9, 5, 150); out = np.zeros((h, w, 4), np.uint8)
    for i, M in enumerate(S.M):
        z = S.I == i
        if not z.any(): continue
        t = np.linspace(0, 1, 8); L0 = dark + (M.L - .6) * .25; c = lch(L0 + (min(M.L * 1.12, .96) - L0) * t, (.044 + .24 * M.C) * (1 - t) + M.C * 1.15 * t, M.h + (30 - M.h) * (1 - t) ** warm); out[z, :3] = c[tone(np.clip(v, 0, .999), 8)][z]; out[z, 3] = 255
    out[m] = despeckle(out.copy(), max_dL=.08, passes=1)[0][m]
    if rim is not None: e = m & ~KG.shift(m, 0, 1, False); out[e & rim(S), :3] = RIM2
    if clip is not None: out[~clip] = 0
    B.paste(out, x0, y0); return m, S
def shade(B, m, k, floor=3):                            # 一块地方压暗：往地面那条色阶的深处走
    m = np.broadcast_to(m, B.X.shape) & (B.a[..., 3] > 0); lab = KG.rgb2lab(B.a[m][:, :3]); k = np.broadcast_to(k, B.X.shape)[m]; lab[:, 0] = np.maximum(lab[:, 0] * (1 - k), .15); lab[:, 1:] *= (1 - .38 * k)[:, None]; B.a[m, :3] = KG.lab2rgb(lab)
