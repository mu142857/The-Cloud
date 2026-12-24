"""陶瓦镇的背景。画.py 天 云 山 远 地 中 坡（不写就全画）→ art/sand_town/背景/<层>.png 和 层.json
每层先用不隔空气的本色画，最后 haze() 统一隔空气。图里第 0 列 = 镜头在最西边（cx = -2060）时屏幕第 0 列；y = 下街（cy = 199）时的屏幕行。"""
import sys; from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H.parent / 'land'))
from 浮雕 import *
BGD = CLOUD / 'art' / 'sand_town' / '背景'; TRAVEL = 5720; HZ = 122
#        横   竖   顶   底   隔着多少空气（最上, 往下 90 行）
SPEC = {'天色': (0, .05, -40, 300), '云远': (.03, .06, -40, 150), '云近': (.14, .08, -40, 150), '极远山': (.05, .10, 40, 190), '远处': (.12, .17, 0, 250), '远地': (.22, .27, 20, 330), '中景': (.38, .43, 20, 400), '近坡': (.58, .63, 100, 480)}
LOOP = {'云远': 1440, '云近': 1920}                     # 两层云左右循环，一圈多宽。一圈里每一段都不一样
def width(n): return 480 if n == '天色' else LOOP[n] if n in LOOP else math.ceil(480 + TRAVEL * SPEC[n][0]) + 2
def feet(n): return HZ + 81 * SPEC[n][0]
def lx(n, cx, sx): return (cx + 2060) * SPEC[n][0] + sx            # 镜头在 cx 时，屏幕 sx 那一列是图里第几列
def save(img, n): (img if isinstance(img, Image.Image) else Image.fromarray(img)).save(BGD / f'{n}.png')
def table():                                            # 层.json 只由主进程写，几层同时画也不会抢
    q = []
    for n, (h, v, y0, _) in SPEC.items():
        w, hh = Image.open(BGD / f'{n}.png').size; q.append({'名': n, '速': [h, v], 'x': 0, 'y': y0, '宽': w, '高': hh, **({'左右循环': True} if n.startswith('云') else {})})
    (BGD / '层.json').write_text(json.dumps({'说明': '屏幕位置 = (x - round((cx+2060)*横), y - round((cy-199)*竖))，cx cy 是镜头左上角（世界坐标减 1960,460）。从后往前。', '层': q}, ensure_ascii=False, indent=1))
# ---------------------------------------------------------------- 隔空气
M1 = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]]); M2 = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]])
def lab(c): c = np.asarray(c, float) / 255; l = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); return np.cbrt(l @ M1.T) @ M2.T
def rgb(L_): l = (L_ @ np.linalg.inv(M2).T) ** 3 @ np.linalg.inv(M1).T; l = np.clip(l, 0, 1); return np.clip(np.round(255 * np.where(l <= .0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - .055)), 0, 255).astype(np.uint8)
pol = lambda L, C, h: np.array([L, C * math.cos(math.radians(h)), C * math.sin(math.radians(h))])
LIT, SHA = pol(.885, .034, 58), pol(.800, .034, 345)
def haze(img, t, keep=None):                            # t：一个数，或者每个像素一个（已经分好档）。亮的往奶油色走，暗的往淡紫走
    o = img.copy(); full = img[..., 3] > 0; t = np.broadcast_to(np.asarray(t, float), full.shape); c = img[full].astype(np.int64); K, inv = np.unique((c[:, 0] << 26) | (c[:, 1] << 18) | (c[:, 2] << 10) | np.round(t[full] * 1000).astype(np.int64), return_inverse=True); U = np.stack([K >> 26, (K >> 18) & 255, (K >> 10) & 255, K & 1023], 1).astype(float); q = lab(U[:, :3]); k = np.clip((q[:, :1] - .42) / .34, 0, 1); a = SHA * (1 - k) + LIT * k; tt = U[:, 3:] / 1000; o[full, :3] = rgb(q * (1 - tt) + a * tt)[inv.ravel()]; return o
def clean(img, n=2):                                    # 一粒一粒跟四周都不一样的点，换成左边（或上边）的颜色
    c = img[..., :3].astype(np.int64); a = (c[..., 0] << 16) | (c[..., 1] << 8) | c[..., 2]; a[img[..., 3] == 0] = -1
    for i in range(n):
        p = np.pad(a, 1, 'edge'); N = [p[1 + dy:p.shape[0] - 1 + dy, 1 + dx:p.shape[1] - 1 + dx] for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))]; lone = (a >= 0) & (a != N[0]) & (a != N[1]) & (a != N[2]) & (a != N[3]); s = N[0] if i % 2 == 0 else N[2]; a = np.where(lone & (s >= 0), s, a)
    o = img.copy(); f = a >= 0; o[f, 0], o[f, 1], o[f, 2] = a[f] >> 16, (a[f] >> 8) & 255, a[f] & 255; return o
def done(S): return clean(S.paint(None, clean_=0))
def steps(S, ys, ts, seed, amp=3):                      # 往近处一档一档变清楚，档的边是弯的
    t = np.full(S.Z.shape, ts[0]); [t.__setitem__(S.Y > y + amp * wave(S.X, 61, seed + i) + amp * .4 * wave(S.X, 17, seed + 9 + i), v) for i, (y, v) in enumerate(zip(ys, ts[1:]))]; return t
# ---------------------------------------------------------------- 本色
EARTH = Mat(.625, .080, 42, .3, (61, 9)); PALE = Mat(.725, .060, 60, .3, (61, 9)); DEEP = Mat(.550, .074, 32, .3, (49, 9)); ROCK = Mat(.600, .072, 38, .5, (15, 9)); HARDR = Mat(.710, .052, 58, .4, (17, 5)); SHADR = Mat(.500, .070, 24, .4, (9, 13)); SAGE = Mat(.590, .058, 104, .3); BRICKO = Mat(.580, .082, 40, .5, (7, 5)); WOODO = Mat(.500, .040, 54, .4, (9, 5)); SALT = Mat(.945, .012, 80, .4, (31, 4)); SAND = Mat(.780, .068, 72, .4, (43, 7)); ROOF = Mat(.560, .110, 34, .3)
def put_(S, z, m, M, k=0.): S.put(z, m, M, k, over=True)
def land(S, crest, seed, mats=(EARTH, PALE, DEEP), z=1., grow=.10, amp=1., big=1.):      # 一片平地：从 crest 那条线往下。越往下（越近）色块越大；只有大块的深浅，不撒碎点
    X, Y = S.X, S.Y; c = crest(X) if callable(crest) else crest; d = Y - c; m = d > 0; u = np.log1p(np.maximum(d, 0) * grow) / grow      # 远处挤、近处松
    n = wn(X, u, 118 * big, 7.5, seed) + .42 * wn(X, u, 47 * big, 4.6, seed + 1); S.put(z + amp * .55 * blur(n, 1), m, mats[0], 0, over=True)
    S.stain(m & (n > .46), mats[1].new(L=mats[1].L - .035), 0); S.stain(m & (n > .74), mats[1], .2); S.stain(m & (n < -.50), mats[2].new(L=mats[2].L + .03), 0); S.stain(m & (d < 1.2 + .5 * wave(X, 23, seed + 3)), mats[1].new(L=mats[1].L - .03), .2); return d
def rise(S, xa, xb, y, h, seed, M=EARTH, z=3, lee=1.):  # 地上一道长长的土坎：顶上一线亮，背后一抹暗，两头慢慢没进地里
    X, Y = S.X, S.Y; t = np.clip((X - xa) / (xb - xa), 0, 1); a = np.sin(np.pi * t ** .8) ** 1.3; c = y - h * a + .8 * wave(X, 31, seed) + .35 * wave(X, 9, seed + 1); d = Y - c; b = (h * 1.5 + 2) * a; m = (t > 0) & (t < 1) & (a > .06) & (d > 0) & (d < b); S.stain(m, M.new(L=M.L - .045 * lee, h=M.h - 6), -.1); S.stain(m & (d < b * .45 + .8 * wave(X, 14, seed + 2)), M, 0); S.stain(m & (d < 1.1) & (a > .55 + .4 * wave(X, 37, seed + 3)), M.new(L=M.L + .06, h=M.h + 8), .2)
