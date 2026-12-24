"""「槐树下」九栋房子共用的零件（镇库的零件照旧能用，这里只加新的）。
Home：画布固定 = 左右各 12、屋顶尖往上 46，最下面一行是地面，和 cloud_steam/docs/槐树下_换图说明.md 一样，换图不用改位置。
坐标：X 从房子左墙算，Y 是离地多高；屋檐、屋脊、楼板照 docs/砂岩星球/槐树下.json。"""
from 镇库 import *; from oscarkit.palette import srgb_to_oklab, oklab_to_srgb
NT = dict(tex=None); OK_ = OAK.new(**NT); OLD_ = OLDW.new(**NT); Z0, ZB = 22, 58; ROPE = Mat(.60, .040, 66, 0)
INW = Mat(.70, .040, 72, .7, (15, 11), t_lime(.60, 0, 9)); INL = Mat(.645, .054, 56, .7, (13, 9), t_rammed); CUT = ADOBE.new(L=.66, C=.058, h=58, tex=t_brick_adobe, amp=.4); PLANKF = OLDW.new(L=.66, tex=lambda u, v, s: 2.4 - 1.2 * (np.mod(u + 7 * wave(u, 40, 3), 27) < 1))

# ================================================================ 新材质
def vor(u, v, cu, cv, s, jit=.42):                      # 不规则的一块块：返回 编号随机数、另一个随机数、离边多远、块里的位置
    u, v = np.asarray(u, float), np.asarray(v, float); a, b = np.floor(u / cu).astype(int), np.floor(v / cv).astype(int); D = []; Q = []
    for i in (-1, 0, 1):
        for j in (-1, 0, 1): p, q = a + i, b + j; x, y = (p + .5 + jit * (2 * cellrand(p, q, s) - 1)) * cu, (q + .5 + jit * (2 * cellrand(p, q, s + 1) - 1)) * cv; D.append(np.hypot((u - x) / cu, (v - y) / cv)); Q.append((cellrand(p, q, s + 2), cellrand(p, q, s + 3), u - x, v - y))
    D = np.stack(D); o = np.argsort(D, 0); t = lambda n, k: np.take_along_axis(np.stack([q[k] for q in Q]), o[n][None], 0)[0]; d = np.take_along_axis(D, o[:2], 0); return t(0, 0), t(0, 1), (d[1] - d[0]) * min(cu, cv) * .5, t(0, 2), t(0, 3)
def t_rubble(cu=13, cv=9, mix=(), gap=.8):              # 毛石墙：大小不一的石头，缝里抹泥；左上沿亮一点
    def tex(u, v, s):
        r, r2, e, x, y = vor(u, v, cu, cv, s); k = (r - .5) * 1.5 + .7 * ((y - x) > cv * .42) - .7 * ((x - y) > cv * .55); g = e < gap; return np.where(g, -.7, k), [((r2 > 1 - .16 * (i + 1)) & (r2 <= 1 - .16 * i) & ~g, m, k) for i, m in enumerate(mix)]
    return tex
def t_shard(base, mats, th=.55, cu=8, cv=6.4, vmax=30):  # 泥墙里嵌着碎陶片：越往下越密，一片片有厚薄
    def tex(u, v, s):
        d, ov = base(u, v, s); r, r2, e, x, y = vor(u, v, cu, cv, s + 31); on = (spots(u, v, s + 12, 34, 19, th - 1.35 * np.clip(1 - v / vmax, 0, 1))) & (e > 1.05); k = (r - .5) * 1.4 + .8 * ((y - x) > 2.2) - .7 * ((x - y) > 2.6)
        return d, ov + [(on & (r2 >= i / len(mats)) & (r2 < (i + 1) / len(mats)), m, k) for i, m in enumerate(mats)]
    return tex
def t_course(mats, h=4.2):                              # 碎瓦和石片一层层摞起来的墙：层厚不匀，长短不一，缝只深一档
    def tex(u, v, s):
        y = v + 1.1 * wave(u, 26, s) + .8 * wave(v, 13, s + 1); j = np.floor(y / h); f = y - j * h; w = 8 + 9 * cellrand(j, 3, s); x = u + 23 * cellrand(j, 5, s); i = np.floor(x / w); g = x - i * w; r, r2 = cellrand(i, j, s), cellrand(i, j, s + 4)
        k = (r - .5) * 1.7 - .8 * ((f < 1) & (r > .25)) - .7 * ((g < 1) & (r2 > .4)) + .6 * ((f > h - 1.1) & (r2 > .6)); return k, [((r2 >= a) & (r2 < b), m, k) for m, a, b in mats]
    return tex
