"""折跃站的画板。每格记：材料 m、明暗 l（0-11）、染多少折跃光 q、染多少灯光 a、凸凹 nx ny（朝哪边）、收不收光 k。
先把东西画好，再由 light() 按光源一次打光：离光远近、朝不朝光、是不是一块块的砖，都在那里算。最后才取整成色阶，所以全是硬边。"""
import math, numpy as np
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]; N = 12
def lin(c): c = np.asarray(c, float) / 255; return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def unlin(c): c = np.clip(c, 0, 1); return np.clip(np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055) * 255, 0, 255)
A1 = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]])
A2 = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]])
def lab(c): return np.cbrt(lin(c) @ A1.T) @ A2.T
def rgb(o): return unlin((o @ np.linalg.inv(A2).T) ** 3 @ np.linalg.inv(A1).T)
hx = lambda s: [int(s[i:i + 2], 16) for i in (0, 2, 4)]
SRC = {
 "night": "040706 070c0b 0b1211 111a18 192522 24332e 34463f 4d6057 74867a a7b3a2 d8dcc6",
 "far":   "070c0b 0b1211 101917 16211e 1e2b27 2a3933 3c4d44 566a5c",
 "tile":  "0d0e0d 1a1917 2c2a25 454138 645e50 857d6b a59c87 c3baa3 dbd3bd ede6d3 f8f4e8 fefdf8",
 "stone": "060a09 0b1210 121c18 1a2923 24382f 31493d 435e4e 5a7764 7b9580 a4b8a1 d0dac5",
 "brass": "120f0b 231b11 392a18 553f22 775a2f 9b7a41 bd9c5a d9bf80 efdfae fbf5da",
 "iron":  "080a0a 101414 1a2020 272e2d 38403d 4e5752 6b746c 8f968a b8bcab dfdfcd",
 "warp":  "04201e 083634 0d524c 14756b 25a08f 4ccab2 86e5cd bdf5e2 e4fcf1 fafff9",
 "lamp":  "2a1c10 4a3218 74501f a5762c cf9f45 ecc774 f9e5ab fef8dc",
 "leather": "140d0a 24160f 3a2417 563621 744c2e 946641 b4855a cfa77c e6cba6",
 "wood":  "120e0a 20180f 33261a 4a3926 655034 836b49 a28a64 c2ac86 dfcfae",
 "cloth": "0e0f0e 1a1b19 2a2a26 3e3d36 56544a 737062 938f7d b4b09b d3cfba eeebd8",
 "olive": "0c100a 171d10 262e19 394324 515c33 6f7a48 919b66 b5bb8d d7d9b8",
 "rust":  "160b08 2a130c 451f13 662f1b 8b4527 ad6139 c98457 dfab80 f0d1ae",
 "plum":  "100b12 1d1420 2f2033 453049 5f4562 7c607c 9b8098 bba4b5 dacbd2",
 "ochre": "161008 291d0c 432f13 63471b 876427 ad8539 cda656 e4c883 f5e6b8",
 "hide":  "120d0b 221814 382820 533e31 725846 927661 b0957e cdb69e e8d8c2",
 "scale": "150e0a 2a1a11 45291a 653d25 885634 aa754b c79a6c dfbf95 f2e1c4",
 "moss":  "0a0f08 141d0e 223016 344823 4c6533 6a8448 8ea566 b4c48c d9deb8",
 "wool":  "14110f 26211d 3d362f 585046 776d60 978c7d b7ad9d d4ccbe eee9de",
 "shell": "120c0c 251515 40201d 60302a 85463b a9655430 c98a72 e1b299 f3d9c5".replace("a9655430", "a96554"),
 "teal":  "070e10 0d1a1e 16292f 223d44 32565d 48747a 69969a 95b7b6 c5d8d2",
 "gill":  "0c0e12 171b22 262c35 39424c 525e68 717f87 95a2a6 bcc6c5 e2e7e0",
 "bone":  "17130f 2d261d 4a4031 6b5f49 8f8265 b2a585 cfc4a4 e6dec4 f8f4e4",
 "red":   "18090a 300f10 511818 772420 9f372c c2553f dc7f61 efb190",
 "glass": "070d0d 0e1817 182725 253a37 36524d 4f7068 74968b a4beb0 d8e6d8 f6fbf0",
}
ALT = {                                                                    # 乙：整面瓶绿釉砖，奶白石收边
 "tile":  "060c0a 0b1712 11251c 183829 214f38 2d6849 40835d 5fa078 8bbd99 bcd9bd e2f0da f7fcee",
 "stone": "0d100e 191c18 292c24 3e4034 575747 75735c 959175 b5b092 d2ccaf ebe6cf faf8ea",
}
SRC["plaster"], SRC["marble"] = SRC["tile"], SRC["stone"]; ALT["plaster"], ALT["marble"] = ALT["tile"], ALT["stone"]      # 抹灰墙、磨石：颜色和瓷砖、绿石一样，明暗多分一倍的档（见 walls.py）
FINE = ("plaster", "marble")
NAMES = ["none"] + list(SRC); M = {n: i for i, n in enumerate(NAMES)}
def ramps(alt=False):
    R = np.zeros((len(NAMES), N, 3))
    for n, s in {**SRC, **(ALT if alt else {})}.items():
        a = np.array([lab(hx(q)) for q in s.split()]); t = np.linspace(0, len(a) - 1, N); R[M[n]] = np.stack([np.interp(t, range(len(a)), a[:, i]) for i in range(3)], 1)
    return R
