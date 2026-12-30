"""画图的底子。一张画布每个像素只有：哪种材质、第几档明暗、是不是自己发光。最后才查色阶变成颜色，
所以全城的颜色数收得住，光也只能一档一档地加，不会出渐变和光晕。
档：0 近黑 … 3 暗墙 … 6 被灯照到 … 10 以上只给真正的光。"""
import sys, math, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, "/Users/jiamulin/Desktop/程序programs/AI Oscar")
from oscarkit.palette import from_lch

N = 17
def ramp(h0, h1, c0, c1, top=.86, bot=.075, mid=None):
    """h 色相暗→亮，c 色度暗→亮（mid 写了就在中间那么高）"""
    out = []
    for i in range(N):
        t = i / (N - 1); L = bot + (top - bot) * t ** 1.06
        c = c0 + (c1 - c0) * t if mid is None else np.interp(t, [0, .55, 1], [c0, mid, c1])
        out.append(from_lch(L, c * min(1, L / .16), h0 + (h1 - h0) * t)[:3])
    return np.array(out, np.uint8)

NAMES = ["none", "stone", "plum", "iron", "copper", "wood", "moss", "marble", "gold", "amber", "pale", "cloth", "water", "sky", "tile", "rose", "clay", "gwater"]
M = {n: i for i, n in enumerate(NAMES)}
RAMPS = np.zeros((len(NAMES), 2, N, 3), np.uint8)      # [材质][0 平时 1 暖光照着][档]
def _set(n, *a, warm=None, **k):
    RAMPS[M[n], 0] = ramp(*a, **k)
    h0, h1, c0, c1 = a
    RAMPS[M[n], 1] = ramp(*(warm or (h0 * .35 + 45 * .65 if h0 < 200 else 35, 72, c0 + .012, c1 + .045)), **k)
_set("stone", 338, 412, .017, .021, warm=(20, 70, .022, .062))
_set("plum", 5, 30, .016, .05)
_set("iron", 318, 420, .010, .016, warm=(20, 70, .016, .055))
_set("copper", 28, 62, .020, .085)
_set("wood", 40, 65, .014, .060)
_set("moss", 185, 165, .014, .035)
_set("marble", 345, 430, .013, .022, warm=(28, 78, .022, .066))
def _keys(n, *ks):
    """直接给几档颜色 (档, 亮度, 色度, 色相)，中间插出来。金属要这样给：暗的压得很深，中间一下子亮起来，最上面近乎奶白"""
    k = np.array(ks, float)
    RAMPS[M[n], :] = np.array([from_lch(*[np.interp(i, k[:, 0], k[:, j]) for j in (1, 2, 3)])[:3] for i in range(N)], np.uint8)
_keys("gold", (0, .075, .020, 22), (2, .150, .044, 30), (4, .225, .066, 38), (5, .285, .078, 45), (6, .385, .094, 56), (7, .495, .110, 66), (8, .590, .122, 73), (9, .668, .129, 78), (10, .735, .130, 82), (11, .790, .122, 85), (12, .842, .104, 89), (13, .892, .078, 93), (14, .935, .054, 96), (16, .972, .034, 98))
_keys("gwater", (0, .10, .018, 200), (3, .24, .024, 190), (5, .38, .030, 160), (7, .53, .048, 110), (9, .68, .072, 92), (11, .82, .074, 90), (13, .92, .050, 94), (16, .97, .030, 98))      # 喷泉的水：暗处还是水，亮处全是大楼的金光
_set("amber", 48, 90, .045, .070, warm=(48, 90, .045, .070), mid=.108)
_set("pale", 190, 160, .012, .020, warm=(190, 160, .012, .020))
_set("cloth", 340, 45, .010, .025)
_set("water", 205, 110, .018, .035)
_set("sky", 20, 50, .012, .036)
_set("tile", 190, 120, .012, .020)
_set("rose", 0, 25, .030, .075)
_set("clay", 32, 55, .030, .080)

def rng(*a): return np.random.default_rng([abs(int(x)) + 7 for x in a])

