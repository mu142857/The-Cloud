"""小东西的画法：每件画在一块小浮雕板上（land/浮雕.py），太阳、颜色和房子是同一套。
@item(名字) 登记一件；函数里拿到 D（画板）：脚底在高 0，x 从左往右，h 从脚底往上。画完自动裁边、出影子 → art/sand_town/小东西/<名>.png、<名>_影.png"""
import sys, math; from pathlib import Path; HERE2 = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE2.parent / 'land'), str(HERE2.parent)]
from 浮雕 import *
OUT2 = CLOUD / 'art/sand_town/小东西'; ITEMS = {}
W_, H_, CX, FY = 96, 80, 48, 72
c0 = lambda m, **k: m.new(tex=None, **k)
WOODL = Mat(.62, .044, 62, .5, (9, 4)); WOODD = Mat(.50, .046, 48, .4, (9, 4)); WORN = Mat(.71, .044, 70, .3, (6, 4)); SALT = Mat(.86, .016, 250, .3, (5, 4)); STONE = Mat(.62, .022, 60, .5, (7, 6)); STONEL = Mat(.70, .024, 74, .5, (7, 6)); STRAW = Mat(.74, .072, 84, .5, (4, 7)); REED = Mat(.68, .060, 92, .4, (4, 8)); LEAF = Mat(.58, .072, 128, .4, (5, 4)); LEAFD = Mat(.50, .060, 140, .4, (5, 4)); REDC = Mat(.60, .105, 30, .3, (6, 5)); BLUEC = Mat(.60, .050, 250, .3, (6, 5)); GOLDC = Mat(.75, .090, 78, .3, (6, 5)); WHITEC = Mat(.84, .020, 84, .3, (6, 6)); PINKC = Mat(.72, .062, 24, .3, (6, 5)); PLUM = Mat(.58, .055, 330, .3, (6, 5)); TEAL = Mat(.62, .050, 190, .3, (5, 5)); LIME = Mat(.80, .030, 84, .3, (6, 5)); IRONM = Mat(.50, .014, 270, .3, (5, 4)); SHADE = Mat(.36, .034, 22, 0); MUDW = Mat(.52, .058, 38, .5, (6, 5)); MUDL = Mat(.62, .056, 46, .5, (6, 5)); TERRA = Mat(.64, .080, 42, .4, (6, 5)); LEATHER = Mat(.50, .058, 44, .4, (6, 5)); SKINF = Mat(.72, .06, 40, 0)
class Board(Relief):
    def __init__(s): super().__init__(0, 0, W_, H_, base=FY); s.cx = CX
    @property
    def H(s): return FY - s.Y                            # 离脚底多高
    @property
    def U(s): return s.X - CX                            # 离中线多远
    def r(s, x0, h0, x1, h1, w, m, z=2., k=0., **kw): return s.rod(CX + x0, FY - h0, CX + x1, FY - h1, w, m, z, k, **kw)
    def line(s, pts, w, m, z=2., k=0., **kw): w = max(w, 1.5); [s.r(*p, *q, w, m, z, k, grain=False, **kw) for p, q in zip(pts, pts[1:])]
    def p(s, pts, z, m, k=0., over=False): return s.poly([(CX + x, FY - h) for x, h in pts], z, m, k, over)
    def box(s, x0, h0, x1, h1, d, m, z=1., k=0., **kw): return s.slab(CX + x0, FY - h1, CX + x1, FY - h0, d, m, z, k, **kw)
    def ball(s, x, h, rx, rh, d, m, z=1., k=0., **kw): return s.dome(CX + x, FY - h, rx, rh, d, m, z, k, **kw)
    def vase(s, x, pr, m, z=1., k=0., flat=.7, tilt=0., over=False):      # 车出来的：pr = [(高, 半径)...]
        u = s.U - x - tilt * s.H; r = np.interp(s.H, [a for a, _ in pr], [b for _, b in pr], left=0, right=0); q = np.abs(u) < r; return s.put(z + flat * np.sqrt(np.clip(r * r - u * u, 0, None)), q, m, k, over)
    def ring(s, x, h, r0, r1, m, z=2., k=0., d=1.6, sq=1.): q = np.hypot(s.U - x, (s.H - h) / sq); t = (q - (r0 + r1) / 2) / ((r1 - r0) / 2); return s.put(z + d * np.sqrt(np.clip(1 - t * t, 0, 1)), np.abs(t) < 1, m, k)
    def dot(s, x, h, r, m=None, k=0., sq=1.): s.stain(np.hypot(s.U - x, (s.H - h) / sq) < r, m, k)
    def cut(s, x, h, r, d=2., m=None, k=-1.): s.dig(np.hypot(s.U - x, s.H - h) < r, d, m, k)
    def tuft(s, x, h=7, n=5, m=None, seed=0, z=3., at=0, lean=0.): s.grass(CX + x, FY - at, h, n, m or DRYG, seed, z, lean)
    def weave(s, q, m=None, a=3.2, b=2.6, k=.55): s.stain(q, m, k * np.sign(np.sin(s.H * 6.283 / b) * np.sin(s.U * 6.283 / a)))
    def sheet_(s, x0, x1, htop, hbot, m, z=3., folds=3.2, seed=0, hem=1.2, k=0., amp=1.1, lean=0.):      # 垂着的布：竖褶、底边不齐
        u = s.U - lean * (htop - s.H); lo = (hbot(u) if callable(hbot) else hbot) + hem * wave(u, 5, seed); q = (u > x0 + .5 * wave(s.H, 6, seed + 1)) & (u < x1 + .5 * wave(s.H, 6, seed + 2)) & (s.H < htop) & (s.H > lo); return s.put(z + amp * wave(u + .12 * s.H, folds, seed + 3), q, m, k, over=True)
    def art(s, rows, pal, x, h, z=6.):                   # 逐格写：rows 从上到下，左下角在 (x, h)
        for j, row in enumerate(rows):
            for i, c in enumerate(row):
                if c in pal: m, k = pal[c]; yy, xx = FY - h - len(rows) + j, CX + x + i; s.Z[yy, xx] = z; s.I[yy, xx] = s.mi(m); s.K[yy, xx] = k; s.free[yy, xx] = True
