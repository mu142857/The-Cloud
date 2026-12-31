"""三家打工的近景用的画板。颜色全从金融街的 oscar_look/kit.py 来，多加了触手（肤色抄 hero_legs.gdshader）、肉、皮鞋几样。
每样东西先画剪影，再按「鼓起来的形体」算受光：vol() 鼓一块，limb() 一根圆的。光一档一档的，没有渐变，也没有半透明。"""
import math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from oscar_look import kit

ROOT = Path(__file__).resolve().parents[3]
FONT = ImageFont.truetype(str(ROOT / "fonts/PixelFont_ui.ttf"), 14)
W, H = 480, 270
N = kit.N
MORE = {
    "octo": "4a2234 6b2f3c 8c4040 a9553f c26d4b d78a5e",                     # 主角触手那六档，一个不差
    "meat": "2a1118 47191d 6b2a26 8b3f30 a85a3c c57b50 dca070",
    "fat":  "7a4a38 a97552 cfa274 e6c698 f4e2be",
    "soup": "2e1416 4e2119 74351f 9a5026 bd7030 d99544 efbf6c",
    "shoe": "0e0c14 17161f 22232f 323644 4a5264 6d7a8d 9fb0bd dfe9ea",       # 擦亮的黑皮
    "dull": "1d191f 2c272d 3b3539 4b4446 5c5453 6e6560 80766d",              # 没擦的，蒙着灰
    "toad": "1c1618 332a24 4c4030 675740 85714f a58e63 c4ad7e e0cd9f",
    "ham":  "3a2119 5a3522 82522d ab7739 cd9a55 e4c084 f3dfb4",             # 仓鼠的金毛
    "grey": "1f1d28 332f3e 4b4757 676271 868190 a9a3ac cbc5c4",             # 犀牛皮
    "liz":  "12231f 1f3a30 305843 4b7a52 74995f a3b878 d3d79e",             # 蜥蜴
    "horn": "1a0f14 2e1a19 4a2a20 6b3f26 925c30 bd8544 e2b86c f8e6b4",      # 擦亮的羊蹄
    "pink": "3d1a24 69303a 96505012 b8706a d79a8a efc4ae".replace("5012", "50"),
}
for n, s in MORE.items():
    if n in kit.NAMES: continue
    kit.NAMES.append(n); kit.M[n] = len(kit.NAMES) - 1
    a = np.array([kit.lab(kit.hx(q)) for q in s.split()]); t = np.linspace(0, len(a) - 1, N)
    if n == "octo": a = a[np.round(t).astype(int)]; q = a
    else: q = np.stack([np.interp(t, range(len(a)), a[:, i]) for i in range(3)], 1)
    kit.RAMP = np.concatenate([kit.RAMP, q[None]])
OCTO = [0, 2, 4, 7, 9, 11]                       # 触手的六档在 12 档里的位置


def rng(*k): return kit.rng(*k)


def cur(pts, closed=True, n=7):
    p = np.array(pts, float); k = len(p); at = (lambda i: p[i % k]) if closed else (lambda i: p[min(max(i, 0), k - 1)]); out = []
    for i in range(k if closed else k - 1):
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        for t in np.arange(n) / n: out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out if closed else out + [p[-1]])


def turn(pts, deg, cx=0, cy=0, dx=0, dy=0):
    q = math.radians(deg); c, s = math.cos(q), math.sin(q); return [((x - cx) * c - (y - cy) * s + cx + dx, (x - cx) * s + (y - cy) * c + cy + dy) for x, y in pts]


def dist(a, R):
    """每格离边多远，最多量到 R。"""
    h, w = a.shape; R = int(math.ceil(R)); big = R + 1.0; row = np.full((h, w), big); run = np.zeros(h)
    for x in range(w): run = np.where(a[:, x], run + 1, 0); row[:, x] = np.minimum(row[:, x], np.where(run > x, big, run))
    run = np.zeros(h)
    for x in range(w - 1, -1, -1): run = np.where(a[:, x], run + 1, 0); row[:, x] = np.minimum(row[:, x], np.where(run > w - 1 - x, big, run))
    out = row ** 2
    for d in range(1, R + 1):
        out[d:] = np.minimum(out[d:], row[:-d] ** 2 + d * d); out[:-d] = np.minimum(out[:-d], row[d:] ** 2 + d * d)
    return np.where(a, np.sqrt(out), 0)


