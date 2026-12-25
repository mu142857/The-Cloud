"""全镇的房子换成逆光（定调说明第 5～7 节）。原图一张不改，换好的存到 art/sand_town/逆光/，文件夹结构和 art/sand_town/ 一样。
逆光.py            全部重出
逆光.py pi 拉坯铺   只出名字里带这些字的
只管房子和 标杆_镇里；地面、崖、背景、小物件归别的对话。拼整屏看：../把关/拼屏.py。
侧边一律不勾亮：镜头左右走，太阳跟着屏幕，同一条边会一会儿朝太阳一会儿背太阳，只有朝天的边一直是对的。"""
import sys, json; from pathlib import Path; HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent / '定调一屏')]
import 定稿 as D; from 光 import *
sys.path[:] = [q for q in sys.path if not q.endswith('定调一屏')] + [str(HERE)]; sys.path.insert(0, str(HERE)); sys.path.append(str(HERE.parent / '小东西'))      # 那边也有一个 上街.py，别认错
import 屏 as PS
from PIL import Image
ST = ROOT / 'art/sand_town'; NEW = ST / '逆光'; ML = ST / '标杆_镇里/_层'; MI = ST / '标杆_镇里/件'
rgba = lambda p: np.array(Image.open(p).convert('RGBA'))
# ---------------------------------------------------------------- 换光一律调 光.py 的 backlit()，勾边也用它的；这里另外管颜色
def cap(o):                                              # 太艳的收一收
    l = rgb2lab(o[..., :3]); C = np.hypot(l[..., 1], l[..., 2]) + 1e-9; q = C > .090; l[..., 1:] *= (np.where(q, .090 + (C - .090) * .40, C) / C)[..., None]; o[q, :3] = lab2rgb(l[q]); return o
KEEP = 1.18; WARM = (.006, .010, .006)                   # backlit 把所有东西都往黄褐推，灰木板和粉瓦就分不开了：本色之间的差别放大一点，再整体暖一点点
def hue_(o, a, foot, bounce, reach):
    l = rgb2lab(o[..., :3]); s = rgb2lab(a[..., :3]); up = np.clip((foot - np.arange(a.shape[0])) / reach, 0, 1)[:, None]; b = bounce * (1 - up) ** 1.3
    for i, (mid, w, g) in enumerate(((.022, WARM[0], .001), (.034, WARM[1], WARM[2]))): l[..., i + 1] = mid + (s[..., i + 1] - mid) * KEEP + w + g * b
    k = np.clip((.36 - l[..., 0]) / .22, 0, 1)[..., None]; l[..., 1:] = l[..., 1:] * (1 - .35 * k) + np.array([.022, .022]) * .35 * k      # 越暗越往暖褐靠，暗处不发青
    m = a[..., 3] > 127; o[m, :3] = lab2rgb(l)[m]; return o
def lit(a, foot, bounce=2.3, base=.095, reach=150, shade=None, rim=True, k=.62, sky=None, soft=False):
    """k：背后不是天的边有多亮。sky：哪些像素背后是天。侧边不勾（不传 sunx）。"""
    p = dict(shade=shade, bounce=bounce, base=base, reach=reach, soft=soft); r0 = backlit(a, foot, rim=False, **p); o = cap(hue_(r0.copy(), a, foot, bounce, reach))
    if not rim: return o
    r1 = backlit(a, foot, **p); z = (r1 != r0).any(-1)
    K = np.full(z.shape, float(k)) if sky is None else np.where(sky, 1., k); q = K[z][:, None]; o[z, :3] = lab2rgb(rgb2lab(o[z, :3]) * (1 - q) + rgb2lab(r1[z, :3]) * q); return o
def green(a): l = rgb2lab(a[..., :3]); return (a[..., 3] > 127) & (box(((l[..., 1] < .002) & (l[..., 2] > .02)) * 1., 2) > .45)
def dim(a, base, gain, bounce, foot, reach, lo=.13):     # 屋里：比 backlit 还暗
    o = a.copy(); m = a[..., 3] > 127; l = rgb2lab(a[..., :3]); up = np.clip((foot - np.arange(m.shape[0])) / reach, 0, 1)[:, None]; N = base + (l[..., 0] - .30) * gain + .085 * bounce * (1 - up) ** 1.3
    o[..., :3] = lab2rgb(np.stack([np.clip(N, lo, .93), l[..., 1] * .9 + .010, l[..., 2] * .9 + .008], -1)); o[~m] = 0; o[m, 3] = 255; return cap(o)
