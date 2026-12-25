"""前景的画法：先堆形体（高低、材料），再按逆光打光。整件压在最暗的几档，朝太阳那边断断续续勾一条细亮边。硬边，没有半透明。
F(宽, 高)：一张板。tube 管子/根/枝/绳，pot 罐子，stone 石头，plank 木板，poly 多边形，blade 草叶，leaf 叶子，cloth 布，straw 席边。
F.out(光=(x,y), 档=5, 边=1.)：打光上色 → RGBA。光是朝太阳的方向（屏幕上，y 往下为正）。"""
import sys, math; from pathlib import Path
sys.dont_write_bytecode = True; TT = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(TT / '定调一屏')]
import numpy as np; from PIL import Image
from 底子 import rgb2lab, lab2rgb, lch, noise, fbm, line1, box, shift
# ---------------------------------------------------------------- 颜色：七档，从最暗到最亮。(明度, 彩度, 色相)
def ramp(c0, c1, h0, h1, l0=.130, l1=.345, n=7): t = np.linspace(0, 1, n); return np.array([lch(l0 + (l1 - l0) * u, c0 + (c1 - c0) * u, h0 + (h1 - h0) * u) for u in t]).reshape(n, 3)
木 = ramp(.044, .070, 25, 39); 陶 = ramp(.036, .088, 18, 36, l1=.355); 酒 = ramp(.044, .112, 12, 24, .140, .370); 草 = ramp(.028, .062, 24, 58, l1=.360); 席 = ramp(.032, .066, 22, 54, .135, .370)
石 = ramp(.034, .050, 28, 46, l1=.350); 铁 = ramp(.028, .036, 32, 56, l1=.345); 叶 = ramp(.024, .058, 58, 98, .125, .345); 土 = ramp(.042, .068, 24, 36, l1=.330); 绳 = ramp(.040, .066, 34, 54, .150, .400); 砖 = ramp(.042, .096, 18, 32, l1=.350); 瓜 = ramp(.026, .060, 52, 94, .130, .350)
布米 = ramp(.038, .062, 32, 52, .165, .430); 布橙 = ramp(.044, .105, 18, 46, .150, .400); 黑洞 = ramp(.022, .024, 14, 16, .095, .110)
MATS = [木, 陶, 酒, 草, 席, 石, 铁, 叶, 土, 绳, 砖, 瓜, 布米, 布橙, 黑洞]
锈 = ramp(.034, .072, 30, 46, .150, .375); MATS.append(锈)
HX = lambda *a: [np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], np.uint8) for c in a]
EDGE = dict(天=HX('#cc986e', '#be835b', '#ae6e4b'), 灯=HX('#8c4a34', '#83422f', '#7a3b2b'), 渠=HX('#8c4a34', '#83422f', '#7a3b2b'))      # 亮边三档：亮、中、暗（定调说明 7.5）
亮 = dict(远=43, 近=34, 地下远=35, 地下近=29); 档次 = dict(现='远', 自己=None, 倍=1.)               # 一件自己的中间亮度。画之前由 摆.py 设好是远一档还是近一档
LUM = lambda c: c[..., 0] * .299 + c[..., 1] * .587 + c[..., 2] * .114
def tone(o, m, want):                                    # 整件往上抬，抬到中间亮度正好：每一格深浅一起抬，档数不变，暗处抬得多一点
    lab = rgb2lab(o[m][:, :3]); a, b = 0., .36
    lab[:, 0] = np.median(lab[:, 0]) + 1.45 * (lab[:, 0] - np.median(lab[:, 0]))      # 抬亮会变平，先把深浅拉开
    for _ in range(14):
        k = (a + b) / 2; q = lab.copy(); q[:, 0] = np.maximum(lab[:, 0] + (k - .06) * (1.15 - lab[:, 0]), .190); s_ = 1 + k * .5; q[:, 1:] *= s_; c = lab2rgb(q)
        if np.median(LUM(c.astype(float))) < want: a = k
        else: b = k
    o[m, :3] = c
