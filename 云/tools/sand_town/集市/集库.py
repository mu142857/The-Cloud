"""集市的公用东西：桥的线、颜色、老桥石、布、棚、梯子、路人。坐标 = 世界坐标（y 往下），数据只从 集市.json 读。
画法借 land/浮雕.py（先堆高低，再统一打光）和 镇库.py 的小物件，都没有改。"""
import sys; from pathlib import Path; HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE.parent), str(HERE.parent / 'land')]
from 浮雕 import *; from 浮雕 import Relief as R0; from 看 import put as paste
CHS = CLOUD / 'art' / 'characters'; OUTJ = CLOUD / 'art' / 'sand_town' / '集市'; J_ = json.loads((CLOUD / 'docs' / '砂岩星球' / '集市.json').read_text()); LN = {q['id']: q['points'] for q in J_['lines']}
DP = [p for i in ('桥头棚梯脚~棚梯脚', '棚梯脚~活板一', '活板一~接缝1430_611', '接缝1430_611~糖铺梯脚', '糖铺梯脚~活板二', '活板二~横梁梯脚', '横梁梯脚~大台阶口', '大台阶口~接缝2455_572') for p in LN[i]]; D = lambda x: np.interp(x, [p[0] for p in DP], [p[1] for p in DP])
# ---- 颜色
ST1 = Mat(.655, .028, 86, .3, (23, 13)); ST2 = Mat(.632, .022, 70, .3, (21, 12)); ST3 = Mat(.680, .032, 90, .3, (21, 12)); MOSS = Mat(.600, .042, 112, .3, (6, 4)); LICH = Mat(.70, .040, 105, .3, (4, 3)); RING = Mat(.685, .028, 86, .4, (9, 9))
GREYW = Mat(.735, .020, 84, .4, (17, 11)); DARKI = Mat(.335, .030, 40, .4, (9, 9)); NEWW = Mat(.665, .062, 74, .3, (5, 12)); POLE = Mat(.565, .046, 58, .4, (9, 5)); PLK = Mat(.56, .036, 58, .5, (14, 4)); PLKV = Mat(.555, .036, 60, .4, (4, 14), t_wood); STRAWM = Mat(.715, .062, 86, .4, (9, 3)); PAPER = Mat(.86, .030, 88, .2)
SAFF = Mat(.775, .135, 78, .2); CREAM = Mat(.865, .038, 86, .2); GREENC = Mat(.625, .115, 142, .2); OCHR = Mat(.735, .060, 80, .3); RAW = Mat(.80, .030, 84, .3); DROSE = Mat(.695, .055, 36, .3); SAGE = Mat(.665, .035, 128, .3); SLATE = Mat(.62, .025, 215, .3); RUST = Mat(.60, .072, 48, .3); WASH = Mat(.76, .022, 200, .3); MUSTD = Mat(.735, .115, 80, .2)
# ---- 石头：一层层大石块，层高、块宽都不一样
def courses(X, Y, seed, hh=(12, 21), ww=(20, 54)):
    r = np.random.default_rng(seed); e = np.cumsum(r.uniform(*hh, 90)) - 60; q = Y + 1.1 * wave(X, 57, seed) + .5 * wave(X, 13, seed + 1); j = np.clip(np.searchsorted(e, q), 1, 89); v0, v1 = e[j - 1], e[j]; x0 = np.zeros_like(X); x1 = np.zeros_like(X); idx = np.zeros(X.shape, int)
    for n in np.unique(j):
        m = j == n; b = np.cumsum(np.random.default_rng(seed * 7 + n).uniform(*ww, 120)) - 60 + n * 5 % 23 - 0.; x = X[m] - X.min() + .7 * wave(Y[m], 9, seed + n); i = np.clip(np.searchsorted(b, x), 1, 119); x0[m], x1[m], idx[m] = x - b[i - 1], b[i] - x, i
    r1, r2 = cellrand(idx * 3 + j * 7, j, seed), cellrand(idx * 5 + j, j + 9, seed + 1); return r1, r2, x0, x1, q - v0, v1 - q      # 随机数两个；离左、右、上、下边多远
