"""陶瓦镇的公用库（纯正面）：白天的材质、瓦屋面、墙洞门窗、能单独拿走的小物件、分层出图。规矩见 说明.md。
房子脚本：b = Town('id', X, Y, Z)；with b.on('facade'): ... 里加的面属于前墙；'room' 室内；'front' 前景；默认 'shell' 屋身。"""
from contextlib import contextmanager
from 渲染器 import *
ROOT = HERE.parents[1]; OUT = ROOT / 'art' / 'sand_town'; PRE = OUT / '_preview'
WMAX = 3

# ================================================================ 材质
def bnoise(u, v, cu, cv, seed):                        # 圆的团块（fnoise 是三角片，用来画掉皮会变成一片片碎玻璃）
    T = np.random.default_rng(seed).uniform(-1, 1, (64, 64)); a, b = np.asarray(u, float) / cu, np.asarray(v, float) / cv; i, j = np.floor(a).astype(int), np.floor(b).astype(int); x, y = a - i, b - j; x, y = x * x * (3 - 2 * x), y * y * (3 - 2 * y); q = lambda di, dj: T[(j + dj) % 64, (i + di) % 64]
    return (q(0, 0) * (1 - x) + q(1, 0) * x) * (1 - y) + (q(0, 1) * (1 - x) + q(1, 1) * x) * y
def spots(u, v, s, cu, cv, th): return bnoise(u, v, cu, cv, s) + .20 * bnoise(u + 9, v + 5, cu * .34, cv * .34, s + 1) + .05 * bnoise(u, v, 2.6, 2.4, s + 2) > th
def lip2(f, u, v):                                     # 一块皮的边：左上那圈亮（厚度接光），右下那圈暗（影子落在底下）
    m = f(u, v); return m, m & ~f(u - 1.2, v + 1.2), ~m & f(u - 1.4, v + 1.4)
def splash(u, v, s, h=13):                             # 雨点把红土溅上墙脚：下面一截发红，上沿毛毛的
    e = h * (.62 + .30 * wave(u, 41, s) + .12 * wave(u, 11, s + 2) + .13 * wave(u, 2.2, s + 1)) + 2.2 * (cellrand(np.floor(u / 2), 4, s + 3) > .8); return np.clip(1.25 - v / np.maximum(e, 1), 0, 1)
def bump(u, v, s, cu, cv, k):                          # 墙面不平：鼓起来的地方朝左上那面亮，背面暗
    n = lambda a, b: bnoise(a, b, cu, cv, s); e = cu * .11; return k * 2.2 * (n(u + e, v - e) - n(u - e, v + e))
def t_rammed(u, v, s, lift=11.5):                      # 夯土：一板一板夯上去的，层与层之间深浅不同；小石子、夯窝眼、竖裂缝、雨水道
    y = v + 1.5 * wave(u, 37, s) + .6 * wave(u, 8, s + 1); j = np.floor(y / lift); f = y - j * lift; r = cellrand(j, 7, s); d = (r - .5) * 1.25
    d = d - .85 * ((f < 1.1) & (wave(u + j * 31, 13, s + 2) > -.25)) + .6 * ((f > 1.1) & (f < 2.3) & (wave(u + j * 31, 13, s + 2) > .15))
    q = cellrand(np.floor(u / 3), np.floor(v / 2), s + 3) + .16 * np.clip(3 - f, 0, 3) / 3; d = d - 1. * (q < .035) + 1.0 * (q > .985)      # 石子多沉在每板的底下
    st = (wave(u, 3.1, s + 4) > .70) & (v > 92 - 74 * cellrand(np.floor(u / 7), 2, s)); d = d - .7 * st
    for i in range(3):                                 # 几道裂缝，歪着往下走，越往下越细
        c = cellrand(i, 11, s) * 260 - 30; x = u - c - 5 * wave(v, 19, s + 20 + i) - 1.3 * wave(v, 4, s + 30 + i); top = 40 + 60 * cellrand(i, 12, s); d = d - 1.5 * ((np.abs(x) < .62) & (v < top) & (v > top * .35)) + .6 * ((x > .6) & (x < 1.6) & (v < top) & (v > top * .35))
    big = bnoise(u + 13, v + 60, 44, 33, s + 6); return d + bump(u, v, s + 23, 30, 20, 1.2) + .6 * (big > .3) - .6 * (big < -.35)
def t_brick_adobe(u, v, s, bw=15, bh=7):               # 土坯砖：大块，缝是泥，浅浅一道
    j = np.floor(v / bh); x = u + (j % 2) * bw / 2 + 2 * cellrand(j, 1, s); i = np.floor(x / bw); r = cellrand(i, j, s); f, g = v - j * bh, x - i * bw
    return (r - .5) * 1.7 - .95 * ((f < 1) | (g < 1)) + .55 * ((f > bh - 1) & (r > .4))
ADOBE = Mat(.625, .068, 52, .6, (9, 7)); EARTH = Mat(.635, .068, 58, .7, (17, 11)); 
def t_lime(adobe=.62, sp=13, seed2=0, vmax=999):                 # 刷过灰的土坯：抹子的弧、雨水道、墙脚溅红；一块块掉皮，露出土坯砖，皮有厚度
    def tex(u, v, s):
        d = bump(u, v, s + 21, 34, 24, 1.5) + bump(u, v, s + 22, 13, 10, .7) + .45 * np.sign(np.sin((u * .55 + v * .9 + 5 * wave(u, 21, s)) / 5.2 + 3 * wave(v, 17, s + 1))) * (fnoise(u, v, 19, 15, s + 3) > .25)
        d = d - .75 * ((wave(u, 2.8, s + 4) > .66) & (v > 60 + 34 * wave(u, 6, s + 5)))
        n = lambda a, b: spots(a + 40 + seed2, b + 20, s + 6, 31, 23, adobe - .32 * np.clip(1 - b / 15, 0, 1) + 9 * (b > vmax)); m, a, c = lip2(n, u, v); sp_ = splash(u, v, s + 8, sp) if sp else 0. * u
        d = d + 1.0 * a * 0 - 1.2 * c * 0; big = bnoise(u, v + 30, 47, 35, s + 9); d = d + .5 * (big > .36) - .5 * (big < -.40)
        edge = ~m & n(u + 1.3, v - 1.3); shad = m & ~n(u - 1.5, v + 1.5)
        return d + .9 * edge - .3 * (sp_ > 0), [((sp_ > .12) & ~m, Mat(.575, .075, 44, 0), .9 - 1.0 * (sp_ > .55)), (m, ADOBE.new(amp=0, tex=None), t_brick_adobe(u, v, s + 7) - 1.5 * shad - .8 * (sp_ > .3))]
    return tex
def t_earth(u, v, s):                                  # 夯土墙 + 墙脚溅红 + 上半截还剩的几块旧抹灰
    n = lambda a, b: spots(a + 11, b + 7, s + 6, 33, 21, .18 + .95 * np.clip((66 - b) / 40, 0, 1)); m = n(u, v); sp_ = splash(u, v, s + 8, 11); return t_rammed(u, v, s) - .9 * (~m & n(u - 1.5, v + 1.5)), [((sp_ > .2) & ~m, Mat(.545, .085, 42, 0), .3 - .9 * (sp_ > .6)), (m, Mat(.70, .042, 68, 0), .4 * fnoise(u, v, 9, 7, s) + .8 * (m & ~n(u - 1.2, v + 1.2)) - .3)]