def mesa(S, xa, xb, yt, yb, tal, seed, z=0, bands=((.0, .10), (.36, .44)), rib=11, cliff=.5):      # 平顶山：上半截是崖，下半截是塌下来的坡
    X, Y = S.X, S.Y; d = (Y - yt - 1.4 * wave(X, 23, seed) - .7 * wave(X, 7, seed + 1)) / (yb - yt); u = np.clip((d - cliff) / (1 - cliff), 0, 1) ** .85; e = 2.2 * wave(Y, 9, seed + 2) + 1.2 * wave(Y, 4, seed + 3); xl, xr = xa - tal * u - e, xb + tal * u * 1.15 + 1.8 * wave(Y, 8, seed + 4); m = (d > 0) & (d < 1.05) & (X > xl) & (X < xr)
    f = wave(X + 3 * wave(Y, 21, seed + 5), rib, seed + 6) + .5 * wave(X, rib * .45, seed + 7); k = np.clip(np.minimum(X - xl, xr - X) / 9, 0, 1); put_(S, z + 5 * np.sqrt(k) + 1.1 * f * (d < cliff + .12) + 1.3 * fnoise(X, Y, rib * 1.7, 9, seed + 8), m, ROCK); S.stain(m & (d > cliff + .04 * f), EARTH, 0)
    for a, b in bands: S.stain(m & (d > a + .015 * f) & (d < b + .02 * f), HARDR, .3)
    cr = np.abs(wave(X + 2.4 * wave(Y, 13, seed + 9), rib * 1.7, seed + 10)) < .07 + .05 * d; S.stain(m & (d < cliff * (.6 + .5 * bnoise(X, Y, 9, 60, seed + 11))) & cr & (d > .05), SHADR, 0); return m
def pillar(S, cx, yb, h, w, seed, z=2):                 # 风蚀的石柱：硬层挺出来，软层细下去；层厚不一，帽子歪的
    X, Y = S.X, S.Y; r = np.random.default_rng(seed + 500); d = (yb - Y) / h; ks = np.cumsum(np.r_[0, r.uniform(.5, 1.6, 6)]); ks = ks / ks[-1]; ws = np.r_[1.35, .95, r.uniform(.62, .8), r.uniform(.72, .9), r.uniform(.46, .58), r.uniform(.8, 1.05), .62]; R = w * np.interp(d, ks, ws) + .7 * wave(Y, 5, seed + 1) + .4 * wave(Y, 2.4, seed + 3); q = X - cx - w * .9 * np.clip(d - .75, 0, 1) * (1 if seed % 2 else -1) - 1.2 * wave(Y, 17, seed + 2)
    m = (d > -.02) & (d < 1 + .03 * wave(X, 5, seed)) & (np.abs(q) < R); put_(S, z + .55 * np.sqrt(np.clip(R * R - q * q, 0, None)) + .8 * wave(X, 5, seed + 5), m, ROCK); [S.stain(m & (np.abs(d - k_ - .02 * wave(X, 7, seed)) < .035), HARDR, .2) for k_ in (ks[2], ks[4])]; S.stain(m & (d > .87), HARDR, .1)
def bush(S, x, y, w, seed, tall=1., leaf=SAGE):         # 矮树：一根斜干顶几团叶子
    r = np.random.default_rng(seed); S.rod(x, y + 1, x + w * .15, y - w * .75 * tall, max(1.2, w * .11), WOODO, z=6, grain=False); [S.dome(x + w * .12 + r.uniform(-.55, .55) * w, y - w * (.85 + r.uniform(0, .35)) * tall, w * r.uniform(.3, .46), w * r.uniform(.17, .27), 3, leaf.new(L=.59 + .03 * r.normal()), z=7, seed=seed + i, rough=.35) for i in range(6)]
def scrub(S, crest, xs, seed, lo=2, hi=40, size=(1.6, 3.4)):   # 贴地的小草团，三五成群，越近越大
    r = np.random.default_rng(seed)
    for x in xs:
        d0 = r.uniform(lo, hi)
        for _ in range(r.integers(2, 6)): d = max(1, d0 + r.normal() * 2.5); w = np.interp(d, [lo, hi], size) * r.uniform(.7, 1.3); xx = x + r.normal() * 9; S.dome(xx, float(crest(np.array(xx))) + d - w * .3, w, w * .55, 1.6, SAGE.new(L=.60 + .03 * r.normal(), h=r.uniform(88, 112)), z=3, seed=int(xx), rough=.3)
def poly_(S, p, z, M, k=0.): S.poly(p, z, M, k, True)
def box(S, x0, y0, x1, y1, z, M, k=0.): put_(S, z, (S.X > x0) & (S.X < x1) & (S.Y > y0) & (S.Y < y1), M, k)
# ---------------------------------------------------------------- 天和云
def sky():
    x0, y0, w, h = 0, SPEC['天色'][2], 480, SPEC['天色'][3] - SPEC['天色'][2]; Y, X = np.mgrid[y0:y0 + h, 0:w].astype(float); R = [(.790, .046, 236), (.812, .043, 232), (.834, .039, 227), (.855, .031, 222), (.874, .020, 218), (.890, .013, 70), (.902, .027, 72), (.910, .038, 78)]      # 颜色一个没动，只把窄的档挪到地平线上
    E = np.array([-99, 4, 34, 62, 82, 97, 108, 117.]); im = np.zeros((h, w, 4), np.uint8); yy = Y + 5 * wave(X, 150, 5) + 2.2 * wave(X, 47, 6)
    for e, c in zip(E, R): im[yy >= e] = (*from_lch(*c)[:3], 255)
    save(im, '天色')
def clouds(n, L_, seed, tones):                         # 一朵云 = 一片平底 + 几座大小悬殊的塔，塔上再长小球。每朵 (中心x, 底y, 半宽, [(塔在哪 -1..1, 高, 半径)…])
    y0, h, W = SPEC[n][2], SPEC[n][3] - SPEC[n][2], LOOP[n]; Y, X = np.mgrid[y0:y0 + h, 0:W].astype(float); Z = np.full((h, W), -99.); V = np.zeros((h, W)); r = np.random.default_rng(seed); wx = lambda c: (X - c + W / 2) % W - W / 2
    for cx, by, hw, T in L_:
        c = np.full((h, W), -99.); H_ = max(t[1] for t in T); P = []
        for u, th, tr in T:
            P.append((u * hw, th - tr, tr)); q = th - tr * 1.5
            while q > 0: P.append((u * hw + r.normal() * tr * .25, q, tr * r.uniform(1.0, 1.25))); q -= tr * .9
            for a in np.linspace(-2.9, -.25, 6): k = tr * r.uniform(.26, .50); P.append((u * hw + math.cos(a) * tr * .95, th - tr - math.sin(a) * tr * .80, k)); P.append((u * hw + math.cos(a + .3) * tr * .45, th - tr - math.sin(a + .3) * tr * .25 - tr * r.uniform(0, .5), tr * r.uniform(.55, .72)))
        if any(t[2] > 16 for t in T): P += [(u * hw + r.normal() * tr * .75, max(tr * .2, th * r.uniform(.15, .88)), tr * r.uniform(.30, .46)) for u, th, tr in T if tr > 12 for _ in range(6)]      # 大云身上再长些小的，别是几个大球
        for px, up, rr in P: q = 1 - (wx(cx + px) / (rr * 1.18)) ** 2 - ((Y - by + up) / rr) ** 2; c = np.maximum(c, np.where(q > 0, np.sqrt(np.clip(q, 0, None)) * rr - .12 * rr, -99))
        dx = wx(cx); hb = H_ * .20 * np.clip(1 - np.abs(dx / hw) ** 2.4, 0, 1) * (.8 + .5 * wave(dx + 500, 13, seed + 3) + .25 * wave(dx + 500, 5, seed + 4)); m = (np.abs(dx) < hw) & (by - Y < hb) & (hb > 1.7); c = np.where(m & (c < -90), .6 + .3 * np.minimum(by - Y, 4), c)      # 平底那一片
        und = np.where(hb > 1.7, 1.8 * np.clip(1 - (dx / hw) ** 2, 0, 1) + .9 * wave(dx + 500, 19, seed + 5) + .5 * wave(dx + 500, 6, seed + 6), 0); c = np.where(Y > by + und, -99, c); m = c > Z; Z = np.where(m, c, Z); V = np.where(m, np.clip((by - Y) / max(H_, 1), 0, 1), V)
    full = Z > -90; f = np.where(full, Z, 0); gx = (np.roll(f, -1, 1) - np.roll(f, 1, 1)) / 2; gy = np.gradient(f, axis=0); gx, gy = np.clip(gx, -1.6, 1.6), np.clip(gy, -1.6, 1.6); nl = (gx * .60 + gy * .60 + .53) / np.sqrt(1 + gx ** 2 + gy ** 2); v = nl * .78 + .62 * V + .10 * fnoise(X, Y, 9, 6, seed) + .06 * fnoise(X, Y, 4, 3, seed + 1)
    k = np.digitize(v, [.34, .60, .88, 1.10]); im = np.zeros((h, W, 4), np.uint8)
    for i, c in enumerate(tones): im[full & (k == i)] = (*from_lch(*c)[:3], 255)
    return clean(im, 3)
