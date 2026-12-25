"""凉沟的公用画法：分层画布、绿的色条、背着光的叶子、带绿气的石头。
叶子的办法：一片一片叠上去，数每个像素叠了几片。一片透光，亮；叠得越厚越暗。所以边上自己就亮，里头自己就暗。
坐标全是屏幕坐标：镜头停在定稿位置时，左上角 0,0。每张层图四周多画一圈（左右各 60、上下各 35），镜头小挪不会露边。"""
import sys; from pathlib import Path
sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / '定调一屏')); sys.path.insert(0, str(Path(__file__).resolve().parents[1] / '沙漠房子'))
from 光 import *
MX, MY, CW, CH = 60, 35, 600, 340
class Q:
    """一层。v、vy：横速、竖速。add：加法叠亮。"""
    def __init__(s, n, v=1., vy=1., add=False): s.n, s.v, s.vy, s.add, s.w, s.h, s.off = n, v, vy, add, CW, CH, MX; s.a = np.zeros((CH, CW, 4), np.uint8)
    def grid(s): return np.meshgrid(np.arange(CW) - MX + 0., np.arange(CH) - MY + 0.)
    def put(s, m, c): c = np.asarray(c, np.uint8); s.a[m, 3] = 255; s.a[m, :3] = c if c.ndim == 1 else c[m]
    def idx(s, m, i, pal): s.put(m, np.asarray(pal)[i])
    def paste(s, im, x, y):
        im = np.asarray(im); h, w = im.shape[:2]; x, y = int(round(x + MX)), int(round(y + MY)); x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, CW), min(y + h, CH)
        if x1 > x0 and y1 > y0: c = im[y0 - y:y1 - y, x0 - x:x1 - x]; m = c[..., 3] > 127; s.a[y0:y1, x0:x1][m] = c[m]; s.a[y0:y1, x0:x1, 3][m] = 255
    def M(s): return s.a[..., 3] > 127
def P(pts): return poly(CW, CH, [(x + MX, y + MY) for x, y in pts])
def line(pts, w=1): im = Image.new('1', (CW, CH)); ImageDraw.Draw(im).line([(round(x + MX), round(y + MY)) for x, y in pts], fill=1, width=w); return np.array(im)
def NZ(sx, sy, sd): return noise(CW, CH, sx, sy, sd)
def FB(sx, sy, sd, o=3): return fbm(CW, CH, sx, sy, sd, o)
XX, YY = np.meshgrid(np.arange(CW) - MX + 0., np.arange(CH) - MY + 0.)
def rehue(l, f, m=None):
    """只转色相，明暗和彩度不动。f：旧色相 → 新色相。"""
    m = l.M() if m is None else m & l.M(); q = rgb2lab(l.a[m][:, :3]); C = np.hypot(q[:, 1], q[:, 2]); h = f(np.degrees(np.arctan2(q[:, 2], q[:, 1])) % 360, q[:, 0]); h = np.radians(h); l.a[m, :3] = lab2rgb(np.stack([q[:, 0], C * np.cos(h), C * np.sin(h)], -1))
def tint(l, m, dL): m = m & l.M(); q = rgb2lab(l.a[m][:, :3]); q[:, 0] += dL[m] if np.ndim(dL) else dL; l.a[m, :3] = lab2rgb(q)
def shelf(l, x0, x1, y, sd, d=.07, h=3):
    """崖上探出来的一道石台：上面一线亮，底下一片影子，两头收尖。"""
    sd = abs(int(sd)); t = np.clip((XX - x0 + 6) / (x1 - x0 + 12), 0, 1); w = np.sin(np.pi * t)**.45; n = (line1(CW, 9, sd) - .5)[None] * 3; top = y + n * .5; hh = h * w + n * .4; m = (t > 0) & (t < 1); tint(l, m & (YY >= top) & (YY < top + 1.2), d * 1.1); tint(l, m & (YY >= top + 1.2) & (YY < top + hh), d * .35); r = 13 * w * (.55 + .9 * noise(CW, 1, 11, 9, sd + 1)[0][None]); tint(l, m & (YY >= top + hh) & (YY < top + hh + r * .45), -d * 1.1); tint(l, m & (YY >= top + hh + r * .45) & (YY < top + hh + r), -d * .55)