def shadow(im, dark, h_=None):                           # 落在脚下那条面上，往右拖；和 land/小件.py 的一样
    w, h = im.size; col = np.nonzero(np.array(im)[-3:, :, 3].any(0))[0]; ex = int(min(h * .34, 11)); d = np.zeros((h + 2, w + ex, 4), np.uint8); C = (*from_lch(*dark)[:3], 255); runs = np.split(col, np.nonzero(np.diff(col) > 6)[0] + 1)
    for r in runs: a, b = r.min(), r.max() + 1; e = ex if len(runs) == 1 else min(ex, 6); d[h, a:min(w + ex, b + e)] = C; d[h + 1, a + 2:min(w + ex, b + e // 2)] = C
    return Image.fromarray(d)
DARKS = dict(street=(.565, .044, 40), roof=(.565, .040, 44), under=(.385, .034, 24), deck=(.47, .036, 50))
def item(name, zone='street', gain=.95, amb=0., T=14, clean_=.075):
    def deco(f): ITEMS[name] = dict(f=f, zone=zone, gain=gain, amb=amb, T=T, clean_=clean_); return f
    return deco
def render(name):
    q = ITEMS[name]; D = Board(); q['f'](D); D.light(gain=q['gain'], amb=q['amb'], T=q['T'], ao_k=1.7); im = Image.fromarray(D.paint(None, clean_=q['clean_'])); a = np.array(im); a[FY:] = 0; im = Image.fromarray(a); return im.crop(im.getbbox())
def save(name):
    im = render(name); im.save(OUT2 / f'{name}.png'); shadow(im, DARKS[ITEMS[name]['zone']]).save(OUT2 / f'{name}_影.png'); return im
def look(names, path, k=8, cols=5):
    ims = [save(n) for n in names]; cw, ch = max(i.width for i in ims) * k + 24, max(i.height for i in ims) * k + 24; s = Image.new('RGB', (cw * min(cols, len(ims)), ch * -(-len(ims) // cols)), (205, 160, 140))
    for j, i in enumerate(ims): t = i.resize((i.width * k, i.height * k), 0); s.paste(t, (cw * (j % cols) + 12, ch * (j // cols) + ch - 12 - t.height), t)
    s.save(path); return {n: i.size for n, i in zip(names, ims)}