def t_shingle(row=7, col=8):                            # 平瓦：一排压一排，下沿抹圆，每片深浅差一点；v 往下长
    def tex(u, v, s):
        y = v + .5 * wave(u, 40, s); j = np.floor(y / row); f = y - j * row; x = u + (j % 2) * col / 2 + .8 * cellrand(j, 3, s); i = np.floor(x / col); g = x - i * col - col / 2; r, r2 = cellrand(i, j, s), cellrand(i, j, s + 1); lo = f > row - .2 - 1.6 * (np.abs(g) / (col / 2)) ** 3 * 1.4
        k = (r - .5) * 1.6 - .9 * (lo | (f > row - 1)) * (r2 > .2) + .4 * (f < 1.4) - .5 * (g > col / 2 - 1); return k, [(r > .86, T_BUFF, k - .4), (r < .13, T_BURN, k + .4)]
    return tex
def t_thatch(u, v, s):                                  # 茅草：一束束往下淌
    a = wave(u, 2.6, s + (0)) + .6 * wave(u + .35 * v, 6, s + 1); return .9 * a + .5 * wave(v, 5, s + 2) - .7 * (wave(u, 1.9, s + 3) > .72)
def stain(tex, *fs):                                    # 在一种墙面上再压几块渍：fs = f(u, v, s) -> (哪儿, 档差) 或 (哪儿, 材质, 档差)
    def t(u, v, s):
        d = tex(u, v, s) if tex else 0. * u; ov = []
        if isinstance(d, tuple): d, ov = d[0], list(d[1])
        for f in fs:
            q = f(u, v, s)
            if len(q) == 3: ov.append(q)
            else: d = d + q[1] * q[0]; ov = [(m, M, k + (q[1] * q[0])) for m, M, k in ov]
        return d, ov
    return t
def soot(cx, y0, w, h): return lambda u, v, s: (np.clip(1.15 - ((u - cx) / (w * (1 + .3 * wave(v, 9, s)))) ** 2 - np.clip((y0 + 10 - v) / 10, 0, 2) - np.clip((v - y0 - h) / 14, 0, 2) + .3 * bnoise(u, v, 7, 6, s + 3), 0, 1), -2.1)