def t_wood(u, v, s, w=6.5):                            # 旧木板（竖）：板子宽窄不同，木纹、节疤，下端泡旧了
    x = u + 1.3 * wave(np.floor(u / w), 1.7, s); i = np.floor(x / w); f = x - i * w; r = cellrand(i, 1, s); g = wave(v + 40 * r, 15, s + 1) * 1.4 + (x - i * w); d = (r - .5) * 1.6 - 1.15 * (f < 1.) + .5 * ((f > 1) & (f < 2)) - .7 * (np.abs(np.mod(g, 3.2) - 1.1) < .45) * (cellrand(i, np.floor(v / 13), s) > .45)
    return d - .8 * np.clip(1 - v / 7, 0, 1)
def t_woodh(u, v, s, w=6.5): return t_wood(v, u, s, w)
def t_beam(u, v, s): return .55 * wave(v * 5 + u * .05, 4, s) - .7 * (np.abs(v - 2.2 - .8 * wave(u, 17, s)) < .5) * (wave(u, 11, s + 1) > 0) - .9 * (cellrand(np.floor(u / 5), 3, s) < .06)
WOOD = Mat(.50, .052, 52, .5, (6, 14), t_wood); OAK = Mat(.46, .055, 46, .5, (11, 4), t_beam); OLDW = Mat(.56, .034, 62, .5, (6, 14), t_wood); TWIG = Mat(.60, .065, 72, .4)
LINEN = Mat(.76, .040, 78, .5, (9, 12)); CLAY = Mat(.585, .098, 42, .5, (9, 8)); WET = Mat(.485, .070, 34, .4, (7, 6)); BISQ = Mat(.70, .060, 58, .5, (8, 7)); SOOT = Mat(.38, .022, 20, .5, (6, 5)); DARK = Mat(.30, .030, 350, 0); GRASS = Mat(.60, .075, 105, 0); STRAW_ = Mat(.72, .075, 82, .6, (4, 3)); INDIGO = Mat(.52, .045, 285, .3); ROSE = Mat(.60, .085, 22, .3); MUST = Mat(.72, .095, 78, .3)

# ---------------------------------------------------------------- 瓦：一道盖瓦一道沟瓦，每列错一点，每片颜色从几窑里出来的
CW = 8.
T_OLD, T_NEW, T_BUFF, T_BURN, T_GREY = Mat(.690, .050, 46, 0), Mat(.715, .068, 52, 0), Mat(.750, .052, 74, 0), Mat(.640, .044, 34, 0), Mat(.680, .026, 66, 0)      # 压浅、偏黄偏粉：章鱼是 .48~.55 的砖红，趴上去要跳出来
def cols(u, s, cw=CW):                                 # 列号、列里的位置（0..cw），列宽略有出入
    x = u + 1.1 * wave(u, 23, s + 40); i = np.floor(x / cw); return i, x - i * cw
def t_pan(gone=(), fresh=(), old=.0, cw=CW, row=9.5, mudmat=None, patchy=1.):
    """gone / fresh = [(u, v, 半宽, 半高)] 没铺（露泥背和木条）/ 新换的那几片；按整片瓦取整，边是一片一片的。"""
    mud = mudmat or Mat(.60, .062, 60, 0)
    def tex(u, v, s):
        i, x = cols(u, s, cw); off = cellrand(i, 3, s) * 3.4; bow = np.where(x < cw * .6, 1.9 * (2 * x / (cw * .6) - 1) ** 2, 1.9 * (1 - (2 * (x - cw * .6) / (cw * .4) - 1) ** 2)); y = v + off + .7 * wave(u, 31, s) + bow; j = np.floor(y / row); f = y - j * row; r, r2, r3 = cellrand(i, j, s), cellrand(i, j, s + 1), cellrand(i, j, s + 2); cov = x < cw * .60; r = np.where(cov, r, cellrand(i + 17, j, s + 5))
        cu, cv = (i + .5) * cw, (j + .5) * row - off; zone = fnoise(cu, cv, 46, 34, s + 9); zg = fnoise(cu + 60, cv + 9, 38, 27, s + 10)
        t = x / (cw * .60); k = np.where(cov, .85 * (t < .38) - .95 * (t > .74), np.where(x < cw * .60 + 1.4, -2.0, -1.0)); k = k + (r2 - .5) * 1.1
        k = k - .95 * ((f > row - 1.15) & (r3 > .22)) + .5 * ((f < 1.6) & cov & (r3 > .5)); k = np.where(cov, k, k - .15)
        ov = [(r < .10 + .16 * (zone > .35), T_BURN, k + .5), ((r > .89 - .13 * (zone < -.3)), T_BUFF, k - .5), ((r3 > .93), T_NEW, k - .2), ((zg > .46 - old) & (r2 > .28), T_GREY, k)]
        lich = spots(u, v, s + 12, 13, 9, .74 - old * .4) & ~(f > row - 1.2); ov.append((lich, Mat(.62, .045, 98, 0), np.round(k * .5)))
        def hit(ps, wob):
            m = np.zeros(u.shape, bool)
            for a, b, c, d in ps: m |= ((cu - a) / c) ** 2 + ((cv - b) / d) ** 2 + (r2 - .5) * wob < 1
            return m
        if fresh: m = hit(fresh, .7); ov.append((m, T_NEW, k + (r3 - .5) * .9 + .2)); ov.append((m & (r3 > .8), T_BUFF, k)); ov.append((m & (r3 < .14), T_OLD, k + .6))
        if gone:
            m = hit(gone, .55); bt = np.mod(v + .4 * wave(u, 19, s), 12.5); ml = .5 * wave(u, 9, s + 3) + .5 * fnoise(u, v, 7, 5, s) - 1.1 * (np.mod(u + 2 * wave(v, 14, s + 7), 9) < 1.1) * (r2 > .4)
            up = hit([(a, b - row * .3, c, d) for a, b, c, d in gone], .55); ov.append((m, mud, ml - 1.6 * (m & ~hit([(a + 1.6, b + 2.4, c, d) for a, b, c, d in gone], .55)))); ov.append((m & (bt < 3), OAK.new(tex=None, amp=0), .9 - 1.5 * (bt < 1) + .3 * wave(u, 13, s + 8)))
        return k, ov
    return tex
def tile(m=T_OLD, **k): return m.new(tex=t_pan(**k), amp=.25, cell=(19, 14), hue=4)