def net(h, w, cx, cy, seed, ox=0, oy=0):
    """三角网上的明暗 -1..1，块边是直的，像剪纸。"""
    r = np.random.default_rng(abs(int(seed))); gx, gy = (w + ox) // cx + 3, (h + oy) // cy + 3; v = r.uniform(-1, 1, (gy, gx)); y, x = np.mgrid[oy:oy + h, ox:ox + w].astype(float)
    x = x + 1.7 * np.sin(y / 5 + seed); x = np.clip(x, 0, None); i, j = (y // cy).astype(int), np.clip(x // cx, 0, gx - 2).astype(int); u, q = x / cx - j, y / cy - i
    a, b, c, d = v[i, j], v[i, j + 1], v[i + 1, j], v[i + 1, j + 1]; return np.where(u + q < 1, a + (b - a) * u + (c - a) * q, d + (c - d) * (1 - u) + (b - d) * (1 - q))


SUN = (-.46, -.66, .60)


class B(kit.K):
    sun = SUN

    def shade(s, a, d, r=0, g=0, only=None):
        a = a & (s.m > 0)
        if only: a = a & np.isin(s.m, [kit.M[q] for q in ([only] if isinstance(only, str) else only)])
        s.l[a] += d[a] if isinstance(d, np.ndarray) else d; s.r[a] += r; s.g[a] += g

    def blob(s, pts, n=7): return s.area(cur(pts, True, n))

    def vol(s, a, m, lo, hi, r=12, seed=1, rough=.35, sun=None, flat=0.0, r_=0, g=0):
        """把剪影 a 鼓起来上色：lo 背光、hi 迎光，r 是边上圆进去几格。"""
        ys, xs = np.nonzero(a)
        if not len(ys): return a
        y0, y1, x0, x1 = max(0, ys.min() - 1), ys.max() + 2, max(0, xs.min() - 1), xs.max() + 2; q = a[y0:y1, x0:x1]
        p = np.pad(q, 2); d = np.minimum(dist(p, r), r); z = np.sqrt(np.maximum(0, r * r - (r - d) ** 2))
        for _ in range(2): z = (z + np.roll(z, 1, 0) + np.roll(z, -1, 0) + np.roll(z, 1, 1) + np.roll(z, -1, 1)) / 5
        gy, gx = np.gradient(z); L = np.array(sun or s.sun); L = L / np.linalg.norm(L); k = 1 / np.sqrt(gx ** 2 + gy ** 2 + 1); t = ((-gx * L[0] - gy * L[1] + L[2]) * k)[2:-2, 2:-2]
        t = np.clip((t + .25) / 1.22, 0, 1); hh, ww = q.shape
        v = lo + (hi - lo) * t + rough * net(hh, ww, 9, 8, seed) + flat * np.linspace(1, -1, hh)[:, None]
        v = np.array(Image.fromarray((np.clip(np.floor(v + .5), 0, N - 1) * 20).astype(np.uint8)).filter(ImageFilter.MedianFilter(3))) / 20.0
        v = np.where(v == 0, np.clip(np.floor(lo + (hi - lo) * t + .5), 0, N - 1), v)
        l = np.zeros((s.h, s.w), np.float32); l[y0:y1, x0:x1] = v; s.put(a, m, l, r_, g); return a

    def limb(s, pts, r0, r1, m, lo, hi, cups=0, n=9, seed=0, fold=0.0, ease=1.0):
        """一根圆的：胳膊、勺柄、触手。cups：1 / -1 吸盘在走向的右手边 / 左手边，0 没有。"""
        q = cur(pts, False, n); seg = np.hypot(*(q[1:] - q[:-1]).T); acc = np.concatenate([[0], np.cumsum(seg)]); tot = acc[-1]
        rad = r0 + (r1 - r0) * (acc / tot) ** ease; pad = max(r0, r1) + 2
        x0, x1 = int(max(0, q[:, 0].min() - pad)), int(min(s.w, q[:, 0].max() + pad)); y0, y1 = int(max(0, q[:, 1].min() - pad)), int(min(s.h, q[:, 1].max() + pad))
        if x1 <= x0 or y1 <= y0: return np.zeros((s.h, s.w), bool)
        y, x = np.mgrid[y0:y1, x0:x1].astype(float); x += .5; y += .5; best = np.full(x.shape, 1.0); W1 = np.zeros(x.shape); W2 = np.zeros(x.shape); S = np.zeros(x.shape); C = np.zeros(x.shape); R = np.ones(x.shape)
        for i in range(len(q) - 1):
            a, d = q[i], q[i + 1] - q[i]; dd = max(float(d @ d), 1e-6); t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / dd, 0, 1); r = rad[i] + (rad[i + 1] - rad[i]) * t
            wx, wy = (x - a[0] - d[0] * t) / r, (y - a[1] - d[1] * t) / r; mm = np.hypot(wx, wy); hit = mm <= best if cups else mm < best
            best = np.where(hit, mm, best); W1 = np.where(hit, wx, W1); W2 = np.where(hit, wy, W2); S = np.where(hit, acc[i] + seg[i] * t, S); R = np.where(hit, r, R); C = np.where(hit, (d[0] * wy - d[1] * wx) / math.sqrt(dd), C)
        on = best < 1; z = np.sqrt(np.maximum(0, 1 - W1 ** 2 - W2 ** 2)); L = s.sun; t = np.clip((W1 * L[0] + W2 * L[1] + z * L[2] + .45) / 1.4, 0, 1)
        mask = np.zeros((s.h, s.w), bool); mask[y0:y1, x0:x1] = on; l = np.zeros((s.h, s.w), np.float32)
        if m == "octo":
            v = np.floor(np.clip(t * 5 * (hi / 5) + .5 + .3 * np.sin(S / 5.0 + seed), lo, 5)).astype(int); l[y0:y1, x0:x1] = np.array(OCTO)[v]
            s.put(mask, m, l)
            if cups:
                pitch = 1.0; at = max(r0, r1) * .9; k = 0; holes = []
                while at < tot - 1.5:
                    i = min(np.searchsorted(acc, at), len(q) - 1); r = rad[i]; d = q[i] - q[i - 1]; d = d / max(np.hypot(*d), 1e-6); nx, ny = -d[1] * cups, d[0] * cups
                    holes.append((q[i][0] + nx * r * .58, q[i][1] + ny * r * .58, max(.9, r * .34), d)); at += max(2.6, r * pitch)
                yy, xx = np.mgrid[:s.h, :s.w]
                for hx_, hy_, hr, d in holes:
                    ex, ey = xx + .5 - hx_, yy + .5 - hy_; al = ex * d[0] + ey * d[1]; ac = -ex * d[1] + ey * d[0]; e = np.hypot(al / hr, ac / (hr * .72))
                    s.put((e <= 1) & mask, "fat", 5.4); s.put((e <= 1) & mask & (ey > hr * .2), "fat", 3.8)
                    if hr > 1.7: s.put((e <= .5) & mask, "octo", 2)
        else:
            v = lo + (hi - lo) * t + (fold * np.sin(S / 2.6 + seed + C * 1.5) * (np.abs(C) < .9) if fold else 0); l[y0:y1, x0:x1] = np.clip(np.floor(v + .5), 0, N - 1); s.put(mask, m, l)
        return mask

    def under(s, a, dx, dy, d=-1.4, only=None, on=None):
        """a 投在后头东西上的影子，先叫它再画 a。"""
        o = np.zeros_like(a); h, w = a.shape; o[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)] = a[max(0, -dy):h - max(0, dy), max(0, -dx):w - max(0, dx)]
        if on is not None: o &= on
        s.shade(o, d, only=only)
        if getattr(s, "sh", None) is not None and only is None: s.sh |= o & (s.m == 0)      # 拆层导出时，落在别的层上的影子单独记下来

    def text(s, t, x, y, m="cloth", l=9): im = Image.new("1", (s.w, s.h)); ImageDraw.Draw(im).text((x, y), t, font=FONT, fill=1); s.put(np.array(im), m, l)

    def copy(s):
        o = B(s.w, s.h)
        for n in "mlrg": setattr(o, n, getattr(s, n).copy())
        return o

    def eye(s, x, y, rx, ry, look=(0, 0), lid=0.0, white=("cloth", 10), low=0.0, pr=None):
        """眼睛：lid 上眼皮盖下来几成，low 下眼皮抬上来几成。look 往哪看，-1..1。"""
        a = s.disc(x, y, rx, ry); yy = np.mgrid[:s.h, :s.w][0] + .5; vis = a & (yy > y - ry + 2 * ry * lid) & (yy < y + ry - 2 * ry * low); s.put(vis, *white); s.put(vis & (yy < y - ry + 2 * ry * lid + 1.2), white[0], white[1] - 3)
        pr = pr or max(1.4, rx * .45); px, py = x + look[0] * (rx - pr), y + look[1] * (ry - pr); s.put(s.disc(px, py, pr, pr * 1.15) & vis, "cloth", 0)
        if vis.any() and lid < .6: s.put(s.disc(px - pr * .35, py - pr * .45, max(.75, pr * .32)) & vis, "cloth", 11)
        return a


