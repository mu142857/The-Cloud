"""全镇的房子换成逆光（定调说明第 5～7 节）。原图一张不改，换好的存到 art/sand_town/逆光/，文件夹结构和原来一样。
逆光.py 车马店 下街   出两屏和换光前后对照。
每张图按类别换：RULE 里写着。侧边一律不勾亮：镜头左右走，太阳跟着屏幕，同一条边会一会儿朝太阳一会儿背太阳，只有朝天的边一直是对的。"""
import sys, json, hashlib; from pathlib import Path; HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent / '定调一屏')]
import 定稿 as D; from 光 import *
sys.path[:] = [q for q in sys.path if not q.endswith('定调一屏')] + [str(HERE)]; sys.path.insert(0, str(HERE))      # 那边也有一个 上街.py，别认错
ART = ROOT / 'art'; NEW = ART / 'sand_town/逆光'
sunx = lambda cx: 283 - .02 * (cx - 200)                 # 和定稿同一颗太阳：上街样图镜头 x 200 时在屏幕 283
# ---------------------------------------------------------------- 换光一律调 光.py 的 backlit()，勾边也用它的；这里只加两样：太艳的收一收，背后是暗崖的边打折
def cap(o):
    l = rgb2lab(o[..., :3]); C = np.hypot(l[..., 1], l[..., 2]) + 1e-9; l[..., 1:] *= (np.where(C > .090, .090 + (C - .090) * .40, C) / C)[..., None]; q = C > .090; o[q, :3] = lab2rgb(l[q]); return o
def lit(a, foot, bounce=2.3, base=.095, reach=150, shade=None, rim=True, k=.62, sky=None, soft=False):
    """k：背后不是天的边有多亮。sky：哪些像素背后是天。侧边不勾（不传 sunx）。"""
    if a.shape[0] < 20:                                  # backlit 要看头顶 16 格，矮的图上下垫空行再调
        P = lambda q: None if q is None else np.pad(q, ((20, 20), (0, 0)) + ((0, 0),) * (q.ndim - 2)); return lit(P(a), foot + 20, bounce, base, reach, P(shade), rim, k, P(sky), soft)[20:-20]
    p = dict(shade=shade, bounce=bounce, base=base, reach=reach, soft=soft); r0 = backlit(a, foot, rim=False, **p); o = cap(r0.copy())
    if not rim: return o
    r1 = backlit(a, foot, **p); z = (r1 != r0).any(-1); m = a[..., 3] > 127
    if not soft:                                         # 薄的（散在地上的草、叶尖）不勾，只提亮两成；叶子也不勾白
        e = edge(m, 0, 1); thin = e & (~shift(m, 0, -2, False) | (box(green(a) * 1., 1) > .2)); bad = thin | (shift(thin, 0, 1, False) & m); r1[bad] = r0[bad]; r1[thin, :3] = lift_(r0[thin, :3])
    K = np.full(z.shape, float(k)) if sky is None else np.where(sky | shift(sky, 0, 1, False), 1., k); q = K[z][:, None]; o[z, :3] = lab2rgb(rgb2lab(o[z, :3]) * (1 - q) + rgb2lab(r1[z, :3]) * q); return o
def green(a): l = rgb2lab(a[..., :3]); return (a[..., 3] > 127) & (box(((l[..., 1] < .002) & (l[..., 2] > .02)) * 1., 2) > .45)
# ---------------------------------------------------------------- 各类东西怎么换。dim：屋里、地下这种比 backlit 还暗的
def dim(a, base, gain, bounce, foot, reach, da=.016, db=.016, lo=.13):
    o = a.copy(); m = a[..., 3] > 127; l = rgb2lab(a[..., :3]); h = m.shape[0]; up = np.clip((foot - np.arange(h)) / reach, 0, 1)[:, None]; b = bounce * (1 - up) ** 1.3; N = base + (l[..., 0] - .30) * gain + .085 * b
    o[..., :3] = lab2rgb(np.stack([np.clip(N, lo, .93), l[..., 1] * .95 + da + .004 * b, l[..., 2] * .98 + db + .014 * b], -1)); o[~m] = 0; o[m, 3] = 255; return cap(o)