# ================================================================ 分层的场景
class Town(Scene):
    def __init__(s, id, X, Y, Z, left=26, right=60, front=26, wob=1.3):
        super().__init__(id, X, Y, Z, left, right, front=front); s.g.vis = False; s.props = []; q = s.seed
        def warp(x, y): x, y = np.asarray(x, float), np.asarray(y, float); g = np.clip(y / 40, 0, 1); return x + g * wob * .75 * wave(y + 30, 47, q + 1), y + g * wob * wave(x + 60, 58, q + 2)
        s.warp = warp; s.skies = []
    @contextmanager
    def on(s, lay): o = s.lay; s.lay = lay; yield s; s.lay = o
    def room_wall(s, f, m): f.lay = 'room'; f.mat = m
    # ---- 算光、上色
    def lit(s, hide=(), cut=False, base=None):
        s.hide = set(hide); s.raster(); P = s.P + s.Nm * .06; nl = s.Nm @ L; sun = np.where(nl > 0, nl, 0); free = np.array([getattr(f, 'free', False) for f in s.F])[s.id_]; sun[np.isfinite(s.hit(P, L, np.full(len(P), 1e9))) & ~free] = 0
        occ, tot = np.zeros(len(P)), np.zeros(len(P))
        for d in ((-.6, .5, -.6), (.6, .5, -.6), (-.6, .5, .6), (.6, .5, .6), (0, 1, .01), (0, .25, -1), (-1, .2, .1), (1, .2, .1), (0, -.7, -.7), (-.5, -.6, -.4), (.5, -.6, -.4)):
            d = A3(*d); d /= np.linalg.norm(d); c = np.clip(s.Nm @ d, 0, 1); m = c > .12
            if m.any(): t = s.hit(P[m], d, 17.); occ[m] += c[m] * np.where(np.isfinite(t), 1 - np.minimum(t, 17) / 17, 0)
            tot += c
        ao = occ / np.maximum(tot, .3); s.ao, s.sun = ao, sun; up = np.maximum(s.Nm[:, 1], 0); room = np.array([f.lay == 'room' for f in s.F])[s.id_]; k = 6.2 * (sun - .40) + .45 * up - 2.9 * ao
        k = np.where(sun > 0, k, k + .25 + .5 * np.maximum(-s.Nm[:, 2], 0))      # 影子里也有天光，朝前的面多一点
        if room.any():                                  # 屋里：天光从门窗进来，离得越远越暗；掀开前墙看的时候整体提一档
            i = np.nonzero(room)[0]; sky = np.zeros(len(i))
            for q, A in s.skies:
                v = np.array(q, float) - P[i]; d2 = (v ** 2).sum(1); d = np.sqrt(d2); c = np.clip((s.Nm[i] * v).sum(1) / d, 0, 1) * .75 + .25; sky += A * c / (d2 + 420) * 1.15
            sk = np.minimum(sky * 1.25, 2.6); r = -4.3 - 2.0 * ao[i] + sk + .5 * up[i] + (1.45 + .5 * np.maximum(-s.Nm[i][:, 2], 0) if cut else 0); k[i] = np.where(sun[i] > 0, np.maximum(r, -.2 + 3 * (sun[i] - .4)), r)
        w = np.where((sun <= 0) & (s.Nm[:, 1] < .4), 3.2 * np.clip(1 - P[:, 1] / 62, 0, 1), 1.2 * np.clip(1 - P[:, 1] / 30, 0, 1) * (s.Nm[:, 1] < .4)); k = k + .22 * np.where(sun <= 0, w, 0); s.bounce = np.clip(np.round(w + .5 * fnoise(s.xs * 1., s.ys * 1., 13, 10, s.seed)), 0, 3).astype(int)
        KI = np.zeros((s.H + 2, s.W + 2)); KI[s.ys + 1, s.xs + 1] = k; FI = np.full((s.H + 2, s.W + 2), -9); FI[s.ys + 1, s.xs + 1] = s.id_
        nb = [(FI[s.ys + 1 + a, s.xs + 1 + b] == s.id_, KI[s.ys + 1 + a, s.xs + 1 + b]) for a, b in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1), (-1, 1), (1, -1))]; srt = np.sort(np.stack([np.where(m, v, np.nan) for m, v in nb]), 0); cn = np.stack([m for m, _ in nb]).sum(0)
        lo = np.where(cn >= 4, srt[1], -99); hi = np.where(cn >= 4, np.take_along_axis(srt, np.maximum(cn - 2, 0)[None], 0)[0], 99); s.k = np.clip(k, lo - .5, hi + .5); return s.paint()
    def paint(s):
        img = np.zeros((s.H, s.W, 4), np.uint8); u, v = s.uu[s.ys, s.xs], s.vv[s.ys, s.xs]; zb = s.zb; pad = np.pad(zb, 1, constant_values=1e9); rim = ((pad[1:-1, :-2] - zb > 5) | (pad[:-2, 1:-1] - zb > 5))[s.ys, s.xs] & (s.sun > 0)
        for i in np.unique(s.id_):
            f = s.F[i]; m = np.nonzero(s.id_ == i)[0]; M = f.mat; a, b = u[m] + f.uo[0], v[m] + f.uo[1]; base = s.k[m] + f.dk + .9 * rim[m]; t, ov = (M.tex(a, b, f.seed) if M.tex else 0.), []
            if isinstance(t, tuple): t, ov = t
            t = np.broadcast_to(t, a.shape); hu = fnoise(a, b, 40, 34, f.seed + 9)
            def put(z, M, dk):
                if not z.any(): return
                n = M.amp * fnoise(a[z], b[z], *M.cell, f.seed); bb = np.clip(base[z], -4.2, 2.) * .9 if getattr(M, 'flat', 0) else base[z]; k = np.clip(np.round(bb + n + dk), M.lo, M.hi).astype(int); ww = np.minimum(s.bounce[m][z], 1 if getattr(M, 'flat', 0) else 3); hh = np.round(hu[z] * 1.4).astype(int); yy, xx = s.ys[m][z], s.xs[m][z]
                for q in np.unique(np.stack([k, ww, hh], 1), axis=0): c = (k == q[0]) & (ww == q[1]) & (hh == q[2]); img[yy[c], xx[c]] = (*color(M.new(h=M.h + q[2] * M.hue), q[0], q[1]), 255)
            put(np.ones(len(m), bool), M, t)
            for mk, M2, dk in ov: mk = np.broadcast_to(mk, a.shape); put(mk, M2 if not getattr(M, 'flat', 0) else M2.new(flat=True, amp=0), np.broadcast_to(dk, a.shape)[mk])
        full = img[..., 3] == 255; tmp = img.copy(); tmp[~full] = 0; tmp = despeckle(tmp, max_dL=.075, passes=1)[0]; img[full] = tmp[full]; return img
    def laymap(s): lm = np.full((s.H, s.W), '', dtype='<U6'); lm[s.ys, s.xs] = np.array([f.lay for f in s.F])[s.id_]; return lm
    # ---- 出图：屋身 / 室内 / 前墙 / 前景，同一块画布，直接叠
    def export(s, name, note=''):
        A = s.lit({'front'}); la = s.laymap(); B = s.lit({'front', 'facade'}, cut=True); lb = s.laymap(); C = s.lit({'shell', 'facade', 'room'}) if any(f.lay == 'front' for f in s.F) else None
        ol = lambda im, m: np.where(m[..., None], im, 0).astype(np.uint8); fac = (la == 'facade') | (la == 'room'); lays = dict(屋身=ol(A, la == 'shell'), 室内=ol(B, (lb == 'room') | ((lb == 'shell') & (la != 'shell'))), 前墙=ol(A, fac))
        if C is not None: lays['前景'] = C
        d = OUT / s.id; d.mkdir(exist_ok=True); [q.unlink() for q in d.glob('*.png')]; a = np.max([v[..., 3] for v in lays.values()], 0); ys, xs = np.nonzero(a); bx = (int(max(0, xs.min() - 1)), int(max(0, ys.min() - 1)), int(min(s.W, xs.max() + 2)), s.H - s.D)
        for n, v in lays.items(): Image.fromarray(v).crop(bx).save(d / f'{n}.png')
        J = dict(id=s.id, name=name, note=note, w=bx[2] - bx[0], h=bx[3] - bx[1], base=s.H - s.D - bx[1], x0=s.ox - bx[0], X=s.X, order=['屋身', '室内', '前墙', '小件', '前景'], stand={k: [[round(p[0] - bx[0]), round(p[1] - bx[1])] for p in map(s.scr, v)] for k, v in getattr(s, 'stand', {}).items()})
        ps = []; (d / '小件').mkdir(exist_ok=True); [q.unlink() for q in (d / '小件').glob('*.png')]; solid = (A[..., 3] > 0) & (la != 'room')
        for n, x, y, z, spr, fade, wz in s.props:
            im, sh, ax = prop_png(spr); im.save(d / '小件' / f'{n}.png'); q = s.scr((x, y, z)); X, Y = round(q[0] - ax), round(q[1] - im.height); e = dict(id=n, x=X - bx[0], y=Y - bx[1], w=im.width, h=im.height, foot=round(q[1] - bx[1]), fade=fade, z=z)
            if y == 0: sh.save(d / '小件' / f'{n}_影.png')
            if wz:                                      # 身后墙上的影子：剪影往右下挪，只落在墙上
                k = round((wz - z) * .95); a = np.array(im)[..., 3] > 0; w = np.zeros((im.height, im.width, 4), np.uint8); yy, xx = np.nonzero(a); gy, gx = yy + Y + k, xx + X + k; ok = (gy < s.H - s.D) & (gx < s.W); ok[ok] &= solid[gy[ok], gx[ok]]; w[yy[ok], xx[ok]] = (*from_lch(.36, .062, 352)[:3], 104); Image.fromarray(w).save(d / '小件' / f'{n}_墙影.png'); e['wall'] = [e['x'] + k, e['y'] + k]
            ps.append(e)
        J['props'] = sorted(ps, key=lambda p: -p['z']); (d / f'{s.id}.json').write_text(json.dumps(J, ensure_ascii=False, indent=1)); print(s.id, J['w'], J['h'], len(s.F), '面', len(ps), '小件'); return J
    def prop(s, n, x, z, spr, y=0, fade=False, wall=0): s.props.append((n, x, y, z, spr, fade, wall))      # fade=挡在屋子前面、跟着前墙一起淡；wall=身后那堵墙的 z
    # ================================================================ 房子零件
    def bbox(s, x0, x1, y0, y1, z0, z1, mat, b=1., cast=True, dk=0., sides='lrtb', edge=None):      # 倒了棱的木头、石头：左、上两条棱接光，右、下两条在暗里
        e = (edge or mat).new(tex=None, amp=.2); s.box(x0, x1, y0, y1, z0 + b, z1, mat, cast=cast, dk=dk); a, c, d, h = (x0 + b * ('l' in sides), x1 - b * ('r' in sides), y0 + b * ('b' in sides), y1 - b * ('t' in sides)); k = dict(cast=cast, dk=dk)
        f = s.add(Face((a, d, z0), (1, 0, 0), (0, 1, 0), [(0, 0), (c - a, 0), (c - a, h - d), (0, h - d)], mat, (0, 0, -1), uo=(a - x0, d - y0), **k)); zb = z0 + b
        if 'l' in sides: s.quad([(x0, y0, zb), (a, d, z0), (a, h, z0), (x0, y1, zb)], e, (-1, 0, -1), **k)
        if 'r' in sides: s.quad([(x1, y0, zb), (c, d, z0), (c, h, z0), (x1, y1, zb)], e, (1, 0, -1), **k)
        if 't' in sides: s.quad([(x0, y1, zb), (a, h, z0), (c, h, z0), (x1, y1, zb)], e, (0, 1, -1), **k)
        if 'b' in sides: s.quad([(x0, y0, zb), (a, d, z0), (c, d, z0), (x1, y0, zb)], e, (0, -1, -1), **k)
        return f
    def wallf(s, x0, x1, y0, y1, z0, z1, mat, peak=0, bl=3., br=3.):      # 前墙：两头的墙角是抹圆的（左边接光、右边背光）；peak=山尖高
        o = Obj(); w = x1 - x0; o.r = (x0, x1, y0, y1, z0, z1); h = y1 - y0; p = [(0, 0), (w, 0), (w, h), (w / 2, h + peak), (0, h)] if peak else [(0, 0), (w, 0), (w, h), (0, h)]
        cut_ = lambda u, v: (u < bl) | (u >= w - br); o.F = s.add(Face((x0, y0, z0), (1, 0, 0), (0, 1, 0), p, mat, (0, 0, -1), holes=[cut_])); o.B = s.add(Face((x0, y0, z1), (1, 0, 0), (0, 1, 0), p, mat, (0, 0, 1)))
        q = o.F.seed
        for i, (xa, xb, n) in enumerate(((x0, x0 + bl, (-1, 0, -1)), (x1, x1 - br, (1, 0, -1)))):      # 圆角分两段
            if not bl: break
            za, xm, zm = z0 + bl, xa + (xb - xa) * .35, z0 + bl * .35; yk = h + (peak * bl / (w / 2) if peak else 0)
            for (p0, r0), (p1, r1) in (((xa, za), (xm, zm)), ((xm, zm), (xb, z0))): g = s.quad([(p0, y0, r0), (p1, y0, r1), (p1, y0 + yk, r1), (p0, y0 + yk, r0)], mat, (n[0], 0, -1 if p1 == xb else -.4), U=(p1 - p0, 0, r1 - r0)); g.seed = q; g.uo = (p0 - x0, 0)
        return o
    def hole(s, bx, u, v, w, h, arch=0, b=2.2, dep=5, mat=None):      # 挖穿一堵墙。洞口往里收一圈斜边：正面看，左沿和上沿在暗里，右沿和下沿接光，墙的厚度就出来了
        x0, y0, z0, z1 = bx.r[0], bx.r[2], bx.r[4], bx.r[5]; n = 9 if arch else 1; top = [(u + w * (1 + math.cos(t)) / 2, v + h + arch * math.sin(t)) for t in np.linspace(0, math.pi, n + 1)] if arch else [(u + w, v + h), (u, v + h)]
        P = [(u, v), (u + w, v)] + top; cx, cy = u + w / 2, v + (h + arch) / 2; G = lambda p: (p[0] + (b if p[0] > cx + .01 else -b if p[0] < cx - .01 else 0) * (1 if not arch or p[1] <= v + h + .01 else abs(p[0] - cx) / (w / 2)), p[1] + (b * .8 if p[1] > v + h - .01 else -b * .8 if p[1] < v + .01 else 0)); Q = [G(p) for p in P]; f = Face((0, 0, 0), (1, 0, 0), (0, 1, 0), Q, WOOD); f2 = Face((0, 0, 0), (1, 0, 0), (0, 1, 0), P, WOOD)
        bx.F.holes.append(f.inside); bx.B.holes.append(f2.inside); m = (mat or bx.F.mat).new(tex=None, amp=.7, cell=(5, 6)); W3 = lambda p, z: (x0 + p[0], y0 + p[1], z)
        for i in range(len(P)): j = (i + 1) % len(P); c = np.array([cx - (P[i][0] + P[j][0]) / 2, cy - (P[i][1] + P[j][1]) / 2]); s.quad([W3(Q[i], z0), W3(Q[j], z0), W3(P[j], z0 + dep), W3(P[i], z0 + dep)], m, (*(c / np.linalg.norm(c)), -.7), cast=True)
        s.skies.append((A3(x0 + cx, y0 + cy, z0), w * h)); return A3(x0 + u, y0 + v, z0)
    def beamend(s, x, y, z0, z1, r=2.4, m=OAK, k=0):      # 伸出墙外的圆木头：正面是个木头截面，身子只用来投影子
        an = np.linspace(0, 2 * math.pi, 11)[:-1] + .3; s.box(x - r * .8, x + r * .8, y - r * .8, y + r * .8, z0 + .3, z1, m.new(tex=None)); s.add(Face((x, y, z0), (1, 0, 0), (0, 1, 0), [(r * math.cos(t), r * math.sin(t)) for t in an], m.new(L=m.L + .11, amp=.2, tex=lambda u, v, q: .9 * (v - u > r * .5) - 1.5 * (u - v > r * .75) - .9 * (np.hypot(u + .3, v - .2) < r * .34)), (0, 0, -1)))
    def skirt(s, x0, x1, z0, h=13, d=5, m=None, seed=0, gaps=()):      # 墙脚：往外撑的一条斜坡，上沿高低不平，比墙亮一点；gaps=门的位置
        g = np.random.default_rng(seed + 5); xs = np.arange(x0, x1 + .1, 4.); xs[-1] = x1; H_ = h * (.75 + .3 * wave(xs, 17, seed) + .12 * wave(xs, 5, seed + 1))
        for i in range(len(xs) - 1):
            a, c = xs[i], xs[i + 1]
            if any(p < (a + c) / 2 < q for p, q in gaps): continue
            f = s.quad([(a, 0, z0 - d), (c, 0, z0 - d), (c, H_[i + 1], z0 - .4), (a, H_[i], z0 - .4)], m or ADOBE, (0, .3, -1), U=(1, 0, 0)); f.seed = seed + 77; f.uo = (a, 0)
    def lintel(s, bx, u, v, w, over=6, h=5, m=OAK, d=2.2): s.bbox(bx.r[0] + u - over, bx.r[0] + u + w + over * .8, bx.r[2] + v, bx.r[2] + v + h, bx.r[4] - d, bx.r[4] + 2, m)      # 过梁：两头搭进墙里，凸出来一点
    def grille(s, bx, u, v, w, h, n=3, z=4, m=OAK, bar=2.):      # 木棂子：竖的圆木条，粗细不匀
        x0, y0, z0 = bx.r[0], bx.r[2], bx.r[4]; r = np.random.default_rng(int(u + v))
        for i in range(1, n + 1): c = w * i / (n + 1) + r.uniform(-.7, .7); s.bbox(x0 + u + c - bar / 2, x0 + u + c + bar / 2, y0 + v - 1, y0 + v + h + 1, z0 + z, z0 + z + 2, m.new(tex=None), b=.8, sides='lr')
    def shutter(s, bx, u, v, w, h, m=OLDW, d=2.4):      # 敞开、贴着墙的木窗扇：两根横档
        x, y, z = bx.r[0] + u, bx.r[2] + v, bx.r[4]; s.bbox(x, x + w, y, y + h, z - d, z, m, b=.9); [s.bbox(x + .8, x + w - .8, y + q * h, y + q * h + 3, z - d - 1.4, z - d, m.new(L=m.L - .03, tex=None), b=.8) for q in (.14, .72)]
    def post(s, x, z, y0, y1, w=4, m=OAK): return s.bbox(x - w / 2, x + w / 2, y0, y1, z - w / 2, z + w / 2, m.new(tex=lambda u, v, q: t_beam(v, u, q)), b=1.1, sides='lr')
    def board(s, x0, x1, y, z0, z1, h=2.6, m=OLDW): s.bbox(x0, x1, y - h, y, z0, z1, m.new(tex=lambda u, v, q: .6 * wave(u, 9, q)), b=.8, sides='lrt')      # 搁板：y 是板面
    def disc(s, x, y, z, r, m, tex=None): an = np.linspace(0, 2 * math.pi, 15)[:-1]; return s.add(Face((x, y, z), (1, 0, 0), (0, 1, 0), [(r * math.cos(t), r * math.sin(t)) for t in an], m.new(tex=tex) if tex else m, (0, 0, -1)))
    def pipe_(s, x, y0, y1, z, r=3., mats=None, seg=15):      # 陶管一节套一节的落水管
        g = np.random.default_rng(int(x)); y = y1; mats = mats or (T_OLD, T_BUFF, T_BURN)
        while y > y0 + 2: h = min(seg + g.uniform(-2, 2), y - y0); m = mats[g.integers(0, len(mats))].new(amp=.3, tex=lambda u, v, q, h=h: .5 * (v > h - 3.4) - 1.4 * (np.abs(v - h + 4) < .6)); s.cyl(x, z, r, y - h, y, m, 12, r1=r); s.cyl(x, z, r + .9, y - 3, y, m.new(tex=None), 12); y -= h
    def ridge(s, x0, x1, y, z, sag=0, seed=0, m=T_OLD, r=3.):      # 屋脊：一截一截扣着的脊瓦，坐在灰泥上，高低不齐
        g = np.random.default_rng(seed + 5); x = x0; s.box(x0 + 1, x1 - 1, y - 5, y + .8, z - r, z + r, Mat(.635, .052, 58, .8, (7, 3)))
        while x < x1 - 3:
            w = min(g.uniform(10, 14), x1 - x); M = [m, m, m, T_BUFF, T_BURN, T_NEW][g.integers(0, 6)]; dy = g.uniform(-.4, .9); s.box(x, x + w - .3, y, y + 3.2 + dy, z - r, z + r - .5, M.new(tex=lambda u, v, q, w=w: -1.1 * (u > w - 1.6) + .8 * ((v > 2) & (u < w - 1.6)) - .5 * (v < 1), amp=.3)); x += w
    def eave(s, p0, p1, seed, m=T_OLD, cw=CW, out=(0, 0, -1), new=()):   # 檐口：一个个瓦头。盖瓦的圆口黑着，沟瓦是一道浅弧
        p0, p1 = np.array(p0, float), np.array(p1, float); U = p1 - p0; w = np.linalg.norm(U); U /= w
        def parts(u, v): i, x = cols(u, seed, cw); c = cw * .30; q = np.hypot((x - c) * 1., (v + .6) * 1.); a = (q < 2.75) & (v > -1.4); pan = (x > cw * .52) & (v > -2.6 + .22 * (x - cw * .8) ** 2) & (v < -.4); return i, x, q, a, pan
        def tx(u, v, s_): i, x, q, a, pan = parts(u, v); r = cellrand(i, 5, seed); k = np.where(a, .9 - .5 * (x - 1), -.4) + (r - .5) * 1.; return k, [(r > .8, T_BUFF, k - .4), (r < .2, T_BURN, k + .4), (a & (q < 1.5) & (v < .8) & (r > .42), T_BURN, -1.1), (a & (q < 1.7) & (v < .8) & (r <= .42), Mat(.595, .068, 50, 0), -.2)]
        s.add(Face(p0, U, (0, 1, 0), [(0, -4), (w, -4), (w, 3), (0, 3)], m.new(tex=tx, amp=0), out, mask=lambda u, v: (lambda p: p[3] | p[4])(parts(u, v)), cast=False))
    def roofx(s, x0, x1, z0, z1, y, h, over=(7, 9), wall=None, seed=0, t=3, ridge=True, **k):      # 屋脊左右走的瓦顶
        ox, oz = over; o = s.gable(x0, x1, z0, z1, y, h, tile(**k), 'x', over, OAK.new(tex=None, L=.53), wall, cov=0, lip=False, t=t); sd_ = s.seed + 100 + seed
        for f in s.F[-12:]:
            if f is o.Fs: f.seed = sd_
        o.Fs.seed = sd_; mz = (z0 + z1) / 2; kk = h / ((z1 - z0) / 2)      # 右头出檐：后坡的底板从这边看得见，不画会漏天
        s.quad([(x1 - 1, y + h, mz), (x1 + ox, y + h, mz), (x1 + ox, y - kk * oz, z1 + oz), (x1 - 1, y - kk * oz, z1 + oz)], OAK.new(L=.56, tex=lambda u, v, s_: -.9 * (np.mod(v, 7) < 1.2)), (0, -1, -kk), U=(1, 0, 0), cast=False, cull=False)
        yl = y - h / ((z1 - z0) / 2) * oz
        with s.on(s.lay): s.eave((x0 - ox, yl + t, z0 - oz - .2), (x1 + ox, yl + t, z0 - oz - .2), sd_)
        if ridge: s.ridge(x0 - ox, x1 + ox, y + h + t, (z0 + z1) / 2, seed=seed)
        r = np.random.default_rng(seed + 3); x = x0 + 4          # 檐下伸出来的椽子头
        while x < x1 - 3: s.box(x, x + 3, yl - .5, yl + 2.4, z0 - oz + 1, z0 + 1, OAK.new(tex=None, L=.44)); x += r.uniform(10, 15)
        o.yl = yl; return o
    def hiptiles(s, p, q, seed=0, w=4.2):
        p, q = np.array(p, float) + A3(1.8, 3.3, -6), np.array(q, float) + A3(1.8, 2.8, -6); n = max(3, round(np.linalg.norm(q - p) / 9)); r = np.random.default_rng(seed)
        for i in range(n): a, c = p + (q - p) * i / n, p + (q - p) * (i + 1) / n; s.stay(a, c + (q - p) / n * .06, w + r.uniform(-.3, .5), [T_OLD, T_OLD, T_BUFF, T_BURN, T_NEW][r.integers(0, 5)].new(tex=lambda u, v, s_: .5 * (v > .3) - .6 * (v < -1)))
    def rope(s, pts, sag=4, w=1.25, m=None):            # 绳子：一根连着的弧
        m = m or Mat(.50, .04, 62, 0)
        for a, b in zip(pts, pts[1:]):
            a, b = np.array(a, float), np.array(b, float); n = max(3, int(np.linalg.norm(b - a) / 4)); Q = [a + (b - a) * t - A3(0, sag * 4 * t * (1 - t), 0) for t in np.linspace(0, 1, n + 1)]
            for p, q in zip(Q, Q[1:]): s.quad([p, q, q + A3(0, w, 0), p + A3(0, w, 0)], m, (0, 0, -1), cull=False, cast=False)
    def mudwall(s, x0, z0, z1, prof, m=None, seed=0):     # 土院墙：墙头高高低低，塌过的地方圆钝；prof = [(离左端多远, 高)...]
        m = m or EARTH.new(L=.60, tex=t_earth); X = np.arange(0, prof[-1][0] + 2.9, 3.); X[-1] = prof[-1][0]; Hh = np.interp(X, *zip(*prof)) + 1.1 * wave(X, 8, seed + 3); w = X[-1]; top = EARTH.new(L=.65, tex=None, amp=.8, cell=(7, 4))
        s.add(Face((x0, 0, z0), (1, 0, 0), (0, 1, 0), [(0, 0), (w, 0)] + [(a, h) for a, h in zip(X[::-1], Hh[::-1])], m, (0, 0, -1))); s.add(Face((x0 + w, 0, z0), (0, 0, 1), (0, 1, 0), [(0, 0), (z1 - z0, 0), (z1 - z0, Hh[-1]), (0, Hh[-1])], m, (1, 0, 0)))
        for i in range(len(X) - 1): s.quad([(x0 + X[i], Hh[i], z0), (x0 + X[i + 1], Hh[i + 1], z0), (x0 + X[i + 1], Hh[i + 1], z1), (x0 + X[i], Hh[i], z1)], top, (0, 1, 0), cull=False).seed = seed + 9
    def stay(s, p, q, w=1.7, m=None):                   # 斜着的一根绳或撑杆，宽度按垂直方向算，不会断成点
        p, q = np.array(p, float), np.array(q, float); a, c = np.array(s.scr(p)), np.array(s.scr(q)); d = c - a; n = np.array([d[1], -d[0]]) / np.linalg.norm(d) * w / 2; o = A3(n[0], -n[1], 0); s.quad([p - o, q - o, q + o, p + o], m or Mat(.50, .04, 62, 0), (0, 0, -1), U=(1, 0, 0), cull=False, cast=m is None or m.L < .5)
    def tuft(s, x, y, z, h=7, seed=0): s.sprite(x, y, z, tuft(h, seed), cast=False)

