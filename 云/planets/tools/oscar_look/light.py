"""背后那片光落到街上：露天的栏杆、屋檐、柱子、人，朝光的那条边带一点暖。只在看得见天的地方，只在光来的方向，量很小。
还有金楼离远以后罩的那层雾。"""
import math, numpy as np
from functools import lru_cache
from PIL import Image
from .kit import lab, rgb, hx
from . import depth as D
from .back import SRC
WARM = lab(hx("f09a78")); GOLD = lab(hx("ffc892")); FOG = lab(hx("553842"))
WORLD = [(cam + sx, 2.3 * a, k) for cam, sx, sy, a, b, k in SRC]         # 光源在街上的哪个 x
def toward(x):
    """街上这一列：光在左还是在右、有多亮"""
    s = b = 0
    for wx, a, k in WORLD: d = wx - x; v = k * math.exp(-(d / (a * 2.4)) ** 2); s += v * math.tanh(d / 40); b += v
    return (1 if s >= 0 else -1), min(1, b)
def blend(a, w, t):
    """a：0-255 的颜色；往 w 上靠 t（分四档）"""
    t = np.floor(np.clip(t, 0, .6) * 10 + .5) / 10; o = a.copy(); q = t > 0
    if q.any(): c = lab(a[q].astype(float)); v = np.maximum(c[:, :1], 0); m = w * np.array([1, 1, 1]); m = np.repeat(m[None], len(c), 0); m[:, 0] = np.minimum(m[:, 0], v[:, 0] + .26); o[q] = np.floor(rgb(c * (1 - t[q][:, None]) + m * t[q][:, None]) + .5)
    return o
def box(a, r):
    c = np.pad(a.astype(np.float32), ((r + 1, r), (r + 1, r))).cumsum(0).cumsum(1); n = 2 * r + 1; return (c[n:, n:] - c[:-n, n:] - c[n:, :-n] + c[:-n, :-n]) / n / n
def back_rail(main):
    """高台后沿那圈栏杆，原来断在金楼两边。金楼现在比街走得慢，得有东西隔在中间，看得出它在后面；当中由喷泉挡着"""
    from .parts import room, balustrade
    from .kit import M
    c = room(480, 60); balustrade(c, 34, 178, 50, 18, "stone", 4.4, 8, 90); balustrade(c, 306, 450, 50, 18, "stone", 4.4, 8, 90); a = c.m == M["stone"]; c.l[a] = 5 + (c.l[a] - 5) * 1.3 - 1.2; o = Image.new("RGBA", main.size); o.alpha_composite(c.image(), (2160, 990)); o.alpha_composite(main); return o
class Street:
    def __init__(s, main, near):
        main = back_rail(main); a, b = np.array(main), np.array(near); s.sky = ~((a[..., 3] > 0) | (b[..., 3] > 0)); s.open = box(s.sky, 26); W = a.shape[1]; q = [toward(x) for x in range(W)]; right = np.array([v[0] > 0 for v in q])[None]; amt = np.array([v[1] for v in q])[None]; o = np.clip((s.open - .10) / .35, 0, 1) * amt
        s.main, s.near = (s.edge(z, right, o) for z in (a, b))
    def edge(s, z, right, o):
        m = z[..., 3] > 0; out = ~m if m.mean() < .1 else s.sky; h = lambda k: np.where(right, np.roll(out, -k, 1), np.roll(out, k, 1)) & m; e1 = h(1); e2 = h(2) & ~e1; up = np.roll(out, 1, 0) & m & ~e1; run = lambda q, ax: q & (np.roll(q, 1, ax) | np.roll(q, -1, ax)); flat = up & np.roll(up, 1, 1) & np.roll(up, -1, 1); up = flat | (up & (np.roll(flat, 1, 1) | np.roll(flat, -1, 1))); e1 = run(e1, 0); e2 = run(e2, 0); t = e1 * .50 * o + e2 * .20 * o + up * .28 * o; z = z.copy(); z[..., :3] = blend(z[..., :3].astype(float), WARM, t); return Image.fromarray(z)
    def rim(s, im, x, y):
        """人和主角：站在露天的地方，朝光那一侧的边"""
        x0, y0 = int(min(4799, max(0, x))), int(min(1859, max(0, y - 30))); o = min(1, max(0, (s.open[y0, x0] - .15) / .4)); r, b = toward(x)
        if o * b < .15: return im
        z = np.array(im); m = z[..., 3] > 0; e = m & ~np.roll(m, -r, 1); z[..., :3] = blend(z[..., :3].astype(float), WARM, e * .46 * o * b); return Image.fromarray(z)
@lru_cache(None)
def _tower(im_id, k): a = np.array(_im[0]); q = a[..., 3] > 0; c = lab(a[q][:, :3].astype(float)); t = .44 * k / 8; m = c * (1 - t) + FOG * t; a[q, :3] = np.floor(rgb(m) + .5); return Image.fromarray(a)
_im = [None]
def haze_tower(im, cx): _im[0] = im; return _tower(id(im), int(min(1, max(0, (abs(cx - D.HOME[0]) - 60) / 380)) * 8 + .5))