def flat_(L, dx=0, dy=0):
    im = np.zeros((270, 480, 3), np.uint8)
    for l in L:
        x, y = int(round(MX + dx * l.v)), int(round(MY + dy * l.vy)); c = l.a[y:y + 270, x:x + 480]; m = c[..., 3] > 0
        im = np.where(m[..., None], np.minimum(255, im.astype(int) + c[..., :3]), im).astype(np.uint8) if l.add else np.where(m[..., None], c[..., :3], im)
    return im
# ---------------------------------------------------------------- 绿。每族 10 档，最暗到青绿为止（色相不过 170），最亮往米白走
N = 10
def R_(*s): return ramp(s, N)
GR = np.array([
 R_((.17, .026, 158), (.25, .040, 153), (.34, .058, 145), (.45, .076, 136), (.57, .092, 127), (.69, .104, 118), (.80, .104, 111), (.89, .088, 106), (.95, .055, 101)),     # 0 嫩绿
 R_((.18, .028, 140), (.26, .044, 131), (.36, .062, 124), (.47, .080, 118), (.59, .094, 112), (.71, .102, 106), (.81, .100, 101), (.89, .082, 97), (.95, .052, 94)),          # 1 黄绿、橄榄
 R_((.16, .028, 168), (.23, .038, 167), (.31, .048, 164), (.41, .058, 159), (.52, .068, 152), (.64, .078, 143), (.76, .082, 131), (.87, .074, 118), (.94, .050, 105)),     # 2 青绿
 R_((.18, .034, 30), (.26, .052, 34), (.35, .070, 37), (.46, .084, 42), (.57, .092, 49), (.68, .092, 58), (.79, .084, 68), (.88, .068, 79), (.95, .045, 88)),             # 3 嫩芽、老叶：锈粉，跟外头的土一个颜色
])
AIRG = lch(.86, .072, 112)                                                          # 沟里的空气：照着叶子的光，黄绿
BACK = ramp([(.225, .034, 166), (.29, .042, 163), (.36, .050, 158), (.44, .058, 151), (.53, .066, 142), (.62, .072, 132), (.71, .076, 122), (.79, .076, 113), (.86, .070, 106), (.915, .056, 99), (.95, .042, 94), (.975, .028, 92)], 18)      # 沟里的光，暗到亮
def rock(l, m, v, b, air, k, dark=.19, warm=.9, sat_=1.):
    """带绿气的石头：还是镇上那六种夹层，往 air 靠 k。"""
    T = table(0, 1., dark, warm).astype(float) * (1 - k) + np.asarray(air, float).reshape(3) * k; T = lab2rgb(rgb2lab(T.reshape(-1, 3)) * np.array([1, sat_, sat_])).reshape(T.shape)
    i = clean(tone(np.clip(v, 0, .999), NV), 1, m); l.put(m, T[b, i])
