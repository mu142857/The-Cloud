"""浮雕板：一张和场景一样大的高度图，凸多少、是什么材料，画完统一打光。崖、台阶、土层、地窖、竹架都用它画。
颜色、材质、太阳方向全部借 ../渲染器.py 和 ../镇库.py 的（只读），所以和房子是同一套光。
坐标就是区域坐标：x 往右，y 往下，Z 朝着镜头为正。只有凸凹，没有侧面、没有往里退的地。"""
import sys, json, math
from pathlib import Path
HERE_ = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE_.parent))
from 镇库 import *
CLOUD = HERE_.parents[2]; LAND = CLOUD / 'art' / 'sand_town' / '槐树下'; PROPS = LAND / 'props'; PREV = LAND / '_preview'
D_ = json.loads((CLOUD / 'docs' / '砂岩星球' / '槐树下.json').read_text()); GW, GH = D_['size']; NODE = D_['nodes']
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def bumpx(x, a, b, s=12): return sm(a - s, a + s, x) * (1 - sm(b - s, b + s, x))      # 一段里是 1，两头慢慢到 0
def blur(a, r):
    for ax in (0, 1):
        for _ in range(2):
            p = np.pad(a, [(r + 1, r) if i == ax else (0, 0) for i in (0, 1)], 'edge'); c = np.cumsum(p, ax); n = a.shape[ax]
            a = (np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), ax) - np.take(c, np.arange(n), ax)) / (2 * r + 1)
    return a