# ================================================================ 房子
class Home(Town):
    topm = 46                                           # 屋顶尖往上留多少（槐树下 46；陶瓦镇其余几块 10）
    def __init__(s, id, name, W, WH, RH): super().__init__(id, X=W, Y=WH + RH + 50, Z=80, left=18, right=18, front=4, wob=.5); s.name, s.Wd, s.WH, s.RH, s.see = name, W, WH, RH, []
    def shell_(s, side, inner, FY=0, side2=None, inner2=None, gap=None, t=7, backpeak=0):      # 两边墙头、后墙、楼板
        W, H = s.Wd, s.WH; top = FY - 4 if FY else H
        for x0, x1 in ((0, t), (W - t, W)):
            s.box(x0, x1, 0, top, Z0, ZB, side)
            if FY: s.box(x0, x1, top, H, Z0, ZB, side2 or side)
        lo = s.wallf(0, W, 0, top, ZB, ZB + 6, inner, 0 if FY else backpeak, 0, 0); s.room_wall(lo.F, inner); up = lo
        if FY:
            up = s.wallf(0, W, top, H, ZB, ZB + 6, inner2 or inner, backpeak, 0, 0); s.room_wall(up.F, inner2 or inner)
            for x0, x1 in ((t, gap[0]), (gap[1], W - t)) if gap else ((t, W - t),):
                if x1 - x0 > 1: s.bbox(x0, x1, FY - 1.8, FY, Z0 + 2, ZB, PLANKF, b=.7, sides='t', dk=1.4); s.bbox(x0, x1, FY - 6, FY - 1.8, Z0 + 2.6, ZB, OAK.new(L=.53), b=.9, sides='tb', dk=1.7)
        s.bbox(-1, W + 1, -1, 1.2, Z0 - 3, ZB, Mat(.68, .040, 60, .9, (9, 4)), sides='lrt'); return lo, up
    def froof(s, m, e0=-7, e1=None, r0=0, r1=None, seed=0, eave=True, ridge=T_OLD, dep=.9, verge=True, zf=Z0 - 10, rr=2.6, rup=0):      # 屋脊左右走、一整片朝前的坡。脚踩的两条线：檐 Y=WH，脊 Y=WH+RH
        W, yE, yR = s.Wd, s.WH, s.WH + s.RH; e1 = W + 7 if e1 is None else e1; r1 = W + 7 if r1 is None else r1; zr = zf + s.RH * dep; Y1 = yR - 3.4
        f = s.quad([(r0, Y1, zr - 3), (r1, Y1, zr - 3), (e1, yE - .4, zf), (e0, yE - .4, zf)], m, (0, 1, -1), U=(1, 0, 0)); f.seed = s.seed + 100 + seed; f.uo = (r0 - e0, 0)
        s.quad([(e0, yE - 3, zf + 1), (e1, yE - 3, zf + 1), (e1, yE - 3, ZB + 6), (e0, yE - 3, ZB + 6)], OAK.new(L=.50, **NT), (0, -1, 0)); s.bbox(e0 + 1, e1 - 1, yE - 4.2, yE - .5, zf + 1, zf + 4, OAK.new(L=.52), b=.7)      # 檐底、封檐板
        s.quad([(e0, yE - .4, zf + .3), (r0, yR, zr), (r0, yR, ZB + 6), (e0, yE, ZB + 6)], OK_, (-1, 0, 0), vis=False); s.quad([(e1, yE - .4, zf + .3), (r1, yR, zr), (r1, yR, ZB + 6), (e1, yE, ZB + 6)], OK_, (1, 0, 0), vis=False)
        if eave: s.eave((e0, yE + .6, zf - .3), (e1, yE + .6, zf - .3), s.seed + 100 + seed, m=m.new(**NT))
        else: s.box(e0, e1, yE - 1.6, yE + 1, zf - .8, zf + 1, m.new(tex=lambda u, v, q: -.9 * (np.mod(u + 3 * wave(u, 30, q), 8) < .9)), dk=.4)
        if verge:                                       # 两头压边的一道盖瓦：一截一截顺着坡下来
            g = np.random.default_rng(seed + 8)
            for a, c in ((r0, e0), (r1, e1)):
                n = max(4, round(s.RH / 6)); sg = 1 if a < W / 2 else -1; P = lambda t: (a + (c - a) * t + sg * 2., Y1 + (yE - Y1) * t, zr - 3 + (zf - zr + 3) * t - 1.6)
                for i in range(n): s.stay(P(i / n), P((i + 1.12) / n), 4. + g.uniform(-.2, .5), [ridge, ridge, T_BUFF, T_BURN, T_NEW][g.integers(0, 5)].new(tex=lambda u, v, q, L=np.hypot(s.RH, c - a) / n: 1. * (v < .6) * (v > -1) - 1.1 * (u > L - 1.2), amp=.2))
        if ridge is not None: s.ridge(r0 + 1, r1 - 1, yR - 3.7 + rup, zr - 2, seed=seed, m=ridge, r=rr)
        return f
    def rafters(s, y, z=Z0 - 7, r=2.1, x0=4, x1=None, lo=14, hi=21, seed=0, m=OAK):      # 檐下露出来的圆木头，间距不匀
        g = np.random.default_rng(seed + 3); x = x0; x1 = s.Wd - 3 if x1 is None else x1
        while x < x1: s.beamend(x, y + g.uniform(-.3, .3), z, Z0 + 2, r, m); x += g.uniform(lo, hi)
    def wallp(s, x0, x1, y0, z0, z1, mat, top, bl=3.):      # 顶边随便什么形状的前墙：top=[(离左端多远, 高)...] 从左到右
        o = Obj(); w = x1 - x0; o.r = (x0, x1, y0, y0 + max(v for _, v in top), z0, z1); p = [(0, 0), (w, 0)] + list(top)[::-1]; o.F = s.add(Face((x0, y0, z0), (1, 0, 0), (0, 1, 0), p, mat, (0, 0, -1), holes=[lambda u, v: (u < bl) | (u >= w - bl)])); o.B = s.add(Face((x0, y0, z1), (1, 0, 0), (0, 1, 0), p, mat, (0, 0, 1))); hh = lambda x: float(np.interp(x - x0, *zip(*top)))
        for xa, xb, n in ((x0, x0 + bl, (-1, 0, -1)), (x1, x1 - bl, (1, 0, -1))) if bl else ():
            xm, za, zm = xa + (xb - xa) * .35, z0 + bl, z0 + bl * .35
            for (p0, r0), (p1, r1) in (((xa, za), (xm, zm)), ((xm, zm), (xb, z0))): g = s.quad([(p0, y0, r0), (p1, y0, r1), (p1, y0 + hh(p1), r1), (p0, y0 + hh(p0), r0)], mat, (n[0], 0, -1 if p1 == xb else -.4), U=(p1 - p0, 0, r1 - r0)); g.seed = o.F.seed; g.uo = (p0 - x0, 0)
        return o
    def verge2(s, WH, PK, OV=8, n=10, mats=(T_OLD, T_BUFF, T_OLD, T_BURN), seed=5, board=5, FZ=Z0 - 11, bm=OAK, th=4.6):      # 山墙朝前的顶：正面看到的是封檐板和一片压一片的边瓦
        M = s.Wd / 2; KR = PK / M; Y_ = lambda x: WH + PK - abs(x - M) * KR; tn = math.hypot(1, KR); n_ = (KR, 1 / 1.); g = np.random.default_rng(seed)
        for sg in (-1, 1):
            xe = M + sg * (M + OV); s.quad([(M, Y_(M), FZ + 1.5), (xe, Y_(xe), FZ + 1.5), (xe, Y_(xe), ZB + 8), (M, Y_(M), ZB + 8)], OAK, (sg * KR, 1, 0)); s.quad([(M, Y_(M) - board, FZ), (xe, Y_(xe) - board, FZ), (xe, Y_(xe), FZ), (M, Y_(M), FZ)], bm.new(tex=t_beam), (0, 0, -1), U=(1, -sg * KR, 0))
            s.quad([(M, Y_(M) - 1.2, FZ - .8), (xe, Y_(xe) - 1.2, FZ - .8), (xe, Y_(xe) + .4, FZ - .8), (M, Y_(M) + .4, FZ - .8)], OLD_.new(L=.62), (0, 0, -1), U=(1, -sg * KR, 0))
            for i in range(n):
                t0, t1 = i / n, min((i + 1.2) / n, 1.01); P = lambda t, h: (M + sg * (1 - t) * (M + OV) + sg * h * KR / tn, WH + PK - (1 - t) * (M + OV) * KR + h / tn); m = mats[g.integers(0, len(mats))].new(tex=None, amp=.3); z = FZ - 2.2 + i * .02; dk = g.uniform(-.4, .4); a, b_ = th + g.uniform(-.2, .8), th - 1.6; Q = lambda pts, d, zz=0, c=True: s.quad([(*q, z - zz) for q in pts], m, (0, 0, -1), U=(1, 0, 0), dk=dk + d, cast=c)
                Q([P(t0, -.6), P(t1, -1.2), P(t1, b_), P(t0, a)], 0); Q([P(t0, a - 1.5), P(t1, b_ - 1.4), P(t1, b_), P(t0, a)], 1.5 if sg < 0 else .7, .2, False); Q([P(t0, -.4), P(t0 + .1 / n, -.4), P(t0 + .1 / n, a), P(t0, a)], .4 if sg < 0 else -1.6, .3, False)
        return Y_
    def light(s, x0, x1, y0, y1): s.skies.append((A3((x0 + x1) / 2, (y0 + y1) / 2, Z0), (x1 - x0) * (y1 - y0)))
    def leaf(s, bx, u, v, w, h, m, z=3., split=0, bands=(.14, .72), arch=0):      # 关着的门扇，缩在门洞里：几块竖板加横档；split=中缝在哪
        x, y, z0 = bx.r[0] + u, bx.r[2] + v, bx.r[4] + z
        for a, c in ((0, split), (split + .8, w)) if split else ((0, w),): s.bbox(x + a, x + c, y, y + h, z0, z0 + 2, m, b=.8, sides='lr'); [s.bbox(x + a + .8, x + c - .8, y + q * h, y + q * h + 3.2, z0 - 1.4, z0, m.new(L=m.L - .03, **NT), b=.8) for q in bands]
    # ---- 出图
    def nospeck(s, im):                                 # 墙面、瓦面上孤零零的一个点抹掉（贴片画的东西不动，鸟的眼睛要留着）
        id_ = np.full((s.H + 2, s.W + 2), -1); id_[s.ys + 1, s.xs + 1] = s.id_; flat = np.array([bool(getattr(f.mat, 'flat', False)) for f in s.F] + [True]); Lm = np.pad(im[..., :3].astype(float) @ [.30, .59, .11], 1); C = np.pad(im, ((1, 1), (1, 1), (0, 0))); c = slice(1, -1); N_ = [(slice(0, -2), c), (slice(2, None), c), (c, slice(0, -2)), (c, slice(2, None))]
        nb = np.stack([Lm[q] for q in N_]); same = np.all([id_[q] == id_[c, c] for q in N_], 0) & ~flat[id_[c, c]]; z = same & (np.abs(nb - Lm[c, c]).min(0) > 11) & (np.ptp(nb, 0) < 22) ; o = im.copy(); o[z] = C[N_[2]][z]; return o
    footy = 5                                           # 墙脚的影子多高；0 = 不画
    def under(s, A, la):                                # 檐下和墙脚各压一道影子，让房子从崖上分出来。只压暗，不改墙和瓦的颜色
        im = A.copy(); f = la == 'facade'; H, W = f.shape; base = H - s.D; yy, xx = np.mgrid[0:H, 0:W]; x = xx + .0; sh = (la == 'shell') & (A[..., 3] > 0)
        top = np.where(f.any(0), f.argmax(0), H); has = np.array([top[i] < H and top[i] > 0 and sh[max(0, top[i] - 6):top[i], i].any() for i in range(W)]); d = np.where(has[None, :], yy - top[None, :], 99); up = base - yy - .5
        k = np.zeros(f.shape); k = np.where(d < 9.6 + 1.1 * wave(x, 13, 3) + .5 * wave(x, 5, 7), .06, k); k = np.where(d < 5.6 + .8 * wave(x, 17, 5), .12, k)
        if s.footy: k = np.maximum(k, np.where(up < s.footy + .9 * wave(x, 11, 2) + .5 * wave(x, 4, 9), .055, 0)); k = np.maximum(k, np.where(up < 2.1 + .5 * wave(x, 9, 4), .11, 0))
        m = f & (k > 0) & (A[..., 3] > 0); o = srgb_to_oklab(im[m][:, :3]); L0 = o[:, 0].copy(); o[:, 0] = np.maximum(np.minimum(L0, .33), L0 - k[m] * np.clip((L0 - .30) / .40, .25, 1.15)); o[:, 2] -= .10 * k[m]; im[m, :3] = oklab_to_srgb(o); return im
    def export2(s, extra=()):
        A = s.nospeck(s.lit({'front'})); la = s.laymap(); A = s.under(A, la); B = s.nospeck(s.lit({'front', 'facade'}, cut=True)); lb = s.laymap(); C = s.lit({'shell', 'facade', 'room'}) if any(f.lay == 'front' for f in s.F) else None; base = s.H - s.D
        yy, xx = np.mgrid[0:s.H, 0:s.W]; X, Y = xx + .5 - s.ox, base - yy - .5; op = np.zeros(la.shape, bool)
        for x0, x1, y0, y1 in s.see: op |= (X > x0) & (X < x1) & (Y > y0) & (Y < y1)
        ol = lambda im, m: np.where(m[..., None], im, 0).astype(np.uint8); fac = (la == 'facade') | ((la == 'room') & ~op); lays = dict(屋身=ol(A, la == 'shell'), 室内=ol(B, (lb == 'room') | ((lb == 'shell') & (la != 'shell'))), 前墙=ol(A, fac))
        if C is not None: lays['前景'] = C
        d = OUT / s.id; d.mkdir(exist_ok=True); [q.unlink() for q in d.glob('*.png')]; bx = (s.ox - 12, base - s.WH - s.RH - s.topm, s.ox + s.Wd + 12, base); al = np.max([v[..., 3] for v in lays.values()], 0) > 0; al[bx[1]:bx[3], bx[0]:bx[2]] = False; al[bx[3]:] = False
        if al.any(): y, x = np.nonzero(al); print(s.id, '画出画布了', al.sum(), '格 X', x.min() - s.ox, x.max() - s.ox, 'Y', base - y.max(), base - y.min())
        for n, v in lays.items(): Image.fromarray(v).crop(bx).save(d / f'{n}.png')
        J = dict(id=s.id, name=s.name, w=bx[2] - bx[0], h=bx[3] - bx[1], base=bx[3] - bx[1], x0=12, X=s.Wd, wall=s.WH, roof=s.RH); (d / f'{s.id}.json').write_text(json.dumps(J, ensure_ascii=False, indent=1)); print(s.id, J['w'], J['h'], len(s.F), '面', '×'.join(lays)); return J