def streaks(im, n, L_, tones, seed):                    # 薄云：被风拉长的几缕，中间断开
    y0, W = SPEC[n][2], LOOP[n]; Y, X = np.mgrid[y0:y0 + im.shape[0], 0:W].astype(float)
    for i, (cx, cy, ln, th, sl) in enumerate(L_):
        dx = (X - cx + W / 2) % W - W / 2; u = dx / ln; e = Y - cy - sl * dx - 1.6 * wave(dx + 500, 41, seed + i); w = th * np.clip(1 - u * u, 0, 1) * (.55 + .8 * wave(dx + 500, 27, seed + 20 + i) + .4 * wave(dx + 500, 9, seed + 40 + i)); m = (np.abs(e) < w) & (np.abs(u) < 1) & (im[..., 3] == 0); im[m] = (*from_lch(*tones[0])[:3], 255); im[m & (e < -w * .1)] = (*from_lch(*tones[1])[:3], 255)
    return im
def cloud():                                            # 云近一圈 1920：0～330 一座压得很低的大云｜330～1030 几乎没云，只有几条薄的｜1040～1160 一座小的｜1160～1300 空｜1300～1620 一群小的｜1650～1900 一条又长又平的
    FT = [(.862, .022, 350), (.880, .020, 20), (.898, .020, 55), (.918, .022, 72), (.936, .022, 82)]
    far = clouds('云远', [(96, 121, 150, [(-.7, 6, 5), (-.35, 11, 7), (-.05, 8, 6), (.3, 15, 9), (.62, 7, 6)]), (430, 122, 60, [(-.3, 5, 4), (.2, 8, 6)]), (800, 121, 120, [(-.5, 12, 8), (-.15, 27, 13), (.15, 38, 15), (.5, 16, 10)]), (1130, 122, 170, [(-.7, 7, 6), (-.2, 12, 8), (.3, 9, 7), (.7, 5, 4)])], 71, FT); save(streaks(far, '云远', [(300, 112, 80, 1.8, 0), (560, 116, 60, 1.6, 0), (1000, 108, 90, 2, .01)], FT[1:3], 72), '云远')
    T = [(.838, .028, 318), (.868, .024, 338), (.904, .018, 40), (.932, .018, 74), (.956, .018, 86)]
    a = clouds('云近', [(150, 88, 176, [(-.74, 14, 10), (-.46, 34, 17), (-.14, 58, 24), (.14, 82, 30), (.42, 50, 22), (.70, 22, 13), (.90, 8, 6)]), (1100, 58, 60, [(-.5, 11, 7), (-.14, 30, 12), (.14, 50, 15), (.5, 17, 9)]),
        (1330, 30, 26, [(-.2, 9, 6), (.4, 6, 4)]), (1392, 44, 36, [(-.4, 8, 5), (.1, 14, 8), (.6, 6, 4)]), (1462, 26, 22, [(0, 8, 6)]), (1500, 58, 44, [(-.4, 9, 6), (.05, 17, 9), (.55, 8, 6)]), (1574, 40, 30, [(-.3, 7, 5), (.3, 11, 7)]), (1770, 72, 112, [(-.62, 8, 8), (-.36, 17, 13), (-.12, 25, 16), (.12, 19, 14), (.36, 12, 11), (.70, 6, 6)])], 83, T)
    a = streaks(a, '云近', [(424, 26, 58, 2.0, -.03), (600, 40, 150, 2.8, .03), (706, 18, 60, 1.6, -.03), (880, 70, 90, 1.8, .015), (964, 12, 46, 1.5, .02), (1236, 88, 60, 1.5, .01), (1668, 20, 90, 2.4, -.02)], [(.872, .020, 300), (.915, .016, 60)], 90); save(a, '云近')
# ---------------------------------------------------------------- 极远山
def new(n, base=None): x0, (a, b) = 0, SPEC[n][2:]; return Relief(0, a, width(n), b - a, base=feet(n) if base is None else base)
def far_hills():
    n = '极远山'; S = new(n); f = feet(n)
    for a in ((196, 262, 108, 26, 11), (276, 292, 113, 12, 12), (330, 352, 101, 17, 13), (404, 470, 112, 22, 14), (560, 604, 108, 24, 15)): mesa(S, a[0], a[1], a[2], f + 2, a[3], a[4], rib=6)
    for a in ((232, 246, 113, 12, 21), (446, 520, 117, 20, 22), (596, 622, 115, 16, 23)): mesa(S, a[0], a[1], a[2], f + 3, a[3], a[4], z=6, rib=5)
    # 图里 640 往右是东头的天际线，空着：给那座黑色基地留的（作者还没定，先不画）
    d = land(S, f + 1. + 0 * S.X, 31, amp=.4); X, Y = S.X, S.Y
    [rise(S, *q) for q in ((30, 190, f + 13, 2.4, 301), (150, 330, f + 21, 3, 302), (300, 420, f + 10, 1.8, 303), (420, 600, f + 25, 3.4, 304), (560, 766, f + 15, 2.6, 305), (-40, 120, f + 28, 3, 306))]      # 站高了才看得到的那一片平地：远远几道坎、一小片干掉的水洼、几丛灌木
    for cx, cy, w, h in ((250, 15, 44, 1.7), (292, 18.5, 20, 1.), (508, 17, 30, 1.4), (90, 19, 34, 1.4)): q = ((X - cx) / w) ** 2 + ((Y - f - cy - .6 * wave(X, 9, cx)) / h) ** 2; S.stain(q < 1, SALT.new(L=.90, C=.02), 0); S.stain((q >= 1) & (q < 1.5) & (Y < f + cy), DEEP, 0)
    r = np.random.default_rng(33)
    for cx, cy in ((206, 12), (330, 22), (372, 16), (470, 21), (610, 24), (130, 24)): [S.dome(cx + r.normal() * 8, f + cy + r.normal() * 1.4, r.uniform(1, 2.4), 1., 1, SAGE.new(L=.50), z=4, seed=cx + i) for i in range(6)]
    S.light(gain=.8, T=6); save(haze(done(S), steps(S, [f + 8], [.79, .73], 34, 1.5)), n)
