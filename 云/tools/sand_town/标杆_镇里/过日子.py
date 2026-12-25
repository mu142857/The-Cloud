"""房子周围过日子的痕迹：画法。每处一个脚本 地_<名>.py，出 <地>_后 / _影 / _墙 / _前 四张。坐标 = 世界减 (1960,460)。"""
from 镇里库 import *; import 上街 as SJ
from 上街 import wall, hole, roof, flat, chim, crown, leaf, LIM, ADB, RAMM, PNK, OCH, TL, HOL, LEAF
RED = Mat(.60, .090, 28, .3, (5, 6)); YEL = Mat(.72, .088, 78, .3, (5, 6)); BLU = Mat(.53, .045, 262, .3, (5, 8)); TEAL = Mat(.60, .046, 200, .3, (5, 6)); LIN = LINEN.new(L=.775); ROSEC = Mat(.68, .060, 20, .3, (5, 6)); STRW = Mat(.70, .070, 82, .5, (5, 4)); MATW = Mat(.66, .052, 88, .4, (7, 3)); WD = LOG; OLDP = PLANK.new(L=.575, C=.034)
class R(R0):
    pass
def board(x0, y0, w, h): return Relief(x0, y0, w, h, base=y0 + h)
def done(S, name, gain=.85, amb=.05, T=14, lift=None):
    if lift is not None: S.lift = lift
    S.light(gain=gain, amb=amb, T=T); msave(S.paint(None), S.x0, S.y0, name)
def ln_(A, B, sag): return lambda x: A[1] + (B[1] - A[1]) * (x - A[0]) / (B[0] - A[0]) + sag * 4 * ((x - A[0]) / (B[0] - A[0])) * (1 - (x - A[0]) / (B[0] - A[0]))
def drape(S, xa, xb, L, ln, M, st=(), z=6, seed=0, notch=None, slant=0.):      # 搭着、挂着的布：竖褶往下散开，下沿不齐
    S = S.view(xa - 8, min(L(xa), L(xb)) - 6, xb + 8 + abs(slant) * ln, max(L(xa), L(xb)) + ln + 10); X, Y = S.X, S.Y; yl = np.array([[L(x) for x in X[0]]]) if X.size else 0; v = Y - yl; u = (X - xa - slant * v) / (xb - xa); m = (u > .03 * wave(Y, 9, seed)) & (u < 1 + .03 * wave(Y, 7, seed + 1)) & (v > -1.2) & (v < ln + 1.4 * wave(X, 6, seed + 2) + .8 * wave(X, 17, seed + 5)); m = m & notch(u, v) if notch else m
    S.put(z + 1.4 * wave(X + .16 * v, 4.8, seed + 3) * np.clip(.25 + v / ln, 0, 1), m, M, 0, over=True); S.stain(m & (v < 1.4), None, .5); [S.stain(m & (np.abs(v - a - .5 * wave(X, 7, seed)) < w), N, 0) for a, w, N in st]
def line(S, A, B, sag, things=(), z=5, w=1.4):          # 晾绳
    L = ln_(A, B, sag); n = 9; P = [(A[0] + (B[0] - A[0]) * t, L(A[0] + (B[0] - A[0]) * t)) for t in np.linspace(0, 1, n)]; [S.rod(*p, *q, w, HEMP.new(L=.56), z=z, grain=False) for p, q in zip(P, P[1:])]; [drape(S, a, b, L, l, M, st, z + 1, seed=i * 7 + int(abs(a)), notch=nt) for i, (a, b, l, M, st, nt) in enumerate(things)]
SHIRT = lambda u, v: ((u > .2) & (u < .8)) | (v < 6.5); PANTS = lambda u, v: (v < 6) | (np.abs(u - .5) > .10)
def thatch(S, x0, x1, y0, y1, th, M=STRW, z=14, seed=0):      # 茅草顶（一头高一头低）：一束一束往下淌，下沿参差
    S = S.view(min(x0, x1) - 4, min(y0, y1) - 6, max(x0, x1) + 4, max(y0, y1) + th + 10); X, Y = S.X, S.Y; t = np.clip((X - x0) / (x1 - x0), 0, 1); top = y0 + (y1 - y0) * t + .9 * wave(X, 11, seed); d = Y - top; m = (d > 0) & (d < th + 2.2 * wave(X, 5, seed + 1) + 1.4 * wave(X, 2.3, seed + 2)) & (X > x0) & (X < x1)
    S.put(z + 1.2 * np.abs(wave(X + .25 * d, 3.4, seed + 3)) + 2 * np.clip(1 - d / th, 0, 1), m, M, .7 * wave(X + .3 * d, 6, seed + 4), over=True); S.stain(m & (np.abs(np.mod(d + 1.5 * wave(X, 13, seed + 5), th * .52) - th * .5) < .7), None, -.8)