RAMP = ramps(); RAMP_B = ramps(True)
def rng(*k):
    h = 2166136261
    for v in k: h = ((h ^ (int(v * 13) & 0xffffffff)) * 16777619) & 0xffffffff
    return np.random.default_rng(h)
def curve(p, closed=True, n=8):
    """过每个点的圆滑线。点后面带第三个数 1 的是尖角，不抹圆"""
    k = len(p); q = [(float(a[0]), float(a[1])) for a in p]; sharp = [len(a) > 2 and a[2] for a in p]; o = []
    at = (lambda i: q[i % k]) if closed else (lambda i: q[min(max(i, 0), k - 1)])
    for i in range(k if closed else k - 1):
        b, c = np.array(at(i)), np.array(at(i + 1)); a = b if sharp[i % k] else np.array(at(i - 1)); d = c if sharp[(i + 1) % k] else np.array(at(i + 2))
        for j in range(n): t = j / n; o.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return o if closed else o + [q[-1]]
def blur(a, n):
    k = np.ones(2 * n + 1) / (2 * n + 1)
    for ax in (0, 1): a = np.apply_along_axis(lambda v: np.convolve(np.pad(v, n, "edge"), k, "valid"), ax, a)
    return a
def noise(h, w, sx, sy, seed):
    r = rng(seed, sx, sy); g = r.uniform(-1, 1, (int(h / sy) + 3, int(w / sx) + 3)); y = np.arange(h) / sy; x = np.arange(w) / sx; yi, xi = y.astype(int), x.astype(int); f = lambda t: t * t * (3 - 2 * t); u, v = f(y - yi)[:, None], f(x - xi)[None]
    return (g[yi][:, xi] * (1 - v) + g[yi][:, xi + 1] * v) * (1 - u) + (g[yi + 1][:, xi] * (1 - v) + g[yi + 1][:, xi + 1] * v) * u