def stonewall(s, m, z, seed=3, off=None, mats=(ST1, ST2, ST3), depth=1.):
    Y = s.Y if off is None else s.Y - off; r1, r2, a, b, c, d = courses(s.X, Y, seed); e = np.minimum(np.minimum(a, b), np.minimum(c, d)); worn = bnoise(s.X, s.Y, 34, 22, seed + 5); e2 = np.minimum(np.minimum(a, b) + 1.4, 9); rnd = np.clip(e, 0, 2.6) - .16 * np.clip(3.4 - np.hypot(np.minimum(a, b), np.minimum(c, d)), 0, 3)
    h = z + depth * (rnd * np.clip(.10 + 1.1 * worn, 0, .55) + (r2 - .5) * .7 + (r1 - .5) * .022 * (a - b) + (r2 - .5) * .03 * (c - d)); h = h + .9 * bnoise(s.X, s.Y, 22, 13, seed + 6) + .16 * bnoise(s.X, s.Y, 6, 4, seed + 7)
    k = (r1 - .5) * 1.1 + .7 * bnoise(s.X, s.Y, 60, 36, seed + 8)
    for i, M in enumerate(mats): s.put(h, m & (np.digitize(r2, (.52, .80)) == i), M, k, over=True)
    pit = (cellrand(np.floor(s.X / 3), np.floor(s.Y / 2), seed + 9) > .994) & m; s.dig(pit, .8, k=-.5); return r1, r2, e
def streaks(s, m, y0, ln, seed=0, k=.8, mat=None, dens=.62): # 水从缝里渗下来，往下淌，越往下越淡
    t = (s.Y - y0) / (ln * (.45 + .6 * (.5 + .5 * wave(s.X, 7, seed)))); z = m & (t > 0) & (t < 1) & (wave(s.X + 1.2 * wave(s.Y, 15, seed + 1), 4.2, seed + 2) > dens - .5 * np.clip(1 - t * 3, 0, 1)); s.stain(z, mat, -k if mat is None else 0.)
def moss(s, m, seed=0, th=.45, mat=MOSS): n = bnoise(s.X, s.Y, 17, 9, seed) + .45 * bnoise(s.X, s.Y, 5, 3, seed + 1) + .22 * np.clip(blur(s.Z, 4) - s.Z, -1, 1.5); s.stain(m & (n > th), mat, .5 * bnoise(s.X, s.Y, 5, 4, seed + 2)); return n
def voussoir(s, cx, cy, r, w, z, seed=0, a0=0., a1=math.pi, mats=(RING, ST1, ST3)):  # 拱圈：一块一块楔形石头，块块长短不一
    dx, dy = s.X - cx, cy - s.Y; rr = np.hypot(dx, dy); th = np.arctan2(dy, dx); n = int(math.pi * r / 17); q = th / math.pi * n + .22 * np.sin(th / math.pi * n * 2.4); i = np.floor(q); f = q - i; ww = w + 3.2 * (cellrand(i, 3, seed) - .45); m = (rr >= r) & (rr < r + ww) & (th >= a0) & (th <= a1); e = np.minimum(np.minimum(f, 1 - f) * math.pi * r / n, np.minimum(rr - r + .6, r + ww - rr)); c = cellrand(i, 5, seed)
    for k, M in enumerate(mats): s.put(z + .7 * np.clip(e, 0, 2.2) + (c - .5) * 1.6 + .5 * bnoise(s.X, s.Y, 8, 6, seed + 2), m & (np.digitize(c, (.5, .8)) == k), M, .55 + (c - .5) * 1.1 - 1.1 * (e < .55), over=True)
    return m