# ---------------------------------------------------------------- 叶子
IVY = [(0, -.12), (.30, -.46), (.66, -.30), (.60, .08), (.30, .52), (0, 1.02), (-.30, .52), (-.60, .08), (-.66, -.30), (-.30, -.46)]       # 心形，尖朝下
GRAPE = [(0, -.16), (.16, -.42), (.40, -.52), (.52, -.40), (.55, -.22), (.80, -.20), (.90, .02), (.74, .24), (.56, .30), (.58, .56), (.44, .70), (.24, .64), (.14, .84), (0, 1.0), (-.14, .84), (-.24, .64), (-.44, .70), (-.58, .56), (-.56, .30), (-.74, .24), (-.90, .02), (-.80, -.20), (-.55, -.22), (-.52, -.40), (-.40, -.52), (-.16, -.42)]      # 掌形，五个圆角
LONG = [(0, -.5), (.20, -.2), (.24, .25), (.12, .75), (0, 1.15), (-.12, .75), (-.24, .25), (-.20, -.2)]                                  # 细长
class Ye:
    """一团叶子。leaf() 一片片叠，出() 上色。"""
    def __init__(s, seed): s.r = np.random.RandomState(seed); s.n = np.zeros((CH, CW), int); s.f = s.n.copy(); s.id = s.n.copy(); s.j = np.zeros((CH, CW)); s.stem = np.zeros((CH, CW), bool); s.k = 0
    def leaf(s, x, y, z, ang=0., fam=0, shape=IVY, j=0.):
        """z：半张叶子有多长（像素）。ang：尖往哪边歪，弧度，0 是朝下。"""
        c, q = np.cos(ang), np.sin(ang); R = int(z * 1.3) + 2; ix, iy = int(round(x)), int(round(y)); x0, y0 = ix - R + MX, iy - R + MY; n = 2 * R + 1; X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), min(x0 + n, CW), min(y0 + n, CH)
        if X1 <= X0 or Y1 <= Y0: return
        im = Image.new('1', (n, n)); ImageDraw.Draw(im).polygon([(R + (u * c + v * q) * z, R + (-u * q + v * c) * z) for u, v in shape], fill=1); cut = (slice(Y0 - y0, Y1 - y0), slice(X0 - x0, X1 - x0)); sl = (slice(Y0, Y1), slice(X0, X1)); m = np.array(im)[cut]
        gx, gy = np.meshgrid(np.arange(-R, R + 1.), np.arange(-R, R + 1.)); u = ((gx * c - gy * q) / z)[cut]; v = ((gx * q + gy * c) / z)[cut]; s.k += 1
        fam = s.famat(x, y) if fam is None else fam; s.n[sl][m] += 1; s.f[sl][m] = fam; s.id[sl][m] = s.k; t = np.full(m.shape, j) + np.where(u > 0, .04, -.03) * (z > 3.4)      # 中间一折，一半亮一半暗
        if z >= 9:                                                                      # 大叶子才画叶脉：中间一根，两边各两根，从叶柄那里散开
            for tx, ty in ((0, .9), (.72, .02), (-.72, .02), (.44, .55), (-.44, .55)): n_ = np.hypot(tx, ty + .1); al = (u * tx + (v + .1) * (ty + .1)) / n_; t = t + np.where((np.abs(u * (ty + .1) - (v + .1) * tx) / n_ * z < .55) & (al > 0) & (al < n_ * .92), .10, 0)
        s.j[sl][m] = t[m]
    warm = None                                                                        # 丁9 用：靠外头那边的叶子往黄里换
    F1, F2 = noise(CW, CH, 46, 60, 7), noise(CW, CH, 30, 44, 8)
    def famat(s, x, y):
        """颜色一片一片地换，不是一张叶子一个色：大块嫩绿，夹着黄绿、青绿的几团。"""
        i, k = np.clip(int(y + MY), 0, CH - 1), np.clip(int(x + MX), 0, CW - 1); a, b = s.F1[i, k] + s.r.normal(0, .05), s.F2[i, k] + s.r.normal(0, .05); f = 1 if a > .64 else 2 if a < .36 else 1 if b > .80 else 0; return s.warm(x, y, f) if s.warm else f
    def mass(s, x0, x1, y0, bot, z=(5, 8), dens=1., curl=.5):
        """一大团：从 y0 一直盖到 bot(x)。越往下边越稀，边上的叶子各歪各的。"""
        r = s.r; pts = []; xs = np.arange(x0, x1 + 1.); area = np.clip(np.interp(xs, *zip(*bot)) - y0, 0, 999).sum()
        for i in range(int(area / (np.mean(z)**2 * .95) * 1.7 * dens)):
            x = r.uniform(x0, x1); b = np.interp(x, *zip(*bot)); u = r.rand()
            if r.rand() < (b - y0) / max(q[1] - y0 for q in bot): pts.append((x, y0 + (b - y0) * u, u))
        for x, y, u in sorted(pts, key=lambda p: -p[1]): s.leaf(x, y, r.uniform(*z) * (1.08 - .3 * u), r.normal(0, curl), None, IVY, r.uniform(-.05, .05))      # 上头的叶子压着下头的
    def mat(s, x0, x1, y, h=6, drop=(6, 40), z=(3, 5), gap=5., dens=1.):
        """顺着一道石台铺开的一层，前头长长短短地垂下去。"""
        r = s.r; g = line1(int(x1 - x0) + 2, 22, r.randint(1 << 30)); k = r.uniform(.25, .75)
        for i in range(int((x1 - x0) * h / np.mean(z)**2 * 1.1 * dens)): x = r.uniform(x0, x1); s.leaf(x, y + r.uniform(-h, h * .4) * np.sin(np.pi * np.clip((x - x0) / (x1 - x0), .06, .94))**.6, r.uniform(*z), r.normal(0, .8), None, IVY, r.uniform(-.05, .05))
        x = x0 + 2
        while x < x1: u = (x - x0) / (x1 - x0); n = drop[0] + (drop[1] - drop[0]) * np.clip(g[int(x - x0)] * 1.9 - .5, 0, 1) * np.exp(-((u - k) / .42)**2); s.vine(x, y, n, (z[0], z[1]), 1.05, 2, bud=0.); x += gap * r.uniform(.5, 1.5)
    def bush(s, x, y, w, h, z=(3, 5), dens=1.):
        """崖台上往上长的一丛。"""
        r = s.r
        for i in range(int(w * h / 9 * dens)):
            a = r.uniform(0, np.pi); q = r.rand()**.5; s.leaf(x + np.cos(a) * w * .5 * q, y - np.sin(a) * h * q, r.uniform(*z), r.normal(np.pi if r.rand() < .3 else 0, .9), None, IVY, r.uniform(-.05, .05))
    def vine(s, x, y, n, z=(5, 9), dens=1., sway=6, fams=None, shape=IVY, tip=True, amp=1., bud=.10):
        """一根垂下来的藤：先密后稀，隔一段一簇，末梢是小嫩芽。"""
        r = s.r; ph, w = r.uniform(0, 6.3), r.uniform(50, 110); path = lambda t: (x + sway * (t / max(n, 60)) * np.sin(ph + t / w * 6.3) + sway * .35 * np.sin(t / 17 + ph), y + t)
        s.stem |= line([path(t) for t in np.arange(0, n, 4)] + [path(n)]); g = noise(1, int(n) + 8, 2, r.uniform(15, 26), r.randint(1 << 30))[:, 0]; t = 0.; side = 1
        while t < n:
            u = t / n; q = g[int(t)]; zz = r.uniform(*z) * (1 - .52 * u**1.8) * amp
            if q > .30 + .16 * u or r.rand() < .18:
                for i in range(1 + (q > .58) + (q > .74 and r.rand() < .7)):
                    side = -side; px, py = path(t + r.uniform(-2, 2)); f = None if fams is None else r.choice(4, p=fams)
                    if tip and u > .90 and r.rand() < bud: f = 3
                    s.leaf(px + side * zz * r.uniform(.35, .95), py + zz * .2, zz * r.uniform(.8, 1.12), -side * r.uniform(.15, .95), f, shape, r.uniform(-.06, .06))
            t += zz * r.uniform(.42, .85) / dens
        if tip: s.leaf(*path(n), z[0] * .6, r.uniform(-.3, .3), None, shape, .06)
    def out(s, l, light, thick=((0, 1), (1, .98), (2, .80), (3, .62), (4.5, .46), (7, .34)), sun=None, rim=.09, lo=.02, hi=.89, stem=(.20, .03, 110), sh=.05, blur=2, soft=.5, air=None, k=0.):
        """light：每个像素背后有多亮（0～1）。叠几片按周围一小圈平均着算，团里头才是一整块暗，不会花。"""
        m = s.n > 0; w = box(m * 1., blur) + 1e-6; nb = np.where(m, box(s.n * 1., blur) / w, 0); q = s.n * (1 - soft) + nb * soft; T = np.interp(q, *zip(*thick)); V = light * T + s.j * (.35 + .65 * T); d = s.id
        V = V - np.where(m & (shift(d, 0, 1, 0) > d) & (shift(d, 0, 1, 0) > 0), sh, 0)
        if sun is not None: o = ~m; e = np.where(XX < sun, m & shift(o, -1, 0, True), m & shift(o, 1, 0, True)); V = V + np.where(e, rim, 0) + np.where(m & shift(o, 0, 1, True), rim * .5, 0)
        c = GR if air is None else lab2rgb(rgb2lab(GR) * (1 - k) + rgb2lab(np.asarray(air, float)) * k); st = s.stem & ~m; l.put(st, lch(*stem)); l.put(m, c[s.f, np.clip((np.clip(V, lo, hi) * N).astype(int), 0, N - 1)]); return m