class K:
    def __init__(s, w=480, h=270):
        s.w, s.h = w, h; z = lambda: np.zeros((h, w), np.float32); s.m = np.zeros((h, w), np.uint8); s.l, s.q, s.a, s.nx, s.ny, s.k = z(), z(), z(), z(), z(), z() + 1; s.j = z(); s.cx, s.cy = np.meshgrid(np.arange(w) + .5, np.arange(h) + .5)
        s.X, s.Y = s.cx.copy(), s.cy.copy()                                 # cx cy：这一格的光按哪一点算。砖是整块按砖心算
    def box(s, x0, y0, x1, y1): b = np.zeros((s.h, s.w), bool); b[max(0, round(y0)):max(0, round(y1)), max(0, round(x0)):max(0, round(x1))] = True; return b
    def area(s, p): im = Image.new("1", (s.w, s.h)); ImageDraw.Draw(im).polygon([(round(x), round(y)) for x, y in p], fill=1); return np.array(im)
    def blob(s, p, n=8): return s.area(curve(p, True, n))
    def disc(s, x, y, rx, ry=None): ry = ry or rx; return ((s.X - x) / rx) ** 2 + ((s.Y - y) / ry) ** 2 <= 1
    def path(s, p, w=1, round_=False):
        p = curve(p, False) if round_ else p; im = Image.new("1", (s.w, s.h)); ImageDraw.Draw(im).line([(round(x), round(y)) for x, y in p], fill=1, width=w); return np.array(im)
    def tube(s, p, r0, r1=None, n=10):
        """粗细渐变的软管：胳膊、尾巴、脖子。弯的地方是圆的"""
        r1 = r0 if r1 is None else r1; q = curve(p, False, n); b = np.zeros((s.h, s.w), bool)
        for i, (x, y) in enumerate(q): r = r0 + (r1 - r0) * i / max(1, len(q) - 1); b |= (s.X - x) ** 2 + (s.Y - y) ** 2 <= max(.72, r) ** 2
        return b
    def put(s, b, m, l, k=1.0, flat=True):
        s.m[b] = M[m]; s.l[b] = l[b] if isinstance(l, np.ndarray) else l; s.j[b] = 0; s.q[b] = 0; s.a[b] = 0; s.k[b] = k
        if flat: s.nx[b] = 0; s.ny[b] = 0; s.cx[b] = s.X[b]; s.cy[b] = s.Y[b]
        return b
    def rect(s, x0, y0, x1, y1, m, l, k=1.0): return s.put(s.box(x0, y0, x1, y1), m, l, k)
    def line(s, p, m, l, w=1, k=1.0, r=False): return s.put(s.path(p, w, r), m, l, k)
    def shade(s, b, d, only=None):
        b = b & (s.m > 0)
        if only: b = b & np.isin(s.m, [M[q] for q in ([only] if isinstance(only, str) else only)])
        s.l[b] += d
    def round(s, b, m, l, bulge=3, k=1.0, contact=True):
        """一个有体积的零件：从边往里鼓起来，光从哪边来由 light() 定。压在别的零件上时，底下留一道影"""
        if contact: u = np.zeros_like(b); u[1:, 1:] = b[:-1, :-1]; s.shade(u & ~b, -1.1)
        ys, xs = np.nonzero(b); bulge = max(1, int(bulge))
        if not len(ys): return b
        g_ = bulge + 3; y0, y1, x0, x1 = max(0, ys.min() - g_), ys.max() + g_ + 1, max(0, xs.min() - g_), xs.max() + g_ + 1; Q = (slice(y0, y1), slice(x0, x1)); t = b[Q]
        f = t.astype(float); h = blur(f, bulge) * f; h = blur(np.sqrt(np.clip(h, 0, 1)), 1); gy, gx = np.gradient(h); g = np.sqrt(gx ** 2 + gy ** 2) + 1e-6; e = np.clip(g * bulge * 1.9, 0, 1)
        s.put(b, m, l, k, False); s.nx[Q][t] = (-gx / g * e)[t]; s.ny[Q][t] = (-gy / g * e)[t]; s.cx[b] = s.X[b]; s.cy[b] = s.Y[b]; return b
    def over(s, o, dx=0, dy=0):
        y0, x0 = max(0, dy), max(0, dx); y1, x1 = min(s.h, dy + o.h), min(s.w, dx + o.w)
        if y1 <= y0 or x1 <= x0: return
        p = (slice(y0, y1), slice(x0, x1)); q = (slice(y0 - dy, y1 - dy), slice(x0 - dx, x1 - dx)); b = o.m[q] > 0
        for n in ("m", "l", "q", "a", "nx", "ny", "k", "j"): getattr(s, n)[p][b] = getattr(o, n)[q][b]
        s.cx[p][b] = o.cx[q][b] + dx; s.cy[p][b] = o.cy[q][b] + dy
    def flip(s):
        for n in ("m", "l", "q", "a", "nx", "ny", "k", "j"): setattr(s, n, getattr(s, n)[:, ::-1].copy())
        s.nx *= -1; s.cx = s.w - s.cx[:, ::-1].copy(); s.cy = s.cy[:, ::-1].copy(); return s
    def upend(s):
        """头朝下：上下、左右各翻一次，像素一格不动"""
        for n in ("m", "l", "q", "a", "nx", "ny", "k", "j"): setattr(s, n, getattr(s, n)[::-1, ::-1].copy())
        s.nx *= -1; s.ny *= -1; return s
    def arr(s, R=None):
        R = RAMP if R is None else R; g = np.isin(s.m, [M[n] for n in FINE]); l = np.clip(np.floor(s.l + .5) - s.j, 0, N - 1).astype(int)      # j：砖缝。取整以后再暗一档，一道缝要么整条都在、要么整条没有
        c = R[s.m, l]
        for t, n in ((s.q, "warp"), (s.a, "lamp")): f = np.clip(np.floor(t * 6 + .5) / 6, 0, .85)[..., None]; c = c * (1 - f) + R[M[n], np.clip(l, 0, N - 1)] * f
        if g.any():                                                         # 大墙面：相邻两档差得小，光一圈圈暗下去，不会一块块跳
            v = np.clip(np.floor(s.l[g] * 2 + .5) / 2 - s.j[g], 0, N - 1); lo = np.floor(v).astype(int); hi = np.minimum(lo + 1, N - 1); f = (v - lo)[:, None]; m = s.m[g]; z = R[m, lo] * (1 - f) + R[m, hi] * f
            for t, n in ((s.q, "warp"), (s.a, "lamp")): u = np.clip(np.floor(t[g] * 14 + .5) / 14, 0, .85)[:, None]; z = z * (1 - u) + (R[M[n], lo] * (1 - f) + R[M[n], hi] * f) * u
            c[g] = z
        return np.dstack([np.floor(rgb(c) + .5), (s.m > 0) * 255.]).astype(np.uint8)
    def image(s, R=None): return Image.fromarray(s.arr(R))