def post(S, x, y0, y1, w=3.4, M=None, z=8, lean=0.): S.rod(x + lean, y0, x, y1, w, M or WD, z=z, seed=int(abs(x)), wob=.4, w1=w * 1.12)
def stack(S, x, y, w, h, M=STRW, z=5, seed=0):          # 草垛：圆的，拍实了，顶上收
    S = S.view(x - w, y - h - 4, x + w, y + 3); X, Y = S.X, S.Y; v = (y - Y) / h; r = w / 2 * np.interp(v, [0, .12, .5, .8, 1], [.92, 1., .93, .62, .08]) + .9 * wave(Y, 5, seed) + .6 * wave(Y, 2.3, seed + 1); q = np.abs(X - x); m = (q < r) & (v > 0) & (v < 1); S.put(z + .75 * np.sqrt(np.clip(r * r - q * q, 0, None)) + 1. * np.abs(wave(X * .8 + Y * .55, 3.2, seed + 2)), m, M, .5 * bnoise(X, Y, 9, 5, seed + 3), over=True)
SK = Mat(.715, .040, 62, .4, (6, 4))
def sack(S, x, y, w, h, M=SK, z=9, seed=0):             # 立着的袋子：扎口，口上散开一撮
    S.dome(x, y - h * .43, w * .52, h * .47, 6, M, z=z, seed=seed, rough=.10, sq=2.8); S.poly([(x - w * .13, y - h * .82), (x - w * .26, y - h * 1.04), (x, y - h * .98), (x + w * .24, y - h * 1.06), (x + w * .13, y - h * .82)], z + 7, M, .3); S.rod(x - w * .15, y - h * .84, x + w * .15, y - h * .85, 1.3, HEMP, z=z + 8, grain=False); S.stain((np.abs(S.X - x - w * .12 - .6 * wave(S.Y, 6, seed)) < .5) & (S.Y > y - h * .7) & (S.Y < y - h * .2) & (S.Z > z + 2), None, -.6)
def pillow(S, x, y, w, h, M=SK, z=9, seed=0):           # 躺着的袋子：两头两只角
    [S.poly([(x + e * w * .40, y - h * .8), (x + e * w * .56, y - h * .92), (x + e * w * .47, y - h * .5)], z + 1, M, 0) for e in (-1, 1)]; S.dome(x, y - h * .5, w * .52, h * .52, 6, M, z=z, seed=seed, rough=.08, sq=3.2); S.stain((np.abs(S.X - x + w * .30 - .4 * wave(S.Y, 5, seed)) < .5) & (np.abs(S.Y - y + h * .5) < h * .42) & (S.Z > z + 1), HEMP.new(L=.56), 0)
def pot(S, x, y, r, h, M=CLAY, z=9, seed=0, rim=2.4, tilt=0): jar(S, x, y - h, [(0, r * .62), (rim, r * .62), (rim + 2, r * .5), (h * .42, r), (h * .7, r * .86), (h, r * .52)], M.new(amp=.4), tilt, z, seed=seed, rim=rim)
def bask(S, x, y, r, h, M=TWIG, z=9, seed=0, fill=None):      # 筐：篾一圈圈压着
    if fill: [S.dome(x + (i - 2) * r * .36, y - h - .3 + abs(i - 2) * .8, r * .36, r * .30, 3, fill, z=z, seed=seed + i, rough=.3) for i in range(5)]
    V = S.view(x - r - 3, y - h - 1, x + r + 3, y + 1); X, Y = V.X, V.Y; v = (y - Y) / h; R_ = r * (.78 + .22 * v); m = (np.abs(X - x) < R_) & (v > 0) & (v < 1); V.put(z + .5 * np.sqrt(np.clip(R_ ** 2 - (X - x) ** 2, 0, None)) + .8 * np.cos((Y + .3 * np.sin(X)) * 2 * math.pi / 3.6) * np.sign(np.sin(X * 1.05)), m, M, 0, over=True); V.put(z + r * .5 + 1.4, (np.abs(X - x) < r + .8) & (np.abs(Y - y + h) < 1.3), M, .6, over=True)