def spline(P, step=.6):                                  # 过这些点的一条顺的线
    P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]; n = max(2, int(np.hypot(*(c - b)[:2]) / step)); t = np.arange(n)[:, None] / n; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(o + [P[-1:]])
class F:
    def __init__(s, w, h, seed=1, up=0):                  # up：上头多画几行（y 从 -up 起），挂着的东西镜头往上挪也不露切口
        k = s.k = 档次['倍']; s.up = up / k; w, h = round(w * k), round(h * k) + up; s.w, s.h, s.seed = w, h, seed; s.Y, s.X = (np.mgrid[0:h, 0:w] + .5) / k; s.Y -= s.up      # 倍：整件放大几倍，形状按倍数画，像素还是一格一格的；上头多画的几行不跟着放
        s.Z = np.full((h, w), -99.); s.M = np.full((h, w), -1); s.T = np.zeros((h, w)); s.E = np.ones((h, w)); s.r = np.random.default_rng(seed); s.n = 0
    def nz(s, cx, cy, k=0): return noise(s.w, s.h, max(1, cx * s.k), max(1, cy * s.k), s.seed * 31 + k) - .5
    def put(s, m, z, mat, t=0., e=1.):                   # 比底下高才盖得住
        z = np.broadcast_to(z, s.Z.shape); m = m & (z >= s.Z); s.Z[m] = z[m]; s.M[m] = next(i for i, q in enumerate(MATS) if q is mat); s.T[m] = np.broadcast_to(t, s.Z.shape)[m]; s.E[m] = e; return m
    def tint(s, m, t): s.T[m & (s.M >= 0)] += t if np.isscalar(t) else t[m & (s.M >= 0)]
    def dig(s, m, d, t=0.): m = m & (s.M >= 0); s.Z[m] -= d; s.T[m] += t
    def cut(s, m): s.M[m] = -1; s.Z[m] = -99.
    # ------------------------------------------------------------ 形
    def tube(s, P, w0, w1=None, mat=None, z=0., t=0., rough=0., twist=0., e=1., flat=.8, pw=1.):
        """沿着一条线走的圆管。w0→w1 粗细，rough 表皮的疙瘩，twist 拧着的绳子一股一股。"""
        s.n += 1; L = spline(P); w1 = w0 if w1 is None else w1; d = np.r_[0, np.cumsum(np.hypot(*np.diff(L[:, :2], axis=0).T))]; u = d / max(d[-1], 1e-6); R = (w0 + (w1 - w0) * u ** pw) / 2
        if rough: q = line1(int(d[-1]) + 12, 9, s.seed * 7 + s.n); R = R * (1 + rough * 2 * (np.interp(d, np.arange(len(q)), q) - .5))
        x0, x1, y0, y1 = L[:, 0].min() - w0 - 2, L[:, 0].max() + w0 + 2, L[:, 1].min() - w0 - 2, L[:, 1].max() + w0 + 2; i0, i1, j0, j1 = max(0, int(x0 * s.k)), min(s.w, int(x1 * s.k) + 1), max(0, int((y0 + s.up) * s.k)), min(s.h, int((y1 + s.up) * s.k) + 1)
        if i1 <= i0 or j1 <= j0: return
        X, Y = s.X[j0:j1, i0:i1], s.Y[j0:j1, i0:i1]; B = np.full(X.shape, 1e9); K = np.zeros(X.shape, int)
        for a in range(0, len(L), 256): D = np.hypot(X[..., None] - L[a:a + 256, 0], Y[..., None] - L[a:a + 256, 1]) - R[a:a + 256]; k = D.argmin(-1); v = np.take_along_axis(D, k[..., None], -1)[..., 0]; m = v < B; B[m] = v[m]; K[m] = (k + a)[m]
        r = R[K]; m = B < np.maximum(0, .52 / s.k - r); q = np.clip((B + r) / np.maximum(r, .3), 0, 1); Z = np.full(s.Z.shape, -99.); Z[j0:j1, i0:i1] = np.where(m, z + r * flat * np.sqrt(1 - q * q), -99); T = np.zeros(s.Z.shape) + t
        if twist: tx, ty = np.gradient(L[:, 0]), np.gradient(L[:, 1]); side = (X - L[K, 0]) * -ty[K] + (Y - L[K, 1]) * tx[K]; T[j0:j1, i0:i1] += np.where(np.mod(d[K] / twist + side / np.maximum(r, .5) * .20 / np.hypot(tx[K], ty[K]).clip(.01), 1) < .42, -.16, .03)
        M = np.zeros(s.Z.shape, bool); M[j0:j1, i0:i1] = m; s.put(M, Z, mat, T, e); return M
    def poly(s, P, z, mat, t=0., e=1.):
        c = np.zeros(s.Z.shape, bool); n = len(P)
        for i in range(n):
            (x0, y0), (x1, y1) = P[i], P[(i + 1) % n]
            if y0 != y1: c ^= ((y0 > s.Y) != (y1 > s.Y)) & (s.X < (x1 - x0) * (s.Y - y0) / (y1 - y0) + x0)
        s.put(c, z, mat, t, e); return c
    def stone(s, cx, cy, rx, ry, h=None, mat=石, z=0., t=0., sq=2.5, rough=.22, k=0):
        s.n += 1; q = (np.abs((s.X - cx) / rx) ** sq + np.abs((s.Y - cy) / ry) ** sq) ** (1 / sq) + rough * 2 * s.nz(rx * .7, ry * .7, s.n + 40); m = q < 1; h = min(rx, ry) * .8 if h is None else h; f = s.nz(rx * 1.1, ry * .9, s.n + 90); g = s.nz(rx * .8, ry * .8, s.n + 120); cut_ = np.minimum(np.sqrt(np.clip(1 - q * q, 0, 1)), .80 + .5 * f) if rough else np.sqrt(np.clip(1 - q * q, 0, 1))      # 削平几个面，不是圆球
        s.put(m, z + h * cut_, mat, t + (np.where(g > .13, .07, np.where(g < -.15, -.07, 0)) if rough else 0)); return m
    def plank(s, x0, y0, x1, y1, w, mat=木, z=0., t=0., thick=3., grain=.10, frayed=0., e=1.):
        """一块木板，从 (x0,y0) 到 (x1,y1)，宽 w。木纹顺着板走，两头不齐。"""
        s.n += 1; ln = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / ln, (y1 - y0) / ln; a = (s.X - x0) * ux + (s.Y - y0) * uy; b = -(s.X - x0) * uy + (s.Y - y0) * ux; nb = line1(400, 4, s.seed + s.n, 2); j = np.interp(b + 200, np.arange(400), nb) - .5; wob = np.interp(np.clip(a, 0, 1e4) + 5, np.arange(2000), line1(2000, 26, s.seed + s.n + 7)) - .5
        m = (np.abs(b + wob * 1.6) < w / 2) & (a > j * frayed * 14 - 0) & (a < ln + j * frayed * 22); g = np.interp(b * 1.0 + wob * 3 + 200, np.arange(400), line1(400, 3, s.seed + s.n + 3)) * (.4 + 1.2 * noise(s.w, s.h, 30, 9, s.seed + s.n)); q = np.clip((w / 2 - np.abs(b + wob * 1.6)) / 1.6, 0, 1); s.put(m, z + thick * (.55 + .45 * q), mat, t + grain * (g - .5) * 1.4, e); return m
    def pot(s, cx, top, prof, mat=陶, z=0., t=0., lip=3.2, seed=0, bands=(), dark=True):
        """罐子：prof 是 [(往下多少, 半宽), …]，顺着它转一圈。口是一道厚沿，里头是黑的。"""
        P = np.array(prof, float); q = spline(P, .5); yy = (np.arange(s.h) + .5) / s.k - s.up - top; o = np.argsort(q[:, 0]); r = np.where((yy >= P[0, 0]) & (yy <= P[-1, 0]), np.interp(yy, q[o, 0], q[o, 1]), 0)[:, None]; b = s.X - cx + .8 * s.nz(60, 18, 3); m = np.abs(b) < r
        Z = z + .75 * np.sqrt(np.clip(r * r - b * b, 0, None)); T = t + .10 * s.nz(30, 5, 8) + 0 * Z
        for y, dt in bands: T = T + dt * (np.abs(s.Y - top - y - (b / np.maximum(r, 1)) ** 2 * 1.6) < .9)
        s.put(m, Z, mat, T); r0 = P[0, 1]
        if lip: l = (np.abs(b) < r0 + 2.4) & (np.abs(s.Y - top - lip / 2) < lip / 2 * np.sqrt(np.clip(1 - (b / (r0 + 2.6)) ** 6, 0, 1))); s.put(l, z + r0 * .8 + 1.5 + 0 * s.X - (b / (r0 + 3)) ** 2 * r0 * .5, mat, t + .06)
        if dark: s.put((np.abs(b) < r0 * .86) & (s.Y - top > -1.6) & (s.Y - top < .5), z + r0 + 3, 黑洞, 0, 0)
        return m
    def blade(s, x, y, h, lean, w=2.6, mat=草, z=0., t=0., curl=1.7, e=1.):
        """一片草叶：根在 (x, y)，往上长 h，往一边弯 lean，越往尖越细。"""
        u = np.linspace(0, 1, 7); s.tube([(x + lean * v ** curl, y - h * (v - .16 * abs(lean) / max(h, 1) * v ** 3)) for v in u], w, .5, mat, z, t, e=e, flat=.55, pw=1.3)
    def tuft(s, x, y, n, h, spread, w=2.6, mat=草, z=0., lean=0., seeds=0):
        """一丛草：中间高两边矮，叶子前后压着，暗的在后头。seeds 带穗的几根。"""
        for i in range(n):
            u = s.r.uniform(-1, 1); hh = h * (1 - .45 * abs(u)) * s.r.uniform(.6, 1.08); back = i < n * .45; s.blade(x + u * spread * .30, y, hh, (u * .75 + lean + s.r.uniform(-.22, .22)) * hh * .72, w * s.r.uniform(.75, 1.2), mat, z + (0 if back else 4) + i * .05, -.14 if back else s.r.uniform(-.04, .08), s.r.uniform(1.5, 2.3))
        for i in range(seeds):
            u = s.r.uniform(-.7, .7); hh = h * s.r.uniform(1.0, 1.25); l = (u * .5 + lean) * hh * .5; s.blade(x + u * spread * .25, y, hh, l, 1.5, mat, z + 6, .05)
            for k in range(6): v = 1 - .035 * k; s.stone(x + u * spread * .25 + l * v ** 1.7 + (k % 2 - .5) * 1.8, y - hh * (v - .16 * abs(l) / hh * v ** 3), 1.6, 2.2, 1.5, mat, z + 7, .14, 2, 0)
    def leaf(s, x, y, a, ln, wd=.36, mat=叶, z=0., t=0., bend=.25, e=1.):
        """一片叶子：从 (x, y) 朝 a 度方向长 ln，中间一道筋，半边亮半边暗。"""
        r = math.radians(a); ux, uy = math.cos(r), math.sin(r); p = (s.X - x) * ux + (s.Y - y) * uy; q = -(s.X - x) * uy + (s.Y - y) * ux; u = p / ln; q = q - bend * ln * u * u; w = wd * ln * np.sin(np.pi * np.clip(u, 0, 1) ** .72) ** .85; m = (u > 0) & (u < 1) & (np.abs(q) < w)
        s.put(m, z + 1.6 - .9 * np.abs(q) / np.maximum(w, .5), mat, t + np.where(np.abs(q) < .55, -.10, np.where(q * (1 if ux >= 0 else -1) < 0, .09, -.05)), e); return m
    def straw(s, x0, y0, x1, y1, ln, sag=8, mat=席, z=0., d=2.3, gap=(), seed=0):
        """席子、草帘的下边：一根一根竖着的草秆，长短不齐，两道绳子编着。gap：烂掉的几段 (从, 到, 剩多长)。"""
        r = np.random.default_rng(seed + s.seed * 5); w = x1 - x0; x = x0; big = line1(int(w) + 9, 34, seed + 3); f = lambda u: y0 + (y1 - y0) * u + sag * 4 * u * (1 - u)
        while x < x1:
            u = (x - x0) / w; l = ln * (.72 + .42 * big[int(x - x0)]) * r.uniform(.84, 1.1)
            for a, b, k in gap:
                if a < u < b: l = ln * k * r.uniform(.5, 1.2)
            y = f(u); bend = r.uniform(-1.6, 1.6); s.tube([(x, y - 3), (x + bend * .3, y + l * .5), (x + bend, y + l)], d * 1.25, d * .8, mat, z + r.uniform(0, 1.6), r.uniform(-.13, .09), flat=.9); x += d * r.uniform(.8, 1.1)
        for k in (.18, .52): s.tube([(x0 + w * u, f(u) + ln * k * .72 + 1.0 * math.sin(u * 23 + k * 9)) for u in np.linspace(0, 1, 26)], 1.7, None, 绳, z + 3.2, -.02)
    def cloth(s, x, y, w, h, mat=酒, n=3., amp=3.2, droop=5., psi=0., z=0., t=0., tear=0., stripe=None, slant=0., seed=0, tilt=0., lift=0.):
        """lift：右下角让风掀起多高。挂着的一块布：上沿跟着绳子垂，褶子一道压一道，下边不齐。amp 褶子多鼓，psi 褶子走到哪儿，stripe=(间隔, 粗, 深浅) 织进去的横条。"""
        S_, T_ = np.meshgrid(np.linspace(0, 1, int(w * 6 * s.k)), np.linspace(0, 1, int(h * 5 * s.k))); ph = 2 * np.pi * (n * S_ ** .92 + .22 * T_) + psi; g = .30 + .70 * T_ ** .6; dz = amp * np.cos(ph) * g; up = droop * 4 * S_ * (1 - S_) + tilt * S_; nb = np.interp(S_, np.linspace(0, 1, 64), line1(64, 11, seed + 5)) - .5
        px = x + w * S_ + amp * .85 * np.sin(ph) * g + slant * T_; py = y + up + (h * (1 + .13 * nb) - (up - tilt * S_) * .55 - tilt * S_ * .75) * T_ + .5 * dz * T_ - lift * np.clip((S_ - .62) / .38, 0, 1) ** 1.8 * T_ ** 1.3 * 2; px = px + lift * .5 * np.clip((S_ - .62) / .38, 0, 1) ** 2 * T_; k = np.ones(px.shape, bool)
        if tear: k = T_ < 1 - tear * np.clip(np.interp(S_, np.linspace(0, 1, 80), line1(80, 6, seed + 9)) - .45, 0, 1) * 1.8
        v = .11 * np.sin(ph) * g - .10 * T_ + t
        if stripe: v = v + stripe[2] * (np.mod(T_ * h, stripe[0]) < stripe[1])
        v = np.where(T_ > 1 - 2.2 / h, v - .10, v); ix, iy = np.floor(px * s.k).astype(int), np.floor((py + s.up) * s.k).astype(int); ok = k & (ix >= 0) & (ix < s.w) & (iy >= 0) & (iy < s.h); o = np.argsort(dz[ok], kind='stable'); Z = np.full(s.Z.shape, -99.); V = np.zeros(s.Z.shape); Z[iy[ok][o], ix[ok][o]] = z + dz[ok][o] * .5 + 2; V[iy[ok][o], ix[ok][o]] = v[ok][o]; m = Z > -90; P_ = np.pad(m, 1).astype(int); nn = P_[:-2, 1:-1] + P_[2:, 1:-1] + P_[1:-1, :-2] + P_[1:-1, 2:]
        hole = ~m & (nn >= 3); Z[hole] = z + 2; m = (m & (nn >= 2)) | hole; s.put(m, Z, mat, V, .8); return m
    def rot(s, k=1):                                     # 整张转 90 度（躺倒的东西先竖着画）
        for n in ('Z', 'M', 'T', 'E'): setattr(s, n, np.rot90(getattr(s, n), k).copy())
        s.h, s.w = s.Z.shape; s.Y, s.X = (np.mgrid[0:s.h, 0:s.w] + .5) / s.k; s.up = 0; return s
    def paste(s, q, x, y, z=0.):                         # 把另一张板上的东西摆过来
        x, y = round(x * s.k), round((y + s.up) * s.k); j0, i0 = max(0, y), max(0, x); j1, i1 = min(s.h, y + q.h), min(s.w, x + q.w); a = (slice(j0, j1), slice(i0, i1)); b = (slice(j0 - y, j1 - y), slice(i0 - x, i1 - x)); m = (q.M[b] >= 0) & (q.Z[b] + z >= s.Z[a])
        for n in ('Z', 'M', 'T', 'E'): t = getattr(s, n)[a]; t[m] = getattr(q, n)[b][m] + (z if n == 'Z' else 0)
    # ------------------------------------------------------------ 打光
    def out(s, 光=(.5, -.86), 档=5, 边=1., 色='天', 底=.36, 沉=.20, k=1., 厚=1, keep=4):
        """档：用几档深浅（近的 5，更近的 3）。沉：往下、往画面外头再暗多少。边：亮边有多连贯。"""
        m = s.M >= 0; H_ = s.Z * s.k; Z = np.where(m, H_, np.nan); p = np.pad(np.where(m, H_, H_[m].min() - 3), 1, 'edge'); gx = np.clip((p[1:-1, 2:] - p[1:-1, :-2]) / 2, -2.5, 2.5); gy = np.clip((p[2:, 1:-1] - p[:-2, 1:-1]) / 2, -2.5, 2.5); n = np.sqrt(1 + gx * gx + gy * gy); d = (-gx * 光[0] - gy * 光[1]) / n
        f = np.where(m, H_, np.nanmin(Z)); ao = np.clip((_blur(f, 4) - f) / 7, 0, 1); v = 底 + .36 * k * d + s.T * (1 if 档 > 3 else .55) - .22 * ao + .07 * s.nz(34, 16, 77) - 沉 * np.clip(s.Y * s.k / s.h - .45, 0, 1) * 1.5; i = np.clip(np.floor(v * 7 + .15), 0, 档 - 1 + (档 > 3)).astype(int); i = _tidy(i, m, s.M)
        o = np.zeros((s.h, s.w, 4), np.uint8)
        for j, q in enumerate(MATS): w = m & (s.M == j); o[w, :3] = q[np.minimum(i[w], 6)]
        tone(o, m, 档次.get('自己') or 亮[档次['现']]); o[m, 3] = 255; lx, ly = 光; H = np.where(m, H_, -99); hit = np.zeros(m.shape, bool); force = np.zeros(m.shape)
        for dx, dy, c in ((1, 0, lx), (-1, 0, -lx), (0, -1, -ly), (0, 1, ly)):
            if c <= .12: continue
            nb = shift(H, -dx, -dy, -99); g = m & (nb > -90) & (H - nb > 9); out_ = m & (nb < -90); hit |= g | out_; force = np.maximum(force, np.where(out_, c, np.where(g, c * .45, 0)))
        rh = _run(m); thin = rh < 4; force = np.where(thin, force * .42 * (noise(s.w, s.h, 5, 9, s.seed + 6) > .50), force)      # 三格以下的细草、草秆只留一点点暗的亮边
        force = force * s.E * (.55 + .9 * noise(s.w, s.h, 21, 13, s.seed + 5)) * 边; rim = m & ~(shift(m, 1, 0, False) & shift(m, -1, 0, False) & shift(m, 0, 1, False) & shift(m, 0, -1, False)); cap = .38 * rim.sum(); th = max(.20, np.sort(force[hit])[-int(cap)] if hit.sum() > cap else 0); hit &= force >= th; hit = _long(hit, max(keep, 5)); lv = np.where(force > .62, 0, np.where(force > .36, 1, 2)); E_ = EDGE[色]
        for j in range(3): o[hit & (lv == j), :3] = E_[j]
        o[~_near(m)] = 0      # 飘着的碎渣去掉
        if 厚 > 1: t = shift(hit & (lv == 0), 0, 1, False) & m & ~hit; o[t, :3] = E_[2]
        return o