# ---------------------------------------------------------------- 远处：几个大区自己
def flag(S, x, y, h, c, s=1): S.rod(x, y, x, y - h, 1.0, WOODO, z=9, grain=False); poly_(S, [(x, y - h), (x + s * 5, y - h + 1), (x + s * 4, y - h + 3.4), (x, y - h + 3.4)], 9, c)
def shipyard(S, x, y):                                  # 船场：趴着的大货船，旁边一堆坏船，一排旗
    X, Y = S.X, S.Y; G = Mat(.560, .030, 205, .4, (9, 6)); q = (np.abs((X - x) / 33) ** 3.2 + np.abs((Y - y + 15) / 9) ** 2.4); m = q < 1; put_(S, 4 + 5 * np.sqrt(np.clip(1 - q, 0, 1)), m, G); S.stain(m & (np.abs(Y - y + 17.5) < 1), G.new(L=.68), 0); S.stain(m & (np.abs(X - x + 9) < .7) | m & (np.abs(X - x - 11) < .7), None, -1.2)
    [S.rod(x + a, y - 8, x + a + b, y + 1, 2, G.new(L=.44), z=3, grain=False) for a, b in ((-20, -3), (20, 3), (2, 0))]; poly_(S, [(x + 20, y - 22), (x + 31, y - 30), (x + 33, y - 29), (x + 30, y - 18)], 4, G.new(L=.50))
    for px, h, w, k in ((-60, 17, 9, 0), (-52, 24, 10, 1), (-68, 10, 9, 2), (-45, 12, 8, 3)): poly_(S, [(x + px - w, y + 1), (x + px - w * .5, y - h * .7), (x + px, y - h), (x + px + w * .7, y - h * .55), (x + px + w, y + 1)], 3 + k, (G.new(L=.52), BRICKO, G.new(L=.60), Mat(.50, .06, 30, .4, (4, 3)))[k])
    [flag(S, x + a, y, h, Mat(.44, .10, 305)) for a, h in ((44, 13), (52, 14), (60, 13))]
def salt(S, x, y):                                      # 盐湖：一条白，湖心一块石头，一片帆
    X, Y = S.X, S.Y; e = Y - y - 1.2 * wave(X, 47, 41); w = 12 * np.clip(1 - ((X - x + 20) / 190) ** 2, 0, 1) ** .7; m = (e > 0) & (e < w); put_(S, .5 + .25 * wn(X, Y, 60, 3, 42), m, SALT); S.stain(m & (wn(X, Y * 1.0, 53, 2.6, 43) < -.35), Mat(.86, .030, 235), 0); S.stain((e >= w) & (e < w + 1.2) & (w > 1), DEEP, -.3)
    d = (Y - (y - 11)) / 12; q = X - x + 126; m = (d > 0) & (d < 1.1) & (np.abs(q + 2 * d) < 2.5 + 8 * d + wave(Y, 4, 48)); put_(S, 4 - .4 * np.abs(q + 3), m, SHADR)
    poly_(S, [(x - 88, y + 3), (x - 88, y - 9), (x - 80, y + 2)], 5, Mat(.66, .10, 34)); poly_(S, [(x + 100, y + 6), (x + 100, y - 4), (x + 106, y + 5)], 5, Mat(.88, .03, 80))
def saltheap(S, x, y):                                  # 大盐堆：几筐几筐往上倒出来的，尖是钝的，坡直；半腰有几处塌过，脚下散开一圈。西头几屏的大个子
    X, Y = S.X, S.Y; W_ = Mat(.815, .030, 300, .5, (9, 7)); L_ = SALT.new(L=.94)
    for cx, h, wl, wr, z, sd in ((x + 50, 27, 34, 40, 3, 3), (x - 47, 36, 46, 44, 4, 1), (x, 70, 74, 68, 6, 2)):
        q = X - cx; W2 = np.where(q < 0, wl, wr); t = np.abs(q) / W2; pr = np.sqrt((1.06 - t).clip(0) ** 2 + 0) - .10 * np.exp(-(t / .10) ** 2) + .05 * np.sin(np.clip(t, 0, 1) * np.pi * 2.2 + sd); top = y - h * np.clip(pr, 0, 1) - (.9 * wave(X, 13, 440 + sd) + .5 * wave(X, 5, 445 + sd)) * (t < .95); m = (Y > top) & (Y < y + 3.5 * np.sqrt(np.clip(1 - t * t, 0, 1)) + .5 * wave(X, 9, 446 + sd)) & (t < 1.03)
        d = (Y - y + h) / h; rg = cx + 5 + 15 * d * wave(Y, 29, 470 + sd) + 6 * d * wave(Y, 9, 475 + sd) + 9 * d; sh = m & (X > rg)      # 背光那面和向光那面的交界弯来弯去
        put_(S, z + 14 - np.abs(X - rg) * .34 + 1.1 * fnoise(X + (Y - y) * np.sign(q) * .7, Y, 15, 9, 450 + sd), m, L_); S.stain(sh, W_, .2)
        n = wn(X - (Y - y) * .75, Y, 25, 8, 460 + sd); S.stain(sh & (n > .50) & (d > .2), W_.new(L=.855, C=.024), .2); n2 = wn(X + (Y - y) * .75, Y, 29, 7, 465 + sd); S.stain(m & ~sh & (n2 < -.52) & (d > .22), SALT.new(L=.885, C=.022, h=350), 0)
        for sx, sy, w in ((-.30, .52, 13), (.34, .60, 12), (-.56, .80, 10)): c = Y - (y - h + h * sy) - .10 * (X - cx - sx * wl) ** 2 / w; S.stain(m & (np.abs(X - cx - sx * wl) < w * h / 70) & (c > 0) & (c < 1.7), W_.new(L=.79), -.6)       # 塌过的口子：一道弯弯的坎
    [S.dome(x + a, y + 3 + b, w, w * .5, 1.5, L_, z=5, seed=480 + int(a), rough=.3) for a, b, w in ((-66, 3, 2.4), (-22, 4, 3), (12, 4.4, 2), (31, 4, 3.4), (74, 2.6, 2.6))]
    [(box(S, x + a, y - h + 5, x + a + w_, y + 6, 31, c), box(S, x + a - 1, y - h + 4, x + a + w_ + 1, y - h + 5.6, 33, WOODO.new(L=.46)), box(S, x + a + w_ * .4, y, x + a + w_ * .4 + 2.6, y + 6, 33, SHADR.new(L=.36), -1)) for a, h, w_, c in ((84, 9, 13, PALE), (100, 6, 9, BRICKO))]      # 坡脚两间盐工的矮棚
def buried(S, x, y):                                    # 埋沙村：两座沙山中间露出几栋楼的头
    X, Y = S.X, S.Y; r = np.random.default_rng(57); C = [Mat(.560, .074, 40, .4, (5, 4)), Mat(.600, .064, 52, .4, (5, 4)), Mat(.520, .076, 32, .4, (5, 4)), Mat(.640, .058, 60, .4, (5, 4))]      # 一层土坯一层土坯往上摞，每层颜色、宽窄都差一点，越往上越细
    for k, (a, h, w, cap) in enumerate(((-27, 12, 11, 0), (-14, 22, 9, 1), (3, 43, 12, 2), (18, 17, 13, 0), (31, 29, 9, 1))):
        yy = y + 3; cx = x + a; ww = w + 3.
        while yy > y - h: st = r.uniform(6, 9); y1 = max(yy - st, y - h); c = C[r.integers(4)]; box(S, cx - ww / 2, y1, cx + ww / 2, yy, 4 + k * .1, c); box(S, cx - ww / 2 - 1, y1, cx + ww / 2 + 1, y1 + 1, 6, WOODO.new(L=.46)); [S.stain((np.abs(X - cx - q) < .8) & (Y > y1 + 2.4) & (Y < y1 + 5), C[2].new(L=.33), -1) for q in ((-ww * .22,) if r.uniform() < .5 else (ww * .24,) if r.uniform() < .5 else ()) if st > 5]; yy = y1; cx += r.normal() * .5; ww = max(5.5, ww - r.uniform(.6, 1.6))
        if cap == 0: [box(S, cx + q, y - h - 2.2, cx + q + 1.6, y - h, 5, c) for q in np.arange(-ww / 2, ww / 2 - 1, 3.2)]
        if cap == 1: poly_(S, [(cx - ww / 2 - 1.5, y - h + .5), (cx + ww / 2 + 1, y - h - 3), (cx + ww / 2 + 1, y - h + .5)], 7, ROOF.new(L=.52, C=.07))
        if cap == 2: [S.rod(cx + q, y - h, cx + q, y - h - 7, 1.1, WOODO, z=7, grain=False) for q in (-3.4, 3.4)]; poly_(S, [(cx - 6, y - h - 6.5), (cx - 3, y - h - 9), (cx + 4, y - h - 8.4), (cx + 6, y - h - 6)], 8, SAND.new(L=.70)); S.rod(cx + 4, y - h - 6, cx + 8, y - h - 14, 1., WOODO, z=8, grain=False)
    S.rope([(x + 4, y - 40), (x + 30, y - 30)], 4, 1., WOODO, z=8); S.rope([(x - 14, y - 22), (x + 1, y - 27)], 2, 1., WOODO, z=8)
    def dune(cx, h, wl, wr, sd, z): t = np.clip(1 - np.abs(X - cx) / np.where(X < cx, wl, wr), 0, 1); c = y - h * np.where(X < cx, t * t * (3 - 2 * t) * .55 + .45 * np.sin(np.pi * t / 2), t ** 1.15 * (1 - .25 * np.sin(np.pi * t))) + .5 * wave(X, 9, sd + 5); m = (Y > c) & (Y < y + 9) & (t > .03); put_(S, z + .3 * wn(X, Y, 23, 5, sd), m, SAND, .2); S.stain(m & (X > cx - 1 + (Y - y + h) * .55 + 3 * wave(Y, 11, sd) - 9 * np.sin(np.clip((Y - y + h) / h, 0, 1) * np.pi)) & (X < cx + wr * .9), SAND.new(L=.66, h=50), 0)
    dune(x - 66, 25, 92, 58, 51, 6); dune(x + 62, 17, 44, 96, 52, 7); dune(x + 4, 8, 52, 46, 53, 8)
