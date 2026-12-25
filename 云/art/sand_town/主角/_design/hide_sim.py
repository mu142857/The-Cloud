"""缩成一团、变成身边的东西：云/scripts/hero_hide.gd 和 octo_mimic.gd 的 Python 版，只为出样板。"""
from hero_sim import *
from stage import *
NECK, HEM_ROW, KEEP = 25, 53, [25, 27, 29, 32, 36, 40, 47, 53]; GLOVES = [(29, 44, 6, 7), (49, 44, 4, 6)]; SLEEVE = [(36, 58, 62), (48, 80, 74), (70, 104, 86), (94, 132, 104)]
WRAP = [[(-4, -5), (-15, -4), (-19, -9), (-15, -14), (-11, -11)], [(2, -6), (8, -9), (4, -11), (-2, -9), (-5, -7)], [(4, -5), (15, -4), (19, -8), (16, -13), (12, -11)], [(-3, -4), (9, -3), (16, -5), (8, -10), (-5, -10), (-9, -7)], [(0, -4), (-10, -3), (-16, -5), (-9, -7), (2, -5), (6, -3)], [(3, -3), (8, -2), (13, -3), (12, -7), (8, -6)]]
ROWS = sorted([r for r in range(NECK, HEM_ROW + 1) if r not in KEEP], key=lambda v: int(f"{v & 31:05b}"[::-1], 2)); MW, MH, FX, FY = 96, 72, 48, 67
sm = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(clamp((v - a) / (b - a), 0, 1)); hand = lambda x, y: SHEET[y, x, 3] > 127 and SHEET[y, x, 0] > SHEET[y, x, 1] * 1.03 and any(a <= x < a + w and b <= y < b + h for a, b, w, h in GLOVES)
def sit(k): return -.05 * math.sin(k / .14 * math.pi) if k < .14 else 1 - (1 - (k - .14) / .86) ** 3 * math.cos((k - .14) / .86 * 4.4)
class Curl:
    def __init__(s, h, G): s.h = h; s.frm = [list(h.shape(l)) for l in h.legs]; s.hem0 = h.hem_x; s.gy = int(G(h.px)) - 1 - h.py; s.dy = [int(clamp(rnd((G(h.px + x - CO[0]) or G(h.px)) - G(h.px)), -7, 7)) if abs(x - CO[0]) <= 30 else 0 for x in range(CW)]
    def put(s, px, y, c):
        x = CO[0] + (px - FOOT[0]) * s.h.facing
        if 0 <= x < CW and 0 <= y < CH: s.im[y, x] = (*c[:3], 255)
    def paint(s, k):
        s.im = np.zeros((CH, CW, 4), np.uint8); e = sit(k); e1 = clamp(e, 0, 1); gy = CO[1] + rnd(s.gy * e1); tot = HEM_ROW - NECK + 1; h = int(clamp(rnd(lerp(tot, 8, e)), 7, tot + 2)); hem = gy + rnd(lerp(HEM_ROW - FOOT[1], -1, e1))
        for i in range(3): s.leg(i, k, gy, hem, e1)
        s.body(h, hem, e1)
        for i in range(3, 6): s.leg(i, k, gy, hem, e1)
        if e1 > .05:
            o = np.zeros_like(s.im)
            for x in range(CW): o[:, x] = np.roll(s.im[:, x], rnd(s.dy[x] * e1), 0)
            s.im = o
        fx = 6 * FW if k > .8 else 0
        for y in range(NECK):
            for x in range(FW):
                c = SHEET[y, fx + x]
                if c[3] > 127: s.put(x, hem - h - (NECK - 1 - y), c)
        s.hands(k, hem, h, e1); return s.im
    def body(s, h, hem, e):
        drop = HEM_ROW - NECK + 1 - h; gone = set(ROWS[:max(0, drop)]); y = hem
        for r in range(HEM_ROW, NECK - 1, -1):
            if r in gone or (drop > len(ROWS) and r == 32): continue
            bulge = e * 5 * clamp((r - 28) / 20, 0, 1); sway = rnd(s.hem0 * s.h.facing * (1 - e) * clamp((r - 41) / 13, 0, 1) ** 2)
            for ox in range(-22, 23):
                sx = 39 + rnd(ox * 13 / (13 + bulge)); c = SHEET[43 if hand(sx, r) else r, sx]
                if c[3] > 127:
                    for i in range(0, 1 + (-drop if drop < 0 and r == 47 else 0)): s.put(39 + ox + sway, y - i, c)
            y -= 1 + (-drop if drop < 0 and r == 47 else 0)
    def hands(s, k, hem, h, e):
        a = sm(.1, .75, k)
        for j, (x0, y0, w, hh) in enumerate(GLOVES):
            brim = ((24, 13), (52, 14))[j]; fr = V(x0, y0 + hem - HEM_ROW); to = V(brim[0] - w * .5, hem - h - (NECK - 1 - brim[1]) - 2); at = lerp(fr, to, a); at = V(rnd(at.real), rnd(at.imag))
            if a > .02:
                sh = V(32 - 3 * e if j == 0 else 48 + 3 * e, lerp(hem - HEM_ROW + 37, hem - 7, e)); hd = at + V(w * .5, hh - 2); m = lerp(sh, hd, .5) + V(-2.5 if j == 0 else 2.5, 1) * a; ps = [bez(sh, lerp(sh, m, .66), lerp(hd, m, .66), hd, i / 12) for i in range(13)]
                for y in range(int(min(p.imag for p in ps)) - 4, int(max(p.imag for p in ps)) + 5):
                    for x in range(int(min(p.real for p in ps)) - 4, int(max(p.real for p in ps)) + 5):
                        q = min(ps, key=lambda p: abs(V(x, y) - p)); v = V(x, y) - q
                        if abs(v) <= 2.6: s.put(x, y, SLEEVE[int(clamp(rnd(1.6 - (v.real + v.imag) / 2.6), 0, 3))])
            for y in range(hh):
                for x in range(w):
                    if hand(x0 + x, y0 + y): s.put(int(at.real) + x, int(at.imag) + y, SHEET[y0 + y, x0 + x])
    def leg(s, i, kk, gy, hem, e):
        g = [V(*p) for p in WRAP[i]]; o = V(*CO) - V(s.h.x, s.h.y); pts = []
        for n in range(N):
            u = n / (N - 1); f = u * (len(g) - 1); a = min(int(f), len(g) - 2); p = cubic(g[a], g[a + 1], g[max(a - 1, 0)], g[min(a + 2, len(g) - 1)], f - a); p = V(p.real * s.h.facing + CO[0], p.imag + gy); k = sm(0, 1, clamp(kk * 1.45 - .1 - (1 - u) * .3, 0, 1)); pts.append(lerp(s.frm[i][n] + o, p, k) - 1j * math.sin(k * math.pi) * u * (3.5 if i >= 3 else 2))
        fine = [cubic(pts[a], pts[a + 1], pts[max(a - 1, 0)], pts[min(a + 2, N - 1)], j / 4) for a in range(N - 1) for j in range(4)] + [pts[-1]]; far = i < 3; t = np.zeros_like(s.im); draw_tube(t, fine, far); m = t[..., 3] > 0; yy = np.arange(CH)[:, None]
        if e < .1: m &= yy >= hem
        elif not far: r = np.zeros_like(s.im); draw_tube(r, fine[:len(fine) // 3], far); m &= ~((r[..., 3] > 0) & (yy < hem))      # 根那一截永远在大衣底下
        s.im[m] = t[m]
lum = lambda c: c[..., 0] * .2126 + c[..., 1] * .7152 + c[..., 2] * .0722
def ramp(im): p = im[im[..., 3] > 127][:, :3].astype(float); p = p[np.argsort(lum(p), kind="stable")]; return np.array([p[int(q * (len(p) - 1))] for q in (.08, .28, .52, .76, .95)])
def recolor(im, r, frm): o = im.copy(); i = abs(lum(im[..., :3].astype(float))[..., None] - lum(frm)).argmin(-1); o[..., :3] = r[i]; o[im[..., 3] < 128] = 0; return o
def sdf(a):
    yy, xx = np.mgrid[:MH, :MW]; P = lambda m: np.argwhere(m); d = lambda m: np.sqrt(((np.stack([yy, xx], -1)[:, :, None] - P(m)[None, None]) ** 2).sum(-1).min(-1)); return d(a) - d(~a)
def box(a): y, x = np.nonzero(a); return x.min(), y.min(), x.max() + 1, y.max() + 1
def near(im, r, u, v):
    x, y = r[0] + int(u * (r[2] - r[0])), r[1] + int(v * (r[3] - r[1])); d = 1 if u < .5 else -1
    while r[0] <= x < r[2] and im[y, x, 3] < 128: x += d
    return im[y, x] if r[0] <= x < r[2] else im[0, 0] * 0
def morph(ball, goal, seed):
    A, B = ball[..., 3] > 127, goal[..., 3] > 127; sa, sb, ua, ub = sdf(A), sdf(B), box(A), box(B); skin = recolor(ball, ramp(goal), ramp(ball)); r = random.Random(seed); yy, xx = np.mgrid[:MH, :MW]; spot = np.full((MH, MW), 99.)
    for gy in range(-1, MH // 7 + 2):
        for gx in range(-1, MW // 7 + 2): spot = np.minimum(spot, np.hypot(xx - gx * 7 - r.uniform(0, 6), yy - gy * 7 - r.uniform(0, 6)) * r.uniform(.75, 1.5) / 6.5)
    out = []
    for t, c1, c2 in ((0, .42, 0), (.22, .85, 0), (.5, 9, .3), (.8, 9, .7)):
        im = np.zeros((MH, MW, 4), np.uint8); l, rr, tp = lerp(ua[0], ub[0], t), lerp(ua[2], ub[2], t), lerp(ua[1], ub[1], t)
        for y, x in np.argwhere((lerp(sa, sb, t) < 0) & (yy <= FY)):
            u, v = clamp((x + .5 - l) / (rr - l), 0, .999), clamp((y + .5 - tp) / (FY + 1 - tp), 0, .999); c = near(goal, ub, u, v) if spot[y, x] < c2 else None
            im[y, x] = c if c is not None and c[3] > 127 else near(skin if spot[y, x] < c1 else ball, ua, u, v)
        out.append(im)
    return out + [goal]
def on(im):                                                          # 贴图放到变形用的画布上：脚底对齐
    o = np.zeros((MH, MW, 4), np.uint8); h, w = im.shape[:2]; o[FY + 1 - h:FY + 1, FX - w // 2:FX - w // 2 + w] = im; return o
def breathe(im):
    a = box(im[..., 3] > 127); p = im[a[1]:a[3], a[0]:a[2]].astype(int); d = [abs(p[i] - p[i + 1]).sum() for i in range(1, len(p) - 1)]; k = 1 + int(np.argmin(d)); o = np.zeros_like(im); o[a[1] + 1:a[3], a[0]:a[2]] = np.delete(p, k, 0); return o