def fence(S, xs, y, h, seed=0, M=WD, z=5):              # 编条篱笆：桩子不一样高，条子绕着编
    r = np.random.default_rng(seed); X, Y = S.X, S.Y; a, b = xs[0], xs[-1]; yt = lambda X: y(X) - h - 1.6 * wave(X, 19, seed) - 1. * wave(X, 7, seed + 1); m = (X > a) & (X < b) & (Y > yt(X)) & (Y < y(X) + 1); S.put(z + 1. * np.cos(Y * 2 * math.pi / 3.2 + math.pi * (np.floor(X / 7) % 2)) + .8 * np.cos(X * 2 * math.pi / 7), m, TWIG.new(L=.55, C=.044), .5 * bnoise(X, Y, 17, 7, seed + 2), over=True); S.dig(m & (bnoise(X, Y, 13, 9, seed + 3) > .78), 1, None, -1.2)
    [S.rod(x, float(y(np.array(x))) + 1, x + r.uniform(-1, 1), float(yt(np.array(x))) - r.uniform(1, 5), 2.4, M, z=z + 2, seed=int(abs(x))) for x in xs]
def slope_wall(S, xa, xb, pts, yb, seed, M=RAMM, cap=()):      # 夯土院墙（上街那堵的写法，地面高低随便）
    X, Y = S.X, S.Y; top = SJ.topline(X, pts, seed); d = Y - top; m = (X > xa + .8 * wave(Y, 7, seed)) & (X < xb + .8 * wave(Y, 9, seed + 3)) & (d > 0) & (Y < yb); j = np.floor((Y + 1.4 * wave(X, 41, seed + 4)) / 9.); f = (Y + 1.4 * wave(X, 41, seed + 4)) / 9. - j; S.put(5 + 1.5 * wn(X, Y, 23, 11, seed + 5) + 1.1 * np.clip(f * 5, 0, 1) - 1.6 * np.clip(1 - d / 3, 0, 1) ** 2, m, M, (cellrand(j, 3, seed) - .5) * .8, over=True)
    S.stain(m & (Y > yb - 9 - 3 * wave(X, 17, seed + 6)), M.new(L=M.L - .03, C=M.C + .010, h=42), 0); n = bnoise(X, Y, 23, 12, seed + 7) + .3 * bnoise(X, Y, 7, 5, seed + 8); S.put(S.Z + 1.2, m & (n > .5) & (d > 3), LIM.new(L=.705, C=.040), .2, over=True)
    for x0, x1 in cap: y = float(np.mean(SJ.topline(np.linspace(x0, x1, 9), pts, seed))); roof(S, x0 - 2, x1 + 2, y - 3.4, y + 3, 1.5, 0, seed + 5, cw=5, rw=5, z=9, pal=TL[:3] + TL[4:5], sag=.25)
def string_(S, x, y, n, M, z=10, seed=0, w=2.3, gap=2.5):      # 一串辣椒、蒜、玉米
    r = np.random.default_rng(seed); S.rod(x, y, x, y + n * gap + 2, 1.2, HEMP, z=z - 1, grain=False)
    for i in range(n): [S.rod(x, y + 2 + i * gap, x + e * r.uniform(1.8, 3.4), y + 5 + i * gap + r.uniform(0, 1.4), w, M.new(L=M.L + .02 * r.normal()), z=z + r.uniform(), w1=w * .5, grain=False) for e in (-1, 1)]
def shade(x0, y0, w, h, f, al=(0, 56, 98, 134)): Y, X = np.mgrid[0:h, 0:w].astype(float); X += x0 + .5; Y += y0 + .5; return shimg(f(X, Y).astype(int), al)
def tint(a, m, c, al): a[m] = (*from_lch(*c)[:3], al)
def piece(name, x0, y0, w, h, f, z, note, T=16):        # 会动的单件：自己一张，不画进整张层里
    S = board(x0, y0, w, h); f(S); S.light(gain=.85, amb=.05, T=T); isave(Image.fromarray(np.ascontiguousarray(S.paint(None))), x0, y0, name, z, note)