def calm(y, l, light, sun, core=.36, edge=.56, w=5, lift=.05, hi=.86):
    """一大团叶子：一片叶子只有一个调子。里头的都一样暗，自然并成整块；朝亮缝那条边上的才一片片亮起来，边还是叶子的形状。y 是叠好的 Ye。"""
    m = y.n > 0; f = box(m * 1., 3); sg = XX < sun; s_ = lambda k: np.where(sg, shift(f, -k, 0, 0), shift(f, k, 0, 0)); op = np.clip(1.2 - (s_(w) + s_(w + 5) * .6 + shift(f, 0, -w, 0) * .3) / 1.5, 0, 1)
    k = y.id.ravel(); c = np.maximum(np.bincount(k), 1); av = lambda v: (np.bincount(k, v.ravel()) / c); o, li, cx, cy = av(op), av(light), av(XX), av(YY); r = np.random.RandomState(9); o = np.clip((o - .12) / .6, 0, 1); V = li * (core + edge * o) + np.where(r.rand(len(c)) < .22, lift, 0) + r.normal(0, .035, len(c)) * o
    i, j = np.clip(cy + MY, 0, CH - 1).astype(int), np.clip(cx + MX, 0, CW - 1).astype(int); a, b_ = y.F1[i, j], y.F2[i, j]; F = np.where(o < .25, np.where(a < .40, 2, 0), np.where(a > .70, 1, np.where(a < .36, 2, 0)))
    V = V[y.id] + np.where(o[y.id] > .45, y.j * .6, 0); st = y.stem & ~m; l.put(st, lch(.20, .03, 110)); l.put(m, GR[F[y.id], np.clip((np.clip(V, .02, hi) * N).astype(int), 0, N - 1)]); return m