class Relief(R0):
    def post(s, x0, y0, x1, y1, w=4, mat=POLE, z=6., seed=0, wob=.5, k=0.): return s.rod(x0, y0, x1, y1, w, mat, z, k, seed=seed, wob=wob)
    def ladder(s, x, y0, y1, w=13, mat=NEWW, z=10., seed=0, lean=0., pitch=8.5):
        r = np.random.default_rng(seed + 5); y = y0 + 4; f = lambda q: x + lean * (q - y0) / (y1 - y0)
        while y < y1 - 3: s.rod(f(y) - w / 2, y + r.uniform(-.5, .5), f(y) + w / 2, y + r.uniform(-.6, .6), 2.2, mat, z, .3, seed=int(y)); y += pitch + r.uniform(-.7, .8)
        for sg in (-1, 1): s.rod(f(y0) + sg * w / 2, y0, f(y1) + sg * w / 2, y1, 2.8, mat, z + 1.4, .2 if sg < 0 else -.2, seed=seed + sg + 3, wob=.25)
    def cloth(s, x0, x1, y, ln, mat, z=6., seed=0, stripes=None, amp=2.2, fold=5.2, sag=1., taper=.0, hem=None, lit=0.):      # 往下挂的布：竖褶越往下越深，下摆不齐
        s = s.view(x0 - 6, y - 4, x1 + 6, y + ln + 8); t = np.clip((s.X - x0) / (x1 - x0), 0, 1); q = (s.Y - y) / ln; c = (x0 + x1) / 2; X = c + (s.X - c) / (1 - taper * np.clip(q, 0, 1)); yt = y + sag * 4 * t * (1 - t); yb = y + ln + 1.7 * wave(s.X, 7, seed) + .8 * wave(s.X, 3, seed + 1); m = (s.Y >= yt) & (s.Y <= yb) & (X > x0 + .7 * wave(s.Y, 11, seed + 2)) & (X < x1 + .7 * wave(s.Y, 13, seed + 3)); f = wave(X + .10 * (s.Y - y), fold, seed + 4); a = amp * np.clip(.35 + q, 0, 1)
        s.put(z + 1.5 + a * f, m, mat, lit + .35 * np.sign(f) * (np.abs(f) > .55) - .5 * (s.Y > yb - 1.4))
        if stripes: s.stain(m & stripes[1](X - x0, s.Y - y), stripes[0], 0.)
        if hem is not None: s.stain(m & (s.Y > yb - 3), hem, 0.)
        return s, m
    def awning(s, x0, x1, y, drop, mats, z=8., out=13., val=6, seed=0, w=11., sag=2.5, sagx=1, scallop=True, lit=0.):      # 往外挑的棚：上面接在横杆上，中间兜下去，前沿垂一条边
        s = s.view(x0 - 8, y - 4, x1 + 8, y + drop + val + 14); t = np.clip((s.X - x0) / (x1 - x0), 0, 1); u = np.mod(t * sagx, 1); sg = sag * 4 * u * (1 - u); ye = y + drop + sg + .8 * wave(s.X, 11, seed); X = s.X + (s.Y - y) * .05 * np.sign(s.X - (x0 + x1) / 2); q = np.clip((s.Y - y) / np.maximum(ye - y, 1), 0, 1); i = np.floor((X - x0 + 1.5 * wave(np.floor((X - x0) / w), 1.3, seed)) / w); g = np.mod((X - x0) / w, 1); yb = ye + (val * (.55 + .45 * np.sqrt(np.clip(1 - (2 * g - 1) ** 2, 0, 1))) if scallop else val + .8 * wave(s.X, 5, seed + 2)); f = wave(X, 6.5, seed + 3)
        a = (s.Y >= y + .4 * sg * (s.Y < y + 2)) & (s.Y < ye) & (s.X > x0 + .6 * wave(s.Y, 6, seed)) & (s.X < x1 + .6 * wave(s.Y, 6, seed + 1)); b = (s.Y >= ye) & (s.Y < yb) & (s.X > x0 - .6) & (s.X < x1 + .6)
        for n, M in enumerate(mats): c = np.mod(i, len(mats)) == n; s.put(z + out * q + 1.5 * f - 2.2 * np.sin(math.pi * q) * (sag > 0), a & c, M, lit - .1); s.put(z + out + .8 + .5 * f, b & c, M, lit + .35)
        return s, a | b
    def finish(s, sun=None, cool=None, gain=1., amb=0., **k): s.light(gain=gain, amb=amb, sunmask=sun, **k); return s.paint()
