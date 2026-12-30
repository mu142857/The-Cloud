"""地铁车厢的画板，抄自 oscar_terminal/kit.py（那边还在改，这里单独留一份），只换了色板。每格记：材料 m、明暗 l（0-11）、染多少车外的光 q、染多少灯光 a、凸凹 nx ny（朝哪边）、收不收光 k。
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
SRC = {                                                                      # 木、铁、青线照作者 art/home_train/car.png 里的颜色排，两头补暗和亮
 "wood":  "0d0a08 19120c 281c13 3a2a1b 493521 584028 765837 96744a b28e5c cdab76 e4c896 f6e4bf",
 "floor": "0a0908 15100c 211811 30241a 413020 55402b 6e543a 8a6d4c a88b66 c6aa82 e2cca6 f5e8cc",
 "iron":  "030406 0a0c0e 111517 1a1f21 222729 2c3234 3a4042 4e5757 687070 8a9290 b4bab4 dde0d8",
 "rust":  "0e0908 1b1310 2a1c16 3a261c 4b3022 5e3d2a 725036 8a6748 a5835f c0a27e d8c2a0",
 "teal":  "081012 0e191b 152426 1c2f31 243a3c 2f4c4e 3e5f60 547678 74979a a0bdba c8dcd6 e6f0ea",
 "brass": "120d09 22170e 392715 553b1d 765428 987038 b98e4b d6b06a e8cd92 f5e5bd fcf4dc",
 "leather": "0d090a 180f10 271819 382223 4a2d2b 5f3b34 775043 926b58 af8b73 ccae95 e6d3bd",
 "robe":  "050708 090b0c 101314 181a1c 1f2124 26292d 2d3035 35373d 3c3f45 52555a 696b6b 92928c",
 "paper": "14120f 28241d 423c30 5f5746 7d745e 9b9078 b8ad92 d1c7ab e4dcc3 f3eedb fbf8ec",
 "canvas": "110e0a 1f1912 33291d 4a3c2a 63523a 7e6a4c 998361 b49d79 cdb896 e2d2b4",
 "wine":  "10080a 1f0e11 33161a 4b2024 662d2f 833f3c a1584f bd786a d69d8b ebc6b4",
 "green": "080d0a 0f1812 18261d 233629 304938 415f4a 577861 75957c 9bb59d c5d5c1",
 "glass": "050a0b 0a1213 101b1c 182728 223536 304748 435d5d 5e7a78 839e99 b2c6bf dfeae3",
 "lamp":  "2a1c10 4a3218 74501f a5762c cf9f45 ecc774 f9e5ab fef8dc",
 "rain":  "070e0d 0e1a18 172a26 233c37 335149 476a60 60867a 7ea397 a2c1b4 c8dcd2 e8f4ee",
 "pale":  "0a0c0e 14181b 20262a 30383d 434d53 59656c 717f87 8b9aa2 a7b5bc c3d0d5 dde7ea f2f7f8",
 "tunnel": "120b07 23150b 3c2412 5b381b 7e5026 a36c36 c68c4c e2af6c f3d094 fdeec4",
}
NAMES = ["none"] + list(SRC); M = {n: i for i, n in enumerate(NAMES)}
def ramps():
    R = np.zeros((len(NAMES), N, 3))
    for n, s in SRC.items():
        a = np.array([lab(hx(q)) for q in s.split()]); t = np.linspace(0, len(a) - 1, N); R[M[n]] = np.stack([np.interp(t, range(len(a)), a[:, i]) for i in range(3)], 1)
    return R
RAMP = ramps()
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
    cold = "rain"                                                          # 车外的光染什么色：rain 法务街雨夜的灯，pale 探监区的白灯，tunnel 隧道和金融街的黄灯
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
        R = RAMP if R is None else R; l = np.clip(np.floor(s.l + .5) - s.j, 0, N - 1).astype(int)      # j：砖缝。取整以后再暗一档，一道缝要么整条都在、要么整条没有
        c = R[s.m, l]
        for t, n in ((s.q, s.cold), (s.a, "lamp")): f = np.clip(np.floor(t * 6 + .5) / 6, 0, .85)[..., None]; c = c * (1 - f) + R[M[n], np.clip(l, 0, N - 1)] * f
        return np.dstack([np.floor(rgb(c) + .5), (s.m > 0) * 255.]).astype(np.uint8)
    def image(s, R=None): return Image.fromarray(s.arr(R))

class Light:
    """一盏光。p 多强；r 走多远减半；z 离墙多远；cone：只往下照时的半张角（弧度），外头还剩 spill"""
    def __init__(s, x, y, p, r, z=30, tint="q", cone=None, spill=.18, wide=0): s.x, s.y, s.p, s.r, s.z, s.tint, s.cone, s.spill, s.wide = x, y, p, r, z, tint, cone, spill, wide
    def at(s, X, Y):
        dx = X - s.x; dx = np.sign(dx) * np.maximum(0, np.abs(dx) - s.wide); dy = Y - s.y; d = np.sqrt(dx * dx + dy * dy + s.z ** 2); e = s.p / (1 + (d / s.r) ** 2)
        if s.cone: t = np.abs(np.arctan2(dx, np.maximum(dy, .001))); t = np.where(dy < 0, 3.14, t); e = e * np.clip(1 - (t - s.cone * .6) / (s.cone * .8), s.spill, 1)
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
def words(c, s, x, y, m="brass", l=8, size=14, k=.2):
    """牌子上的字，正中对着 x"""
    f = ImageFont.truetype(str(FONT), size); im = Image.new("1", (c.w, c.h)); d = ImageDraw.Draw(im); d.fontmode = "1"; d.text((round(x - f.getlength(s) / 2), y), s, fill=1, font=f); b = np.array(im); c.put(b, m, l, k); return b