# ================================================================ 小画板：逐个形体往上盖；明暗按同一个太阳
class Pad:
    def __init__(s, w, h): s.w, s.h = w, h; s.Y, s.X = np.mgrid[0:h, 0:w]; s.X = s.X + .5; s.Y = h - s.Y - .5; s.I = np.full((h, w), -1); s.K = np.zeros((h, w)); s.M = []
    def mat(s, m):
        for i, q in enumerate(s.M):
            if q is m: return i
        s.M.append(m); return len(s.M) - 1
    def put(s, z, m, k=0.): z = np.broadcast_to(z, s.I.shape); s.I[z] = s.mat(m); s.K[z] = np.broadcast_to(k, s.I.shape)[z]
    def dark(s, z, k): z = np.broadcast_to(z, s.I.shape) & (s.I >= 0); s.K[z] += np.broadcast_to(k, s.I.shape)[z]
    def poly(s, pts, m, k=0.):
        c = np.zeros(s.I.shape, bool); n = len(pts)
        for i in range(n):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
            if y0 != y1: c ^= ((y0 > s.Y) != (y1 > s.Y)) & (s.X < (x1 - x0) * (s.Y - y0) / (y1 - y0) + x0)
        s.put(c, m, k); return c
    def bar(s, x0, y0, x1, y1, w, m, k=0., seed=0):      # 一根棍子：上/左边亮，下/右边暗
        d = np.array([x1 - x0, y1 - y0], float); ln = np.linalg.norm(d); d /= ln; a = (s.X - x0) * d[0] + (s.Y - y0) * d[1]; b = -(s.X - x0) * d[1] + (s.Y - y0) * d[0]; b = b if d[0] >= 0 else -b
        if abs(d[0]) < .4: b = np.where(True, -(s.X - (x0 + a * d[0])), 0)
        z = (a > -.3) & (a < ln + .3) & (np.abs(b) <= w / 2); s.put(z, m, k + 1.1 * (b > w / 2 - 1.1) - 1.1 * (b < -w / 2 + 1.1) + .4 * wave(a, 7, seed + 3)); return z
    def lathe(s, cx, y0, prof, m, open_=True, dk=0., seed=0, amp=.55, paint=None, inner=None, sq=1.):
        """车出来的罐子：prof = [(高, 半径)...]。按圆柱面受光，口是椭圆，里头暗、右内壁接光。paint(相对高, 角度) -> (mask, Mat, 档)"""
        H = prof[-1][0]; hs = np.arange(0, H + .01, .34); rs = np.interp(hs, *zip(*prof)); X = s.X - cx; dr = np.gradient(np.convolve(np.pad(rs, 3, 'edge'), np.ones(7) / 7, 'valid'), hs) if len(hs) > 8 else np.gradient(rs, hs)
        for hh, r, d in zip(hs, rs, dr):
            ins = np.abs(X) < r; q = np.sqrt(np.clip(r * r - X * X, 0, None)); yy = y0 + hh - KZ * q * sq; z = ins & (np.abs(s.Y - yy) < .62)
            if not z.any(): continue
            nx = X / max(r, .1); nz = -np.sqrt(np.clip(1 - nx * nx, 0, 1)); ny = np.clip(-d, -1.6, 1.6); nn = np.sqrt(1 + ny * ny); lam = (nx * L[0] + ny * L[1] + nz * L[2]) / nn; th = np.arcsin(np.clip(nx, -1, 1)); k = 6.4 * (np.maximum(lam, 0) - .55) - .9 * (lam < .06) + .9 * (nx > .86) + amp * fnoise(th * 9 + 50, np.full_like(X, hh), 5, 6, seed) + dk
            s.put(z, m, k)
            if paint is not None:
                for mk, M2, dd in paint(hh, th, hh / H): s.put(z & mk, M2, k + dd)
        if open_:
            r = rs[-1]; nx = X / r; yt = y0 + H; s.put((np.abs(X) < r + .4) & (np.abs(s.Y - yt + .5) < 1.), m, 1.7 - 2.3 * (nx > .35) - 1. * (nx > .8) + dk); s.dark((np.abs(X) < r - .5) & (np.abs(s.Y - yt + 2.) < .5), -1.3)
        return s
    def spr(s): return dict(mat=s.M or [CLAY], i=s.I, k=s.K, w=s.w, h=s.h)