# ---- 整张图调颜色（同一种颜色总变成同一种，颜色数不会涨）
def lch(a): a = a.astype(float) / 255; a = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); l = np.cbrt(a @ np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]]).T); o = l @ np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]]).T; return o[:, 0], o[:, 1], o[:, 2]
def remap(img, f, m=None):
    a = np.array(img); full = a[..., 3] > 0; m = full if m is None else full & m
    if not m.any(): return a
    u, inv = np.unique(a[m][:, :3], axis=0, return_inverse=True); L, A, B = f(*lch(u)); a[m, :3] = np.array([from_lch(float(np.clip(l, .16, .97)), math.hypot(p, q), math.degrees(math.atan2(q, p)) % 360)[:3] for l, p, q in zip(L, A, B)], np.uint8)[inv.ravel()]; return a
def toward(L, C, h, t, con=1.): A, B = C * math.cos(math.radians(h)), C * math.sin(math.radians(h)); return lambda l, a, b: (l * (1 - t) + L * t, a * (1 - t) + A * t, b * (1 - t) + B * t)
def shade_(k=.80, C=.020, h=205, t=.42): A, B = C * math.cos(math.radians(h)), C * math.sin(math.radians(h)); return lambda l, a, b: (l * k, a * (1 - t) + A * t, b * (1 - t) + B * t)
# ---- 人
def sprite(who, act='idle', n=0, face=1):
    d = CHS / who; J = json.loads((d / f'{who}.json').read_text()); w, h = J['frame']; ax, ay = J.get('anchor', (48, 60)); f = J['anims'][act]['frames']; f = f[n % len(f)]; S = Image.open(d / f'{who}.png').convert('RGBA'); c = S.width // w; q = S.crop((f % c * w, f // c * h, f % c * w + w, f // c * h + h))
    if face < 0: q = q.transpose(Image.FLIP_LEFT_RIGHT); ax = w - 1 - ax
    return np.array(q), ax, ay