def far_bush(l, spots, pal, z, sd, sun):
    """远处的叶丛：一片叶子只涂一个平色，不画折、不画影。三遍：深的铺底，中间色压上去，亮的只在朝光那头点几片。
    spots=[(x0,x1,y,厚,最长垂多少),...]；z：半张叶子多长。"""
    r = np.random.RandomState(sd); I = np.full((CH, CW), -1)
    def lf(x, y, q, a, t):
        c, n = np.cos(a), np.sin(a); R = int(q * 1.4) + 3; X0, Y0 = max(int(x + MX) - R, 0), max(int(y + MY) - R, 0); X1, Y1 = min(int(x + MX) + R, CW), min(int(y + MY) + R, CH)      # 只在这片叶子周围画，大画布才画得动
        if X1 <= X0 or Y1 <= Y0: return
        im = Image.new('1', (X1 - X0, Y1 - Y0)); ImageDraw.Draw(im).polygon([(x + MX - X0 + (u * c + v * n) * q, y + MY - Y0 + (-u * n + v * c) * q) for u, v in IVY], fill=1); I[Y0:Y1, X0:X1][np.array(im)] = t
    for x0, x1, yy, h, d in spots:
        w = x1 - x0; L = []; top = lambda x: h * np.sin(np.pi * np.clip((x - x0) / w, .04, .96))**.6 * (.6 + .4 * np.sin(x / 9. + x0)**2); S = []; x = x0 + 3; k = r.uniform(.2, .8)
        while x < x1 - 2: u = (x - x0) / w; S.append((x, (d * np.exp(-((u - k) / .30)**2) + d * .22) * r.uniform(.35, 1))); x += z * r.uniform(1.3, 4.2)      # 垂下去的几条，间隔有宽有窄
        for t, dens in ((0, 1.), (1, .50), (2, .16)):
            for i in range(int(w * (h + 4) / z**2 * 1.25 * dens)):
                x = r.uniform(x0, x1); v = r.rand()**(1 + t * .5); e = 1 if t < 2 else (np.exp(-abs(sun - x) / 60) * .7 + .3)
                if r.rand() < e: lf(x, yy + 2 - (top(x) + 1) * (v if t < 2 else 1 - v * .5), z * r.uniform(.8, 1.15), r.normal(0, .8), t)
            for x, n in S:
                j = 0.
                while j < n: u = j / n; (t == 0 or r.rand() < (.42 if t == 1 else .12)) and lf(x + np.sin(j / 11 + x) * 1.5 + (-1)**int(j / z) * z * .45 * (1 - u * .5) * (t == 0 or r.choice([-1, 1])), yy + j, z * (1.05 - .45 * u), r.normal(0, .5), t); j += z * .78
    m = I >= 0; l.put(m, np.asarray(pal)[np.clip(I, 0, 3)]); return m
def nums(n, a):
    L = lum(a); lab = rgb2lab(a); C = np.hypot(lab[..., 1], lab[..., 2]); h = np.degrees(np.arctan2(lab[..., 2], lab[..., 1])) % 360; g = (h > 100) & (h < 172) & (C > .02)
    print(n, '最暗5/中/最亮5', np.percentile(L, [5, 50, 95]).round().astype(int).tolist(), '暗<45 %.0f%% 亮>220 %.0f%%' % ((L < 45).mean() * 100, (L > 220).mean() * 100), '彩中 %.3f 95%% %.3f 最高 %.3f' % (*np.percentile(C, [50, 95]), C.max()), '绿 %.0f%%' % (g.mean() * 100), '过170的 %.2f%%' % (((h > 170.5) & (h < 330) & (C > .012)).mean() * 100), '最冷 %.0f' % (h[(C > .02) & (h < 330)].max()))