def bridge(S, x, y):                                    # 集市：老桥一排拱洞，桥上一溜棚子，鼓楼最高
    X, Y = S.X, S.Y; B = Mat(.650, .060, 52, .5, (9, 4)); t = y - 13 - 3.4 * np.clip(1 - ((X - x) / 60) ** 2, 0, 1); m = (np.abs(X - x) < 62) & (Y > t) & (Y < y + 5 - 5 * np.clip((np.abs(X - x) - 46) / 16, 0, 1)); put_(S, 4 + .4 * wn(X, Y, 11, 4, 61), m, B); S.stain(m & (Y < t + 1.6), HARDR, .5)
    for c, r in ((-42, 5), (-27, 7), (-9.5, 8), (9.5, 8), (27, 7), (42, 5)): q = np.hypot((X - x - c) / r, np.minimum(Y - y + 1, 0) / (r * 1.1)); put_(S, -2, (q < 1) & (Y < y + 5) & m, SHADR.new(L=.42)); S.stain((q >= 1) & (q < 1.2) & m & (Y < y), HARDR, .2)
    top = lambda a: y - 13 - 3.4 * max(0, 1 - (a / 60) ** 2)
    for i, (a, w, h) in enumerate(((-54, 7, 4), (-45, 8, 6), (-35, 6, 5), (-27, 9, 7), (-16, 6, 5), (12, 9, 8), (22, 7, 5), (31, 9, 7), (41, 7, 5), (50, 6, 4))): c = (Mat(.60, .11, 30), Mat(.78, .07, 82), Mat(.62, .07, 200), Mat(.84, .02, 80), Mat(.66, .10, 50))[(i * 3) % 5]; box(S, x + a, top(a) - h + 1, x + a + w, top(a) + 1, 4, WOODO.new(L=.42)); poly_(S, [(x + a - 1, top(a) - h + 2.4), (x + a + 1, top(a) - h - .6), (x + a + w - 1, top(a) - h - .6), (x + a + w + 1, top(a) - h + 2.4)], 6, c)
    a = x - 3; box(S, a - 5.5, y - 43, a + 5.5, top(0) + 1, 7, BRICKO); box(S, a - 6.5, y - 43.5, a + 6.5, y - 41.6, 8, HARDR); box(S, a - 5, y - 49, a + 5, y - 43, 5, SHADR.new(L=.42)); [box(S, a + b - .7, y - 49, a + b + .7, y - 43, 8, WOODO) for b in (-4.6, 4.6)]; S.dome(a, y - 45.6, 2.3, 2.3, 2, Mat(.62, .12, 32), z=7); poly_(S, [(a - 8.5, y - 48.4), (a, y - 57), (a + 8.5, y - 48.4)], 10, ROOF); [box(S, a - 1, yy, a + 1, yy + 3, 5, SHADR.new(L=.36), -1) for yy in (y - 37, y - 29)]
def bigrock(S, x, y, k=1.5):                            # 大石头：一整块翻起来的彩色石头，右边悬着，底下是空的
    X, Y = S.X, S.Y; u, v = (X - x) / k, (Y - y) / k; P = [(-98, 2), (-88, -9), (-70, -15), (-60, -27), (-44, -33), (-36, -47), (-14, -62), (12, -70), (38, -67), (60, -55), (76, -38), (82, -24), (76, -13), (62, -2), (52, 3)]
    top = line_at(P[:12], u) + .9 * wave(X, 13, 71) / k + .8 * wave(X, 5, 72) / k; low = np.interp(u, [-98, -52, -40, -18, 8, 30, 44, 58, 70, 83], [3, 3, -4, -14, -18, -14, -4, 3, -9, -25]) + 1.0 * wave(X, 9, 73); m = (u > -98) & (u < 83 + wave(Y, 7, 74)) & (v > top) & (v < low)
    q1 = np.hypot((u - 40) * .9, (v + 8) * 1.25); q2 = np.hypot((u + 52) * .85, (v - 4) * 1.5); q = np.where(q1 < q2 + 22, q1, q2 + 400) + 2.6 * wn(X, Y, 53, 25, 75) + .7 * wn(X, Y, 19, 9, 79); C = [Mat(.530, .105, 30, .4, (15, 7)), Mat(.760, .062, 66, .4, (15, 7)), Mat(.450, .080, 20, .4, (15, 7)), Mat(.640, .100, 44, .4, (15, 7)), Mat(.590, .070, 10, .4, (15, 7))]; b = np.array([0, 1, 3, 0, 2, 4, 1, 0, 3, 2, 1, 4]); f_ = q / 6.2 + .5 * wave(q, 13, 76); w = np.floor(f_).astype(int)
    f = np.clip(np.minimum(v - top, 30) / 30, 0, 1); zz = 5 + k * (9 * np.sqrt(f) - .0008 * (u + 10) ** 2) + 1.3 * (f_ % 1); [put_(S, zz, m & (b[w % 12] == i), c) for i, c in enumerate(C)]
    S.stain(m & (f_ % 1 > .80) & (wn(X, Y, 31, 11, 80) > .1), None, -.9); S.stain(m & (v - top < 9 + 3 * wave(X, 21, 81)) & (np.abs(wave(X + 2 * wave(Y, 11, 82), 17, 83)) < .10), SHADR, 0)       # 层和层之间的缝；顶上雨水冲下来的几道
    s = m & (np.abs(u - 13 - .10 * (v + 30) - .9 * wave(Y, 13, 77)) < 3.0) & (v > top + 1.5); put_(S, 3, s, SHADR.new(L=.34))
    [box(S, x + (9.6 + 2.1 * i) * k, y + (-60 + 5 * (i % 2)) * k, x + (11.2 + 2.1 * i) * k, y + (-26 - 6 * ((i * 2) % 3)) * k, 5, c, .5) for i, c in enumerate((Mat(.70, .13, 82), Mat(.58, .09, 210), Mat(.64, .14, 28)))]
    S.stain(m & (v > low - 3.4) & (u > -46) & (u < 66), SHADR.new(L=.40), 0)                                 # 悬着的底沿是暗的，再往下就空了，看得见后头的天
    e = (Y > y - 1.5 + .8 * wave(X, 9, 78)) & (v < 5.0) & (np.abs(u - 10) < 58 - 5 * np.abs(v - 2)); put_(S, .5, e, DEEP.new(L=.50, h=20))      # 底下那一片荫
    [S.dome(x + q * k, y + 2 + p * k, 2.2, 1.6, 1.4, SALT.new(L=.90), z=9, seed=int(q + 99)) for q, p in ((-22, 0), (-18, 1.6), (-14, .4), (-3, 1.8), (2, .6), (24, 1.2), (28, .2), (39, 1.6))]; flag(S, x + 14 * k, y - 69 * k, 11, Mat(.78, .12, 84))      # 羊