SKIN = [Mat(.70, .062, 48, 0), Mat(.62, .064, 46, 0), Mat(.55, .058, 44, 0)]; HAIR = Mat(.40, .030, 40, 0); SHOE = Mat(.42, .030, 40, 0)
def folk(seed=0, h=46, robe=RAW, skin=0, hat='straw', hatm=STRAWM, carry=None, cm=TWIG, step=3, sash=None, fat=1.):      # 路人：朝右走，46 高上下，左上受光
    r = np.random.default_rng(seed); p = Pad(70, h + 34); c = 34.; sk_ = SKIN[skin]; X, Y = p.X, p.Y; sh = h - 11.5; q = lambda m: m.new(tex=None, amp=0)
    if carry == 'mat': p.bar(c - 7, 9, c - 4, h + 11, 6.5, q(STRAWM), .1, seed)
    if carry == 'sack': e = np.hypot((X - c + 7) / 8.5, (Y - sh + 1) / 9.5); p.put(e < 1, q(cm), 1.3 * (Y - sh) / 9 - .9 * (X - c + 7) / 8 + .4 * wave(X + Y, 4, seed))
    for sg, dk in ((-1, -.6), (1, .2)): p.bar(c + sg * step, .5, c + sg * 1.5, 11, 3.4, q(Mat(.47, .034, 44, 0)), dk); p.put((np.abs(X - c - sg * step - .8) < 2.6) & (Y < 2.4), q(SHOE), .2)
    t = np.clip((Y - 7) / (sh - 7), 0, 1); wd = fat * (7.8 - 2.6 * t + 1.6 * (t > .55) * np.sin((t - .55) / .45 * math.pi)); cx = c + 1.2 * t; bot = 7 + 1.3 * wave(X, 3, seed); z = (Y > bot) & (Y < sh + 2.5 - .10 * (X - cx) ** 2) & (np.abs(X - cx) < wd); fd = wave(X + .25 * Y, 3.6, seed + 1); p.put(z, q(robe), np.round(1.1 - 1.5 * (X - cx + wd) / (2 * wd) * 1.4 + .7 * fd))
    if sash is not None: p.put(z & (np.abs(Y - h * .47 - .1 * (X - c)) < 1.5), q(sash), .2 - .8 * (X > cx + 2))
    up = carry in ('head', 'jarhead', 'bolt'); a = (c + 1, sh - 1); b = (c + 6.5, sh - 12) if not up else (c + 6, sh + 9); p.bar(*a, *b, 4.2, q(robe), .5 if not up else .2, seed); p.put(np.hypot(X - b[0] - .4, Y - b[1]) < 1.9, q(sk_), .3)
    hy = h - 6.; hx = c + 2.; p.put(np.hypot((X - hx) / 4.3, (Y - hy) / 5.) < 1, q(sk_), .7 - .9 * (X > hx + 2)); p.put((X > hx + 3.4) & (X < hx + 6.2) & (np.abs(Y - hy + .6) < 1.1), q(sk_), .5); p.put((np.abs(X - hx - 2.5) < .6) & (np.abs(Y - hy - .5) < .9), q(HAIR), -.5)
    if hat == 'straw': p.put(np.hypot((X - hx) / 9.4, (Y - hy - 3.2) / 1.7) < 1, q(hatm), .8 - 1.2 * (Y < hy + 3)); p.put(np.hypot((X - hx) / 5., (Y - hy - 4) / 4.2) * 1. < 1.02 * (Y > hy + 3), q(hatm), 1. - 1.3 * (X > hx + 1.5))
    elif hat == 'turban': p.put(np.hypot((X - hx + .6) / 5.6, (Y - hy - 3.4) / 3.5) < 1, q(hatm), np.round(1. - .16 * (X - hx + 5) + .7 * wave(X * .6 + Y, 2.2, seed)))
    elif hat == 'scarf': e = np.hypot((X - hx + 1.6) / 5.6, (Y - hy) / 6.2) < 1; p.put((e & ((X < hx + .4) | (Y > hy + 3))) | ((np.abs(X - hx + 2) < 4.6 + .2 * (sh + 2 - Y)) & (Y < hy - 2) & (Y > sh - 3)), q(hatm), np.round(.9 - .22 * (X - hx + 5) + .5 * wave(Y + X, 3, seed)))
    elif hat == 'cap': p.put((np.hypot((X - hx) / 5., (Y - hy - 2.) / 4.3) < 1) & (Y > hy + 1.8), q(hatm), .8 - .9 * (X > hx + 1))
    else: p.put((np.hypot((X - hx + .8) / 5.1, (Y - hy - .8) / 5.2) < 1) & ((X < hx - .8) | (Y > hy + 2.6)), q(HAIR), .8 - .5 * (X > hx))
    top = hy + (7 if hat == 'straw' else 6)
    if carry == 'head': B = basket(10, 9, seed, m=cm); stamp(p, B, c + 2, top - 3); [p.put(np.hypot(X - c - 2 - u, Y - top - 9 - v) < 3.1, q(cm if cm is not TWIG else SAGE), 1. - .5 * (u > 1) + .4 * r.uniform(-1, 1)) for u, v in ((-5, 0), (0, 1.6), (5, 0), (2, -1))]
    if carry == 'jarhead': stamp(p, jar(7, 15, cm, P_JUG, seed=seed), c + 2, top - 2)
    if carry == 'bolt':
        for n, M in enumerate((cm, RAW, DROSE)): y = top + 1 + n * 4.6; p.put((np.abs(X - c + 1 - n) < 17 - n * 2) & (np.abs(Y - y) < 2.4), q(M), .9 - 1.5 * (Y < y - .8)); p.put(np.hypot((X - c - 16 + n), (Y - y)) < 2.1, q(M), -.9)
    if carry == 'cage': p.bar(b[0], b[1], b[0], b[1] - 5, 1.4, q(HEMP), 0); B = basket(7, 12, seed); stamp(p, B, b[0], b[1] - 18)
    if carry == 'pole':
        p.bar(c - 25, sh + 1, c + 26, sh + 3, 2.2, q(POLE), .4)
        for u in (-24, 25): [p.bar(c + u, sh + 2, c + u + v, sh - 14, 1.2, q(HEMP), 0) for v in (-6, 6)]; stamp(p, basket(8, 10, seed + abs(u)), c + u, sh - 28); [p.put(np.hypot(X - c - u - v, Y - sh + 15) < 3., q(cm), .7 - .4 * v) for v in (-4, 0, 4)]
    return p.spr()