# ================================================================ 家具
def bed(b, x0, x1, y, m, stripe=None, z=42, head=17, st=9, thick=9, pil=LINEN, foot=10):
    b.bbox(x0, x0 + 3, y, y + head, z, z + 15, OK_); b.bbox(x1 - 3, x1, y, y + foot, z, z + 15, OK_); b.bbox(x0 + 3, x1 - 3, y + 5, y + 8.4, z + 1, z + 14, OAK); w = x1 - x0 - 6
    p = Pad(int(w) + 4, thick + 8); X = p.X - 2; top = thick + 2.2 * np.exp(-((X - w * .62) / (w * .26)) ** 2) + .7 * wave(X, 6, int(x0)); p.put((X > 9) & (X < w) & (p.Y < top) & (p.Y > .5 + 1.2 * wave(X, 7, 5) * (X > 12)), m, np.round(1.2 * wave(X + p.Y * .4, 5.4, 2) + .9 * (p.Y > top - 2) - .9 * (p.Y < 3)))
    if stripe: p.put((p.I >= 0) & (np.mod(X + .7 * p.Y, st) < st * .3), stripe, .8 * wave(X + p.Y * .4, 5.4, 2) + .8 * (p.Y > top - 2))
    p.put(((X - 5.4) / 5.4) ** 2 + ((p.Y - 7.6) / 3.) ** 2 < 1, pil, 1.2 - 1.6 * (X - 5 > p.Y - 5)); b.sprite((x0 + x1) / 2, y + 6, z - .6, p.spr())
