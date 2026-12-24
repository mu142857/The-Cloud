"""《云》陶瓦镇的渲染器。从《圣诞伪人》美术/街/街库.py 拷来改成白天（改了哪几处见 说明.md），雪和灯的零件留着没用。
原说明：街的公用库：小奥斯卡色块派 + 一个很小的平行投影渲染器。规矩见 说明.md。
b = House('daxiong', X=150, Y=150, Z=70)  世界：X 右、Y 上、Z 里；Z=0 最靠前。最后 b.save()。
房子用 box / gable / hip / cyl / cone / mound 搭，window / door 挖进墙面，ledge / drift 压雪。"""
import json, math, sys, zlib
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, "/Users/jiamulin/Desktop/程序programs/AI Oscar")
from oscarkit.palette import from_lch
from oscarkit.fx import despeckle
HERE = Path(__file__).resolve().parent
KX, KZ, STEP = .30, .22, .042      # 侧面、顶面的斜度比原来收小：横版走路，脚要踩得住
L = np.array([-.58, .56, -.59])      # 低角度斜阳，左上前方; L /= np.linalg.norm(L)
VIEW = np.array([-KX, -KZ, 1.])
A3 = lambda *p: np.array(p, float)
sd = lambda s: zlib.crc32(str(s).encode()) % 99991

# ---------------------------------------------------------------- 噪声：三角格上分段直线，量化后是直边色块
def fnoise(u, v, cu, cv, seed, wrap=0):
    r = np.random.default_rng(seed); T = r.uniform(-1, 1, (64, 64)); D = r.integers(0, 2, (64, 64)).astype(bool)
    a, b = u / cu, v / cv; i, j = np.floor(a).astype(int), np.floor(b).astype(int); x, y = a - i, b - j; m = wrap or 64
    q = lambda di, dj: T[(j + dj) % 64, ((i + di) % m) % 64]
    p00, p10, p01, p11 = q(0, 0), q(1, 0), q(0, 1), q(1, 1); d = D[j % 64, (i % m) % 64]
    t1 = np.where(x + y < 1, p00 + (p10 - p00) * x + (p01 - p00) * y, p11 + (p01 - p11) * (1 - x) + (p10 - p11) * (1 - y))
    t2 = np.where(x > y, p00 + (p10 - p00) * x + (p11 - p10) * y, p00 + (p11 - p01) * x + (p01 - p00) * y)
    return np.where(d, t1, t2)
def wave(u, cell, seed, wrap=0):                      # 一维平滑起伏 -1..1
    T = np.random.default_rng(seed).uniform(-1, 1, 64); a = np.asarray(u, float) / cell; i = np.floor(a).astype(int); f = a - i; f = f * f * (3 - 2 * f); m = wrap or 64
    return T[(i % m) % 64] * (1 - f) + T[((i + 1) % m) % 64] * f
def cellrand(i, j, seed): T = np.random.default_rng(seed).uniform(0, 1, (61, 61)); return T[np.asarray(j).astype(int) % 61, np.asarray(i).astype(int) % 61]

# ---------------------------------------------------------------- 材质。tex(u, v, seed) -> 档差，或 (档差, [(mask, Mat, 档差)...])
class Mat:
    def __init__(s, L, C, h, amp=.9, cell=(11, 13), tex=None, emis=False, lo=-7, hi=5, hue=7): s.L, s.C, s.h, s.amp, s.cell, s.tex, s.emis, s.lo, s.hi, s.hue = L, C, h, amp, cell, tex, emis, lo, hi, hue
    def new(s, **k): m = Mat(s.L, s.C, s.h); m.__dict__.update(s.__dict__); m.__dict__.update(k); return m
def t_plaster(u, v, s):                                # 抹灰：水渍往下淌、墙脚泛潮、几块补过的灰、掉皮露出底下的砖
    st = wave(u, 2.6, s) > .72; d = -.9 * np.clip(1 - v / 9, 0, 1) - .75 * (st & (wave(u, 5, s + 1) * 18 + 24 < v)); n = fnoise(u + 90, v + 50, 23, 17, s + 4) + .3 * fnoise(u, v, 6, 5, s + 6); d = d + .8 * (n > .62) - .5 * (np.abs(n - .60) < .035)
    e = fnoise(u + 30, v + 70, 19, 15, s + 8) + .35 * fnoise(u, v, 5, 4, s + 2); off = e > .74; j = np.floor(v / 3); i = np.floor((u + (j % 2) * 3) / 6); br = (cellrand(i, j, s) - .5) * 1.4 - .8 * (v - j * 3 < 1); return np.where(off, 0, d), [(off, Mat(.50, .055, 38, 0), br), ((e > .66) & (e <= .74) & (fnoise(u + 30.5, v + 71.5, 19, 15, s + 8) > e - .02), Mat(.66, .02, 80, 0), .2)]
def t_brick(u, v, s, bw=7, bh=4):                      # 砖：一片一片露出砖缝，别处只剩深浅；下雨那侧泛白
    j = np.floor(v / bh); x = u + (j % 2) * bw / 2; i = np.floor(x / bw); r = cellrand(i, j, s); n = fnoise(u + 40, v + 20, 21, 16, s + 3) + .3 * (r - .5); seam = ((v - j * bh < 1) | (x - i * bw < 1)) & (n > -.02)
    return np.where(r < .15, -1., np.where(r > .87, 1., 0.)) - .85 * seam - .8 * np.clip(1 - v / 8, 0, 1) + .7 * (fnoise(u, v + 9, 30, 12, s + 7) > .6)
def t_stone(u, v, s, bw=15, bh=9):                     # 石墙：错缝大石块，少数亮暗，个别有亮唇
    j = np.floor(v / bh); off = cellrand(j, 3, s) * bw; i = np.floor((u + off) / bw); r = cellrand(i, j, s + 1); fx, fy = (u + off) - i * bw, v - j * bh
    return np.where(r < .2, -.9, np.where(r > .82, .9, 0.)) + .8 * ((r > .74) & (fy > bh - 1.2)) - .8 * ((r < .34) & ((fy < 1) | (fx > bw - 1)))
def t_tile(u, v, s, row=5, col=7):                     # 瓦：每排下沿暗一点、上半亮一点，个别瓦片掉色
    j = np.floor(v / row); f = v / row - j; i = np.floor((u + (j % 2) * col / 2) / col); r = cellrand(i, j, s); return np.where(f > .8, -.95, .2) + np.where(r < .13, -.9, np.where(r > .88, .8, 0.))
def t_plankv(u, v, s, w=7): i = np.floor(u / w); f = u / w - i; r = cellrand(i, 1, s); return (r - .5) * 1.5 - .9 * (f < 1 / w)
def t_plankh(u, v, s, w=6): i = np.floor(v / w); f = v / w - i; r = cellrand(i, 1, s); return (r - .5) * 1.3 - .9 * (f < 1 / w) + .5 * (f > 1 - 1 / w)
def t_block(u, v, s, bw=16, bh=8):                     # 日式砌块院墙：缝只差一档
    j = np.floor(v / bh); i = np.floor((u + (j % 2) * bw / 2) / bw); r = cellrand(i, j, s); f, g = v - j * bh, (u + (j % 2) * bw / 2) - i * bw
    return np.where(r < .2, -.8, np.where(r > .8, .8, 0.)) - .9 * ((f < 1) & (r < .8)) - .9 * ((g < 1) & (r > .25)) - .8 * np.clip(1 - v / 6, 0, 1)
GK = 1.; SNOW = Mat(.70, .038, 272, .8, (17, 12), lo=-5, hi=4, hue=12); SNOWS = SNOW.new(L=.62, C=.046, amp=.35)      # SNOWS：雪板的侧沿
SNOWG = SNOW.new(L=.525, C=.058, h=276, amp=.7)              # 地上的雪；平地 = GK 档
SNOWB = SNOW.new(L=.59, C=.052, h=274, amp=.7)              # 墙根、门边堆的雪：比地面亮一点，比屋顶暗
ICE = Mat(.74, .045, 235, .3, (3, 5), lo=-4, hi=3); GLASS = Mat(.33, .05, 262, .4, (6, 7), lo=-3); GLOW = Mat(.86, .1, 80, .6, (7, 6), emis=True, lo=-9, hi=2)
FRAME = Mat(.62, .03, 300, .3); WOOD = Mat(.42, .05, 40, .7, (6, 14), t_plankv); IRON = Mat(.32, .03, 285, .4); ROCK = Mat(.44, .035, 285, .7, (10, 9))
def w_rock(P, q):                                      # 岩层：厚薄不等的横层被几条不等距的竖裂缝劈开，每一大块一个明暗，裂缝朝光那侧亮一道唇
    X_, y = P[:, 0] + P[:, 2] * .7 + 60, P[:, 1]; c0 = np.cumsum(np.random.default_rng(12).uniform(11, 38, 60)); x = X_ + 3.2 * wave(y + 30, 9, 9); b = np.searchsorted(c0, x); g = c0[np.clip(b, 0, 59)] - x; lift = cellrand(b, 5, 3) * 7
    e = np.cumsum(np.random.default_rng(8).uniform(4, 12, 40)); yy = y + lift + 2.4 * wave(X_, 23, 5) + X_ * .06; i = np.searchsorted(e, yy); f = e[np.clip(i, 0, 39)] - yy; c = cellrand(i, b, 4)
    return (cellrand(b, 2, 6) - .5) * 1.5 + (c - .5) * 1.5 - 1.8 * ((g < 1.2) & (cellrand(b, i, 7) < .8)) + .9 * ((g > 1.2) & (g < 2.4)) - 1.1 * ((f < 1) & (c < .6))
ROCK.wtex = w_rock