def prop_png(spr, base=.45):                           # 单独一件：透明底、边缘完整，另给一张落在地上的影子
    I, K, M = spr['i'], spr['k'], spr['mat']; h, w = I.shape; k = np.clip(np.round(K + base), -6, 5).astype(int); im = np.zeros((h, w, 4), np.uint8)
    for j, m in enumerate(M):
        for q in np.unique(k[I == j]): im[(I == j) & (k == q)] = (*color(m, q, 0), 255)
    ys, xs = np.nonzero(I >= 0); x0, x1, y0 = xs.min(), xs.max() + 1, ys.min(); im = im[y0:, x0:x1]; return Image.fromarray(im), shadow(im), int((spr['w'] / 2) - x0)
def clean(m, gap=5, run=5):                            # 影子里的细缝补上、碎条抹掉：地面压得很扁，不补就是一道道虚线
    m = m.copy()
    for lim, val in ((gap, False), (run, True)):
        for y in range(m.shape[0]):
            r = m[y]; e = np.flatnonzero(np.diff(np.concatenate([[-1], r.astype(int), [-1]]))); 
            for a, b in zip(e, e[1:]):
                if r[a] == val and b - a < lim and (val or (a > 0 and b < len(r))): m[y, a:b] = not val
    p = np.pad(m, 1); n = sum(np.roll(np.roll(p, i, 0), j, 1).astype(int) for i in (-1, 0, 1) for j in (-1, 0, 1))[1:-1, 1:-1]; return np.where(m, n >= 3, n >= 6)