def kites(img, n, x, y, L_):                            # 风筝：线只画靠近风筝的一小截，是连着的
    y0 = SPEC[n][2]
    for kx, ky, c, s in L_:
        for t in np.linspace(.74, 1, 80):
            px, py = x + (kx - x) * t, y + (ky - y) * t + 9 * math.sin(math.pi * t)
            img[int(py - y0), int(px)] = (*from_lch(.800, .022, 40)[:3], 255)
        col = from_lch(*c)[:3]; dk = from_lch(c[0] - .10, c[1], c[2])[:3]
        for j in range(-s, s + 1):
            for i in range(-(s - abs(j)), s - abs(j) + 1): img[int(ky + j - y0), int(kx + i)] = (*(col if i + j < 1 else dk), 255)
        for i, (a, b) in enumerate(((0, 1), (1, 2), (1, 3), (0, 4), (0, 5))): img[int(ky + s + b - y0), int(kx + a)] = (*col, 255)
def places():
    n = '远处'; S = new(n); f = feet(n); X = S.X; crest = lambda x: f - 1.5 + 1.6 * wave(x, 120, 81) + .7 * wave(x, 37, 82) - 3.5 * bumpx(x, 770, 980, 40); land(S, crest, 83, amp=.7)
    [rise(S, *q) for q in ((150, 470, f + 17, 3, 201), (430, 620, f + 24, 3, 202), (690, 880, f + 15, 2.4, 203), (20, 200, f + 30, 4, 204), (900, 1100, f + 26, 4, 205))]
    salt(S, 290, f - 1); buried(S, 805, f + 1); bridge(S, 882, f + 1); scrub(S, crest, np.random.default_rng(5).uniform(0, width(n), 40), 84, 8, 60, (1, 2.2))
    S.light(gain=.85, T=10); t = steps(S, [f + 9, f + 26, f + 52], [.53, .52, .49, .46], 85); img = haze(done(S), t); kites(img, n, 811, f - 43, [(756, 13, (.70, .12, 28), 3), (832, 47, (.80, .10, 82), 2), (822, 18, (.66, .07, 200), 2), (886, 28, (.72, .09, 350), 2)]); save(img, n)
# ---------------------------------------------------------------- 远地
def smoke(img, n, x, y, h, lean, seed, w0=1.5, w1=8.):  # 窑烟：一团接一团，出口细，越高越散、越淡，最后只剩几缕。三档，都贴着天色
    y0 = SPEC[n][2]; Y, X = np.mgrid[y0:y0 + img.shape[0], 0:img.shape[1]].astype(float); r = np.random.default_rng(seed); Z = np.full(Y.shape, -9.); V = np.zeros(Y.shape); t = 0.
    while t < 1:
        rr = (w0 + (w1 - w0) * t ** .75) * (1 - .62 * max(0, t - .62) / .38); cx = x + lean * t ** 1.7 + rr * r.normal() * (.28 + .5 * t); cy = y - h * t; q = 1 - ((X - cx) / (rr * 1.15)) ** 2 - ((Y - cy) / (rr * .85)) ** 2 - .35 * bnoise(X, Y, 5, 4, seed + int(t * 40)) * t; z = np.where(q > 0, np.sqrt(np.clip(q, 0, None)) * rr, -9); m = z > Z; V = np.where(m, (-(X - cx) * .6 - (Y - cy) * .7) / rr + .5 * t, V); Z = np.maximum(Z, z); t += rr * (.62 + (2.6 * (t - .6) if t > .6 else 0)) / h * r.uniform(.8, 1.2)
    for lo, c in ((-9, (.835, .020, 340)), (-.10, (.862, .018, 10)), (.45, (.888, .018, 50))): img[(Z > -9) & (V > lo)] = (*from_lch(*c)[:3], 255)
def kiln(S, x, y, w, h, seed):                          # 小馒头窑，一根矮烟囱
    X, Y = S.X, S.Y; q = np.hypot((X - x) / w, np.minimum(Y - y, 0) / h); m = (q < 1) & (Y < y + 2); put_(S, 4 + 6 * np.sqrt(np.clip(1 - q * q, 0, 1)) + .4 * wn(X, Y, 7, 4, seed), m, BRICKO); S.stain(m & (q > .8), BRICKO.new(L=.66), .2); d = np.hypot((X - x + w * .2) / (w * .24), np.minimum(Y - y, 0) / (h * .5)); put_(S, 2, (d < 1) & (Y < y + 2), SHADR.new(L=.30), -1); box(S, x + w * .55, y - h * 1.5, x + w * .55 + 4, y, 7, BRICKO.new(L=.62)); box(S, x + w * .55 - .6, y - h * 1.5 - 1, x + w * .55 + 4.6, y - h * 1.5 + 1, 8, HARDR)
def bigjar(S, x, y, k=3.):                              # 暗渠上头那口最大的缸，房子那么高：裂了一道，拿铁箍箍着，右边搭着架子，底下开了个门洞
    X, Y = S.X, S.Y; v = (y - Y) / k; q = np.abs(X - x) / k; R = np.interp(v, [0, 1.5, 6, 12, 18, 23, 27, 30, 32, 33.4, 34, 35.6, 37], [9.6, 10.6, 14.2, 16.6, 17.2, 16.2, 13.6, 10.8, 9.6, 9.5, 11.4, 11.9, 11.3]); m = (v > 0) & (v < 37 + .15 * wave(X, 9, 90)) & (q < R)
    put_(S, 5 + .62 * k * np.sqrt(np.clip(R * R - q * q, 0, None)) + .22 * np.sin(Y * 1.15 + .8 * wave(X, 40, 85)) * (v < 33) + .7 * fnoise(X, Y, 23, 7, 88), m, Mat(.585, .098, 38, .5, (17, 9))); S.stain(m & (wn(X, Y, 41, 13, 87) > .45), Mat(.63, .092, 44, .4, (17, 9)), 0); S.stain(m & (v < 5 + 1.5 * wave(X, 15, 86)), Mat(.53, .080, 34, .4, (13, 7)), 0); S.stain(m & (v > 33.6), HARDR, .4)
    zz = 1.1 * np.abs(((X - x) / 5.) % 2 - 1); S.stain(m & (np.abs(v - 25.2 - zz * .9) < .42), Mat(.76, .058, 68), .2); [S.stain(m & (np.abs(v - a) < .24), Mat(.76, .058, 68), .2) for a in (23.8, 27.6)]      # 肩上一圈白的折线
    cr = X - x - 6 * k - 2.6 * wave(Y, 19, 91) - 1.5 * wave(Y, 5, 92); S.stain(m & (np.abs(cr) < np.interp(v, [7, 14, 33.5], [.4, .9, 2.2])) & (v > 7), SHADR.new(L=.34), -2); [S.stain(m & (np.abs(v - a - .10 * (X - x - 6 * k) / k) < .32) & (np.abs(X - x - 6 * k) < 9), Mat(.42, .03, 60), .5) for a in (12, 18.5, 29.6)]
    d = np.hypot((X - x + 4 * k) / (3.6 * k), np.minimum(Y - y + 3.2 * k, 0) / (3.4 * k)); put_(S, 4, (d < 1) & (v > 0) & (np.abs(X - x + 4 * k) < 3.6 * k), SHADR.new(L=.30), -1); S.stain(m & (d >= 1) & (d < 1.22) & (np.abs(X - x + 4 * k) < 4.3 * k), HARDR, .4)
    [S.rod(x + a * k, y + 1, x + (a - .4) * k, y - 38.6 * k, 2., WOODO, z=30, grain=False) for a in (18.6, 22.4)]; [S.rod(x + 17.6 * k, y - b * k, x + 23.2 * k, y - b * k, 1.4, WOODO.new(L=.56), z=32, grain=False) for b in np.arange(3, 38, 3.4)]; S.rod(x + 8 * k, y - 37.6 * k, x + 23.6 * k, y - 37.6 * k, 2.2, WOODO.new(L=.60), z=34, grain=False)