# 灯照在雪上的五档：外圈粉紫、往里才暖成奶油色；不许走土黄（会像沙地）
LIT = [None] + [(from_lch(*c)[:3], al) for c, al in (((.66, .09, 24), 42), ((.72, .11, 40), 82), ((.79, .115, 54), 120), ((.86, .10, 66), 156), ((.93, .08, 78), 190))]
def relief(X, Z, seed): return np.clip((fnoise(X - 2.5, Z + 2.5, 19, 23, seed + 61) - fnoise(X + 2.5, Z - 2.5, 19, 23, seed + 61)) * 1.6, -1, 1)      # 雪面一鼓一鼓：正=朝灯，负=背光那面留蓝灰
_lut = {}; NIGHT = .30; DARK = .075; WMAX = 6
def color(m, k, w):                                    # 档 -> rgb。亮处偏暖黄，暗处偏紫褐；w 是反光（红土地映上来的）
    q = (m.L, m.C, m.h, m.emis, int(k), int(w))
    if q not in _lut:
        pol = lambda C, h: (C * math.cos(math.radians(h)), C * math.sin(math.radians(h))); mix = lambda p, r, t: (p[0] * (1 - t) + r[0] * t, p[1] * (1 - t) + r[1] * t)
        Lz = m.L + k * STEP * (1. if k < 0 else .82); p = pol(m.C, m.h)
        p = mix(p, pol(.052, 342), min(.50, -k * .105)) if k < 0 else mix(p, pol(.075, 78), min(.34, k * .10))
        if w: p = mix(p, pol(.085, 40), .11 * w); Lz += .008 * w
        _lut[q] = from_lch(min(.955, max(.235, Lz)), math.hypot(*p), math.degrees(math.atan2(p[1], p[0])) % 360)[:3]
    return _lut[q]

# ---------------------------------------------------------------- 面
class Face:
    def __init__(s, O, U, V, poly, mat, out=None, holes=(), mask=None, cast=True, vis=True, cull=True, lit=None, seed=0, uo=(0, 0), dk=0.):
        s.O, s.U, s.V = map(lambda q: np.array(q, float), (O, U, V)); s.N = np.cross(s.U, s.V); s.N /= np.linalg.norm(s.N)
        if out is not None and s.N @ np.array(out, float) < 0: s.N = -s.N
        s.poly, s.mat, s.holes, s.mask, s.cast, s.lit, s.seed, s.uo, s.dk = [tuple(p) for p in poly], mat, list(holes), mask, cast, lit, seed, uo, dk
        s.vis = vis and (s.N @ VIEW < -1e-6 or not cull); s.d = s.N @ s.O
    def inside(s, u, v):
        c = np.zeros(u.shape, bool); P = s.poly; n = len(P)
        for i in range(n):
            (x0, y0), (x1, y1) = P[i], P[(i + 1) % n]
            if y0 == y1: continue
            c ^= ((y0 > v) != (y1 > v)) & (u < (x1 - x0) * (v - y0) / (y1 - y0) + x0)
        for h in s.holes: c &= ~h(u, v)
        if s.mask is not None: c &= s.mask(u, v)
        return c
    def at(s, u, v, d=0.): return s.O + s.U * u + s.V * v - s.N * d
class Obj: pass
def ascii_inside(rows, pal, x0, y0):                   # 窗里的小图：rows 逐像素写，pal 字母→Mat；x0,y0 是图左下角在窗里的位置
    def f(a, b, w, h, on):
        o = []; q, r = (a - x0).astype(int), (len(rows) - 1 - (b - y0)).astype(int); ok = (q >= 0) & (q < len(rows[0])) & (r >= 0) & (r < len(rows)); G = np.array([list(z) for z in rows]); ch = np.where(ok, G[np.clip(r, 0, len(rows) - 1), np.clip(q, 0, len(rows[0]) - 1)], '.')
        for k, M in pal.items(): o.append((ch == k, (M if on else M.new(L=min(M.L, .50), C=M.C * .7)).new(emis=on, amp=0), 0. if on else -2.5))
        return o
    return f
def shelves(seed, rows=3, cols=((.52, .13, 25), (.70, .10, 82), (.48, .08, 160), (.50, .09, 255), (.74, .03, 80), (.56, .10, 45)), book=False):   # 窗里一层层的架子：货或书；book=书脊窄、高低不齐
    def f(a, b, w, h, on):
        rh = h / rows; j = np.floor(b / rh); y = b - j * rh; cw = 2.4 if book else 4.6; x = a + cellrand(j, 1, seed) * 5; i = np.floor(x / cw); c = cellrand(i, j, seed + 2); hh = rh * (.55 + .35 * cellrand(i, j, seed + 3)); o = []; gap = cellrand(i, j, seed + 4) < (.06 if book else .16); d = 0. if on else -2.6
        for k, cc in enumerate(cols): M = Mat(cc[0] if on else min(cc[0], .50), cc[1] * (1 if on else .7), cc[2], 0, emis=on); z = (np.floor(c * len(cols)) == k) & (y < hh) & (y >= 1) & ~gap; o.append((z, M, d + .6 * (x - i * cw < 1) - .8 * (y < 2)))
        o.append((y < 1, Mat(.42, .06, 50, 0, emis=on), d)); return o
    return f
def text_tex(s_, size=12, font='/Users/jiamulin/Desktop/程序programs/小游戏/meme/meme/Shared/PixelFont.ttf'):   # 字 → 像素掩码（招牌用；原作的店名校名不写）
    from PIL import ImageDraw, ImageFont
    im = Image.new('L', (size * len(s_) + 4, size + 6)); d = ImageDraw.Draw(im); d.fontmode = '1'; d.text((1, 1), s_, 255, font=ImageFont.truetype(font, size)); a = np.array(im) > 128; ys, xs = np.nonzero(a); return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
def on_tex(M_, x0, y0, mat, dk=0.):                   # 把一张掩码贴到面上：左下角在 (x0,y0)；放进 tex 的 ov 里
    h, w = M_.shape
    def f(u, v): a, b = np.floor(u - x0).astype(int), h - 1 - np.floor(v - y0).astype(int); ok = (a >= 0) & (a < w) & (b >= 0) & (b < h); return (ok & M_[np.clip(b, 0, h - 1), np.clip(a, 0, w - 1)], mat, dk)
    return f
def pic(rows, pal):                                    # 逐格写的小立牌：pal 字母 → (Mat, 档)；给 sprite 用
    G = np.array([list(z) for z in rows]); I = np.full(G.shape, -1); K = np.zeros(G.shape); ms = []
    for k, (M, d) in pal.items(): I[G == k] = len(ms); K[G == k] = d; ms.append(M)
    return dict(mat=ms, i=I, k=K)
def rect_hole(u0, v0, w, h, arch=0): # arch：拱高（矩形上面加半椭圆或尖拱）
    def f(u, v):
        r = (u >= u0) & (u < u0 + w) & (v >= v0) & (v < v0 + h)
        if arch: t = np.abs((u - u0 - w / 2) / (w / 2)); r |= (v >= v0 + h) & (t < 1) & (v < v0 + h + arch * (1 - np.clip(t, 0, 1) ** 1.6) + .01)
        return r
    return f