def _blur(a, r):
    for ax in (0, 1): p = np.pad(a, [(r + 1, r) if q == ax else (0, 0) for q in (0, 1)], 'edge'); c = np.cumsum(p, ax); n = a.shape[ax]; a = (np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), ax) - np.take(c, np.arange(n), ax)) / (2 * r + 1)
    return a
def _tidy(i, m, M):                                      # 零散的单个像素并进旁边那一片
    for _ in range(2):
        p = np.pad(i, 1, 'edge'); N = np.stack([p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]]); same = (N == i).sum(0); med = np.sort(N, 0)[1:3].mean(0); i = np.where(m & (same == 0), np.round(med).astype(int), i)
    return i
def _run(m):                                            # 每个像素那一行连着有多宽
    h, w = m.shape; a = np.zeros((h, w), int); b = np.zeros((h, w), int); c = np.zeros(h, int)
    for x in range(w): c = np.where(m[:, x], c + 1, 0); a[:, x] = c
    c[:] = 0
    for x in range(w - 1, -1, -1): c = np.where(m[:, x], c + 1, 0); b[:, x] = c
    return a + b - 1
def _near(m, r=4, n=16):                                 # 周围 9×9 里不够 n 格的是碎渣
    p = np.pad(m * 1, ((r + 1, r), (r + 1, r))).cumsum(0).cumsum(1); k = 2 * r + 1; return (p[k:, k:] - p[:-k, k:] - p[k:, :-k] + p[:-k, :-k] >= n) & m
def _long(t, n):                                         # 短于 n 格的亮边不要，不然是一圈碎点
    c = np.pad(t * 1, 3); h, w = t.shape; return t & (sum(c[3 + j:3 + j + h, 3 + i:3 + i + w] for i in range(-2, 3) for j in range(-2, 3)) >= n)
def bend(a, d, root='上', p=1.6, y0=0, y1=None):
    """晃：一行一行往旁边挪，离根越远挪得越多。d 最外头挪几像素。根在上（挂着的）或者下（草）。"""
    h, w = a.shape[:2]; y1 = h if y1 is None else y1; o = np.zeros_like(a)
    for y in range(h):
        u = np.clip((y - y0) / max(y1 - y0, 1), 0, 1); u = u if root == '上' else 1 - u; k = int(round(d * u ** p)); o[y, max(0, k):w + min(0, k)] = a[y, max(0, -k):w - max(0, k)]
    return o
def trim(a, pad=0): ys, xs = np.nonzero(a[..., 3]); return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1], xs.min(), ys.min()