def lamp(a, foot, at, seed=3, base=.115, gain=.34):
    """屋里：真的暗。at = [(x, y, 半径, 多亮)]，一盏灯或者一口灶，一圈一圈分档亮起来。"""
    o = dim(a, base, gain, .5, foot, 60, .10); m = o[..., 3] > 0; h, w = m.shape; Y, X = np.mgrid[:h, :w]; l0 = rgb2lab(a[..., :3]); l = rgb2lab(o[..., :3]); g = np.zeros((h, w)); wob = (fbm(w, h, 15, 11, seed) - .5) * 34
    for x, y, r, k in at: q = np.clip(1 - (np.hypot(X - x, (Y - y) * 1.15) + wob) / r, 0, 1); g = np.maximum(g, k * np.ceil(q * 5) / 5)
    N = l[..., 0] * (1 - g) + (l0[..., 0] * .98 + .03) * g; o[..., :3] = np.where(m[..., None], lab2rgb(np.stack([N, l[..., 1] * (1 - g) + (l0[..., 1] + .030) * g, l[..., 2] * (1 - g) + (l0[..., 2] + .062) * g], -1)), 0); return o
def cloth(o, a, z): t = through(a); z = z & (a[..., 3] > 127); o[z] = t[z]; return o
def blank(w, h): l = Lay(0); l.w = w; l.h = h; l.a = np.zeros((h, w, 4), np.uint8); l.grid = lambda: np.meshgrid(np.arange(w) + 0., np.arange(h) + 0.); return l
# ---------------------------------------------------------------- 每栋房子：檐底的线（本地坐标，斜的写几个点）、影子深多少、瓦的波纹宽（0 = 直檐）
E = lambda y, d, per=0, *x: ([(-9999, y), (9999, y)] if np.isscalar(y) else y, d, per, x or (-9999, 9999))
HOUSE = dict(che=(E(282, 17, 9.4), E(351, 13)), gang=(E(339, 15, 10.6),), mian=(E(325, 17, 10.6),), pi=(E(279, 12), E(349, 17)), yan=(E([(904, 293), (972, 250), (1040, 293)], 11), E(345, 14, 8.5)),
             piao=(E(57, 17, 8.2), E(124, 13)), bank=(E(63, 9), E(117, 6)), liang=(E([(660, 119), (751, 68), (842, 119)], 13),), tuo=(E([(894, 127), (1004, 100)], 11),), shu=(E(111, 14, 9.),),
             pu=(E(340, 15, 10.6),), peng=(E([(1638, -66), (1774, -51)], 12),), yao=())
FOOT = dict(che=407, gang=401, mian=401, pi=402, yan=399, piao=180, bank=181, liang=180, tuo=180, shu=180, pu=399, peng=10)
# 全镇亮着的灯，一屏最多一处。车马店：梁上一盏灯，修车轮的人在底下干活。面铺：灶里的火，正在下面条
LAMP = dict(che=[(-786, 371, 56, .80)], mian=[(266, 374, 58, .95)])
def dots(o, x, y, n):
    h, w = o.shape[:2]
    def dot(u, v, c): 0 <= v - y < h and 0 <= u - x < w and o.__setitem__((v - y, u - x), (*c, 255))
    if n == 'che': [dot(-786, v, D.G[4]) for v in range(352, 364)]; [dot(-786 + i, v, D.G[2] if v in (364, 365, 372) else (255, 246, 208) if abs(i) < 1 and 367 <= v <= 370 else (255, 206, 128)) for v in range(364, 373) for i in range(-2, 3) if not (v == 364 and abs(i) == 2)]
    if n == 'mian': [dot(u, v, (255, 240, 190) if v > t + 2 else (250, 176, 92)) for u, t in ((254, 372), (255, 369), (256, 367), (257, 370), (258, 373), (262, 374), (268, 374), (274, 372), (275, 369), (276, 366), (277, 368), (278, 371)) for v in range(t, 378)]
    return o
def shear(a, x, back=False):                             # 窑是斜的：按坡拉平，勾完边再斜回去
    d = np.round(.352 * (np.arange(a.shape[1]) + x - 1700)).astype(int); H = a.shape[0] - (back and d.max()); o = np.zeros((H + (0 if back else d.max()), *a.shape[1:]), a.dtype)
    for i, t in enumerate(d):
        if back: o[:, i] = a[t:t + H, i]
        else: o[t:t + H, i] = a[:, i]
    return o