def table(b, x0, x1, y, h=16, z=42, dep=13, m=OLDW, leg=3): b.bbox(x0, x1, y + h - 3, y + h, z, z + dep, m.new(tex=lambda u, v, s: .6 * wave(u, 9, s))); [b.bbox(x, x + leg, y, y + h - 3, z + 1.5, z + 5, OK_) for x in (x0 + 3, x1 - 3 - leg)]
def stool(b, x, y, w=11, h=10, z=40): b.bbox(x, x + w, y + h - 2.6, y + h, z, z + 8, OLD_); [b.bbox(x + a, x + a + 2, y, y + h - 2.6, z + 1, z + 3, OK_, b=.6) for a in (1.4, w - 3.4)]
def shelf(b, x0, x1, y, items, z=ZB - 9, brk=True, gap=1.):      # 搁板和上面的一排罐子：items = [(样子, 半径, 高, 材质, 前面空多少)]
    b.board(x0, x1, y, z, ZB); x = x0 + 2.5
    if brk: [b.bbox(a, a + 2.4, y - 6.5, y - 2.4, z + 2, ZB, OK_, b=.7) for a in (x0 + 5, x1 - 7.4)]
    for i, (P, r, h, m, *g) in enumerate(items): x += g[0] if g else 0; b.sprite(x + r, y, z + 3, jar(r, h, m.new(**NT), P, seed=i + int(x0))); x += 2 * r + gap