def well(S, x, y, w, seed):                             # 一口井：淘上来的泥堆成一圈，中间塌下去一个口；近的上头有辘轳架
    X, Y = S.X, S.Y; h = w * .52; q = np.abs(X - x) / w; top = y - h * np.clip(1.25 * (1 - q ** 1.7), 0, 1) + .6 * wave(X, 5, seed); m = (q < 1) & (Y > top) & (Y < y + 1.2 * (1 - q * q) + .4 * wave(X, 7, seed)); put_(S, 3 + (Y - top) * .35 - (X - x) * .22 + .5 * wn(X, Y, 7, 3, seed), m, PALE.new(L=.74, C=.052)); S.stain(m & (X - x > w * .25 + 1.2 * wave(Y, 4, seed)), DEEP.new(L=.60), 0)
    p = np.hypot((X - x) / (w * .40), (Y - y + h * .93) / (h * .20 + .5)); S.stain((p < 1) & (Y > top - 1), SHADR.new(L=.44), 0)
    if seed % 3 and w > 11: [S.rod(x + a * w * .46, y - h * .85, x + a * w * .30, y - h - w * .46, 1.3, WOODO, z=14, grain=False) for a in (-1, 1)]; S.rod(x - w * .42, y - h - w * .42, x + w * .42, y - h - w * .42, 1.3, WOODO.new(L=.58), z=15, grain=False); S.rod(x, y - h - w * .42, x, y - h * .9, 1., HEMP, z=14, grain=False)
def track(S, pts, seed, lim=None):                      # 车辙：往远处走越来越窄。pts = [(y, 中线x, 半宽)]
    X, Y = S.X, S.Y; ys = [p[0] for p in pts]; c = np.interp(Y, ys, [p[1] for p in pts]); w = np.interp(Y, ys, [p[2] for p in pts]); q = X - c + w * .16 * wave(Y, 5, seed); m = (Y > ys[0]) & (Y < ys[-1]) & (S.I >= 0) & (True if lim is None else lim)
    S.stain(m & (np.abs(q) < w * (1 + .18 * wave(Y, 4, seed + 1))), PALE.new(L=.735, C=.056), .2); [S.stain(m & (np.abs(q - a * w) < np.maximum(.6, w * .13)), PALE.new(L=.655, C=.066, h=50), 0) for a in (-.55, .50)]
def stones(S, crest, L_, seed):                         # 几块半埋的石头，挨着放
    r = np.random.default_rng(seed)
    for x, d, w in L_: [S.dome(x + r.normal() * w * 1.5, float(crest(np.array(float(x)))) + d + r.uniform(-1, 1), w * r.uniform(.4, 1), w * r.uniform(.25, .55), w * .5, HARDR.new(L=.64 + .03 * r.normal()), z=3, seed=x + i, rough=.25) for i in range(4)]
def smooth(y, pts, k):                                  # 点和点之间圆滑地拐弯
    ys = [p[0] for p in pts]; i = np.clip(np.searchsorted(ys, y, 'right') - 1, 0, len(ys) - 2); y0, y1 = np.array(ys)[i], np.array(ys)[i + 1]; v = np.array([p[k] for p in pts], float); t = np.clip((y - y0) / (y1 - y0), 0, 1); return v[i] + (v[i + 1] - v[i]) * (t * t * (3 - 2 * t))
def river(S, pts, seed, bank=1.):                       # 干河：pts = [(y, 中线x, 半宽)]。左岸的坎在河床上投一道暗，右岸迎光一道亮；河床当中水最后走过的地方最白
    X, Y = S.X, S.Y; c = smooth(Y, pts, 1) + bank * 1.2 * wave(Y, 5, seed + 7); w = smooth(Y, pts, 2) * (1 + .10 * wave(Y, 6, seed)); q = X - c; m = (Y > pts[0][0]) & (np.abs(q) < w); e = 1.4 * bank * wave(X, 9, seed + 5)
    S.stain((Y > pts[0][0]) & (np.abs(q) < w * 1.13 + 2 * bank), EARTH.new(L=.665, C=.066), 0); S.stain(m, PALE.new(L=.775, C=.045, h=68), 0); S.stain(m & (q < -w + w * .13 + 1.5 * bank + e), SHADR.new(L=.52), 0); S.stain(m & (q > w - w * .07 - bank), PALE.new(L=.70), 0); S.stain((Y > pts[0][0]) & (q >= w) & (q < w + w * .05 + 1.2 * bank), HARDR.new(L=.76), .3)
    b = w * .20 * wave(Y, 11, seed + 2); S.stain(m & (np.abs(q - b) < w * .26 * (1 + .4 * wave(Y, 5, seed + 3))), PALE.new(L=.84, C=.028, h=76), .1); S.stain(m & (np.abs(q - b - w * .5) < w * .07) & (wave(Y, 9, seed + 4) > -.2), PALE.new(L=.83, C=.03), 0)
def midfar():
    n = '远地'; S = new(n); f = feet(n); X, Y = S.X, S.Y; crest = lambda x: f - 2 + 2.6 * wave(x, 150, 101) + 1.1 * wave(x, 41, 102) + .4 * wave(x, 11, 103); land(S, crest, 104)
    [rise(S, *q) for q in ((20, 260, f + 8, 3, 211), (180, 520, f + 17, 4, 212), (700, 1010, f + 30, 6, 213), (1080, 1420, f + 12, 4, 214), (1300, 1739, f + 22, 5, 215), (-60, 220, f + 30, 6, 216))]
    [well(S, x, float(crest(np.array(float(x)))) + d, w, x) for x, d, w in ((536, 4, 5), (516, 8, 6.4), (622, 5, 5), (482, 13, 8.5))]
    river(S, [(f - .5, 756, 1.6), (f + 3, 738, 3), (f + 7, 706, 6.5), (f + 13, 690, 12), (f + 22, 650, 20), (f + 40, 690, 32), (f + 190, 610, 90)], 105, .7)
    c = np.interp(X - 106, [744, 756, 772, 796, 820, 842, 862], [f + 8, f + 5, f + 6, f + 4, f + 7, f + 5, f + 9]) + .9 * wave(X, 7, 106); b = np.interp(X - 106, [744, 762, 796, 828, 862], [f + 9, f + 21, f + 27, f + 22, f + 9]) + 1.2 * wave(X, 9, 107); m = (Y > c) & (Y < b) & (X > 850) & (X < 968); put_(S, -2 + .5 * wn(X, Y, 9, 13, 108), m, SHADR.new(L=.44)); S.stain(m & (Y > c + 6 + 2 * wave(X, 9, 109)), Mat(.50, .075, 128, .5, (7, 5)), .2); S.stain((Y > c - 1.5) & (Y <= c) & (X > 852) & (X < 966), HARDR, .5); [S.dome(x + 106, float(np.interp(x, [744, 796, 862], [f + 7, f + 4, f + 8])) - 1, 3.4, 2.2, 2, Mat(.56, .08, 126), z=4, seed=x, rough=.3) for x in (753, 759, 778, 813, 817, 846)]
    for x, w, h, s in ((681, 13, 13, 1), (659, 9, 9, 2)): kiln(S, x, float(crest(np.array(float(x)))) + 5, w, h, 110 + s)
    bigrock(S, 1282, f + 5, 1.5); saltheap(S, 300, f + 9)
    for x, h, w, s in ((1050, 24, 5, 3), (1062, 14, 4, 4)): pillar(S, x, float(crest(np.array(float(x)))) + 5, h, w, s)
    for x, d, w, s in ((60, 6, 6, 1), (196, 10, 7, 2), (1000, 8, 6, 4), (1690, 9, 6, 7)): bush(S, x, float(crest(np.array(float(x)))) + d, w, s)
    scrub(S, crest, np.random.default_rng(7).uniform(0, width(n), 70), 111, 4, 60); S.light(gain=.9, T=14); t = steps(S, [f + 8, f + 24, f + 50], [.50, .46, .42, .38], 112); img = haze(done(S), t); smoke(img, n, 690, f - 16, 96, 24, 113); smoke(img, n, 666, f - 11, 30, 9, 114, 1.2, 3.4); save(img, n)