def shadow(im):                                        # 影子：正面看地面只有一条边，影子就是路面上贴着脚往右拖的一条，越远越窄。第 0 行 = 路面第一行
    H, W = im.shape[:2]; a = im[..., 3] > 0; fx = np.nonzero(a[-min(5, H):].any(0))[0]; f0, f1 = fx.min(), fx.max() + 1; ex = int(min(H * .5, 26)); sh = np.zeros((4, W + ex + 2, 4), np.uint8)
    for y in range(4): x1 = int(f1 + ex * (1, .82, .5, .2)[y]); sh[y, max(0, f0 - 1 + y):x1] = (*from_lch(.36, .062, 352)[:3], (128, 112, 84, 52)[y])
    return Image.fromarray(sh)

# ================================================================ 小物件（全是手工陶、木、麻）
P_JAR = [(0, .52), (.10, .66), (.36, .97), (.56, 1.), (.74, .84), (.87, .56), (.93, .52), (1, .62)]; P_VAT = [(0, .64), (.2, .82), (.62, 1.), (.88, .97), (.94, .92), (1, 1.)]; P_BOWL = [(0, .40), (.15, .46), (.5, .80), (1, 1.)]; P_JUG = [(0, .62), (.25, .95), (.5, 1.), (.7, .62), (.86, .40), (1, .52)]; P_POT = [(0, .58), (.3, .94), (.6, 1.), (.85, .80), (.92, .76), (1, .88)]; P_PLATE = [(0, .5), (1, 1.)]
def pr(p, r, h): return [(a * h, b * r) for a, b in p]
def band(lo, hi, m, dk=0., th0=-9, th1=9, wob=0.): return lambda y, t, q: [((q > lo + wob * np.sin(t * 5)) & (q < hi + wob * np.sin(t * 5 + 1)) & (t > th0) & (t < th1), m, dk)]
def drip(m, q0=.55, s=1, dk=0.): return lambda y, t, q: [(q > q0 - .28 * (wave(t * 6 + 30, 1.3, s) + .25), m, dk)]      # 釉水、泥浆从口往下挂
def jar(r=9, h=24, m=CLAY, prof=P_JAR, paint=None, seed=0, ears=False, **k):
    p = Pad(int(2 * r + 8), int(h + r * KZ + 5)); cx = p.w / 2; p.lathe(cx, .4, pr(prof, r, h), m, seed=seed, paint=paint, **k)
    if ears:
        for sg in (-1, 1): e = np.hypot((p.X - cx - sg * r * .86) / 3., (p.Y - h * .74) / 3.6); p.put((e < 1) & (e > .42) & (sg * (p.X - cx) > r * .72), m, .8 if sg < 0 else -1.6)
    return p.spr()