def shift(a, dx, dy, fill): # 往右下挪 (dx, dy)
    o = np.full_like(a, fill); h, w = a.shape; dx, dy = int(dx), int(dy)
    o[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = a[max(0, -dy):h - max(0, dy), max(0, -dx):w - max(0, dx)]; return o
EMPTY = -60.
def wn(x, y, cu, cv, s): return fnoise(x + cu * .22 * wave(y, cv * 1.7, s + 1), y + cv * .30 * wave(x, cu * 1.3, s + 2), cu, cv, s)      # 切面的格线歪一歪，不然会连成一条横贯的直线
class Relief:
    def __init__(s, x0=0, y0=0, w=GW, h=GH, base=0):
        s.x0, s.y0, s.w, s.h = x0, y0, w, h; s.Y, s.X = np.mgrid[0:h, 0:w].astype(float); s.X += x0 + .5; s.Y += y0 + .5
        s.Z = np.full((h, w), EMPTY); s.I = np.full((h, w), -1); s.K = np.zeros((h, w)); s.M = []; s.occ = np.full((h, w), EMPTY); s.base = base; s.lift = np.zeros((h, w)); s.free = np.zeros((h, w), bool)
    def view(s, xa, ya, xb, yb):                        # 只算这一小块（和大板共用同一份数据），省时间
        i0, i1 = int(np.clip(math.floor(xa - s.x0) - 2, 0, s.w)), int(np.clip(math.ceil(xb - s.x0) + 2, 0, s.w)); j0, j1 = int(np.clip(math.floor(ya - s.y0) - 2, 0, s.h)), int(np.clip(math.ceil(yb - s.y0) + 2, 0, s.h)); v = object.__new__(Relief); v.__dict__.update(s.__dict__); q = (slice(j0, max(j0, j1)), slice(i0, max(i0, i1)))
        for n in ('X', 'Y', 'Z', 'I', 'K', 'occ', 'lift', 'free'): setattr(v, n, getattr(s, n)[q])
        v.x0, v.y0, v.h, v.w = s.x0 + i0, s.y0 + j0, *v.X.shape; return v
    def mi(s, m):
        for i, q in enumerate(s.M):
            if q is m: return i
        s.M.append(m); return len(s.M) - 1
    def put(s, z, m, mat, k=0., over=False):           # 比现在高才盖得住；over=True 直接换掉
        m = np.broadcast_to(m, s.Z.shape); z = np.broadcast_to(z, s.Z.shape); m = m if over else m & (z >= s.Z); s.Z[m] = z[m]; s.I[m] = s.mi(mat); s.K[m] = np.broadcast_to(k, s.Z.shape)[m]; return m
    def stain(s, m, mat=None, k=0.):                   # 只换颜色，不改凸凹
        m = np.broadcast_to(m, s.Z.shape) & (s.I >= 0)
        if mat is not None: s.I[m] = s.mi(mat)
        s.K[m] += np.broadcast_to(k, s.Z.shape)[m]
    def dig(s, m, d, mat=None, k=0.):                  # 挖进去 d
        m = np.broadcast_to(m, s.Z.shape) & (s.I >= 0); s.Z[m] -= np.broadcast_to(d, s.Z.shape)[m]
        if mat is not None: s.I[m] = s.mi(mat); s.K[m] = 0
        s.K[m] += np.broadcast_to(k, s.Z.shape)[m]
    def under(s, x, y, r=0):                           # 这一点附近现在有多高（东西要贴着它放）
        i, j = int(round(x - s.x0)), int(round(y - s.y0)); a = s.Z[max(0, j - r):j + r + 1, max(0, i - r):i + r + 1]; return float(a.max()) if a.size else 0.
    # ---- 形体
    def rod(s, x0, y0, x1, y1, w, mat, z=None, k=0., w1=None, seed=0, wob=.0, flat=.55, grain=True):      # 圆木、竹竿、绳子、陶管
        seed = abs(int(seed)); w1 = w if w1 is None else w1; dx, dy = x1 - x0, y1 - y0; ln = math.hypot(dx, dy); ux, uy = dx / ln, dy / ln; z0 = max(s.under(x0, y0, 1), s.under(x1, y1, 1), -4) if z is None else z; q = max(w, w1) + abs(wob) * 2; s = s.view(min(x0, x1) - q, min(y0, y1) - q, max(x0, x1) + q, max(y0, y1) + q); a = (s.X - x0) * ux + (s.Y - y0) * uy; b = -(s.X - x0) * uy + (s.Y - y0) * ux
        if wob: b = b + wob * wave(a + seed * 7, 19, seed + 3)
        r = (w + (w1 - w) * np.clip(a / ln, 0, 1)) / 2; m = (np.abs(b) <= r) & (a >= -.01) & (a <= ln + .01); h = np.sqrt(np.clip(r * r - b * b, 0, None)) * flat * 2
        kk = k + (.45 * wave(a, 9, seed + 1) * (np.abs(b) < r * .8) if grain else 0); s.put(z0 + h, m, mat, kk); return a, s, m
    def slab(s, x0, y0, x1, y1, d, mat, z=None, k=0., bev=1.2, seed=0, rough=.5):      # 木板、石条：边角磨过，四边倒棱
        seed = abs(int(seed)); z0 = s.under((x0 + x1) / 2, (y0 + y1) / 2, 2) if z is None else z; s = s.view(x0 - 3, y0 - 3, x1 + 3, y1 + 3); e = rough * wave(s.X, 9, seed + 1); f = rough * wave(s.Y, 7, seed + 2)
        q = np.minimum(np.minimum(s.X - x0 + f, x1 - s.X + f), np.minimum(s.Y - y0 + e, y1 - s.Y - e)); c = np.minimum(np.minimum(s.X - x0, x1 - s.X) + np.minimum(s.Y - y0, y1 - s.Y), 9)
        m = (q > 0) & (c > 1.1); s.put(z0 + d - np.clip(bev - q, 0, bev), m, mat, k); return m
    def poly(s, pts, z, mat, k=0., over=False):
        c = np.zeros(s.Z.shape, bool); n = len(pts)
        for i in range(n):
            (x0, y0), (x1, y1) = pts[i], pts[(i + 1) % n]
            if y0 != y1: c ^= ((y0 > s.Y) != (y1 > s.Y)) & (s.X < (x1 - x0) * (s.Y - y0) / (y1 - y0) + x0)
        return s.put(z, c, mat, k, over)
    def dome(s, cx, cy, rx, ry, h, mat, z=None, k=0., seed=0, rough=.0, sq=2.):      # 石头、土块、匣钵底
        seed = abs(int(seed)); z0 = s.under(cx, cy, 1) if z is None else z; s = s.view(cx - rx * 1.5, cy - ry * 1.5, cx + rx * 1.5, cy + ry * 1.5); dx, dy = (s.X - cx) / rx, (s.Y - cy) / ry; q = (np.abs(dx) ** sq + np.abs(dy) ** sq) ** (1 / sq)
        if rough: q = q + rough * bnoise(s.X, s.Y, rx * .6, ry * .6, seed)
        m = q < 1; s.put(z0 + h * np.sqrt(np.clip(1 - q * q, 0, 1)), m, mat, k); return m
    def rope(s, pts, sag=0, w=1.6, mat=None, z=2., k=0.):
        mat = mat or HEMP
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 5)); Q = [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)) for t in np.linspace(0, 1, n + 1)]
            for p, q in zip(Q, Q[1:]): s.rod(*p, *q, w, mat, z, k, grain=False)
    def grass(s, x, y, h=7, n=6, mat=None, seed=0, z=1., lean=0.):      # 一丛草，根在 (x, y)，往上收尖
        seed = abs(int(seed)); r = np.random.default_rng(seed + 9); mat = mat or GR; s = s.view(x - h * 1.6 - n, y - h - 2, x + h * 1.6 + n, y + 2)
        for i in range(n):
            hh = h * r.uniform(.5, 1); a = r.uniform(-1, 1) + lean; x0 = x + r.uniform(-1, 1) * n * .35; t = np.clip((y - s.Y) / hh, 0, 9); m = (s.Y <= y + .5) & (t < 1) & (np.abs(s.X - x0 - a * hh * (.18 + .55 * t ** 1.6)) < 1.05 * (1 - t * .5)); s.put(z + .4 * i / n + 0 * s.X, m, mat, .7 - 1.5 * (a > .25) - .9 * (t < .25) + r.uniform(-.5, .5))
    def hang(s, x, y, h=7, n=5, mat=None, seed=0, z=1.):      # 从崖沿往下耷拉的草
        seed = abs(int(seed)); r = np.random.default_rng(seed + 9); mat = mat or GR; s = s.view(x - n * 2 - 4, y - 2, x + n * 2 + 4, y + h + 2)
        for i in range(n):
            hh = h * r.uniform(.45, 1); a = r.uniform(-1, 1); x0 = x + r.uniform(-1, 1) * n * .5; t = np.clip((s.Y - y) / hh, 0, 9); m = (s.Y >= y - .5) & (t < 1) & (np.abs(s.X - x0 - a * 2.6 * np.sqrt(t)) < 1.05 * (1 - t * .45)); s.put(z + 0 * s.X, m, mat, .8 - 1.3 * (a > .3) - .7 * (t > .6) + r.uniform(-.4, .4))
    # ---- 打光
    def light(s, gain=1., amb=0., T=26, warm=1., ao_r=(4, 11), ao_k=2.4, sunmask=None):
        full = s.I >= 0; Z = np.where(full, s.Z, np.nan); f = np.where(full, s.Z, s.Z[full].min() if full.any() else 0); p = np.pad(f, 1, 'edge'); gx = (p[1:-1, 2:] - p[1:-1, :-2]) / 2; gy = (p[2:, 1:-1] - p[:-2, 1:-1]) / 2      # gy：往下变高
        gx, gy = np.clip(gx, -2.2, 2.2), np.clip(gy, -2.2, 2.2); n = np.sqrt(1 + gx * gx + gy * gy); nl = (gx * .58 + gy * .56 + .59) / n; up = np.maximum(gy, 0) / n
        C = np.maximum(np.where(full, s.Z, EMPTY), s.occ); dark = np.zeros(s.Z.shape, bool)
        for t in range(1, T + 1): dark |= shift(C, round(t * .98), round(t * .95), EMPTY) > f + t + .7
        dark &= ~s.free; sun = np.where(dark, 0, np.maximum(nl, 0))
        if sunmask is not None: sun = sun * sunmask
        ao = sum(np.clip((blur(f, r) - f - .6) / (r * 1.1), 0, 1) for r in ao_r) / len(ao_r); s.dark = sun <= 0; s.ao = ao
        k = 6.2 * (sun - .40) + .45 * up - ao_k * ao; k = np.where(sun > 0, k, k + .75); s.k = (k - 1.18) * gain + 1.18 + amb + s.lift; return s.k
    def paint(s, wfoot=None, hue=5, clean_=.075):       # wfoot：离地面多近就映上多少红光
        img = np.zeros((s.h, s.w, 4), np.uint8); v = s.base - s.Y; hu = np.round(1.3 * fnoise(s.X, s.Y, 61, 43, 77)); w = np.zeros(s.Z.shape) if wfoot is None else np.clip(np.round(wfoot), 0, 3)
        for i, M in enumerate(s.M):
            m = np.nonzero(s.I == i)
            if not len(m[0]): continue
            a, b = s.X[m], v[m]; t = M.tex(a, b, 31 + i * 7) if M.tex else 0.; t, ov = t if isinstance(t, tuple) else (t, []); base = s.k[m] + s.K[m]
            def go(z, M, dk):
                if not z.any(): return
                k = np.clip(np.round(base[z] + dk + M.amp * fnoise(a[z], b[z], *M.cell, 13 + i)), M.lo, M.hi).astype(int); yy, xx = m[0][z], m[1][z]; ww, hh = w[yy, xx].astype(int), hu[yy, xx].astype(int)
                for q in np.unique(np.stack([k, ww, hh], 1), axis=0): c = (k == q[0]) & (ww == q[1]) & (hh == q[2]); img[yy[c], xx[c]] = (*color(M.new(h=M.h + q[2] * hue), q[0], q[1]), 255)
            go(np.ones(len(a), bool), M, np.broadcast_to(t, a.shape))
            for mk, M2, dk in ov: mk = np.broadcast_to(mk, a.shape); go(mk, M2, np.broadcast_to(dk, a.shape)[mk])
        full = img[..., 3] == 255
        if clean_: tmp = despeckle(img.copy(), max_dL=clean_, passes=1)[0]; img[full] = tmp[full]; img[~full] = 0
        return img