class Light:
    end = None; soft = False                                                             # True：灯口往上也慢慢暗，墙上不横着切一刀
    """一盏光。p 多强；r 走多远减半；z 离墙多远；cone：只往下照时的半张角（弧度），外头还剩 spill"""
    def __init__(s, x, y, p, r, z=30, tint="q", cone=None, spill=.18, wide=0): s.x, s.y, s.p, s.r, s.z, s.tint, s.cone, s.spill, s.wide = x, y, p, r, z, tint, cone, spill, wide
    def at(s, X, Y):
        dx = X - s.x; dx = np.sign(dx) * np.maximum(0, np.abs(dx) - s.wide); dy = Y - s.y; d = np.sqrt(dx * dx + dy * dy + s.z ** 2); e = s.p / (1 + (d / s.r) ** 2)
        if s.cone: t = np.abs(np.arctan2(dx, dy if s.soft else np.maximum(dy, .001))); t = t if s.soft else np.where(dy < 0, 3.14, t); e = e * np.clip(1 - (t - s.cone * .6) / (s.cone * .8), s.spill, 1)
        if s.end: e = e * np.clip((s.end - X) / 190, 0, 1)                    # end：走到这一列正好收完，隔壁那张画布里就不用再算它
        return e, -dx / d, -dy / d
