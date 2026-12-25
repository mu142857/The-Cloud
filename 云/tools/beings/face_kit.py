"""偷窃界面半身像的画法（12-25）。跟街上小人的 kit 不是一套：这里一格 300×152，先把每一块鼓起来（高低），
再照右边靠后的低太阳算明暗、分成一档一档，所以鳞片、皱褶、壳纹都是同一个光照出来的。不描黑边，没有半透明。
点先绕脖子转再画，歪头每一档都是重新画的，不是把图拧歪。只用 numpy、scipy、PIL。"""
import sys, numpy as np; from pathlib import Path; from PIL import Image, ImageDraw
from scipy import ndimage as nd; from scipy.sparse import coo_matrix; from scipy.sparse.linalg import spsolve; from scipy.spatial import cKDTree
sys.dont_write_bytecode = True
from kit import ramp
W, H, NECK = 300, 152, (157, 116); SUN = np.array([.70, -.52, .49]); SUN /= np.linalg.norm(SUN); BACK = np.array([-.75, .15, .64])
rgb = lambda c: tuple(int(c[i:i+2], 16) for i in (1, 3, 5)) if isinstance(c, str) else tuple(c)
def P(q):                                                                                                      # 'x,y x,y! …'，! = 尖角
    if not isinstance(q, str): return [tuple(p) for p in q]
    return [tuple(map(float, p.rstrip('!').split(','))) for p in q.split() for _ in range(3 if p.endswith('!') else 1)]
def curve(q, closed=True, n=10):
    q = np.array(P(q)); m = len(q); o = []
    for i in range(m if closed else m-1):
        g = (lambda k: q[k % m]) if closed else (lambda k: q[max(0, min(m-1, k))]); a, b, c, d = g(i-1), g(i), g(i+1), g(i+2); t = np.linspace(0, 1, n, endpoint=False)[:, None]
        o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.vstack(o+([] if closed else [q[-1:]]))