LAMPS = []                                        # 全城的灯（build.py 画完主图后填）
class Can:
    def __init__(s, w, h):
        s.w, s.h = w, h; s.lamps = []                                    # 灯照到地上的位置，路人按它挑光从哪边来
        s.m = np.zeros((h, w), np.uint8); s.l = np.zeros((h, w), np.float32)
        s.e = np.zeros((h, w), bool); s.k = np.zeros((h, w), bool)      # 自己发光；被暖光照着
    def box(s, x0, y0, x1, y1):
        return slice(max(0, int(y0)), max(0, min(s.h, int(y1)))), slice(max(0, int(x0)), max(0, min(s.w, int(x1))))
    def rect(s, x0, y0, x1, y1, m, l, e=False):
        b = s.box(x0, y0, x1, y1); s.m[b] = M[m]; s.l[b] = l; s.e[b] = e; s.k[b] = False
    def mask(s, pts, kind="poly", width=1):
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        x0, y0 = int(min(xs)) - width - 1, int(min(ys)) - width - 1
        x1, y1 = int(max(xs)) + width + 2, int(max(ys)) + width + 2
        im = Image.new("1", (max(1, x1 - x0), max(1, y1 - y0))); d = ImageDraw.Draw(im)
        q = [(p[0] - x0, p[1] - y0) for p in pts]
        if kind == "poly": d.polygon(q, fill=1)
        elif kind == "oval": d.ellipse([q[0], q[1]], fill=1)
        else: d.line(q, fill=1, width=width)
        a = np.array(im)
        cx0, cy0 = max(0, x0), max(0, y0); cx1, cy1 = min(s.w, x1), min(s.h, y1)
        if cx1 <= cx0 or cy1 <= cy0: return (slice(0, 0), slice(0, 0)), np.zeros((0, 0), bool)
        return (slice(cy0, cy1), slice(cx0, cx1)), a[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0]
    def fill(s, bm, m, l, e=False):
        b, a = bm; s.m[b][a] = M[m]; s.l[b][a] = l; s.e[b][a] = e; s.k[b][a] = False
    def poly(s, pts, m, l, e=False): s.fill(s.mask(pts), m, l, e)
    def oval(s, x0, y0, x1, y1, m, l, e=False): s.fill(s.mask([(x0, y0), (x1, y1)], "oval"), m, l, e)
    def line(s, pts, m, l, width=1, e=False): s.fill(s.mask(pts, "line", width), m, l, e)
    # ---- 光：只给已经有的东西加减档
    def add(s, bm, d, warm=None):
        b, a = bm; a = a & (s.m[b] > 0) & ~s.e[b]; s.l[b][a] += d
        if warm is not None: s.k[b][a] = warm
    def shade(s, x0, y0, x1, y1, d, warm=None):
        b = s.box(x0, y0, x1, y1); s.add((b, np.ones(s.m[b].shape, bool)), d, warm)
    def cut(s, x0, y0, x1, y1):
        b = s.box(x0, y0, x1, y1); s.m[b] = 0; s.l[b] = 0; s.e[b] = False
    def cutm(s, bm): b, a = bm; s.m[b][a] = 0; s.e[b][a] = False
    def cone(s, x, y0, y1, w0, w1, d=1.0, steps=2, warm=True):
        """罩着的灯照在墙上：贴着灯最亮，往下、往外一层层暗。每层的边顺着砖缝走，一皮砖一皮砖地进出，不是一条光滑的弧"""
        r = rng(x, y0, w1); H = y1 - y0; n = max(2, steps + 1); warm and s.lamps.append((x, y1))
        for i in range(n):
            f = 1 - i * (.62 / n); bot = y1 - H * i * (.52 / n) - (0 if i else r.uniform(0, H * .04)); y = y0
            while y < bot:
                h = int(r.integers(4, 8)); e = min(bot, y + h); t = (y - y0) / H; w = (w0 + (w1 - w0) * (1 - (1 - t) ** 1.5)) * f; end = max(0, (e - bot) / H + .16) / .16 if i else 0; w *= 1 - .45 * min(1, end) ** 2
                L, R = x - w + r.integers(-3, 4) * min(1, t * 5), x + w + r.integers(-3, 4) * min(1, t * 5); b = s.box(L, y, R, e); a = np.ones(s.m[b].shape, bool)
                s.add((b, a), d * (.40, .55, .65, .7)[min(i, 3)], warm); y += h
    def pool(s, x, y, rx, ry, d=1.0, steps=2, warm=True):
        for i in range(steps):
            f = 1 - i * .36
            s.add(s.mask([(x - rx * f, y - ry * f), (x + rx * f, y + ry * f)], "oval"), d, warm)
    def grain(s, x0, y0, x1, y1, amt=1.0, cell=(9, 5), dens=.22, seed=0, only=None):
        """材质：成片地旧。一片砖、一块补过的墙、一大块潮印，都有自己的边界，砖缝对得齐；别处留平。不撒零碎的短条"""
        b = s.box(x0, y0, x1, y1); H, W = s.m[b].shape
        if H < 6 or W < 6: return
        r = rng(seed, x0, y0); X0, Y0 = b[1].start, b[0].start; bw, bh = max(8, int(cell[0])), max(4, int(cell[1])); add = np.zeros((H, W), np.float32)
        for _ in range(max(1, int(H * W * dens / 2600))):
            cx, cy = r.uniform(0, W), r.uniform(0, H); t = r.random()
            if t < .55 and H > 22:                                          # 一片露出来的砖：一皮一皮，两头参差，整片亮半档，个别几块再亮
                n = int(r.integers(3, 7)); y = int(cy // bh) * bh; m = r.uniform(1.6, 3.4) * bw
                for k in range(n):
                    w = m * (1 - abs(k - n / 2) / n) + r.uniform(0, bw * .6); a, e = int((cx - w) // bw), int((cx + w) // bw)
                    for q in range(a, e + 1): u = q * bw + (k % 2) * (bw // 2); z = slice(max(0, u), max(0, u + bw - 1)); add[max(0, y + k * bh):max(0, y + k * bh + bh - 1), z] = amt * (1.15 if r.random() < .16 else .6)
            else:                                                           # 一大块潮印或补丁：边是折的
                w, h = min(W * .3, r.uniform(16, 52)), min(H * .34, r.uniform(8, 30)); im = Image.new("1", (W, H)); d = ImageDraw.Draw(im)
                d.polygon([(cx - w, cy - h * r.uniform(.5, 1)), (cx - w * .2, cy - h), (cx + w * .9, cy - h * r.uniform(.4, .9)), (cx + w, cy + h * .5), (cx + w * .3, cy + h), (cx - w * .8, cy + h * r.uniform(.5, 1))], fill=1); add[np.array(im)] = amt * (.6 if t > .8 else -.55)
        ok = (s.m[b] > 0) & ~s.e[b]; ok &= s.m[b] != M["gold"]
        if only: ok &= s.m[b] == M[only]
        s.l[b][ok] += add[ok]
    def stains(s, x0, y0, x1, y1, n, seed=0, d=-.8, long=(8, 40)):
        """雨水从台口、窗台往下拖的印子，头重脚轻"""
        r = rng(seed, x0, y1)
        for _ in range(n):
            x = int(r.integers(x0, max(x0 + 1, x1))); L = max(18, int(r.integers(*long))); w = int(r.choice([2, 3, 3, 5])); q = d * (.7 if w < 4 else .5)
            y = int(y0); r.random() > .7 and (q := q * .6)                      # 都从台口开始往下拖，墙中间不凭空冒一道
            s.shade(x, y, x + w, min(y + L, y1), q)
            if w > 1: s.shade(x + int(r.integers(0, w)), min(y + L, y1), x + w, min(y + int(L * 1.4), y1), q * .8)
    def fall(s, x0, y0, x1, y1, a, b, steps=4, seed=0):
        """一面墙从上到下慢慢变 a→b 档，切成几大块，块边高低错开"""
        r = rng(seed, x0, y0, 5)
        for i in range(steps):
            t = (i + .5) / steps; v = a + (b - a) * t
            ya, yb = y0 + (y1 - y0) * i / steps, y0 + (y1 - y0) * (i + 1) / steps
            x = x0
            while x < x1:
                w = int(r.integers(18, 70)); o = int(r.integers(-5, 6)) if i else 0
                s.shade(x, ya + o, min(x + w, x1), y1, v if i == 0 else (b - a) / steps); x += w
            if i == 0: pass
    def paste(s, o, x, y, d=0):
        b = s.box(x, y, x + o.w, y + o.h); sy, sx = b[0].start - int(y), b[1].start - int(x)
        q = (slice(sy, sy + b[0].stop - b[0].start), slice(sx, sx + b[1].stop - b[1].start)); a = o.m[q] > 0
        for n in "mlek": getattr(s, n)[b][a] = getattr(o, n)[q][a]
        if d: s.l[b][a & ~o.e[q]] += d
        s.lamps += [(p + x, v + y) for p, v in o.lamps]
    def flip(s):
        for n in "mlek": setattr(s, n, getattr(s, n)[:, ::-1].copy())
        return s
    def rgba(s, tint=None):
        i = np.clip(np.floor(s.l + .5), 0, N - 1).astype(int)
        out = np.zeros((s.h, s.w, 4), np.uint8); out[..., :3] = RAMPS[s.m, s.k.astype(int), i]; out[..., 3] = (s.m > 0) * 255
        out[s.m == 0] = 0
        return out
    def image(s): return Image.fromarray(s.rgba())