def eaves(n, X, Y):
    z = np.zeros(X.shape, bool)
    for pts, d, per, (x0, x1) in HOUSE.get(n, ()):
        e = np.interp(X[0], *zip(*pts))[None]; sc = np.abs(np.sin(X[:1] * np.pi / per)) * 2.2 if per else (noise(X.shape[1], 1, 14, 9, 4)[0][None] - .5) * 3; z |= (Y >= e) & (Y < e + d + sc) & (X >= x0) & (X <= x1)
    return z
def tilt(a, x, y, sky, f):                               # f 在拉平的图上算
    o = f(shear(a, x), shear(sky, x)); return shear(o, x, True)
def house(n, k, a, x, y, sky):
    h, w = a.shape[:2]; Y, X = np.mgrid[:h, :w]; Y = Y + y; X = X + x
    if n == 'yao': return tilt(a, x, y, sky, lambda q, s: lamp(q, 420 - y, [], base=.115) if k == '室内' else lit(q, 420 - y, rim=k == '屋身', sky=s, base=.085))
    foot = FOOT[n] - y
    if k == '室内': return dots(lamp(a, foot, [(u - x, v - y, r, q) for u, v, r, q in LAMP.get(n, ())], base=.115), x, y, n)
    if k == '漏光': return through(a)
    o = lit(a, foot, shade=eaves(n, X, Y) if k == '前墙' else None, rim=k in ('屋身', '前景', '补瓦'), sky=sky)
    for b in HCLOTH.get(n, ()): o = cloth(o, a, box_(X, Y, b)) if k == '前墙' else o
    return o
HCLOTH = dict(piao=[(292, 62, 322, 103), (328, 62, 357, 90), (364, 62, 390, 88)], bank=[(782, 9, 802, 28)], pi=[(640, 336, 692, 356), (640, 236, 676, 250)])      # 衣服、旗、棚布：太阳从背后透过来
# ---------------------------------------------------------------- 标杆_镇里 的层和件
HUTS = __import__('叠顶').HUTS
CLOTH = {'车马店_后': [(-670, 381, -650, 397), (-638, 381, -618, 397)], '叠顶': [(262, 220, 292, 246), (322, 199, 342, 213)]}
OLD = ('影', '沉', '墙根')                                 # 左上来光画的旧影子：换成全透明的一张
OWNER = {'车马店': 'che', '通铺': 'pu', '粮仓': 'liang', '鸽子房': 'shu', '缸婆': 'gang', '面铺': 'mian', '拉坯铺': 'pi', '坡顶': 'peng'}
def box_(X, Y, b): return (X >= b[0]) & (X <= b[2]) & (Y >= b[1]) & (Y <= b[3])
def layer(k, a, x, y, sky):
    h, w = a.shape[:2]; m = a[..., 3] > 127
    if any(q in k for q in OLD): return np.zeros_like(a)
    if k.endswith('_光'): return a                        # 屋里照进来的光，本来就是暖的
    Y, X = np.mgrid[:h, :w]; X = X + x; Y = Y + y; a = np.where(m[..., None], a, 0).astype(np.uint8); a[m, 3] = 255; gr = green(a)
    if k.startswith('屋里_'): n = k.split('_')[1]; return lamp(a, FOOT[n] - y, [(u - x, v - y, r, q) for u, v, r, q in LAMP.get(n, ())], base=.115)
    if k in SLOPE: return slow(k, a, x, y)
    if k.startswith('最前'): return front_(a, sky)
    if k == '叠顶':
        l = rgb2lab(a[..., :3]); q = m & (np.degrees(np.arctan2(l[..., 2], l[..., 1])) > 72) & (np.hypot(l[..., 1], l[..., 2]) > .05) & ~gr; b_ = a.copy(); l[..., 1:] *= .72; l[..., 1] += .010; b_[q, :3] = lab2rgb(l)[q]      # 黄墙压暗了会变芥末色，往土色收
        z = np.zeros((h, w), bool)
        for x0, x1, y0, yb in HUTS: sc = (noise(w, 1, 9, 9, int(x0))[0][None] - .5) * 3; z |= (X >= x0 - 1) & (X <= x1 + 1) & (Y > y0 + 2) & (Y < y0 + 10 + sc)
        lo = lit(b_, 304 - y, 1.5, .075, 95, shade=z & m, k=.6, sky=sky); up = lit(b_, 180 - y, 1.5, .095, 95, shade=z & m, sky=sky); o = np.where((Y < 190)[..., None], up, lo).astype(np.uint8)
        for b in CLOTH[k]: o = cloth(o, a, box_(X, Y, b) & (np.hypot(*np.moveaxis(rgb2lab(a[..., :3])[..., 1:], -1, 0)) > .03))
        return o
    if any(q in k for q in ('晾面', '布幌', '染布', '晾_')): return through(a)
    if k.startswith('龙窑'):
        def f(q, s): g = green(q); return np.where(g[..., None], lit(q, 420 - y, k=.8, soft=True, sky=s), lit(q, 420 - y, base=.085, sky=s, rim='墙' not in k)).astype(np.uint8)
        return tilt(a, x, y, sky, f)
    if '_墙' in k:                                       # 挂在墙上、摊在瓦上的，跟着那栋房子的光
        n = k.split('_')[-1]; n = n if n in HOUSE else OWNER.get(k.split('_')[0], ''); foot = FOOT.get(n, 401 if y > 200 else 180) - y; return lit(a, foot, shade=eaves(n, X, Y), rim=False)
    foot = (401 if y + h > 260 else 180 if y + h > 30 else 10) - y; z = np.zeros((h, w), bool)
    if k == '车马店_后': z = (X > -686) & (X < -600) & (Y > 352 + .13 * (X + 686)) & (Y < 366 + .13 * (X + 686)) & m & ~gr      # 草棚底下
    p = dict(bounce=1.5, base=.10, reach=130, sky=sky); o = lit(a, foot, shade=z, rim=k not in ('陶铃一', '陶铃二', '陶铃三', '晾绳', '秋千'), **p)
    for b in CLOTH.get(k, ()): o = cloth(o, a, box_(X, Y, b))
    return np.where(gr[..., None], lit(a, foot, k=.8, soft=True, **p), o).astype(np.uint8)
