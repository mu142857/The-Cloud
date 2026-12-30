"""商业城定调用的新画板。每格记：材料、明暗（0-11）、染多少红（天光）、染多少金（金楼和灯）。
颜色只从 RAMP 出；红和金是「同一档明暗的红、金」掺进来，所以蓝石头朝天的边自己会泛红。"""
import math, numpy as np
from PIL import Image, ImageDraw
N = 12
def lin(c): c = np.asarray(c, float) / 255; return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def unlin(c): c = np.clip(c, 0, 1); return np.clip(np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055) * 255, 0, 255)
A1 = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]])
A2 = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]])
def lab(c): return np.cbrt(lin(c) @ A1.T) @ A2.T
def rgb(o): return unlin((o @ np.linalg.inv(A2).T) ** 3 @ np.linalg.inv(A1).T)
def hx(s): return [int(s[i:i + 2], 16) for i in (0, 2, 4)]
SRC = {
 "sky":    "1b1019 2d1620 431f2d 5b2b38 764045 955550 b56f5e d08c72 e6ad8a f5cfa6",
 "night":  "090e11 190c12 3b151e 7d2a37 c64c57 ee746c fb9a7c ffc087 ffe09c",
 "hull":   "0d090d 190b11 2b1118 471a24 702a33 a84a4a d87460 f4a878",
 "hedge":  "100f17 191824 252532 343545 6b5450 9c6f50 cf9760 efc680",
 "stone":  "1a1a28 242a3c 2f3947 3b4b5b 4b6171 617b8b 7d97a5 9fb7c0 c6d6d8 e9efe6",
 "gold":   "260c18 481623 70292a 984a31 bb6b39 d6904a e7b167 f2cf90 fbe6b8 fff7df",
 "copper": "1e1019 391a23 5a2d2c 7e4837 a1623f be7f50 d6a06b eac394 f7e0bd",
 "wine":   "1a0a14 32101f 521a2a 762735 9c3a42 c15a54 dc8874 efb598",
 "wood":   "1c0f15 341e1f 52312a 754934 9a6643 bd895a dab082",
 "glass":  "181a2b 222a40 2f3e57 43586f 5f7a8a 8aa5ad bccfce e6eee2",
 "amber":  "4a1f1d 7c3b22 b0632b d98d3d f0b75c fbd98a ffeeb8 fffbe4",
 "leaf":   "24111d 431b29 672a35 8d4240 b4624c d68c64 efb98a",
 "cloth":  "1a1620 2b2632 433a46 62555c 877672 b09c8c d7c5ac f0e4cc",
 "skin":   "22151c 402830 63423f 8b6350 b28a68 d4b288 efd8b0",
}
NAMES = ["none"] + list(SRC); M = {n: i for i, n in enumerate(NAMES)}
RAMP = np.zeros((len(NAMES), N, 3))
for n, s in SRC.items():
    a = np.array([lab(hx(q)) for q in s.split()]); t = np.linspace(0, len(a) - 1, N); RAMP[M[n]] = np.stack([np.interp(t, range(len(a)), a[:, i]) for i in range(3)], 1)
for n in ("night", "hull", "hedge"):                                        # 这几样一格就是一档，颜色不插值
    a = np.array([lab(hx(q)) for q in SRC[n].split()]); RAMP[M[n]] = a[np.minimum(np.arange(N), len(a) - 1)]
def rng(*k):
    h = 2166136261
    for v in k: h = ((h ^ (int(v * 13) & 0xffffffff)) * 16777619) & 0xffffffff
    return np.random.default_rng(h)