def coat(m, w=15, h=24, seed=0, lin=LINEN, open_=True):  # 挂在钩子上的褂子：领子、溜肩、两只垂着的袖子、敞开的前襟
    p = Pad(w + 10, h + 6); c = p.w / 2; X, Y = p.X - c + .25 * wave(p.Y, 7, seed), p.Y; hb = w * .30; sh = h - 2.2 - .55 * np.abs(X)
    body = (np.abs(X) < hb + .05 * (h - Y) + .3 * wave(Y, 6, seed + 1)) & (Y > 2 + .7 * wave(X, 4, seed)) & (Y < sh); ax = np.abs(X) - hb - 1.4 - .045 * (h - 5 - Y); arm = (np.abs(ax) < 1.9 + .2 * wave(Y, 5, seed + 2)) & (Y > h * .30 + 1.2 * (X > 0) + .5 * wave(X, 2, seed)) & (Y < sh)
    p.put(body, m, np.round(1.1 * wave(X + .15 * Y, 3.2, seed + 3) - .8 * (X > hb * .45) + .7 * (Y > sh - 1.4) - .8 * (Y < 4))); p.put(arm, m, np.round(.7 - 1.5 * (X > 0) + .7 * (Y > sh - 1.6) - .9 * (Y < h * .30 + 3))); p.dark((np.abs(np.abs(X) - hb - .05 * (h - Y)) < .6) & (Y < h - 7) & (Y > h * .32) & (p.I >= 0), -1.3)
    if open_: p.dark((np.abs(X + .5 - .06 * (h - Y)) < .55) & body & (Y < h - 5), -1.3); p.put((np.abs(X) < 2.4 - .5 * (h - 1.4 - Y)) & (Y > h - 6) & (Y < h - 1.4) & (Y > h - 6 + 1.6 * np.abs(X)), lin, -.2)
    p.bar(c, h - 2, c + .4, h + 3, 1.2, ROPE); return p