class Cv:
    def __init__(s, w=W, h=H, dx=0, dy=0, deg=0., scale=1., org=(0, 0)):
        s.w, s.h, s.dx, s.dy, s.t = w, h, dx, dy, np.radians(deg); s.rid = np.full((h, w), -1); s.idx = np.zeros((h, w), int); s.R = []; Y, X = np.mgrid[0:h, 0:w].astype(float); X, Y = X-dx-NECK[0], Y-dy-NECK[1]; c, n = np.cos(s.t), np.sin(s.t)
        s.U, s.V = X*c+Y*n+NECK[0], -X*n+Y*c+NECK[1]                                                                 # 每个像素在没歪头时的位置：纹理跟着头走
    def to(s, q): q = np.asarray(q, float); c, n = np.cos(s.t), np.sin(s.t); x, y = q[..., 0]-NECK[0], q[..., 1]-NECK[1]; return np.stack([NECK[0]+x*c-y*n+s.dx, NECK[1]+x*n+y*c+s.dy], -1)
    def mask(s, q, smooth=True):
        q = s.to(curve(q) if smooth else P(q)); k = 4; m = Image.new('L', (s.w*k, s.h*k)); ImageDraw.Draw(m).polygon([(float(x*k+k/2), float(y*k+k/2)) for x, y in q], fill=1); a = np.array(m); return a.reshape(s.h, k, s.w, k).sum((1, 3)) >= 8
    def rix(s, R):
        R = [rgb(c) for c in R]
        if R not in s.R: s.R.append(R)
        return s.R.index(R)
    def puff(s, m, k=1., soft=1.):                                                                             # 把一块平的鼓起来：四周是零，中间最高
        o = np.zeros(m.shape); n = int(m.sum())
        if not n: return o
        ix = -np.ones(m.shape, int); ix[m] = np.arange(n); y, x = np.nonzero(m); r, c, v = [np.arange(n)], [np.arange(n)], [np.full(n, 4.)]
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            yy, xx = y+a, x+b; ok = (yy >= 0) & (yy < s.h) & (xx >= 0) & (xx < s.w); j = np.full(n, -1); j[ok] = ix[yy[ok], xx[ok]]; j[~ok] = np.nonzero(~ok)[0]; g = j >= 0; r.append(np.nonzero(g)[0]); c.append(j[g]); v.append(np.full(g.sum(), -1.))      # 出了画面的边当成还在往外长
        o[m] = np.sqrt(np.maximum(0, spsolve(coo_matrix((np.concatenate(v), (np.concatenate(r), np.concatenate(c))), (n, n)).tocsr(), np.full(n, 4.)))); return nd.gaussian_filter(o, soft)*k
    def tube(s, q, k=1.):                                                                                      # 一截肉：点是 (x, y, 粗细)，返回 (形状, 高低)
        q = curve(q, False, 14); z = np.full((s.h, s.w), -1.); xy = s.to(q[:, :2])
        for (x, y), r in zip(xy, q[:, 2]):
            x0, x1, y0, y1 = max(0, int(x-r-1)), min(s.w, int(x+r+2)), max(0, int(y-r-1)), min(s.h, int(y+r+2))
            if x1 <= x0 or y1 <= y0: continue
            Y, X = np.mgrid[y0:y1, x0:x1]; z[y0:y1, x0:x1] = np.maximum(z[y0:y1, x0:x1], r*r-(X-x)**2-(Y-y)**2)
        m = z > 0; return m, nd.gaussian_filter(np.sqrt(np.maximum(z, 0)), .8)*k
    def far(s, q, closed=False, n=12):                                                                               # 每个像素离一条线多远（没歪头时的位置）
        q = curve(q, closed, n); return cKDTree(q).query(np.stack([s.U, s.V], -1).reshape(-1, 2))[0].reshape(s.h, s.w)
    def groove(s, q, w=1.6, d=1.6, closed=False, n=12): return -d*np.exp(-(s.far(q, closed, n)/w)**2)       # 长褶子 n 要大，不然断成一粒一粒
    def scales(s, size, amp, seed=1, sx=1., sy=1., flow=None):                                              # 鳞：一片一片小鼓包，大小不齐
        r = np.random.default_rng(seed); n = int(s.w*s.h/size**2*1.9); X = r.uniform(-60, s.w+60, n*2); Y = r.uniform(-60, s.h+60, n*2); g = []; 
        gx, gy = np.arange(-60, s.w+60, size*sx), np.arange(-60, s.h+60, size*sy)
        for j, y in enumerate(gy): g += [(x+(j % 2)*size*sx/2+r.uniform(-.26, .26)*size*sx, y+r.uniform(-.24, .24)*size*sy) for x in gx]
        g = np.array(g); uv = np.stack([s.U, s.V], -1) if flow is None else flow(s.U, s.V); d, i = cKDTree(g/[sx, sy]).query((uv/[sx, sy]).reshape(-1, 2), 2); e = (d[:, 1]-d[:, 0])/size; t = r.uniform(-1, 1, len(g))[i[:, 0]]; s.cell = g[i[:, 0]].reshape(s.h, s.w, 2); s.gap = np.clip(1-e.reshape(s.h, s.w)/.17, 0, 1); return (amp*np.minimum(1, e*2.2)**.7).reshape(s.h, s.w), t.reshape(s.h, s.w)
    def noise(s, sx, sy, seed): r = np.random.default_rng(seed); g = r.uniform(-1, 1, (160, 160)); return nd.map_coordinates(g, [(s.V/sy+40) % 150, (s.U/sx+40) % 150], order=3)
    def paint(s, m, z, R, amb=.20, key=.84, tone=0., rim=None, edge=0, shade=(-1, 1, 1), clip=None, fill=.16):
        """m 形状，z 高低，R 颜色从暗到亮。tone 是整体或逐点加的档数。shade=(往哪边, 几档) 落在底下的影子"""
        full = m; m = m if clip is None else m & clip
        gy, gx = np.gradient(z); L = 1/np.sqrt(gx*gx+gy*gy+1); n = lambda d: np.maximum(0, (-gx*d[0]-gy*d[1]+d[2])*L); t = amb+key*n(SUN)+fill*n(BACK)
        k = np.clip(np.floor(t*len(R)+tone-.35), 0, len(R)-1).astype(int)
        if shade:
            ox, oy, a = shade
            for j in range(1, 3): q = nd.shift(m, (oy*j, ox*j), order=0) & ~m & (s.rid >= 0); s.idx[q] = np.maximum(0, s.idx[q]-(a if j == 1 else a-1 if a > 1 else 0))
        was = nd.shift(s.rid, (2, -2), order=0, cval=-1) == s.rix(R)                                            # 挨着自己的肉：不勾亮边，只亮一档
        s.rid[m] = s.rix(R); s.idx[m] = k[m]; s.clean(m)
        if edge: q = m & ~nd.binary_erosion(m, border_value=1); q &= (n(np.array([-.8, .5, 0])) > .3); s.idx[q] = np.maximum(0, s.idx[q]-edge)
        if rim is not None: s.rim(full, rim, clip=clip, was=was, own=R)
        return m
    def clean(s, m):                                                                                             # 孤零零一个像素的并进旁边
        for _ in range(2):
            i = s.idx; same = sum(((np.roll(i, d, a) == i) & (np.roll(s.rid, d, a) == s.rid)) for d, a in ((1, 0), (-1, 0), (1, 1), (-1, 1))); q = m & (same == 0); s.idx = np.where(q, nd.median_filter(i, 3), i)
    def rim(s, m, R, w=1, ang=(.86, -.5), lim=.35, clip=None, was=None, own=None):                                                          # 太阳在右后头：右沿、上沿一道亮边，连着的
        f = nd.gaussian_filter(m.astype(float), 2.2); gy, gx = np.gradient(-f); l = np.hypot(gx, gy)+1e-6; d = (gx*ang[0]+gy*ang[1])/l; e = nd.distance_transform_edt(np.pad(m, 1, mode='edge'))[1:-1, 1:-1]; q = m & (e <= w+.2) & (d > lim); q = q if clip is None else q & clip; o = q & was if was is not None else q & False; q = q & ~o; s.idx[o] = np.minimum(len(own)-1, s.idx[o]+1) if own is not None else s.idx[o]; s.rid[q] = s.rix(R); s.idx[q] = np.clip((d[q]-lim)/(1-lim)*len(R)*1.25, 0, len(R)-1).astype(int)
    def cut(s, m): s.rid[m] = -1
    def add(s, m, d): m = m & (s.rid >= 0); s.idx[m] = np.clip(s.idx[m]+(d if np.isscalar(d) else d[m]), 0, [len(s.R[r])-1 for r in s.rid[m]])
    def flat(s, m, c): s.rid[m] = s.rix([c]); s.idx[m] = 0
    def line(s, q, c, clip=None, smooth=True):
        q = s.to(curve(q, False) if smooth and len(P(q)) > 2 else P(q)); im = Image.new('1', (s.w, s.h)); ImageDraw.Draw(im).line([(round(float(x)), round(float(y))) for x, y in q], fill=1); m = np.array(im); m = m if clip is None else m & clip
        if isinstance(c, int): s.add(m, c)
        else: s.flat(m, c)
    def out(s):
        o = np.zeros((s.h, s.w, 4), np.uint8)
        for r, R in enumerate(s.R): m = s.rid == r; o[m, :3] = np.array(R)[np.clip(s.idx[m], 0, len(R)-1)]; o[m, 3] = 255
        return Image.fromarray(o)