def light(c, L, face=.55, side=1.35, tint=.62, sky=.5, cap=None):
    """face：正对着我们的平面吃多少；side：朝光、背光的那部分差多少；sky：没有灯时也有一点从上面来的亮"""
    on = c.m > 0; c.l[on] += (-c.ny * sky * c.k)[on]
    for g in L:
        e, ux, uy = g.at(c.cx, c.cy); t = c.nx * ux + c.ny * uy; f = np.clip(face + side * t, -.35, 2.0) * c.k; d = 3.2 * (np.sign(f) * np.abs(f) ** .9) * e ** .75
        if cap: d = np.minimum(d, cap)
        c.l[on] += d[on]; v = np.clip(np.clip(f, 0, 1.3) * e * tint, 0, .8); T = c.q if g.tint == "q" else c.a; T[on] = np.maximum(T, v)[on]
    return c
FONT = ROOT / "fonts/PixelFont_ui.ttf"
def hanzi(q, _c={}):
    """汉字。字库是按 14 号一格一像素画的，别的字号一缩笔画就糊在一起、断开。放大八倍再在每格正中取一点，取到的就是原来那 11×11 格"""
    if q not in _c: f = ImageFont.truetype(str(FONT), 112); im = Image.new("1", (112, 144)); d = ImageDraw.Draw(im); d.fontmode = "1"; d.text((0, 0), q, fill=1, font=f); a = np.array(im); oy, ox = f.getbbox(q)[1] % 8, f.getbbox(q)[0] % 8; a = a[oy + 4::8, ox + 4::8]; r, u = np.nonzero(a.any(1))[0], np.nonzero(a.any(0))[0]; _c[q] = a[r[0]:r[-1] + 1, u[0]:u[-1] + 1].copy()
    if q == "回" and _c[q].shape[0] == 11: a = _c[q]; m = a.shape[1] // 2; a[:] = True; a[1:9, 2:-2] = False; a[2:8, m - 2:m + 3] = True; a[3:7, m - 1:m + 2] = False                     # 字库里的回，里面那个口底下缺一格，像开口的 C
    return _c[q]
def words(c, s, x, y, m="brass", l=8, size=12, gap=2, k=.4, align="m", deep=-2.2):
    f = ImageFont.truetype(str(FONT), size); w = [12 if q > "一" else int(f.getlength(q)) for q in s]; W = sum(w) + gap * (len(s) - 1); X = round(x - W / 2) if align == "m" else x
    for q, v in zip(s, w):
        im = Image.new("1", (c.w, c.h)); d = ImageDraw.Draw(im); d.fontmode = "1"; d.text((X, y), "E" if q == "É" else q, fill=1, font=f); b = np.array(im)
        if q == "É": t = np.nonzero(b.any(1))[0][0]; u = np.nonzero(b.any(0))[0]; z = (u[0] + u[-1]) // 2; b[t - 2, z:z + 2] = True; b[t - 3, z + 1:z + 3] = True       # 字库里的尖音符糊成一横，自己点
        if q == "I" and b.any(): r = np.nonzero(b.any(1))[0]; u = np.nonzero(b.any(0))[0][-1]; b[[r[0], r[-1]], u + 1] = True                     # 字库里的 I 只有左半边衬线
        if q == "%": r = np.nonzero(b.any(1))[0]; u = np.nonzero(b.any(0))[0]; t0, u0 = r[0], u[0]; b[:] = False; b[t0:t0 + 3, u0:u0 + 3] = True; b[t0 + 1, u0 + 1] = False; b[t0 + 5:t0 + 8, u0 + 5:u0 + 8] = True; b[t0 + 6, u0 + 6] = False; [b.__setitem__((t0 + 7 - i, slice(u0 + i, u0 + i + 2)), True) for i in range(1, 7)]      # 字库的百分号糊成一团，重写
        if q > "一": g = hanzi(q); r = np.nonzero(b.any(1))[0]; b[:] = False; g = g[:, max(0, -X):]; t0 = y + 1 + (11 - g.shape[0]) // 2; u0 = max(0, X + (11 - g.shape[1]) // 2); z = b[t0:t0 + g.shape[0], u0:u0 + g.shape[1]]; z[:] = g[:z.shape[0], :z.shape[1]]
        if deep: c.shade(np.roll(b, (1, 1), (0, 1)) & ~b, deep)
        c.put(b, m, l, k); X += v + gap
    return W