def lamp(a, foot, at, seed=3, base=.115, gain=.34):
    """屋里：真的暗。at = [(x, y, 半径, 多亮)]，一盏灯或者一口灶，一圈一圈分档亮起来。"""
    o = dim(a, base, gain, .5, foot, 60, .014, .008, .10); m = o[..., 3] > 0; h, w = m.shape; Y, X = np.mgrid[:h, :w]; l0 = rgb2lab(a[..., :3]); l = rgb2lab(o[..., :3]); g = np.zeros((h, w)); wob = (fbm(w, h, 15, 11, seed) - .5) * 34
    for x, y, r, k in at: q = np.clip(1 - (np.hypot(X - x, (Y - y) * 1.15) + wob) / r, 0, 1); g = np.maximum(g, k * np.ceil(q * 5) / 5)
    N = l[..., 0] * (1 - g) + (l0[..., 0] * .98 + .03) * g; o[..., :3] = np.where(m[..., None], lab2rgb(np.stack([N, l[..., 1] * (1 - g) + (l0[..., 1] + .030) * g, l[..., 2] * (1 - g) + (l0[..., 2] + .062) * g], -1)), 0); return o
def cloth(o, a, z): t = through(a); z = z & (a[..., 3] > 127); o[z] = t[z]; return o
def blank(w, h): l = Lay(0); l.w = w; l.h = h; l.a = np.zeros((h, w, 4), np.uint8); l.grid = lambda: np.meshgrid(np.arange(w) + 0., np.arange(h) + 0.); return l
GX0, GY0, GW_, GH_ = -2060, -270, 6200, 1050             # 夹层按全镇的坐标排一次，切开的图接起来不会断
_B = {}
def strata(x, y, w, h, seed=58):
    if seed not in _B: l = blank(GW_, GH_); _B[seed] = (bands(l, seed, (3, 9), 3.).astype(np.uint8), fbm(GW_, GH_, 30, 5, 71))
    i = np.clip(np.arange(h) + y - GY0, 0, GH_ - 1); j = np.clip(np.arange(w) + x - GX0, 0, GW_ - 1); return [q[np.ix_(i, j)] for q in _B[seed]]
def rock(a, x, y, v, gain, dark=.18, warm=1.5, mid=.60, smooth=0):       # 崖和剖面：原来的明暗留着，颜色换成夹层。v 可以是整张
    m = a[..., 3] > 127; h, w = m.shape; l = blank(w, h); L = rgb2lab(a[..., :3])[..., 0]; b, n = strata(x, y, w, h); clay(l, m, v + (L - mid) * gain + (n - .5) * .12, b, .0, .92, dark, 2, warm); return l.a
# ---------------------------------------------------------------- 房子：檐底的 y、墙脚的 y（本地坐标）
HOUSE = dict(che=dict(eave=((282, 17, 9.4), (351, 13, 0)), foot=407, room=(-898, 279, 214, 128)), gang=dict(eave=((339, 15, 10.6),), foot=401, room=(34, 336, 128, 64)), mian=dict(eave=((325, 17, 10.6),), foot=401, room=(226, 322, 206, 78)))
LAMP = dict(che=[(-786, 371, 56, .80)], mian=[(266, 374, 58, .95)], gang=[])       # 屋里亮着的：车马店梁上一盏灯，面铺灶里的火
def house(n, k, a, x, y, sky=None):
    H_ = HOUSE[n]; h, w = a.shape[:2]; Y = np.arange(h)[:, None] + y; X = np.arange(w)[None] + x; foot = H_['foot'] - y
    if k == '室内':
        o = lamp(a, foot, [(u - x, v - y, r, q) for u, v, r, q in LAMP[n]], base=.115)
        def dot(u, v, c): 0 <= v - y < h and 0 <= u - x < w and o.__setitem__((v - y, u - x), (*c, 255))
        if n == 'che': [dot(-786, v, D.G[4]) for v in range(352, 364)]; [dot(-786 + i, v, D.G[2] if v in (364, 365, 372) else (255, 246, 208) if abs(i) < 1 and 367 <= v <= 370 else (255, 206, 128)) for v in range(364, 373) for i in range(-2, 3) if not (v == 364 and abs(i) == 2)]
        if n == 'mian': [dot(u, v, (255, 240, 190) if v > t + 2 else (250, 176, 92)) for u, t in ((254, 372), (255, 369), (256, 367), (257, 370), (258, 373), (262, 374), (268, 374), (274, 372), (275, 369), (276, 366), (277, 368), (278, 371)) for v in range(t, 378)]
        return o
    z = np.zeros((h, w), bool)
    if k == '前墙':
        for e, d, per in H_['eave']: sc = np.abs(np.sin(X * np.pi / per)) * 2.2 if per else (noise(w, 1, 14, 9, 4)[0][None] - .5) * 3; z |= (Y >= e) & (Y < e + d + sc)
    return lit(a, foot, shade=z, rim=k == '屋身', sky=sky)