# 后两排：上半截是人家，下半截是一面土坡。坡从哪儿起（图里的 x, y）；隔着的空气、压平、中间明度
SLOPE = dict(后一=([(0, 212), (196, 216), (274, 214), (276, 176), (404, 172), (408, 161), (1250, 161)], (.18, .55, .47), 7), 后二=([(0, 226), (256, 233), (326, 233), (330, 206), (378, 204), (382, 180), (470, 178), (474, 168), (1230, 170)], (.42, .45, .60), 8))
def slow(k, a, x, y):
    pts, air, seed = SLOPE[k]; h, w = a.shape[:2]; m = a[..., 3] > 127; o = hazy(a, *air); gr = box(green(a) * 1., 1) > .4; Y, X = np.mgrid[:h, :w]; c = np.interp(np.arange(w), *zip(*pts)); z = m & (Y > c[None] + (noise(w, 1, 30, 9, seed)[0][None] - .5) * 7) & ~gr
    l = blank(w, h); gl, fc = gullies(l, c[None] - 8, seed + 20, 46 if k == '后一' else 30); b = bands(l, seed + 70, (10, 26), 5., gl * .7); q = .50 + fc * .11 + (fbm(w, h, 70, 14, seed + 2) - .5) * .20; clay(l, z, q, b, air[0], 1., .20, 2); u = rgb2lab(l.a[..., :3]); mid = np.median(u[z], 0); u = mid + (u - mid) * np.array([.75, .6, .6])      # 条纹收一收，别抢房子
    v = np.clip((Y + y - 236 + (fbm(w, h, 90, 16, 9) - .5) * 60) / 165, 0, 1) ** 1.5 * (.95 if k == '后一' else .8); v = np.floor(v * 9) / 9; A = rgb2lab(np.array(lch(.93, .062, 70))[None])[0]; u = u * (1 - v[..., None]) + A * v[..., None]; o[z, :3] = lab2rgb(u)[z]; return o      # 坡脚的尘土接住太阳，越往下越亮
def front_(a, sky):                                      # 前景：几乎全暗，形状要认得出：留三档明暗，上沿一道暗红的边
    m = a[..., 3] > 127; L = rgb2lab(a[..., :3])[..., 0]; r = (L - L[m].min()) / (np.ptp(L[m]) + 1e-6); i = clean(tone(np.clip(r * .26 + .06, 0, .99), 19), 2, m); o = np.zeros_like(a); o[m, :3] = D.G[i[m]]; o[m, 3] = 255; e = edge(m, 0, 1); e &= long_(e) & shift(m, 0, -4, False); o[e, :3] = D.G[9]; o[shift(e, 0, 1, False) & m & ~e, :3] = D.G[6]; return o