def tuft(h=7, seed=0, m=GRASS):
    r = np.random.default_rng(seed + 9); p = Pad(h * 2 + 6, h + 2); c = p.w / 2
    for i in range(int(h * .8) + 3): a = r.uniform(-1, 1); t = np.clip(p.Y / (h * r.uniform(.55, 1)), 0, 9); p.put((t < 1) & (np.abs(p.X - c - a * h * (.28 + .7 * t ** 1.6)) < .95 * (1 - t * .55)), m, .9 - 1.6 * (a > .2) - .8 * (t < .3) + r.uniform(-.5, .5))
    return p.spr()
def cloth(p, x0, x1, y1, ln, m, seed=0, stripe=None, taper=0., sag=1.5, hem=None):      # 搭着、晾着的布：竖褶、下摆不齐
    x = p.X; t = (x - x0) / (x1 - x0); top = y1 - sag * 4 * t * (1 - t); bot = y1 - ln + 1.6 * wave(x, 6, seed) ; b = (p.Y <= top) & (p.Y > bot) & (x > x0 + taper * (y1 - p.Y)) & (x < x1 - taper * (y1 - p.Y) + .8 * wave(p.Y, 7, seed + 1)); fold = wave(x + .16 * (y1 - p.Y), 5.2, seed + 2)
    k = 1.25 * fold - .9 * (t > .86) + .8 * (t < .1) - .5 * (p.Y > top - 1.2); p.put(b, m, np.round(k * 1.2) / 1.2)
    if stripe is not None:
        M, a, w = stripe; q = np.mod(top - p.Y, a) < w; p.put(b & q, M, k)
    if hem is not None: p.put(b & (p.Y < bot + 2.4), hem, k)
def tiles_stack(n=5, rows=4, seed=0, new=.5, w=9.5):    # 码好的瓦：一摞一摞扣着，每摞高矮不一（一片一片画成弯口会像一堆小脸，别那么画）
    r = np.random.default_rng(seed + 3); top = rows * 2; p = Pad(int(n * w) + 14, top * 3 + 14)
    for i in r.permutation(n):
        k = max(2, top + int(r.integers(-2, 2)) - (rows > 2) * 2 * (i in (0, n - 1)) * int(r.integers(0, 2))); ms = [T_NEW] * 2 if r.uniform() < new else [T_OLD, [T_BUFF, T_BURN, T_NEW][r.integers(0, 3)]]
        tilepile(p, 7 + (i + .5) * w + r.uniform(-.5, .5), 1, k, ms, w + .6, int(seed * 31 + i))
    return p.spr()