# ---------------------------------------------------------------- 哪张图怎么换
WALK_ = [(-1200, 405), (-1075, 405.4), (-911, 407.5), (-686, 404.3), (-552, 401.7), (-460, 400.5), (0, 402), (227, 401), (625, 398), (960, 399), (1440, 399)]
wline = lambda xs: np.interp(xs, *zip(*WALK_))
HUTS = __import__('叠顶').HUTS
CLOTH = {'车马店_后': [(-670, 381, -650, 397), (-638, 381, -618, 397)], '叠顶': [(262, 220, 292, 246), (322, 199, 342, 213)]}       # 挂着的布：太阳从背后透过来
DROP = ('影', '沉', '崖影', '树影', '剖影', '屋影')                                                    # 旧的影子都是左上来光画的，不要
def convert(n, a, x, y, sky):
    """n：图的路径；sky：这张图每个像素背后是不是天。返回换好的图，或者 None（不要了）。"""
    k = Path(n).stem; d = Path(n).parent.name; h, w = a.shape[:2]; m = a[..., 3] > 127; Y, X = np.mgrid[:h, :w]; X = X + x; Y = Y + y
    if any(q in k for q in DROP) or (d == '_层' and k == '墙根'): return None
    a = np.where(m[..., None], a, 0).astype(np.uint8); a[m, 3] = 255; gr = green(a); sk = sky if sky.any() else None
    if d in HOUSE: return house(d, k, a, x, y, sk)
    if k == 'cliff':                                     # 崖背着太阳，越往右越沉；底下挖空的地方最暗
        v0 = .30 + .16 * np.exp(-np.clip(X - 150, 0, 999) / 70.) - np.clip(Y - 230, 0, 170) * .0004; v0 = np.where(Y > 402, .13, v0); return rock(a, x, y, v0, np.where(Y > 402, .6, 1.5), .15, 1.2)
    if k in ('main', 'lower', 'upper'):
        W = wline(X[0])[None]; g = (Y >= W + (4 if d == '槐树下' else 1)) & m & (k == 'main'); o = lit(a, int(405 - y), 1.4, .10, 120, k=.5 if k == 'main' else .62, sky=sk)
        if g.any(): r = rock(a, x, y, .45 - np.clip(Y - W, 0, 70) * .0036, 1.5, .16, 1.2, mid=.52); q = rgb2lab(r[..., :3]) * .62 + rgb2lab(dim(a, .06, .70, 0, 1, 9)[..., :3]) * .38; o[g, :3] = lab2rgb(q)[g]
        if k == 'main': return ledge(o, a, X, Y, W, sky)
        return np.where(gr[..., None], lit(a, int(405 - y), 1.4, .10, 120, k=.8, sky=sk, soft=True), o).astype(np.uint8)
    if k == '叠顶':
        l = rgb2lab(a[..., :3]); q = m & (np.degrees(np.arctan2(l[..., 2], l[..., 1])) > 72) & (np.hypot(l[..., 1], l[..., 2]) > .05) & ~gr; b_ = a.copy(); l[..., 1:] *= .72; l[..., 1] += .010; b_[q, :3] = lab2rgb(l)[q]      # 黄墙压暗了会变芥末色，往土色收
        z = np.zeros((h, w), bool)
        for x0, x1, y0, yb in HUTS: sc = (noise(w, 1, 9, 9, int(x0))[0][None] - .5) * 3; z |= (X >= x0 - 1) & (X <= x1 + 1) & (Y > y0 + 2) & (Y < y0 + 10 + sc)
        o = lit(b_, 304 - y, 1.5, .075, 95, shade=z & m, k=.6, sky=sk)
        z = m & box_(X, Y, (326, 264, 334, 273)); o[z, :3] = np.where((X[z] == 330)[:, None], D.G[7], np.where((Y[z] > 269)[:, None], (252, 206, 132), (226, 158, 92)))      # 有一户亮着灯
        for b in CLOTH[k]: o = cloth(o, a, box_(X, Y, b) & (np.hypot(*np.moveaxis(rgb2lab(a[..., :3])[..., 1:], -1, 0)) > .03))
        return o
    if k.startswith('最前'): return front_(a, sky)
    if d == '_层' and k.split('_')[1:2] == ['墙']:       # 挂在墙上、摊在瓦上的，跟着那栋房子的光
        i = 'che' if '车马店' in k else k.split('_')[-1]; return house(i, '前墙', a, x, y) if i in HOUSE else lit(a, h, rim=False)
    if any(q in k for q in ('晾面', '布幌', '染布', '晾_')): return through(a)
    foot = 401 - y if y > 200 else h; z = np.zeros((h, w), bool)
    if k == '车马店_后': z = (X > -686) & (X < -600) & (Y > 352 + .13 * (X + 686)) & (Y < 366 + .13 * (X + 686)) & m & ~gr      # 草棚底下
    p = dict(bounce=1.15 if d != '_层' else 1.5, base=.10, reach=130, sky=sk); o = lit(a, foot, shade=z, rim=k not in ('陶铃一', '陶铃二', '陶铃三', '晾绳', '秋千'), **p)
    for b in CLOTH.get(k, ()): o = cloth(o, a, box_(X, Y, b))
    return np.where(gr[..., None], lit(a, foot, k=.8, soft=True, **p), o).astype(np.uint8)