class Scene:
    def __init__(s, id, X, Y, Z, left=6, right=34, seed=None, out=None, front=0):
        s.id, s.F, s.lights, s.meta = id, [], [], dict(chimney=None, windows=[], pools=[]); s.seed = sd(id) if seed is None else seed; s.n = 0; s.ox, s.X = left, X
        s.D = front; s.patch = []; s.W, s.H = int(left + X + KX * Z + right), int(Y) + front; s.out = Path(out or HERE); s.lay = 'shell'; s.warp = lambda x, y: (x, y); s.hide = set(); s.open = []; s.g = s.add(Face((-left - 90, 0, -front / KZ - 2 * (front > 0)), (1, 0, 0), (0, 0, 1), [(0, 0), (900, 0), (900, 700), (0, 700)], SNOW, (0, 1, 0), cast=False)); s.shadow_t = 40
    def add(s, f): s.n += 1; f.seed = f.seed or s.seed + s.n * 7; f.id = len(s.F); f.lay = getattr(f, 'lay', s.lay); s.F.append(f); return f
    def scr(s, p): return (s.ox + p[0] + KX * p[2], s.H - s.D - (p[1] + KZ * p[2]))
    def snowbank(s, x0, x1, z, h=6, seed=0):           # 大东西脚下堆的雪：几团前后错开
        r = np.random.default_rng(seed + 31); x = x0
        while x < x1: w = r.uniform(12, 24); hh = h * r.uniform(.55, 1.1); s.mound(x + w / 2, z + r.uniform(0, 2), [(0, w * .72, 5.5), (hh * .6, w * .55, 4), (hh, w * .22, 2)], n=12, mat=SNOWB, seed=int(x) + seed, jit=.1); x += w * r.uniform(.75, 1.05)
    # ---- 基本体
    def box(s, x0, x1, y0, y1, z0, z1, mat, side=None, top=None, cast=True, front=None, dk=0.):
        o = Obj(); w, h, d = x1 - x0, y1 - y0, z1 - z0; R = lambda a, b: [(0, 0), (a, 0), (a, b), (0, b)]; k = dict(cast=cast, dk=dk)
        o.F = s.add(Face((x0, y0, z0), (1, 0, 0), (0, 1, 0), R(w, h), front or mat, (0, 0, -1), **k)); o.R = s.add(Face((x1, y0, z0), (0, 0, 1), (0, 1, 0), R(d, h), side or mat, (1, 0, 0), **k)); o.T = s.add(Face((x0, y1, z0), (1, 0, 0), (0, 0, 1), R(w, d), top or mat, (0, 1, 0), **k))
        o.L = s.add(Face((x0, y0, z0), (0, 0, 1), (0, 1, 0), R(d, h), mat, (-1, 0, 0), **k)); o.B = s.add(Face((x0, y0, z1), (1, 0, 0), (0, 1, 0), R(w, h), mat, (0, 0, 1), **k)); o.r = (x0, x1, y0, y1, z0, z1); return o
    def lbox(s, f, u0, u1, v0, v1, d0, d1, mat, cast=True, dk=0.):   # 贴着某个面的小方块；d 往墙里为正
        P = lambda u, v, d: f.at(u, v, d); w, h, t = u1 - u0, v1 - v0, d1 - d0; R = lambda a, b: [(0, 0), (a, 0), (a, b), (0, b)]; k = dict(cast=cast, dk=dk)
        s.add(Face(P(u0, v0, d0), f.U, f.V, R(w, h), mat, f.N, **k))
        for q, U, V, a, b, out in ((P(u1, v0, d0), -f.N, f.V, t, h, f.U), (P(u0, v0, d0), -f.N, f.V, t, h, -f.U), (P(u0, v1, d0), f.U, -f.N, w, t, f.V), (P(u0, v0, d0), f.U, -f.N, w, t, -f.V)): s.add(Face(q, U, V, R(a, b), mat, out, **k))
    def quad(s, pts, mat, out=(0, 1, 0), U=None, **k):               # 任意共面多边形，u 沿第一条边
        p = [np.array(q, float) for q in pts]; U = (p[1] - p[0]) if U is None else np.array(U, float); U = U / np.linalg.norm(U); n = np.zeros(3)
        for i in range(len(p)): n += np.cross(p[i], p[(i + 1) % len(p)])
        n /= np.linalg.norm(n); V = np.cross(n, U); cen = sum(p) / len(p)
        if V @ (cen - p[0]) < 0: V = -V
        return s.add(Face(p[0], U, V, [((q - p[0]) @ U, (q - p[0]) @ V) for q in p], mat, out, **k))
    # ---- 屋顶
    def slope(s, a, b, c, d, tile, cov=.6, amp=.16, thick=3, cell=13, out=(0, 1, 0), seed=None, solo=False):   # a b 屋脊左右，d c 屋檐左右；雪板从脊往下盖
        a, b, c, d = [np.array(q, float) for q in (a, b, c, d)]; f = s.quad([a, b, c, d], tile, out); vm = max(p[1] for p in f.poly); sq = seed or f.seed
        if cov <= 0: return f
        f.B = lambda u: vm * (cov + amp * wave(u, cell, sq) + amp * .5 * wave(u, cell * .45, sq + 1)); f.vm = vm; tt = tile.tex; 
        def tx(u, v, q, B=f.B):                          # 瓦色 + 雪板压在瓦上的一条影子；瓦的纹理也可以带叠色（条纹雨棚）
            z = tt(u, v, q) if tt else 0.; dk = 1.5 * (v < B(u) + 3.6 + (thick - 1) * .8)
            return (z[0] - dk, [(m, M2, k - dk) for m, M2, k in z[1]]) if isinstance(z, tuple) else z - dk
        f.mat = tile.new(tex=tx)
        for j in range(thick if solo else 1, thick + 1):
            up = A3(0, j, 0); B = lambda u, j=j: vm * (cov + amp * wave(u, cell, sq) + amp * .5 * wave(u, cell * .45, sq + 1)) + (thick - j) * .7; e = (d - a) / np.linalg.norm(d - a) * 1.5 * (cov > .9)
            g = s.quad([a + up, b + up, c + up + e, d + up + e], SNOW if j == thick else SNOWS, out, mask=lambda u, v, B=B: v < B(u), cast=j == thick, dk=0 if j == thick else -.3); g.seed = sq + 5; g.noshadow = j < thick
        return f
    def lip(s, p0, p1, back, h=3.2, droop=2.6, seed=None, ice=1.):   # 屋檐边上那条厚雪：沿 p0→p1，上沿起伏、下沿往下垂；back 是往屋顶里的方向；ice=冰凌多长
        p0, p1, back = (np.array(q, float) for q in (p0, p1, back)); U = p1 - p0; w = np.linalg.norm(U); U /= w; q = seed or s.seed + s.n; n = max(3, int(w / 2.5)); xs = np.linspace(0, w, n + 1); end = np.minimum(1, (np.minimum(xs, w - xs) + 1.5) / 5)
        up = (h * (.75 + .35 * wave(xs, 11, q))) * end; g_ = np.clip(wave(xs, 17, q + 2) + .75, 0, 1); dn = (droop * (.35 + .95 * np.abs(wave(xs, 7, q + 1))) * end + .3) * (.25 + .75 * g_); N = np.cross(U, A3(0, 1, 0)); N = N if N @ VIEW < 0 else -N; N = N / np.linalg.norm(N); O = p0 + N * 1.2
        s.add(Face(O, U, (0, 1, 0), [(x, -d) for x, d in zip(xs, dn)] + [(x, d) for x, d in zip(xs[::-1], up[::-1])], SNOWS, N, dk=.5, cast=False)).noshadow = True
        P = [O + U * x + A3(0, d, 0) for x, d in zip(xs, up)]
        for i in range(n): f = s.quad([P[i], P[i + 1], P[i + 1] + back, P[i] + back], SNOW, (0, 1, 0), cull=False, cast=False); f.seed = q
        if ice: s.icicles(p0 + N * .6, p1 + N * .6, ice, q + 5)
    def icicles(s, p0, p1, k=1., seed=0):              # 冰凌：长短粗细不一，成簇，簇和簇之间空着
        p0, p1 = np.array(p0, float), np.array(p1, float); U = p1 - p0; w = np.linalg.norm(U); U /= w; r = np.random.default_rng(seed + 17); c = np.concatenate([[0], np.cumsum(r.uniform(2.2, 5.2, int(w / 2.2) + 3))]); ln = np.array([(1.5 + 7.5 * r.uniform() ** 1.7) * k * (wave(np.array([x]), 21, seed + 3)[0] > -.12) * (r.uniform() > .18) for x in c]); N = np.cross(U, A3(0, 1, 0)); N = N if N @ VIEW < 0 else -N
        def cell(u): i = np.clip(np.searchsorted(c, u, 'right') - 1, 0, len(c) - 2); return i, c[i], c[i + 1] - c[i]
        def mk(u, v): i, a, d = cell(u); t = -v / np.maximum(ln[i], .01); return (t <= 1) & (np.abs(u - a - d * .5) < np.maximum(.55, d * .42 * (1 - t)))
        def tx(u, v, q): i, a, d = cell(u); return 1.2 * (u < a + d * .5) - .6 + .8 * (v > -1.5)
        s.add(Face(p0, U, (0, 1, 0), [(0, -11 * k), (w, -11 * k), (w, .5), (0, .5)], ICE.new(tex=tx), N, mask=mk, cast=False))
    def bulbs(s, pts, sag=2.5, gap=9, on=True, seed=0, light=True, first=0):   # first=从第几种颜色开始；彩灯：一根连着的线，灯泡一颗颗挂在下面，间距有变化；pts 是固定点，点和点之间往下坠
        r = np.random.default_rng(seed + 41); W_ = Mat(.30, .04, 160, 0); COL = [(.60, .17, 27), (.80, .14, 85), (.62, .13, 150), (.60, .12, 245), (.74, .13, 60)]; nb = first
        for a, b in zip(pts, pts[1:]):
            a, b = np.array(a, float), np.array(b, float); d = np.linalg.norm(b - a); n = max(2, int(d / 3)); Q = [a + (b - a) * t - A3(0, sag * 4 * t * (1 - t), 0) for t in np.linspace(0, 1, n + 1)]; U = (b - a) / d; N = np.cross(A3(U[0], 0, U[2]), A3(0, 1, 0)); N = N / np.linalg.norm(N); N = N if N @ VIEW < 0 else -N
            for p, q in zip(Q, Q[1:]): th = 1.15 * min(4., np.hypot(1, (q - p)[1] / max(.05, abs((q - p) @ A3(1, 0, .4))))); s.quad([p, q, q + A3(0, th, 0), p + A3(0, th, 0)], W_, N, cull=False, cast=False)
            x = r.uniform(2, gap * .7)
            while x < d - 1:
                t = x / d; p = a + (b - a) * t - A3(0, sag * 4 * t * (1 - t), 0) + N * .5; c = COL[nb % 5]; nb += 1; hh = U * A3(1, 0, 1); hh /= np.linalg.norm(hh); f = s.add(Face(p - hh * 1.1 - A3(0, 2.6, 0), hh, (0, 1, 0), [(0, 0), (2.2, 0), (2.2, 2.8), (0, 2.8)], Mat(c[0] - .12, c[1] * .6, c[2], 0), N, cast=False, lit=Mat(min(.88, c[0] + .16), c[1], c[2], 0, emis=True) if on else None)); f.cool = .2; x += gap * r.uniform(.75, 1.25)
            if on and light:
                for t in np.arange(.5 / max(1, round(d / 34)), 1, 1 / max(1, round(d / 34))): s.lights.append((a + (b - a) * t + N * 5 - A3(0, 3, 0), 9, .42))
    # ---- 门前的地
    def path(s, x0, x1, z1=0, z0=-66, mat=None, bend=5, h=5.5, side=True, seed=3):   # 扫出来的小路：从门口 z1 通到路边 z0，两边是铲出来的雪垄，路面有扫把印和脚印
        r = np.random.default_rng(seed + s.seed); M = mat or Mat(.47, .026, 280, .6, (9, 12)); mid = lambda z: bend * np.sin((z - z1) / (z0 - z1 + 1e-6) * 2.2); c, hw = (x0 + x1) / 2, (x1 - x0) / 2
        def surf(X, Z):
            e = 1.6 * fnoise(X, Z, 9, 11, seed) ; j = np.floor((Z + 400) / 15); xx = X - mid(Z); i = np.floor((xx + (j % 2) * 6) / 12); q = cellrand(i, j, seed); cov = fnoise(X, Z, 13, 17, seed + 2) + .5 * np.abs(xx - c) / hw
            return (np.abs(xx - c) < hw + e) & (Z <= z1) & (Z > z0 - 5) & (cov < .52), M.new(tex=None), (q - .5) * 1.8 - .8 * ((Z + 400) - j * 15 < 3)
        s.patch.append(lambda X, Z: ((np.abs(X - mid(Z) - c) < hw + 2.4 + 1.2 * fnoise(X, Z, 7, 12, seed + 1)) & (Z <= z1) & (Z > z0 - 8), SNOWG, -1.1)); s.patch.append(surf)
        for sg in ((-1, 1) if side else ()):
            z = z1 - 1
            while z > z0 + 12: d = r.uniform(17, 27); hh = h * r.uniform(.45, .9) * min(1, .5 + (z - z0) / 45); wd = r.uniform(7.5, 10.5); s.mound(c + mid(z - d / 2) + sg * (hw + 6 + r.uniform(-1.2, 2.2)), z - d / 2, [(0, wd, d * .56), (hh * .6, wd * .74, d * .46), (hh, wd * .36, d * .24)], n=12, mat=SNOWG, seed=int(z) + sg + seed, jit=.2, top=SNOWG, snow=2, amp=.6); z -= d * r.uniform(.7, 1.05)      # 圆钝的一团团，别收成长尖（像木头）
        s.steps([(c - 3 + mid(z1), z1 - 5), (c + 3 + mid(z0), z0 + 6)], seed=seed, soft=.7)
    def steps(s, pts, seed=0, soft=1., stride=15, foot=(2.1, 5.2)):   # 一串脚印：左右脚错开，深浅、步子都不匀；pts = [(x, z)...]
        r = np.random.default_rng(seed + 71); F_ = []; side = 1
        for (xa, za), (xb, zb) in zip(pts, pts[1:]):
            d = math.hypot(xb - xa, zb - za); u, v = (xb - xa) / d, (zb - za) / d; t = r.uniform(0, 4)
            while t < d: F_.append((xa + u * t - v * side * 3.4 + r.uniform(-.7, .7), za + v * t + u * side * 6 + r.uniform(-1.4, 1.4), u, v)); side = -side; t += stride * r.uniform(.8, 1.2)
        def f(X, Z, grow=0.):
            m = np.zeros(X.shape, bool)
            for x, z, u, v in F_: a, b = (X - x) * u + (Z - z) * v, -(X - x) * v + (Z - z) * u; m |= (a / (foot[1] + grow)) ** 2 + (b / (foot[0] * (1 + 1.1 * abs(u)) + grow)) ** 2 < 1
            return m
        s.patch.append(lambda X, Z: (f(X - 1, Z + 3, .8) & ~f(X, Z), SNOWG, .9)); s.patch.append(lambda X, Z: (f(X, Z), SNOWG, -2.2 * soft - .9 * f(X + 1, Z - 2.5)))
    def foot(s, x0, x1, z, h=6, d=12, seed=0): s.drift(x0, x1, z, h, d, seed=(seed or s.n) + s.seed)      # 墙根堆的雪
    def gable(s, x0, x1, z0, z1, y, h, tile, axis='x', over=(5, 5), board=None, wall=None, cov=.6, amp=.16, thick=4, t=3, seed=None, eave=0, ice=1., lip=True):
        """双坡顶。axis='x' 屋脊左右走（坡朝前后）；'z' 屋脊往里走（山墙朝前）。y 是墙顶，h 是山尖高。wall 给山墙料。"""
        o = Obj(); board = board or FRAME; ox, oz = over; seed = seed or s.seed + s.n
        if axis == 'z':
            m, hw = (x0 + x1) / 2, (x1 - x0) / 2; k = h / hw; yl = y - k * ox; za, zb = z0 - oz, z1 + oz; top = y + h + t
            if wall: o.F = s.add(Face((x0, y, z0), (1, 0, 0), (0, 1, 0), [(0, 0), (x1 - x0, 0), (hw, h)], wall, (0, 0, -1)))
            o.Ls = s.slope((m, top, za), (m, top, zb), (x0 - ox, yl + t, zb), (x0 - ox, yl + t, za), tile, cov, amp, thick, seed=seed, solo=True); o.Rs = s.slope((m, top, za), (m, top, zb), (x1 + ox, yl + t, zb), (x1 + ox, yl + t, za), tile, cov, amp, thick, seed=seed + 3)
            if cov > 0:                                 # 断面：从脊顶顺着两坡往下，末端收圆
                for sg, f in ((-1, o.Ls), (1, o.Rs)):
                    B = min(float(f.B(0.)), f.vm + 1); q = A3(sg * hw, -h, 0); q /= np.linalg.norm(q); p = A3(m, top, za - .05); up = A3(0, thick, 0); s.quad([p, p + up, p + q * (B - 2) + up, p + q * (B + .3) + up * .6, p + q * (B + .3)], SNOW, (0, 0, -1), U=(1, 0, 0), cast=False, dk=.4)
            for sg, xe in ((-1, x0 - ox), (1, x1 + ox)): s.quad([(xe, yl, za), (xe, yl + t, za), (m, top, za), (m, top - t * 1.15, za)], board, (0, 0, -1), U=(1, 0, 0), cull=False)
            s.quad([(x1 + ox, yl, za), (x1 + ox, yl, zb), (x1 + ox, yl + t, zb), (x1 + ox, yl + t, za)], board, (1, 0, 0))
            if lip and cov > 0: s.lip((x1 + ox, yl + t, za), (x1 + ox, yl + t, zb), (-4, 4 * k, 0), ice=ice, h=2.6)
            if lip and cov > 0 and ice:
                for a, b, q in (((x0 - ox, yl, za - .2), (m, top - t * 1.15, za - .2), 1), ((m, top - t * 1.15, za - .2), (x1 + ox, yl, za - .2), 2)): s.icicles(a, b, ice * .8, seed + q)
            for xe, xw in ((x0 - ox, x0), (x1 + ox, x1)) if ox > 0 else ():       # 出檐的底板：坡陡的时候从左边看得见它，不画就会漏出天
                sg = np.sign(xw - xe); s.quad([(xe, yl, za), (xe, yl, zb), (xw + sg * 2, yl + k * (ox + 2), zb), (xw + sg * 2, yl + k * (ox + 2), za)], board.new(L=.44), np.array([sg * k, -1, 0]) / np.hypot(k, 1), U=(0, 0, 1), cast=False)
            o.top = (m, top, (za + zb) / 2); o.y = lambda x: y + h - abs(x - m) * k + t
        else:
            m, hw = (z0 + z1) / 2, (z1 - z0) / 2; k = h / hw; yl = y - k * oz; xa, xb = x0 - ox, x1 + ox; top = y + h + t
            if wall:
                for x, out in ((x1, (1, 0, 0)), (x0, (-1, 0, 0))): o.R = s.add(Face((x, y, z0), (0, 0, 1), (0, 1, 0), [(0, 0), (z1 - z0, 0), (hw, h)], wall, out))
            o.Fs = s.slope((xa, top, m), (xb, top, m), (xb, yl + t, z0 - oz), (xa, yl + t, z0 - oz), tile, cov, amp, thick, seed=seed); s.slope((xa, top, m), (xb, top, m), (xb, yl + t, z1 + oz), (xa, yl + t, z1 + oz), tile, cov, amp, thick, seed=seed + 3)
            s.quad([(xa, yl, z0 - oz), (xb, yl, z0 - oz), (xb, yl + t, z0 - oz), (xa, yl + t, z0 - oz)], board, (0, 0, -1))
            if lip and cov > 0: s.lip((xa, yl + t, z0 - oz), (xb, yl + t, z0 - oz), (0, 4 * k, 4), ice=ice)
            for ze in (z0 - oz, z1 + oz): s.quad([(xb, yl, ze), (xb, yl + t, ze), (xb, top, m), (xb, top - t * 1.15, m)], board, (1, 0, 0), U=(0, 0, 1), cull=False)
            for ze, zw in ((z0 - oz, z0), (z1 + oz, z1)) if ox > 0 and oz > 0 else (): s.quad([(x1, yl, ze), (xb, yl, ze), (xb, yl + k * (oz + 2), zw + np.sign(zw - ze) * 2), (x1, yl + k * (oz + 2), zw + np.sign(zw - ze) * 2)], board.new(L=.44), np.array([0, -1, np.sign(zw - ze) * k]) / np.hypot(k, 1), cast=False)
            o.top = ((xa + xb) / 2, top, m); o.y = lambda z: y + h - abs(z - m) * k + t
        return o
    def hip(s, x0, x1, z0, z1, y, h, tile, over=4, inset=None, board=None, cov=.6, amp=.16, thick=4, t=3, seed=None, ice=1., lip=True):   # 四坡顶；inset=屋脊两头往里收多少
        x0, x1, z0, z1 = x0 - over, x1 + over, z0 - over, z1 + over; m = (z0 + z1) / 2; i = (z1 - z0) / 2 if inset is None else inset; seed = seed or s.seed + s.n; T = y + h + t; e = y + t; o = Obj(); a, b = (x0 + i, T, m), (x1 - i, T, m)
        o.Fs = s.slope(a, b, (x1, e, z0), (x0, e, z0), tile, cov, amp, thick, seed=seed); s.slope(a, b, (x1, e, z1), (x0, e, z1), tile, cov, amp, thick, seed=seed + 1)
        for p, xe, sg in ((b, x1, 1), (a, x0, -1)):
            f = s.quad([(xe, e, z0), (xe, e, z1), p], tile, (sg, 1, 0)); L0 = max(q[1] for q in f.poly)
            for j in range(1, thick + 1): s.quad([(xe, e + j, z0), (xe, e + j, z1), (p[0], p[1] + j, p[2])], SNOW if j == thick else SNOWS, (sg, 1, 0), cast=j == thick, mask=lambda u, v, j=j: L0 - v < L0 * (cov + amp * wave(u, 13, seed + 7)) + (thick - j) * .7).noshadow = j < thick
        s.box(x0, x1, y, y + t, z0, z1, board or FRAME)
        if lip and cov > 0: kk = h / (m - z0); s.lip((x0, e, z0), (x1, e, z0), (0, 4 * kk, 4), ice=ice, seed=seed + 5); s.lip((x1, e, z0), (x1, e, z1), (-4, 4 * h / i, 0), ice=ice * .8, h=2.4, seed=seed + 6)
        o.top = ((x0 + x1) / 2, T, m); o.ridge = (a, b); return o
    # ---- 圆的
    def cyl(s, cx, cz, r, y0, y1, mat, n=22, r1=None, cap=None, cast=True, dk=0., rot=0.):   # 圆柱 / 圆台；返回正对镜头那几面的函数 at(角度)
        r1 = r if r1 is None else r1; o = Obj(); o.f = []; an = [2 * math.pi * i / n + math.radians(rot) for i in range(n + 1)]
        for i in range(n):
            a, b = an[i], an[i + 1]; P = lambda t, q, y: (cx + q * math.sin(t) + KX * q * math.cos(t), y, cz - q * math.cos(t)); mid = (a + b) / 2; out = (math.sin(mid), .001, -math.cos(mid))
            p0, p1, p2, p3 = P(a, r, y0), P(b, r, y0), P(b, r1, y1), P(a, r1, y1); f = s.quad([p0, p1, p2, p3] if r1 > .01 else [p0, p1, p2], mat, out, cast=cast, dk=dk); f.uo = (a * r, 0); f.seed = s.seed + sd((cx, cz)); f.ang = mid; o.f.append(f)
        if cap: s.quad([(cx + r1 * math.sin(t) + KX * r1 * math.cos(t), y1, cz - r1 * math.cos(t)) for t in an[:-1]], cap, (0, 1, 0))
        o.p = (cx, cz, r, y0, y1); return o
    def on_cyl(s, cx, cz, r, t0, t1, y0, y1, mat, tail=0, **k):   # 角度（度，0=正对镜头）t0..t1 之间贴一块布；tail=下摆燕尾
        P = lambda t, y: (cx + r * math.sin(math.radians(t)) + KX * r * math.cos(math.radians(t)), y, cz - r * math.cos(math.radians(t))); m = math.radians((t0 + t1) / 2); a, b = np.array(P(t0, y0)), np.array(P(t1, y0)); c = (a + b) / 2 + A3(0, tail, 0)
        return s.quad([P(t0, y1), P(t1, y1), b, tuple(c), a], mat, (math.sin(m), 0, -math.cos(m)), **k)
    def railing(s, x0, x1, y0, y1, z, mat=None, gap=6, spear=True, side=False):   # 铁栅栏：两道横档加竖杆，杆头带尖；side=True 往里走（x0..x1 当深度，z 当 x）
        mat = mat or IRON; w, h = x1 - x0, y1 - y0; bw = 1.3 if not side else 3; gap = gap if not side else gap * 2
        m = lambda u, v: ((np.mod(u, gap) < bw) & (v < h - (1.5 * (np.floor(u / gap) % 2) if spear else 0))) | ((v > 2) & (v < 3.4)) | ((v > h - 5) & (v < h - 3.6)) | (spear & (v > h - 3) & (v < h - 1.4) & (np.mod(u + 1, gap) < bw + 1.6))
        return s.add(Face((x0, y0, z) if not side else (z, y0, x0), (1, 0, 0) if not side else (0, 0, 1), (0, 1, 0), [(0, 0), (w, 0), (w, h), (0, h)], mat, (0, 0, -1) if not side else (1, 0, 0), mask=m))
    def crenel(s, cx, cz, r, y, mat, n=14, w=4, h=4, d=3):  # 塔顶一圈垛口，每个垛上压雪
        for i in range(n):
            t = 2 * math.pi * (i + .5) / n; x, z = cx + (r - d / 2) * (math.sin(t) + KX * math.cos(t)), cz - (r - d / 2) * math.cos(t); s.box(x - w / 2, x + w / 2, y, y + h, z - d / 2, z + d / 2, mat); s.box(x - w / 2 - .4, x + w / 2 + .4, y + h, y + h + 1.4, z - d / 2 - .4, z + d / 2 + .4, SNOW)
    def cone(s, cx, cz, r, y, h, tile, n=16, snow=.35, flare=0, rot=0.): # 尖顶：背风少雪，朝月光那侧和下沿挂雪
        sdv = s.seed + sd((cx, y)); o = Obj(); apex = (cx, y + h, cz); Ls = math.hypot(r, h)
        for i in range(n):
            a, b = 2 * math.pi * i / n + math.radians(rot), 2 * math.pi * (i + 1) / n + math.radians(rot); m = (a + b) / 2; P = lambda t, q=r, yy=y: (cx + q * math.sin(t) + KX * q * math.cos(t), yy, cz - q * math.cos(t)); ew = 2 * r * math.sin((b - a) / 2)
            def tex(u, v, q, m=m, ew=ew, da=b - a, tl=tile):
                base = tl.tex(u + m * r, v, q) if tl.tex else np.zeros_like(u); th = m + np.clip((u - ew / 2) / np.maximum(ew * (1 - v / Ls), .8), -.5, .5) * da; th = (th + math.pi) % (2 * math.pi) - math.pi; fc = np.clip(np.cos(th + .95), 0, 1)
                edge = Ls * (snow * (.42 + 1.15 * fc ** 1.5) + .09 * wave(th * 6 + 40, 2.1, sdv) + .03 * wave(th * 6 + 40, .8, sdv + 1)); tip = Ls * (1 - .10 * (snow > 0)); sn = (v < edge) | (v > tip)
                if r < 7: sn = (th < -.15 + .25 * wave(v, 5, sdv)) | (v < 1.5); edge = np.zeros_like(v) - 9
                return base - 1.1 * ((v < edge + 1.7) & ~sn), [(sn, SNOW, -.9 * ((v > edge - 1.2) & (v < tip)))]
            f = s.quad([P(a), P(b), apex], tile.new(tex=tex, amp=.4), (math.sin(m), r / h, -math.cos(m))); f.seed = sdv
        s.cyl(cx, cz, r, y - 1.5, y, FRAME, n, rot=rot); return o
    def mound(s, cx, cz, rings, n=18, mat=ROCK, seed=0, top=None, snow=.55, jit=.12, amp=0, sq=1.): # 土坡、岩石：一圈圈多边形连成小切面，朝上的面积雪
        r = np.random.default_rng(seed + s.seed); R = []; pw = lambda t: math.copysign(abs(t) ** sq, t)
        for y, rx, rz in rings:
            q = 1 + r.uniform(-jit, jit, n); R.append([(cx + rx * q[i] * pw(math.sin(2 * math.pi * (i + (len(R) % 2) * .5) / n)), y + r.uniform(-1, 1) * amp * (y > 0 and len(R) < len(rings) - 1), cz - rz * q[i] * pw(math.cos(2 * math.pi * (i + (len(R) % 2) * .5) / n))) for i in range(n)])
        for k in range(len(R) - 1):
            A, B, o = R[k], R[k + 1], k % 2
            for i in range(n):
                for t in ((A[i], A[(i + 1) % n], B[(i + o) % n]), (B[i], B[(i + 1) % n], A[(i + 1 - o) % n])):
                    p = [np.array(z) for z in t]; N = np.cross(p[1] - p[0], p[2] - p[0]); l = np.linalg.norm(N)
                    if l < 1e-6: continue
                    N /= l; c = sum(p) / 3; N = -N if N @ (c - A3(cx, c[1] - 6, cz)) < 0 else N; s.quad(t, SNOW if N[1] > snow else mat, N, cull=True)
        s.quad(R[-1], top or SNOW, (0, 1, 0))
    # ---- 雪
    def ledge(s, x0, x1, y, z0, z1, h=3, seed=None, mat=SNOW, cell=9, droop=0, end=.35):   # 压在平台、墙头、窗台上的一条雪，上沿起伏，两头圆
        q = seed or s.seed + s.n; w = x1 - x0; n = max(2, int(w / 2)); xs = [w * i / n for i in range(n + 1)]; prof = [max(.6, h * (.72 + .4 * float(wave(x, cell, q))) * min(1, (min(x, w - x) + .8) / max(1.2, h * 1.1)) ** end) for x in xs]
        s.add(Face((x0, y, z0), (1, 0, 0), (0, 1, 0), [(0, -droop)] + [(w, -droop)] + [(x, p) for x, p in zip(xs[::-1], prof[::-1])], SNOWS if mat is SNOW else mat, (0, 0, -1), dk=.6))
        for i in range(n): s.quad([(x0 + xs[i], y + prof[i], z0), (x0 + xs[i + 1], y + prof[i + 1], z0), (x0 + xs[i + 1], y + prof[i + 1], z1), (x0 + xs[i], y + prof[i], z1)], mat, (0, 1, 0), cull=False).seed = q
        s.quad([(x1, y - droop, z0), (x1, y - droop, z1), (x1, y + prof[-1], z1), (x1, y + prof[-1], z0)], SNOWS, (1, 0, 0))
    def drift(s, x0, x1, z, h=5, d=7, seed=None):       # 墙脚的雪坡：从墙上斜着铺到地上
        q = seed or s.seed + s.n; w = x1 - x0; n = max(3, int(w / 4)); xs = [w * i / n for i in range(n + 1)]; H = [max(.5, h * (.6 + .5 * float(wave(x, 13, q))) * min(1, (min(x, w - x) + 1) / 6)) for x in xs]
        for i in range(n): s.quad([(x0 + xs[i], H[i], z), (x0 + xs[i + 1], H[i + 1], z), (x0 + xs[i + 1], 0, z - d * H[i + 1] / h), (x0 + xs[i], 0, z - d * H[i] / h)], SNOWB, (0, 1, -1), cast=False, cull=False).seed = q
    def ledge_side(s, x, y, z0, z1, h=3): s.box(x - 4, x, y, y + h, z0, z1, SNOW)
    # ---- 门窗
    def window(s, f, u, v, w, h, lit=True, mull=(1, 1), arch=0, frame=None, fw=1.6, depth=3, inside=None, sill=True, curtain=None, light=1., rec=True, bar=1.):
        frame = frame or FRAME; f.holes.append(rect_hole(u, v, w, h, arch)); R = [(0, 0), (w, 0), (w, h + arch), (0, h + arch)]; side = abs(f.U[2]) > .5; depth = min(depth, 1.5) if side else depth; q = s.seed + s.n * 3
        def style(on):
            def tex(a, b, _):
                a, b = a - .001, b; cx, cy = w * .5, h * .42; k = (.6 - 2.6 * np.hypot((a - cx) / w, (b - cy) / (h + arch)) * 1.5 - 1.2 * (b > (h + arch) * .86)) if on else (1.9 * (np.abs((a - w * .35) - (b - h * .5) * .55 - 1) < max(1.1, w * .11)) - .4 * (b > h * .7)); ov = []
                if curtain is not None: e = w * (.2 + .1 * (b / h) ** 2) + .6 * wave(b, 5, q); ov += [((a < e) | (a > w - e), curtain.new(emis=on), (-.6 if on else -1.6) - .9 * (np.floor(a / 1.7) % 2))]
                if inside: ov += inside(np.floor(a), np.floor(b), w, h, on)
                return k, ov
            return tex
        s.add(Face(f.at(u, v, depth), f.U, f.V, R, GLASS.new(tex=style(False)), f.N, lit=GLOW.new(tex=style(True)) if lit else None, cast=False))
        for p, U, V, a, b, out in ((f.at(u, v), -f.N, f.V, depth, h, f.U), (f.at(u + w, v), -f.N, f.V, depth, h, -f.U), (f.at(u, v), f.U, -f.N, w, depth, f.V)): s.add(Face(p, U, V, [(0, 0), (a, 0), (a, b), (0, b)], frame.new(tex=None), out, cast=False, dk=-.5))
        nx, ny = mull; t = 2.5 if side else bar
        for i in range(1, nx + 1): c = round(w * i / (nx + 1) - t / 2) if not side else w * i / (nx + 1) - t / 2; s.lbox(f, u + c, u + c + t, v, v + h + (arch if abs(c + t / 2 - w / 2) < 1 else arch * .55), depth - 1, depth, frame, cast=False)
        for i in range(1, ny + 1): c = round(h * i / (ny + 1)); s.lbox(f, u, u + w, v + c, v + c + bar, depth - 1, depth, frame, cast=False)
        if not arch:
            for a, b, c, d in ((u - fw, u, v - fw, v + h + fw), (u + w, u + w + fw, v - fw, v + h + fw), (u, u + w, v + h, v + h + fw), (u, u + w, v - fw, v)): s.lbox(f, a, b, c, d, -1, 0, frame)
        if sill and not side: p = f.at(u - fw - 1, v - fw - 1, -3); s.lbox(f, u - fw - 1, u + w + fw + 1, v - fw - 1.5, v - fw, -3, 0, frame); s.ledge(p[0], p[0] + w + 2 * fw + 2, p[1] + 1, p[2], p[2] + 3, 2.2)
        if lit and light: s.lights.append((f.at(u + w / 2, v + h * .75, -8), 11 + 1.0 * math.sqrt(w * h), light))
        c_ = f.at(u + w / 2, v)
        if lit and light and abs(f.U[0]) > .9 and f.N[2] < 0 and c_[1] < 26: s.__dict__.setdefault('wins', []).append((c_[0], c_[1], w, h + arch, c_[2], light))
        if rec: a, b = s.scr(f.at(u, v + h + arch, depth)), s.scr(f.at(u + w, v, depth)); s.meta['windows'].append(dict(x=round(min(a[0], b[0])), y=round(min(a[1], b[1])), w=max(1, round(abs(b[0] - a[0]))), h=round(abs(b[1] - a[1])), lit=bool(lit)))
    def door(s, f, u, v, w, h, mat, depth=3, frame=None, arch=0, tex=None, glass=None, knob=True, wreath=True, fw=2):   # glass=(u,v,w,h) 门上的小玻璃
        frame = frame or FRAME; f.holes.append(rect_hole(u, v, w, h, arch)); g = s.add(Face(f.at(u, v, depth), f.U, f.V, [(0, 0), (w, 0), (w, h + arch), (0, h + arch)], mat, f.N, cast=False))
        for p, U, V, a, b, out in ((f.at(u, v), -f.N, f.V, depth, h, f.U), (f.at(u, v), f.U, -f.N, w, depth, f.V)): s.add(Face(p, U, V, [(0, 0), (a, 0), (a, b), (0, b)], frame.new(tex=None), out, cast=False, dk=-.5))
        if not arch:
            for a, b, c, d in ((u - fw, u, v, v + h + fw), (u + w, u + w + fw, v, v + h + fw), (u, u + w, v + h, v + h + fw)): s.lbox(f, a, b, c, d, -1, 0, frame)
        if glass: s.window(g, *glass, mull=(0, 0), fw=1, depth=1, sill=False, light=.4)
        if knob: s.lbox(f, u + w - 3, u + w - 1.5, v + h * .42, v + h * .42 + 2.5, depth - 1, depth, Mat(.74, .09, 85, 0))
        if wreath: s.wreath(f, u + w / 2, v + h * .7, min(4.5, w * .3), depth - 1)
        return g
    def wreath(s, f, u, v, r, d=-1): # 圣诞花环
        G = Mat(.45, .07, 155, 0); B = Mat(.55, .15, 25, 0)
        K = Mat(.27, .035, 40, 0)      # 洞里是压暗的门板，蝴蝶结歪在右下，免得像一张戴帽子的小脸
        def tex(a, b, q): t = np.hypot(a - r, b - r); z = np.arctan2(b - r, a - r); return .8 * np.sign(np.sin(z * 4 + 1)) + .6 * (b > r), [(t < r * .42, K, 0), ((np.abs(a - r * 1.55) < max(1., r * .3)) & (np.abs(b - r * .5) < max(1., r * .24)), B, .3)]
        g = s.add(Face(f.at(u - r, v - r, d), f.U, f.V, [(0, 0), (2 * r, 0), (2 * r, 2 * r), (0, 2 * r)], G.new(tex=tex), f.N, cast=False, mask=lambda a, b: np.hypot(a - r, b - r) < r)); g.cool = .25
    def chimney(s, x, y0, y1, z, w=11, d=15, mat=None, snow=True, pot=None):  # 烟囱：口是空的，里面黑，沿上有雪；记下口的位置给圣诞老人
        mat = mat or Mat(.45, .06, 25, .7, (8, 9), t_brick); s.box(x, x + w, y0, y1 - 3, z, z + d, mat); c = s.box(x - 1, x + w + 1, y1 - 3, y1, z - 1, z + d + 1, mat.new(L=mat.L + .05)); c.T.holes.append(rect_hole(2.5, 2.5, w - 3, d - 3))
        dark = Mat(.17, .025, 285, 0); s.add(Face((x + .2, y1 - 5, z + .2), (1, 0, 0), (0, 0, 1), [(0, 0), (w - .4, 0), (w - .4, d - .4), (0, d - .4)], dark, (0, 1, 0), cast=False)); s.quad([(x, y1 - 5, z + d - .5), (x + w, y1 - 5, z + d - .5), (x + w, y1, z + d - .5), (x, y1, z + d - .5)], dark, (0, 0, -1), dk=1, cast=False); s.quad([(x + 1.5, y1 - 4, z + 1.5), (x + 1.5, y1 - 4, z + d - 1.5), (x + 1.5, y1, z + d - 1.5), (x + 1.5, y1, z + 1.5)], mat, (1, 0, 0), dk=-1, cast=False)
        if snow: s.box(x - 1.4, x + w + 1.4, y1, y1 + 1, z - 1.4, z + 1.5, SNOW); s.box(x - 1.4, x + 1.5, y1, y1 + 2, z - 1.4, z + d + 1.4, SNOW); s.box(x - 1.4, x + w + 1.4, y1, y1 + 2, z + d - 1.5, z + d + 1.4, SNOW); s.box(x + w - 1.5, x + w + 1.4, y1, y1 + 1, z - 1.4, z + d + 1.4, SNOW)
        s.meta['chimney'] = [round(v) for v in s.scr((x + w / 2, y1, z + d / 2))]
    def pool(s, x, big=False, dy=6): s.meta['pools'].append((x, big, dy))     # 门口、窗前落在雪地上的暖光：x 是世界坐标，画在房子前面的地上
    def pipe(s, f, u, v0, v1, w=2, mat=None): s.lbox(f, u, u + w, v0, v1, -2.5, -.5, (mat or FRAME).new(tex=None, amp=.2))
    def sprite(s, x, y, z, spr, cast=True):             # 立着的一张画（树、灌木）：spr = dict(mat=[Mat...], i=下标图, k=档图)，-1 透明；底边中点放在 (x,y,z)
        I, K, M = spr['i'], spr['k'], spr['mat']; h, w = I.shape; ix = lambda u, v: (np.clip(h - 1 - np.floor(v).astype(int), 0, h - 1), np.clip(np.floor(u).astype(int), 0, w - 1))
        def tex(u, v, q): a = ix(u, v); return K[a], [(I[a] == j, m, K[a]) for j, m in enumerate(M)]
        f = s.add(Face((x - w // 2, y, z), (1, 0, 0), (0, 1, 0), [(0, 0), (w, 0), (w, h), (0, h)], M[0].new(tex=tex, amp=0, flat=True), (0, 0, -1), mask=lambda u, v: I[ix(u, v)] >= 0, cast=cast)); f.cool = .22; return f
    # ---------------------------------------------------------------- 渲染
    def raster(s):
        W, H = s.W, s.H; zb = np.full((H, W), 1e9); fid = np.full((H, W), -1); uu, vv = np.zeros((H, W)), np.zeros((H, W))
        for f in s.F:
            if not f.vis or f.lay in s.hide: continue
            P = [f.O + f.U * a + f.V * b for a, b in f.poly]; q = [s.scr(p) for p in P]; x0, x1 = max(0, int(min(a for a, _ in q)) - 5), min(W, int(max(a for a, _ in q)) + 6); y0, y1 = max(0, int(min(b for _, b in q)) - 5), min(H, int(max(b for _, b in q)) + 6)
            if x1 <= x0 or y1 <= y0: continue
            Y, X = np.mgrid[y0:y1, x0:x1]; sx, sy = s.warp(X + .5 - s.ox, H - s.D - Y - .5); n = f.N; Z = (f.d - n[0] * sx - n[1] * sy) / (n @ VIEW); p = np.stack([sx - KX * Z - f.O[0], sy - KZ * Z - f.O[1], Z - f.O[2]], -1)
            UU, VV, UV = f.U @ f.U, f.V @ f.V, f.U @ f.V; a, b = p @ f.U, p @ f.V; D = UU * VV - UV * UV; u, v = (a * VV - b * UV) / D, (b * UU - a * UV) / D
            t = zb[y0:y1, x0:x1]; m = (Z <= t + 1e-6); m[m] = f.inside(u[m], v[m])
            t[m] = Z[m]; fid[y0:y1, x0:x1][m] = f.id; uu[y0:y1, x0:x1][m] = u[m]; vv[y0:y1, x0:x1][m] = v[m]
        F = np.pad(fid, 1, constant_values=-1); nb = np.stack([F[:-2, 1:-1], F[2:, 1:-1], F[1:-1, :-2], F[1:-1, 2:]]); mid = {}; mt = np.array([mid.setdefault(id(f.mat), len(mid)) for f in s.F] + [-1]); nm = mt[nb]
        lone = (fid >= 0) & (nb != fid).all(0) & (nm != mt[fid]).all(0); src = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        for y, x in zip(*np.nonzero(lone)):
            v, c = np.unique(nm[:, y, x], return_counts=True)
            if c.max() >= 2 and v[c.argmax()] >= 0: dy, dx = src[int(np.argmax(nm[:, y, x] == v[c.argmax()]))]; fid[y, x], zb[y, x], uu[y, x], vv[y, x] = fid[y + dy, x + dx], zb[y + dy, x + dx], uu[y + dy, x + dx], vv[y + dy, x + dx]
        s.zb, s.fid, s.uu, s.vv = zb, fid, uu, vv; ys, xs = np.nonzero(fid >= 0); Z = zb[ys, xs]; s.ys, s.xs = ys, xs; wx, wy = s.warp(xs + .5 - s.ox, H - s.D - ys - .5); s.P = np.stack([wx - KX * Z, wy - KZ * Z, Z], -1); s.id_ = fid[ys, xs]; s.Nm = np.stack([f.N for f in s.F])[s.id_]
    def hit(s, P, d, tmax):                                    # 从 P 沿 d 走，多远碰到东西（没碰到 = inf）
        if d.ndim == 1 and len(P) > 400:                # 先投到垂直于 d 的平面上，用包围盒筛掉挡不到的面和点
            e1 = np.cross(d, A3(.3, .1, .95)); e1 /= np.linalg.norm(e1); e2 = np.cross(d, e1); pa, pb = P @ e1, P @ e2; o = np.argsort(pa); pa_ = pa[o]; best = np.full(len(P), np.inf); tmv = np.broadcast_to(tmax, (len(P),))
            for f in s.F:
                nd = d @ f.N
                if not f.cast or abs(nd) < 1e-6: continue
                q = np.array([f.O + f.U * a + f.V * b for a, b in f.poly]); qa, qb = q @ e1, q @ e2; i0, i1 = np.searchsorted(pa_, qa.min() - .01), np.searchsorted(pa_, qa.max() + .01); i = o[i0:i1]; i = i[(pb[i] >= qb.min() - .01) & (pb[i] <= qb.max() + .01)]
                if not len(i): continue
                t = (f.d - P[i] @ f.N) / nd; m = (t > .35) & (t < tmv[i]) & (t < best[i]); i, t = i[m], t[m]
                if not len(i): continue
                q = P[i] + d * t[:, None] - f.O; UU, VV, UV = f.U @ f.U, f.V @ f.V, f.U @ f.V; a, b = q @ f.U, q @ f.V; D = UU * VV - UV * UV; ok = f.inside((a * VV - b * UV) / D, (b * UU - a * UV) / D); best[i[ok]] = t[ok]
            return best
        best = np.full(len(P), np.inf); tm = np.broadcast_to(tmax, (len(P),)); near = np.concatenate([P, P + (d if d.ndim > 1 else d[None]) * np.minimum(tm, 1e4)[:, None]]) if len(P) else P; lo, hi = (near.min(0) - 1, near.max(0) + 1) if len(P) else (0, 0)
        for f in s.F:
            if not f.cast: continue
            if not hasattr(f, 'bb'): q = np.array([f.O + f.U * a + f.V * b for a, b in f.poly]); f.bb = (q.min(0), q.max(0))
            if (f.bb[0] > hi).any() or (f.bb[1] < lo).any(): continue
            nd = d @ f.N
            if np.ndim(nd) == 0 and abs(nd) < 1e-6: continue
            t = (f.d - P @ f.N) / (nd if np.ndim(nd) == 0 else np.where(np.abs(nd) < 1e-6, 1e-6, nd)); m = (t > .35) & (t < tm) & (t < best)
            if not m.any(): continue
            q = P[m] + (d if d.ndim == 1 else d[m]) * t[m][:, None] - f.O; UU, VV, UV = f.U @ f.U, f.V @ f.V, f.U @ f.V; a, b = q @ f.U, q @ f.V; D = UU * VV - UV * UV; ok = f.inside((a * VV - b * UV) / D, (b * UU - a * UV) / D); i = np.nonzero(m)[0][ok]; best[i] = t[i]
        return best
    def light_all(s):
        s.raster(); P = s.P + s.Nm * .06; nl = s.Nm @ L; gr = s.id_ == s.g.id; sun = np.where(nl > 0, nl, 0); sun[np.isfinite(s.hit(P, L, np.where(gr, s.shadow_t, 1e9)))] = 0
        occ = np.zeros(len(P)); tot = np.zeros(len(P))
        for d in ((-.6, .5, -.6), (.6, .5, -.6), (-.6, .5, .6), (.6, .5, .6), (0, 1, 0.01), (0, .25, -1), (-1, .2, .1), (1, .2, .1), (0, -.7, -.7), (-.5, -.6, -.4), (.5, -.6, -.4)):
            d = A3(*d); d /= np.linalg.norm(d); c = np.clip(s.Nm @ d, 0, 1); m = c > .12
            if m.any(): t = s.hit(P[m], d, 13.); occ[m] += c[m] * np.where(np.isfinite(t), 1 - np.minimum(t, 13) / 13, 0)
            tot += c
        s.ao = occ / np.maximum(tot, .3); s.sun = sun; s.k = 6 * (sun - .52) + .7 * s.Nm[:, 1] * (s.Nm[:, 1] > 0) - 3.4 * s.ao
        ns = np.array([getattr(f, 'noshadow', False) for f in s.F])[s.id_]; s.k = np.where(ns, 6 * (np.maximum(nl, 0) - .52) + .7 * np.maximum(s.Nm[:, 1], 0) - .8, s.k)
        KI = np.zeros((s.H + 2, s.W + 2)); KI[s.ys + 1, s.xs + 1] = s.k; FI = np.full((s.H + 2, s.W + 2), -9); FI[s.ys + 1, s.xs + 1] = s.id_   # 同一个面里孤零零的一格亮暗，收回到旁边的范围
        nb = [(FI[s.ys + 1 + a, s.xs + 1 + b] == s.id_, KI[s.ys + 1 + a, s.xs + 1 + b]) for a, b in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1), (-1, 1), (1, -1))]; srt = np.sort(np.stack([np.where(m, v, np.nan) for m, v in nb]), 0); cn = np.stack([m for m, _ in nb]).sum(0)
        lo = np.where(cn >= 4, srt[1], -99); hi = np.where(cn >= 4, np.take_along_axis(srt, np.maximum(cn - 2, 0)[None], 0)[0], 99); s.k = np.clip(s.k, lo - .5, hi + .5)
        w = np.zeros(len(P)); low = gr | ((s.P[:, 2] < -.5) & (s.P[:, 1] < 14) & (s.D > 0))
        for q, r, p in s.lights:
            v = np.array(q) - P; dist = np.linalg.norm(v, axis=1); R_ = r * np.where(low, 6.2, 3.1); m = dist < R_; c = np.clip((s.Nm[m] * v[m]).sum(1) / np.maximum(dist[m], 1), 0, 1) * .92 + .08; mm = np.nonzero(m)[0]; vis = ~np.isfinite(s.hit(P[mm], v[mm] / np.maximum(dist[mm], 1)[:, None], dist[mm] - 5.5)); c = c * vis; up = np.where(low[m], .5, 1.) if q[1] > 40 and not getattr(s, 'high', 0) else 1.; w[m] += up * p * (c * .85 + .15 * vis) * np.clip(1 - dist[m] / R_[m], 0, 1) ** 1.6 * np.where(low[m], 2.2, 1.4)
        w = np.where(low, 1.04 * (1 - np.exp(-1.0 * w)), w)
        for cx, y0, ww, hh, z0, p in getattr(s, 'wins', ()):
            g_ = np.nonzero(gr & (s.P[:, 2] < z0 - 2))[0]; X, Z = s.P[g_][:, 0], s.P[g_][:, 2]; t = z0 - Z; a, b = 4 + .4 * y0, 12 + .4 * y0 + 1.1 * hh; e = 1.6 * fnoise(X, Z, 7, 5, s.seed + 31); hw_ = ww / 2 * (1 + t * .013); in_ = (t + e > a) & (t + e < b) & (np.abs(X - cx) + e * .6 < hw_) & (np.abs(X - cx) > .9 + t * .02)
            g_ = g_[in_]
            if len(g_): v = np.array((cx, y0 + hh * .9, z0 - 3.)) - P[g_]; d_ = np.linalg.norm(v, axis=1); w[g_] += .5 * min(1, p) * (1 - .45 * (t[in_] - a) / (b - a)) * ~np.isfinite(s.hit(P[g_], v / d_[:, None], d_ - 3))      # 地上的光叠多了也不糊成一片
        w = np.where(low, w * (1 + .20 * fnoise(s.P[:, 0], s.P[:, 2] + 900, 34, 40, s.seed + 7)), w); w = w * np.array([getattr(f, 'cool', 1.) for f in s.F])[s.id_]      # 光的边跟着雪的起伏断开
        s.warm = np.clip(w * (1 + .2 * fnoise(s.xs * 1., s.ys * 1., 11, 9, s.seed + 5)), 0, 1.2)
    def shade(s, on):
        H, W = s.H, s.W; img = np.zeros((H, W, 4), np.uint8); u, v = s.uu[s.ys, s.xs], s.vv[s.ys, s.xs]; zb = s.zb; pad = np.pad(zb, 1, constant_values=1e9); gm = np.pad(s.fid == s.g.id, 1); far = np.where(gm, 1e9, pad)
        rim = ((far[1:-1, :-2] - zb > 5) | (far[:-2, 1:-1] - zb > 5))[s.ys, s.xs]; warm = np.round(np.minimum(s.warm, 1) * WMAX) * on; wk = s.warm * 3. * on
        for i in np.unique(s.id_):
            f = s.F[i]; m = np.nonzero(s.id_ == i)[0]
            if f is s.g:                                 # 地：影子和灯光是半透明的几档；门前的小路、脚印是实的（patch）
                fl_ = 1. if not s.D else np.clip(2.6 * (1.02 - np.hypot((s.xs[m] - (s.bx[0] + s.bx[1]) / 2) / ((s.bx[1] - s.bx[0]) / 2), np.maximum(0, s.ys[m] - (s.H - s.D)) / s.D) - .05 * fnoise(s.xs[m] * 1., s.ys[m] * 1., 19, 7, 5)), 0, 1)
                sh = np.where((s.sun[m] <= 0), 2, np.where(s.ao[m] > .3, 1, 0)); rl = relief(s.P[m][:, 0], s.P[m][:, 2], s.seed); w = np.clip(np.round(s.warm[m] * fl_ * 5.4 - .7 * (rl < -.62)), 0, 5) * on; zz = s.P[m][:, 2]; far_ = (s.P[m][:, 0] > s.X + 32 - .5 * np.abs(zz - 14)) | (zz > 46); y, x = s.ys[m], s.xs[m]
                for a, al in ((1, 80), (2, 140)): z = (sh == a) & ~far_; img[y[z], x[z]] = (*from_lch(.29, .075, 280)[:3], al)
                for a in range(1, 6): z = w == a; img[y[z], x[z]] = (*LIT[a][0], LIT[a][1])
                X_, Z_ = s.P[m][:, 0], s.P[m][:, 2]
                for fn in s.patch:
                    mk, M, dk = fn(X_, Z_); mk = np.broadcast_to(mk, X_.shape)
                    if not mk.any(): continue
                    k = np.clip(np.round(GK + M.amp * fnoise(X_[mk], Z_[mk], *M.cell, s.seed + 3) + np.broadcast_to(dk, X_.shape)[mk] - 2. * (sh[mk] == 2) - 1. * (sh[mk] == 1) + s.warm[m][mk] * fl_[mk] * 3 * on), M.lo, M.hi).astype(int); ww = np.clip(np.round(np.minimum(1, s.warm[m][mk] * fl_[mk]) * WMAX), 0, WMAX).astype(int) * on; yy, xx = y[mk], x[mk]
                    for q in np.unique(np.stack([k, ww], 1), axis=0): c = (k == q[0]) & (ww == q[1]); img[yy[c], xx[c]] = (*color(M, q[0], q[1]), 255)
                continue
            M = f.lit if (on and f.lit) else f.mat; a, b = u[m] + f.uo[0], v[m] + f.uo[1]; base = s.k[m] + wk[m] + f.dk + .9 * rim[m]; t, ov = (M.tex(a, b, f.seed) if M.tex else 0.), []
            if isinstance(t, tuple): t, ov = t
            t = np.broadcast_to(t, a.shape) + (M.wtex(s.P[m], f.seed) if getattr(M, 'wtex', None) else 0.); hu = fnoise(a, b, 40, 34, f.seed + 9)
            def put(z, M, dk):
                if not z.any(): return
                n = M.amp * fnoise(a[z], b[z], *M.cell, f.seed); bb = 0 if M.emis else (np.clip(base[z], -2.6, 2.2) * .8 if getattr(M, 'flat', 0) else base[z]); k = np.clip(np.round(bb + n + dk), M.lo, M.hi).astype(int); ww = np.zeros(len(k), int) if M.emis else np.clip(warm[m][z], 0, WMAX).astype(int); hh = np.round(hu[z] * 1.4).astype(int); yy, xx = s.ys[m][z], s.xs[m][z]
                for q in np.unique(np.stack([k, ww, hh], 1), axis=0): c = (k == q[0]) & (ww == q[1]) & (hh == q[2]); img[yy[c], xx[c]] = (*color(M if M.emis else M.new(h=M.h + q[2] * M.hue), q[0], q[1]), 255)
            z = np.ones(len(m), bool); put(z, M, t)
            for mk, M2, dk in ov: mk = np.broadcast_to(mk, a.shape); put(mk, M2 if not getattr(M, 'flat', 0) else M2.new(flat=True, amp=0), np.broadcast_to(dk, a.shape)[mk])
        full = img[..., 3] == 255; tmp = img.copy(); tmp[~full] = 0; tmp = despeckle(tmp, max_dL=.1, passes=2)[0]; img[full] = tmp[full]; return img
    def render(s): s.light_all(); s.base = s.shade(False); s.on = s.shade(True); d = (s.on != s.base).any(-1); s.lit = np.where(d[..., None], s.on, 0).astype(np.uint8); return s
    def full(s): im = Image.fromarray(s.base); im.alpha_composite(Image.fromarray(s.lit)); return im
class House(Scene):                                   # 房子图：h 是到地面线的高度，图往下还多 D 行（门前的雪地、小路、灯光），游戏按 h 对齐
    def __init__(s, id, X, Y, Z, left=26, right=40, **k): super().__init__(id, X, Y, Z, left, right, front=k.pop('front', 62), **k)
    def light_all(s):
        super().light_all(); o = s.xs[(s.id_ != s.g.id)]; s.box_ = (int(o.min()), int(o.max())); s.bx = (max(0, int(o.min()) - 14), min(s.W, max(int(o.max()) + 8, s.ox + s.X + 34)))
    def save(s, name=None):
        s.render(); n = f'房子_{s.id}'; ys, xs = np.nonzero(s.base[..., 3]); t = ys.min(); l, r = s.bx; bx = (int(l), int(t), int(r), s.H); mv = lambda x, y: (int(x - l), int(y - t)); h = s.H - s.D - t
        Image.fromarray(s.base).crop(bx).save(s.out / f'{n}.png'); Image.fromarray(s.lit).crop(bx).save(s.out / f'{n}_灯.png'); c = s.meta['chimney']
        J = dict(id=s.id, name=name or s.id, w=int(r - l), h=int(h), img_h=int(s.H - t), chimney=list(mv(*c)) if c else None, windows=[{**w, 'x': int(w['x'] - l), 'y': int(w['y'] - t)} for w in s.meta['windows']], pools=[], wall=[int(s.ox - l), int(s.ox - l + s.X)]); (s.out / '数据' / f'{s.id}.json').write_text(json.dumps(J, ensure_ascii=False)); print(s.id, J['w'], J['h'], J['chimney'], len(s.F), '面'); return s
