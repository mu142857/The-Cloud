"""老桥的桥身（两张图共用同一套画法）：大石块、拱圈、桥沿的石板、挑出来的石头托、渗水和苔。定了之后交给 sand-land。"""
from 集库 import *
ARCH = [(q['x0'], q['x1'], q['top']) for q in J_['arches']]; RW = 16; INNER = Mat(.40, .022, 60, .5, (16, 9))
def circ(a): x0, x1, top = a; r = (x1 - x0) / 2; return (x0 + x1) / 2, top + r, r
def hole(s, a, grow=0.): cx, cy, r = circ(a); return (np.hypot(s.X - cx, s.Y - cy) < r + grow) | ((np.abs(s.X - cx) < r + grow) & (s.Y > cy))
def bridge(s, wet=0., seed=3):
    d = s.Y - D(s.X); body = d > 6
    for a in ARCH: body &= ~hole(s, a)
    stonewall(s, body, 0., seed, off=D(s.X) - 760)
    for a in ARCH:                                        # 拱圈压在墙面上，鼓出一点；直下来的墩边砌长短错开的角石
        cx, cy, r = circ(a); voussoir(s, cx, cy, r, RW, 3.4, seed=int(a[2]) % 50)
        for sg in (-1, 1):
            j = np.floor((s.Y - cy) / 13); w = 13 + 8 * (np.mod(j, 2)); q = sg * (s.X - cx) - r; m = (s.Y > cy) & (q >= 0) & (q < w); f = np.mod((s.Y - cy) / 13, 1) * 13; c = cellrand(j, 3 + sg, seed); s.put(2.4 + .6 * np.clip(np.minimum(np.minimum(f, 13 - f), np.minimum(q + .6, w - q)), 0, 2.2) + (c - .5), m, RING, (c - .5) * 1.2, over=True)
    # 桥沿：一条挑出来的石板，下面隔一段一个石头托，长短不齐，掉了几个
    b = np.random.default_rng(seed).uniform(19, 46, 80).cumsum() + 8180; i = np.searchsorted(b, s.X); x0, x1 = b[np.clip(i - 1, 0, 79)], b[np.clip(i, 0, 79)]; e = np.minimum(s.X - x0, x1 - s.X); c = cellrand(i, 4, seed); lo = 7.2 + 2.2 * (c - .5) + .7 * wave(s.X, 7, seed); m = (d >= 0) & (d < lo)
    s.put(7 + .8 * np.clip(np.minimum(e + .4, lo - d), 0, 2) + (c - .5) * 1.2 + .4 * bnoise(s.X, s.Y, 8, 4, seed), m, ST3, (c - .5) * .9, over=True); s.stain(m & (d < 1.6 + .6 * wave(s.X, 9, seed + 2)), Mat(.735, .040, 74, 0), .4)      # 踩上来的土，薄薄一层
    r = np.random.default_rng(seed + 1); x = s.x0 // 1 - 20
    x = 8200.
    while x < 9700:
        x += r.uniform(24, 47); w, h = r.uniform(7, 11), r.uniform(8, 13); gone = r.uniform() < .22; y = D(x) + 6; q = (np.abs(s.X - x) < w / 2 * np.clip(1.05 - .35 * (s.Y - y) / h, 0, 1)) & (s.Y > y) & (s.Y < y + h)
        if not gone: s.put(5.6 - 3.4 * np.clip((s.Y - y) / h, 0, 1) ** 1.5, q, ST2, .1)
    cr = [(9172, 812), (8858, 800), (9246, 830), (8700, 900), (8742, 1010)]
    for n, (cx, y) in enumerate(cr): t = (s.Y - y) / 44; q = body & (t > 0) & (t < 1) & (np.abs(s.X - cx - 7 * wave(s.Y, 15, n) - 2 * wave(s.Y, 5, n + 3)) < .8); s.dig(q, 1.1, k=-.9)
    for n, (x, y, l) in enumerate(((8830, 800, 30), (9120, 790, 44), (9210, 778, 30), (9292, 770, 60), (8690, 800, 130), (8738, 812, 180), (8600, 806, 80), (8652, 820, 120))): streaks(s, body & (np.abs(s.X - x) < 13 + 4 * wave(s.Y, 23, n)), y, l, n * 3 + 1, .75)
    for a in ARCH: s.put(-8 + .5 * bnoise(s.X, s.Y, 20, 12, 4), hole(s, a) & (d > 8), INNER, -.2)
    return d, body
def weeds(s, pts):
    for n, (x, y, h) in enumerate(pts): s.hang(x, y, h, 5, seed=n * 5 + 2, z=2.5) if h > 0 else s.grass(x, y, -h, 6, seed=n * 5 + 2, z=9)