def hang(b, x, y, z, p): b.sprite(x, y, z, p.spr())
def paper(b, x, y, w, h, m=Mat(.80, .030, 80, 0), draw=None, seed=0, z=ZB - 1.2):      # 贴在墙上的一张纸或布：边不直；draw(X, Y) -> [(哪儿, 材质, 档)]
    p = Pad(w + 2, h + 2); X, Y = p.X - 1, p.Y - 1; p.put((X > .2 + .4 * wave(Y, 3, seed)) & (X < w - .2 + .4 * wave(Y, 3, seed + 1)) & (Y > .4 * wave(X, 4, seed)) & (Y < h), m, .4 * wave(X, 4, seed) - .8 * (Y < 1)); on = p.I >= 0
    for z_, M, k in (draw(X, Y) if draw else ()): p.put(z_ & on, M, k)
    b.sprite(x + w / 2, y, z, p.spr())
def plate(b, x, y, z, r, m, m2=None, staple=False):      # 嵌在墙里、挂在墙上的盘子
    p = Pad(int(2 * r) + 4, int(2 * r) + 4); X, Y = p.X - p.w / 2, p.Y - p.h / 2; q = np.hypot(X, Y) / r; p.put(q < 1, m.new(**NT), .9 - 1.6 * (X - Y > r * .5)); p.put(q < .66, (m2 or m).new(**NT), -.7 + 1.3 * (X - Y > r * .3))
    if staple: p.dark((np.abs(X - .5 * Y) < .8) & (q < .95), -1.8); [p.put((np.abs(X - .5 * y_) < 1.8) & (np.abs(Y - y_) < .6), Mat(.64, .012, 260, 0), .8) for y_ in (-r * .4, r * .35)]
    b.sprite(x, y - r - 2, z, p.spr())
def bird(m=Mat(.64, .018, 250, 0), wing=Mat(.76, .012, 230, 0), flip=1, peck=0):      # 鸽子
    p = Pad(14, 11); X = (p.X - 7) * flip + 7; Y = p.Y; p.put(np.hypot((X - 6.4) / 4.4, (Y - 4.6) / 2.7) < 1, m, .8 - 1.5 * (Y < 4)); p.put((X > .6) & (X < 4) & (np.abs(Y - 4.4 + .3 * (X - 4) * -1) < 1.2), m, -.6); p.put(np.hypot((X - 6) / 3, (Y - 5) / 1.5) < 1, wing, .3 - 1. * (X < 5)); hx, hy = (10.6, 3) if peck else (9.8, 8); p.put((np.abs(X - 9.6) < 1.3) & (Y > min(hy, 4)) & (Y < 8), Mat(.60, .050, 160, 0), .2); p.put(np.hypot(X - hx, Y - hy) < 1.8, m, .5); p.put((X > hx + 1.4) & (X < hx + 3) & (np.abs(Y - hy) < .7), Mat(.70, .06, 60, 0), .3); [p.put((np.abs(X - x) < .6) & (Y < 2.4), Mat(.62, .09, 30, 0), 0) for x in (5.6, 7.6)]; return p.spr()
def rock(w, h, m=Mat(.66, .020, 70, 0), seed=0):
    p = Pad(int(w) + 4, int(h) + 3); X, Y = (p.X - p.w / 2) / (w / 2), p.Y / h; p.put((np.abs(X) ** 2.6 + np.clip(Y, 0, 9) ** 2.2 < 1 + .08 * wave(p.X, 3, seed)), m, np.round(1.3 * (Y > .62) - 1.2 * (X > .4) + .4 - .8 * (Y < .25))); return p.spr()