def basket(r=12, h=18, seed=0, fill=None, m=TWIG):       # 编的筐：一圈圈的篾，错着压；fill 往里堆东西
    p = Pad(int(2 * r + 10), int(h + r * KZ + 14)); cx = p.w / 2; y0 = r * KZ + .4
    def wv(y, t, q): a = np.floor(y / 2.6); b = np.floor((t + 9) * 3.1 + (a % 2) * .5); return [(np.mod((t + 9) * 3.1 + (a % 2) * .5, 1) < .32, m, -.9), ((q > .9), m, .7)]
    p.lathe(cx, y0, pr([(0, .74), (.5, .92), (1, 1.)], r, h), m, seed=seed, paint=wv, amp=.3)
    if fill: fill(p, cx, y0 + h, r)
    return p.spr()
def rack(seed=1, w=62, h=56, shelves_=(14, 32), kinds=None):      # 晾坯架：木架子，板上一排没烧的湿坯，下层干了发白，上层还深
    p = Pad(w + 16, h + 22); r = np.random.default_rng(seed); A, B = 5, 5 + w; leg = OAK.new(tex=None)
    for n, y in enumerate((*shelves_, h - 5)):
        p.put((p.X > A - 2) & (p.X < B + 2) & (p.Y > y - 1.4) & (p.Y <= y + 1.8), OLDW.new(tex=None), .2 + .6 * wave(p.X, 9, n) + 1. * (p.Y > y + .8) - .9 * (p.Y < y - .4))
        x = A + 5; m = (BISQ, CLAY.new(L=.63, C=.078), WET)[n] if n < 3 else WET
        while x < B - 3:
            q = r.integers(0, 4); rr = r.uniform(4.2, 6.4); top = ((*shelves_, h - 5, h + 20)[n + 1] - y - 7); hh = min(top, [r.uniform(9, 13), r.uniform(6, 8), r.uniform(4, 5.4), r.uniform(10, 13)][q]); rr = rr * (1.15 if q == 2 else 1); 
            if x + rr * 2 > B + 1: break
            p.dark((np.abs(p.X - x - rr - 1) < rr + 1.) & (np.abs(p.Y - y - 1.3) < .6), -1.4); p.lathe(x + rr, y + 1.9, pr((P_JAR, P_POT, P_BOWL, P_JUG)[q], rr, hh), m, seed=n * 7 + int(x), amp=.3); x += rr * 2 + r.uniform(.8, 3.4)
    for x in (A, B - 2): p.bar(x, 0, x, h - 5, 3.2, leg, .2)
    p.put((p.X > A) & (p.X < B) & (np.abs(p.Y - 4.5) < 1.1), leg, -.4); return p.spr()
def tilepile(p, cx, y, n, m_, w=9.5, seed=0):           # 一摞扣着的瓦：一片套一片，从正面看是一叠弯弯的拱
    r = np.random.default_rng(seed); p.put((np.abs(p.X - cx) < w / 2) & (p.Y > y - 1) & (p.Y < y + n * 3. - 2), m_[0], .3 - 1.8 * np.clip((p.X - cx) / (w / 2), 0, 1))
    for i in range(n):
        m = m_[r.integers(0, len(m_))]; o = cx + (r.integers(0, 3) - 1) * .5; yy = y + i * 3.; e = yy + w * .40 * np.sqrt(np.clip(1 - ((p.X - o) / (w / 2)) ** 2, 0, 1)); z = (np.abs(p.X - o) < w / 2) & (p.Y < e) & (p.Y > e - 3.); p.put(z, m, 1.2 - 2.4 * np.clip((p.X - o) / (w / 2), 0, 1) - .9 * (p.Y < e - 2.)); 
        if i == 0: p.put((np.abs(p.X - o) < w / 2 - 1.5) & (p.Y <= e - 3.) & (p.Y > yy - 2), m, -2.4)
def tree(h=84, seed=0, m=Mat(.565, .058, 118, 0), bark=Mat(.52, .040, 50, 0)):      # 院里的小树：干歪着长，几团叶子前后叠，左上受光，缝里漏天
    r = np.random.default_rng(seed); p = Pad(int(h * .95), h + 4); c = p.w * .46; k = [(c, 0), (c + 3, h * .22), (c - 2, h * .42), (c + 1, h * .60)]
    for (a, b), w in zip(zip(k, k[1:]), (6.5, 5, 4)): p.bar(*a, *b, w, bark, 0., seed)
    for tx, ty, w in ((c - h * .27, h * .66, 2.6), (c + h * .25, h * .62, 2.8), (c + h * .05, h * .82, 2.6)): p.bar(k[2][0], k[2][1], tx, ty, w, bark, -.3)
    for bx, by, rx, ry in ((.16, .66, .17, .11), (-.24, .62, .19, .12), (.30, .62, .16, .10), (-.05, .70, .20, .13), (.10, .86, .19, .12), (-.16, .80, .17, .11), (.24, .76, .15, .09)):
        cx, cy, rx, ry = c + bx * h, by * h, rx * h, ry * h; dx, dy = (p.X - cx) / rx, (p.Y - cy) / ry; n = .24 * bnoise(p.X, p.Y, 4.5, 4, seed + int(cx)) + .07 * bnoise(p.X, p.Y, 2.4, 2.2, seed + int(cy)); q = np.hypot(dx, dy) + n * 1.2; z = q < 1; p.dark((np.hypot((p.X - cx - 1) / rx, (p.Y - cy + 3) / ry) + n < 1.05) & ~z, -1.)
        p.put(z, m, np.round(1.9 * (-dx * .55 + dy * .75) + 2.4 * n - .1))
    a = np.pad(p.I >= 0, 1); p.I[sum(np.roll(np.roll(a, i, 0), j, 1).astype(int) for i in (-1, 0, 1) for j in (-1, 0, 1))[1:-1, 1:-1] < 4] = -1; return p.spr()
def tilecat(m=T_BURN, seed=0):                            # 屋脊上的瓦猫：烧瓦剩的泥捏的，张着大嘴，尾巴翘着
    R = ['.E....E.......', '.EE..EE.....T.', '.HHHHHH.....TT', 'HHHHHHHH.....T', 'HWKHHWKH....TT', 'HHHHHHHHH..TT.', 'HMMMMMHHHHHT..', 'HMRRRMHHHHHH..', '.HMMMHHHHHHH..', '..HHHHHHHHHH..', '..HHHDHHHDHH..', '..HD.HD.HHDD..', '.PPPPPPPPPPPP.']
    return {**pic(R, dict(E=(m, .6), H=(m, .9), T=(m, .2), W=(Mat(.80, .05, 80, 0), 0), K=(DARK, 0), M=(m, -1.8), R=(Mat(.55, .11, 25, 0), 0), D=(m, -1.4), P=(T_OLD, -.3))), 'w': 14, 'h': 13}
def ladder(h=80, w=15, lean=9, seed=0, m=OAK):
    p = Pad(w + abs(int(lean)) + 8, h + 4); q = m.new(tex=None); f = lambda y: lean * y / h; r = np.random.default_rng(seed)
    y = 7.
    while y < h - 4: p.bar(3 + f(y), y, 3 + w + f(y), y + r.uniform(-.8, .8), 2.2, q, .3); y += r.uniform(9.2, 11)
    for a in (3, 3 + w): p.bar(a, 0, a + lean, h + (a > 5) * 2, 2.8, q, 0.)
    return p.spr()