# ---------------------------------------------------------------- 全部走一遍。次序和 小东西/屏.py 一样，一边走一边记下哪儿背后已经有东西
X0, Y0, GW, GH = -2060, -270, 6200, 1050
def every():
    """(存到哪, 图, 左上角 x, y, 怎么换)，从后到前。怎么换 = None 的是别人的，只拿来挡天。"""
    J = lambda p: json.loads(p.with_suffix('.json').read_text()); L = lambda n: [(ML / f'{n}.png', rgba(ML / f'{n}.png'), *J(ML / f'{n}.png'), lambda a, x, y, s, n=n: layer(n, a, x, y, s))] if (ML / f'{n}.png').exists() else []
    T = lambda n: [(PS.newest(b['id'], n), rgba(PS.newest(b['id'], n)), b['x'], b['y'], None) for b in PS.B.values() if PS.newest(b['id'], n).exists()]; I = json.loads((ST / '标杆_镇里/件.json').read_text()); bits = lambda z: [(MI / f'{n}.png', rgba(MI / f'{n}.png'), d['x'], d['y'], lambda a, x, y, s, n=n: layer(n, a, x, y, s)) for n, d in I.items() if d['层'] == z]
    HS = [(b, h) for b in PS.B.values() for h in b['w'].get('houses', [])]
    H = lambda *ps: [(ST / h['id'] / f'{p}.png', rgba(ST / h['id'] / f'{p}.png'), b['x'] + h['at'][0], b['y'] + h['at'][1], lambda a, x, y, s, n=h['id'], p=p: house(n, p, a, x, y, s)) for p in ps for b, h in HS if (ST / h['id'] / f'{p}.png').exists()]
    R = T('cliff') + T('upper') + L('崖影') + L('街后') + T('lower') + L('树影')
    for p in PS.PLACE: R += L(f'{p}_后')
    R += bits('屋后') + L('下街_沉') + L('叠顶') + L('叠顶_沉') + T('main') + L('剖影') + H('屋身', '室内', '漏光', '前墙', '补瓦') + bits('影下') + L('墙根') + L('屋影_面铺') + L('屋影_拉坯铺')
    for p in PS.PLACE: R += [q for t in ('影', '沉', '墙') for f in sorted(ML.glob(f'{p}_{t}*.png')) for q in L(f.stem)]
    R += bits('人后') + H('前景') + bits('人前')
    for p in PS.PLACE: R += L(f'{p}_前')
    return R + [q for n in ('后二', '后一', '最前_上街', '最前_树下') + tuple(f.stem for f in sorted(ML.glob('屋里_*.png'))) for q in L(n)]
def main(A):
    O = np.zeros((GH, GW), bool); t = 0
    for p, a, x, y, f in every():
        x, y = int(x), int(y); h, w = a.shape[:2]; s = np.ones((h, w), bool); i0, i1, j0, j1 = max(Y0 - y + 3, 0), min(Y0 + GH - y + 3, h), max(X0 - x, 0), min(X0 + GW - x, w); s[i0:i1, j0:j1] = ~O[y + i0 - 3 - Y0:y + i1 - 3 - Y0, x + j0 - X0:x + j1 - X0]      # 往上错 3 格看背后是不是天
        if f and (p.parent != MI or p.stem in ('晾面', '染布')) and p.relative_to(ST) and (not A or any(q in str(p.relative_to(ST)) for q in A)): q = NEW / p.relative_to(ST); q.parent.mkdir(parents=True, exist_ok=True); o = f(a, x, y, s); assert o.shape == a.shape, p; Image.fromarray(o.astype(np.uint8)).save(q); t += 1
        if p.stem not in ('后一', '后二') and not p.stem.startswith(('最前', '屋里')) and not any(k in p.stem for k in OLD): i0, i1 = max(Y0 - y, 0), min(Y0 + GH - y, h); O[y + i0 - Y0:y + i1 - Y0, x + j0 - X0:x + j1 - X0] |= a[i0:i1, j0:j1, 3] > 127
    print('出了', t, '张')
if __name__ == '__main__': main(sys.argv[1:])