def font_w(t): return int(FONT.getlength(t))


def plate(im, t, x, y, side="c", tone=(255, 225, 162)):
    """游戏里那种深底小字牌。x 是中线。"""
    d = ImageDraw.Draw(im); w = font_w(t) + 12; x0 = round(x - w / 2); x0 = min(max(4, x0), W - 4 - w); d.rectangle([x0, y, x0 + w - 1, y + 18], fill=(22, 18, 28)); m = Image.new("1", im.size); ImageDraw.Draw(m).text((x0 + 6, y + 1), t, font=FONT, fill=1); im.paste(tone, mask=m); return x0, w


def strip(items, path, cols=3, note=20):
    """分步图：每格 480×270 原大，上头写这一步在干什么。"""
    rows = -(-len(items) // cols); o = Image.new("RGB", (cols * (W + 6) + 6, rows * (H + note + 6) + 6), (12, 12, 16)); d = ImageDraw.Draw(o)
    for i, (im, t) in enumerate(items):
        x, y = 6 + (i % cols) * (W + 6), 6 + (i // cols) * (H + note + 6); o.paste(im, (x, y + note)); m = Image.new("1", o.size); ImageDraw.Draw(m).text((x + 2, y + 2), f"{i + 1}  {t}", font=FONT, fill=1); o.paste((232, 220, 190), mask=m)
    o.save(path)