# ---------------------------------------------------------------- 中景
def road(S, line, w, seed, xa, xb):                     # 踩出来的路，两道车辙
    X, Y = S.X, S.Y; e = Y - line(X); q = (X > xa) & (X < xb); S.stain(q & (np.abs(e) < w + .5 * wave(X, 13, seed)), PALE.new(L=.715), .1); [S.stain(q & (np.abs(e - a) < .55) & (wave(X, 19, seed + 1 + i) > .1), EARTH, .2) for i, a in enumerate((-w * .4, w * .45))]
def middle():
    n = '中景'; S = new(n); f = feet(n); X, Y = S.X, S.Y; crest = lambda x: f - 1 + 3.6 * wave(x, 190, 121) + 1.5 * wave(x, 53, 122) + .6 * wave(x, 13, 123); land(S, crest, 124, amp=1.4); y = lambda x: float(crest(np.array(float(x))))
    [rise(S, *q) for q in ((-40, 210, f + 20, 6, 221), (190, 520, f + 16, 5, 222), (480, 800, f + 26, 7, 223), (1000, 1300, f + 14, 5, 224), (1900, 2240, f + 20, 6, 225), (2250, 2654, f + 16, 5, 226))]
    road(S, lambda x: crest(x) + 9 + 1.6 * wave(x, 97, 125), 2.2, 126, 0, 860); road(S, lambda x: crest(x) + 8 + 1.8 * wave(x, 91, 127), 2.2, 128, 1800, 2700)
    track(S, [(f + 8, 330, 1.6), (f + 14, 338, 3), (f + 24, 330, 5), (f + 60, 345, 12)], 135); track(S, [(f - 5, 2520, .8), (f + 1, 2532, 1.3), (f + 6, 2524, 2), (f + 12, 2544, 3.4), (f + 22, 2542, 5.5), (f + 60, 2550, 12)], 136)
    (BGD / '路.json').write_text(json.dumps({'层': '中景', '说明': '这一层图里的坐标，牛车脚底踩的地方', '西': [[int(x), round(y(x) + 9 + 1.6 * float(wave(np.array(float(x)), 97, 125)), 1)] for x in range(0, 861, 10)], '东': [[int(x), round(y(x) + 8 + 1.8 * float(wave(np.array(float(x)), 91, 127)), 1)] for x in range(1800, 2701, 10)]}, ensure_ascii=False))
    [well(S, x, y(x) + d, w, x) for x, d, w in ((560, 6, 8), (772, 15, 18))]; river(S, [(f - 3, 958, 9), (f + 4, 934, 22), (f + 13, 896, 36), (f + 26, 906, 50), (f + 60, 950, 74), (f + 240, 900, 160)], 129, 1.5)
    bigjar(S, 655, y(655) + 6, 2.8); [S.dome(655 + a, y(655) + 7 + b, c, c * .5, 2, SAGE.new(L=.54), z=30, seed=600 + int(a), rough=.4) for a, b, c in ((-34, 1, 5), (-41, 2, 4), (27, 1, 6), (36, 2, 4))]
    for x, h, w, s in ((-4, 40, 8, 5), (24, 21, 6, 6)): pillar(S, x, y(x) + 6, h, w, s)
    for x, d, w, s in ((330, 6, 10, 1), (470, 4, 8, 2), (1052, 7, 15, 3), (1085, 9, 10, 4), (2050, 6, 10, 5), (2400, 5, 9, 6), (2620, 9, 13, 7)): bush(S, x, y(x) + d, w, s)
    for q, d, k in ((2508, 5, 1), (2519, 8, 1), (2527, 4, .8), (2566, 9, 1.1), (2578, 7, 1), (2470, 6, .9)):                  # 羊道上的羊：白身子、黑头、短腿
        yy = y(q) + d; [box(S, q + a, yy - 1, q + a + 1, yy + 2, 5, SHADR.new(L=.36)) for a in (-2, 2)]; S.dome(q, yy - 3, 4 * k, 2.6 * k, 2, SALT.new(L=.90), z=8, seed=q, rough=.2); S.dome(q - 4 * k, yy - 3.4, 1.5, 1.3, 1, SHADR.new(L=.36), z=10)
    scrub(S, crest, np.random.default_rng(9).uniform(0, width(n), 110), 130, 3, 60, (2, 5)); S.light(gain=.95, T=18); save(haze(done(S), steps(S, [f + 10, f + 30], [.38, .34, .30], 131)), n)
def near():
    n = '近坡'; S = new(n); f = feet(n); X, Y = S.X, S.Y; crest = lambda x: f + 4 + 9 * wave(x, 230, 141) + 3.2 * wave(x, 71, 142) + 1.2 * wave(x, 19, 143) + .5 * wave(x, 6, 144) + 5 * bumpx(x, 3040, 3430, 70); land(S, crest, 145, (EARTH.new(L=.615, C=.076, h=46), PALE, DEEP.new(h=36)), amp=2.); y = lambda x: float(crest(np.array(float(x))))
    [rise(S, *q) for q in ((40, 330, f + 24, 8, 231), (300, 700, f + 32, 9, 232), (820, 1200, f + 22, 8, 233), (1250, 1620, f + 30, 9, 234), (2980, 3330, f + 24, 8, 235), (3380, 3798, f + 28, 9, 236))]
    vm = bumpx(X, 3030, 3430, 80) + .10 * wn(X, Y, 61, 9, 147) + .05 * wn(X, Y, 23, 5, 148); S.stain(vm > .30, PALE.new(L=.675, C=.066, h=52), 0); S.stain(vm > .62, PALE.new(L=.725), 0); S.stain((vm > .88) & (wn(X, Y, 83, 8, 149) > .1), PALE.new(L=.765, C=.050, h=66), 0)      # 三脚架后头那条亮的谷地：浅、空，不放东西
    river(S, [(f - 10, 1236, 40), (f + 4, 1206, 50), (f + 20, 1216, 72), (f + 50, 1190, 110), (f + 300, 1200, 260)], 261, 2.)
    track(S, [(f - 14, 446, 1.2), (f + 4, 449, 2.4), (f + 14, 456, 5), (f + 24, 458, 9), (f + 38, 452, 16), (f + 90, 430, 34)], 257); track(S, [(f - 14, 3672, 1.2), (f + 2, 3668, 2.2), (f + 12, 3676, 4.5), (f + 22, 3680, 8), (f + 36, 3672, 14), (f + 90, 3650, 34)], 258)
    stones(S, crest, ((255, 9, 4), (394, 14, 5), (640, 7, 4), (905, 12, 6), (1240, 8, 4), (3640, 11, 6)), 259)
    for x, d, w, s in ((210, 4, 17, 1), (690, 3, 14, 2), (952, 6, 17, 3), (1490, 4, 16, 4), (3560, 3, 19, 6), (3700, 5, 15, 7)): bush(S, x, y(x) + d, w, s, .8)
    r = np.random.default_rng(11)
    for x in r.uniform(0, width(n), 90):
        if 3060 < x < 3420: continue
        S.grass(x, y(x) + r.uniform(0, 3), r.uniform(4, 9), 7, (SAGE, DRYG, GR)[r.integers(3)], int(x), z=6)
    S.light(gain=1., T=22); save(haze(done(S), steps(S, [f + 26], [.27, .22], 146) + np.select([vm > .62, vm > .30], [.14, .07], 0)), n)
JOBS = {'天': sky, '云': cloud, '山': far_hills, '远': places, '地': midfar, '中': middle, '坡': near}
def job(a): JOBS[a]()
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    BGD.mkdir(parents=True, exist_ok=True); q = sys.argv[1:] or list(JOBS)
    with ProcessPoolExecutor(min(4, len(q))) as ex: list(ex.map(job, q))
    table()