GR = Mat(.60, .062, 104, 0); DRYG = Mat(.70, .062, 84, 0); HEMP = Mat(.60, .045, 66, 0); BAMB = Mat(.68, .062, 78, .3, (5, 9)); LOG = Mat(.52, .045, 48, .4, (9, 5)); PLANK = Mat(.60, .036, 60, .5, (16, 4)); ROCKG = Mat(.625, .034, 46, .5, (8, 7))
def occ_rect(s, x0, y0, x1, y1, z): s.occ[(s.X > x0) & (s.X < x1) & (s.Y > y0) & (s.Y < y1)] = np.maximum(s.occ[(s.X > x0) & (s.X < x1) & (s.Y > y0) & (s.Y < y1)], z)
def line_at(pts, x): return np.interp(x, [p[0] for p in pts], [p[1] for p in pts])
def path(a, b): return next(p['points'] for p in D_['paths'] if p['a'] == a and p['b'] == b)
STREET = [[0, 401.9], *path('下街西口', '大台阶脚'), *path('大台阶脚', '瓦匠梯脚'), *path('瓦匠梯脚', '泥场梯口'), *path('泥场梯口', '下街东口'), [1440, 399.3]]
CAVE = [[0, 515.9], *path('水洞口', '泥窖梯脚'), *path('泥窖梯脚', '泥场梯脚'), *path('泥场梯脚', '旧土洞口'), [1440, 514.7]]
def out_png(a, name):
    p = LAND / f'{name}.png'; p.parent.mkdir(parents=True, exist_ok=True); (a if isinstance(a, Image.Image) else Image.fromarray(a)).save(p)

def roofline(x): return line_at(CAVE, x) - 68 + 4.2 * wave(x, 63, 201) + 2.6 * wave(x, 21, 202) + 1.5 * wave(x, 8, 203) + .8 * wave(x, 3, 204) - 4 * bumpx(x, 600, 1160, 40)      # 地窖的顶
SOIL = [Mat(.600, .078, 40, 0), Mat(.555, .078, 37, 0), Mat(.510, .074, 33, 0), Mat(.465, .068, 29, 0)]      # 和 ../拼景.py 的路底下同一组土色