def stamp(p, spr, cx, y):                                # 把一件小物件盖进同一张小画布里，底对 y
    I, K, M = spr['i'], spr['k'], spr['mat']; h, w = I.shape; ox = int(round(cx - w / 2)); oy = int(round(p.h - y - h))
    for j, m in enumerate(M):
        yy, xx = np.nonzero(I == j); a, b = yy + oy, xx + ox; g = (a >= 0) & (a < p.h) & (b >= 0) & (b < p.w); n = p.mat(m.new(tex=None)); p.I[a[g], b[g]] = n; p.K[a[g], b[g]] = K[yy[g], xx[g]]
class Pic:                                               # 480×270 的一张图：一层层往上贴
    def __init__(s, x0, y0, M=36): s.x0, s.y0, s.M = x0, y0, M; s.im = Image.new('RGBA', (480, 270))
    def board(s): return Relief(s.x0 - s.M, s.y0 - s.M, 480 + 2 * s.M, 270 + 2 * s.M, base=0)
    def lay(s, a): M = s.M; s.im.alpha_composite(Image.fromarray(np.ascontiguousarray(a[M:M + 270, M:M + 480])))
    def spr(s, spr, x, y, f=None, face=1, sh=.0): im, _, ax = prop_png(spr) if isinstance(spr, dict) else spr; s.pic(np.array(im), ax, im.height - 1, x, y, f, face)
    def pic(s, a, ax, ay, x, y, f=None, face=1):
        if face < 0: a = a[:, ::-1]; ax = a.shape[1] - 1 - ax
        if f: a = remap(a, f)
        paste(s.im, Image.fromarray(np.ascontiguousarray(a)), round(x - s.x0 - ax), round(y - s.y0 - ay))
    def who(s, name, x, y, act='idle', n=0, face=1, f=None): a, ax, ay = sprite(name, act, n, face); s.pic(a, ax, ay, x, y, f)
    def ground(s, x, y, w, k=.80):                       # 脚下的影子：贴着地面两行，往右拖
        a = np.array(s.im); X0 = int(x - s.x0)
        for r, (l, q) in enumerate(((w, k), (w - 2, k + .08))):
            yy = int(round(y - s.y0)) + r; xs = slice(max(0, X0 - w // 2), max(0, min(480, X0 - w // 2 + l + 4)))
            if 0 <= yy < 270: a[yy, xs, :3] = (a[yy, xs, :3] * q).astype(np.uint8)
        s.im = Image.fromarray(a)
    def save(s, n): a = np.array(s.im); assert (a[..., 3] == 255).all(), (a[..., 3] < 255).sum(); p = OUTJ / '_preview'; Image.fromarray(a).convert('RGB').save(p / f'{n}.png'); Image.fromarray(a).convert('RGB').resize((1920, 1080), 0).save(p / f'{n}_4倍.png')