def box_(X, Y, b): return (X >= b[0]) & (X <= b[2]) & (Y >= b[1]) & (Y <= b[3])
def ledge(o, a, X, Y, W, sky):                           # 街沿：没被崖挡住的地方，太阳擦着路面过来，一条发白的边；崖脚下只有一点反光
    h, w = X.shape; m = a[..., 3] > 127; g = m & (Y >= W); t = np.zeros_like(m); top = np.argmax(g, 0); flat_ = np.abs(Y[top, np.arange(w)] - W[0]) < 5; t[top, np.arange(w)] = g.any(0) & (box(np.repeat(flat_[None] * 1., 3, 0), 3)[1] > .95); n = noise(w, 1, 16, 9, 19)[0][None]; free = np.ones((1, w)); [free.__setitem__((0, slice(None)), np.where((X[0] > q['room'][0] - 3 + 3 * n[0]) & (X[0] < q['room'][0] + q['room'][2] + 3 * n[0]), .25, free[0])) for q in HOUSE.values()]; op = box(np.repeat(sky.any(0)[None], 3, 0) * 1., 9)[1][None]
    for i in (0, 1, 2): z = shift(t, 0, i, False) & m & (i < 1.6 + n * 1.8); v = np.clip(.40 + op * .42 * free + (n - .5) * .25 - i * .10, 0, .96); q = np.broadcast_to(tone(v, 19), m.shape); o[z, :3] = D.G[q[z]]
    return o
def front_(a, sky):                                      # 前景：几乎全暗，形状要认得出：留三档明暗，上沿一道暗红的边
    m = a[..., 3] > 127; L = rgb2lab(a[..., :3])[..., 0]; r = (L - L[m].min()) / (np.ptp(L[m]) + 1e-6); i = clean(tone(np.clip(r * .26 + .06, 0, .99), 19), 2, m); o = np.zeros_like(a); o[m, :3] = D.G[i[m]]; o[m, 3] = 255; e = edge(m, 0, 1); e &= long_(e) & shift(m, 0, -4, False); o[e, :3] = D.G[9]; o[shift(e, 0, 1, False) & m & ~e, :3] = D.G[6]; return o