class K:
    def __init__(s, w=480, h=270):
        s.w, s.h = w, h; s.m = np.zeros((h, w), np.uint8); s.l = np.zeros((h, w), np.float32); s.r = np.zeros((h, w), np.float32); s.g = np.zeros((h, w), np.float32)
    # ---- 形状都先变成一张格子图
    def box(s, x0, y0, x1, y1):
        a = np.zeros((s.h, s.w), bool); a[max(0, round(y0)):max(0, round(y1)), max(0, round(x0)):max(0, round(x1))] = True; return a
    def area(s, pts):
        im = Image.new("1", (s.w, s.h)); ImageDraw.Draw(im).polygon([(round(x), round(y)) for x, y in pts], fill=1); return np.array(im)
    def disc(s, cx, cy, rx, ry=None):
        ry = ry or rx; y, x = np.mgrid[:s.h, :s.w]; return ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1
    def path(s, pts, w=1):
        im = Image.new("1", (s.w, s.h)); ImageDraw.Draw(im).line([(round(x), round(y)) for x, y in pts], fill=1, width=w); return np.array(im)
    # ---- 上料
    def put(s, a, m, l, r=0, g=0):
        s.m[a] = M[m]; s.l[a] = l[a] if isinstance(l, np.ndarray) else l; s.r[a] = r; s.g[a] = g
    def cut(s, x0, y0, x1, y1): return slice(max(0, round(y0)), max(0, round(y1))), slice(max(0, round(x0)), max(0, round(x1)))
    def rect(s, x0, y0, x1, y1, m, l, r=0, g=0):
        if isinstance(l, np.ndarray): s.put(s.box(x0, y0, x1, y1), m, l, r, g); return
        q = s.cut(x0, y0, x1, y1); s.m[q] = M[m]; s.l[q] = l; s.r[q] = r; s.g[q] = g
    def poly(s, pts, m, l, r=0, g=0): s.put(s.area(pts), m, l, r, g)
    def oval(s, cx, cy, rx, ry, m, l, r=0, g=0): s.put(s.disc(cx, cy, rx, ry), m, l, r, g)
    def line(s, pts, m, l, w=1, r=0, g=0): s.put(s.path(pts, w), m, l, r, g)
    def shade(s, a, d, r=0, g=0, only=None):
        a = a & (s.m > 0)
        if only: a = a & np.isin(s.m, [M[q] for q in ([only] if isinstance(only, str) else only)])
        s.l[a] += d; s.r[a] += r; s.g[a] += g
    def dim(s, x0, y0, x1, y1, d, r=0, g=0, only=None):
        q = s.cut(x0, y0, x1, y1); a = s.m[q] > 0
        if only: a &= np.isin(s.m[q], [M[n] for n in ([only] if isinstance(only, str) else only)])
        s.l[q] += d * a; s.r[q] += r * a; s.g[q] += g * a
    def over(s, o, dx=0, dy=0):
        H, W = s.h, s.w; y0, x0 = max(0, dy), max(0, dx); y1, x1 = min(H, dy + o.h), min(W, dx + o.w)
        if y1 <= y0 or x1 <= x0: return
        p = (slice(y0, y1), slice(x0, x1)); q = (slice(y0 - dy, y1 - dy), slice(x0 - dx, x1 - dx)); a = o.m[q] > 0
        for n in "mlrg": getattr(s, n)[p][a] = getattr(o, n)[q][a]
    def lamp(s, x, y, rx, ry, d=1.4, g=.5, only=None, down=True):
        """一盏灯照到的墙：几层套着的折边块，不是软光圈。down：主要往下照"""
        r = rng(x, y, rx)
        for i, f in enumerate((1, .68, .4)):
            n = 11; pts = []
            for k in range(n): t = 2 * math.pi * k / n; q = f * r.uniform(.9, 1.08); pts.append((x + math.cos(t) * rx * q, y + math.sin(t) * ry * q * (1 if math.sin(t) > 0 or not down else .45)))
            s.shade(s.area(pts), d * (.7, .8, .9)[i], 0, 0, only)
    def arr(s):
        l = np.clip(np.floor(s.l + .5), 0, N - 1).astype(int); c = RAMP[s.m, l]
        for t, n in ((s.r, "sky"), (s.g, "gold")):
            q = np.clip(np.floor(t * 5 + .5) / 5, 0, .8)[..., None]; k = np.clip(l + (n == "sky"), 0, N - 1); c = c * (1 - q) + RAMP[M[n], k] * q
        return np.dstack([np.floor(rgb(c) + .5), (s.m > 0) * 255.]).astype(np.uint8)
    def image(s): return Image.fromarray(s.arr())
