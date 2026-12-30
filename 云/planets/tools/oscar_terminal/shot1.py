"""图一 · 接收机大厅：人和行李从光里落下来。世界坐标左上角 (180, 322)"""
import math, numpy as np
from PIL import Image
from .kit import *
from .parts import *
from .things import *
from . import folk, hero as HE
FL = 238; MX, MY = 226, 74                                              # 楼面；喇叭口正中、口沿
def lamps(full=1.0): return [Light(MX, MY + 2, 2.7 * full, 60, 32, "q", 1.35, .06, 60), Light(MX, 196, .5 * full, 38, 20, "q", None, 1, 40)]
WARM = Light(418, 118, 1.0, 46, 22, "a")
def beam(c, k=1.0, x=MX, y=MY, w=82, reach=96, seed=5, only=None):
    """看得见的那束光：口沿底下最亮，越往下越散、越暗；一缕缕长短不一，边上不齐，墙砖一直透得出来"""
    r = rng(seed); W = c.w; X = np.arange(W); n = np.zeros(W); i = 0
    while i < W: q = int(r.integers(2, 9)); n[i:i + q] = r.uniform(-1, 1); i += q
    d = np.clip(c.Y - y, 0, None); u = np.abs(c.X - x) / (w + d * .28); prof = np.clip(1.06 - u ** 2 * (1.0 + .2 * n[None]), 0, 1); L_ = reach * (1 + .34 * n); I = np.exp(-d / L_[None]) * prof * (c.Y >= y) * k; I = np.floor(I * 9 + .5) / 9
    on = c.m > 0
    if only is not None: on = on & only
    c.l[on] += (I * 5.6)[on]; c.q[on] = np.maximum(c.q, np.clip(I * 1.05, 0, .84))[on]
    h = I > .9; c.put(h & on, "warp", 9.4 + np.broadcast_to(n[None] > .2, h.shape) * .8, 0); return I
def hall_beyond(c):
    """右边门洞外：远远的那一头。两层墙、一条排着队的廊子，最高最远处有一扇安静的门"""
    f = K(); f.rect(396, 0, 480, 270, "far", 2.4); n = noise(270, 480, 40, 10, 8); f.shade(f.Y > 70, .5); f.shade(f.Y > 112, .5)
    for x in (401, 428, 455):
        f.rect(x - 2, 0, x + 20, 122, "far", 3.6); f.rect(x, 0, x + 18, 120, "night", 1); f.rect(x + 8, 0, x + 10, 120, "far", 3.4); [f.rect(x, y, x + 18, y + 1, "far", 3.6) for y in (44, 84)]; f.rect(x - 3, 120, x + 21, 122, "far", 5.2)
    for x, y in ((405, 34), (415, 62), (433, 38), (443, 96), (459, 30), (468, 92), (433, 70), (411, 104)): f.rect(x, y, x + 1, y + 1, "night", 8)
    r = rng(6); x = 398
    while x < 480:                                                          # 远远一条排着的队
        h = int(r.integers(9, 19)); w = int(r.integers(5, 9)); hd = max(3, w - 2); f.put(f.blob([(x, 152), (x, 152 - h * .6), (x + w * .5, 152 - h * .75), (x + w, 152 - h * .6), (x + w, 152)]), "far", 1.2); f.put(f.disc(x + w * .5, 152 - h * .82, hd * .55, hd * .6), "far", 1.4); x += w + int(r.integers(1, 5))
    f.rect(396, 152, 480, 154, "far", 6); f.rect(396, 154, 480, 164, "far", 3.4); f.rect(396, 162, 480, 164, "far", 2); f.rect(396, 164, 480, 270, "far", 2.8)
    f.rect(448, 66, 480, 68, "far", 6); f.rect(448, 68, 480, 80, "far", 3); f.rect(448, 78, 480, 80, "far", 1.8); f.rect(462, 45, 472, 66, "far", 4.6); f.rect(464, 48, 470, 66, "warp", 5.6, 0); f.rect(465, 49, 469, 66, "warp", 7.6, 0)
    for R_ in (17, 10): q = f.disc(467, 60, R_, R_ * .8); f.q[q] += .2; f.l[q] += .5
    f.shade(f.Y > 176 + n * 9, .9); f.shade(f.Y > 200 + n * 9, .9); c.over(f)
def back():
    c = K(); hall_beyond(c); w = K(); tiles(w, 0, 0, 372, 206, 4.1, seed=11, fall=(-.75, .1))
    w.rect(0, 146, 372, 154, "stone", 4.4); [w.rect(x, 146, x + 1, 154, "stone", 3.4) for x in range(17, 372, 17)]; w.rect(0, 145, 372, 146, "tile", 1.8); w.rect(0, 154, 372, 155, "tile", 1.6); w.ny[146, 0:372] = -.6
    slabs(w, 0, 211, 372, FL, 3, 52, 27, 4); mould(w, 0, 372, 205, [(2, 4.4, 0), (4, 3.4, 0)], "stone", 3); w.rect(0, 207, 372, 208, "brass", 4.6)
    [words(w, t, 88, y, "stone", 3, 12, g, 1.0, "m", 0) for t, y, g in (("接收", 74, 6), ("ARRIVALS", 94, 1), ("ARRIVÉES", 111, 1))]
    clear(w, 46, 72, 134, 128)
    for x, n in ((52, 40), (112, 26), (300, 34), (348, 50)): stain(w, x, 155 if x < 200 else 60, n, 3, x)
    column(w, 18, 0, FL, 30, 3, band=(142,)); column(w, 384, 0, FL, 26, 3, band=(142,))
    # 门洞上头的过梁和牌子
    slabs(w, 397, 0, 480, 26, 2.6, 60, 26, 8); mould(w, 397, 480, 24, [(3, 3.6, 0), (4, 2.6, 0)], "stone", 0)
    return c, w
def front_floor(c):
    """落客台的楼面和往右下去的台阶。磨得发亮，映着上面的光"""
    slabs(c, 0, FL + 3, 398, 270, 2, 70, 37, 9, vein=.4); c.rect(0, FL, 398, FL + 2, "stone", 4.6); c.ny[FL:FL + 2, 0:398] = -1; c.rect(0, FL + 2, 398, FL + 3, "brass", 5)
    steps(c, 398, FL + 8, 5, 18, 8, 270, 3.2)
def reflect(a, y0, y1, rays, people=.2, x0=0, x1=480):
    """磨光楼面。灯往下拉成几条长光，上宽下窄、一段段错开一格；人和墙只留很淡的一整片影子，不碎。
    rays：(哪一列, 半宽, 多亮, 颜色, 拉多长)"""
    s = a.astype(float); n = y1 - y0; W3 = np.array([.3, .59, .11]); X = np.arange(a.shape[1]) + .5; w = np.array([1, 2, 3, 2, 1]) / 9
    m = np.stack([np.convolve(s[y0 - 34:y0 - 6, :, :3].mean(0)[:, i], w, "same") for i in range(3)], 1); q = slice(x0, x1)          # 影子：身子下半截的颜色，上下抹匀
    for d in range(n):
        f = (1 - d / n) ** 1.3; g = d // 5; o = (0, 1, 0, -1)[g % 4] * (d > 5); r = np.floor(np.roll(m, o, 0) * people * f / 6 + .5) * 6; r *= (np.roll(m, o, 0) @ W3 > 34)[:, None]; t = s[y0 + d, :, :3] + r * .7
        for x, h, k, c, L_ in rays:
            if d >= L_: continue
            u = d / L_; b = h * (1 - .2 * u) + (.4, 0, .6, 0)[(g + int(x)) % 4]; e = np.abs(X - x - o); v = k * (1 - u) ** .8; I = np.where(e < b * .45, v, np.where(e < b, v * .5, 0)); I = np.floor(I * 8 + .5) / 8; t += I[:, None] * np.array(c)
        a[y0 + d, q, :3] = np.clip(t[q], 0, 255)
    return a
def merge(p, k, dim):
    """离得远、不是主角：同一种料子里的明暗往平均靠，压暗一点"""
    for v in np.unique(p.m[p.m > 0]): b = p.m == v; p.l[b] += (p.l[b].mean() - p.l[b]) * k
    on = p.m > 0; p.l[on] -= dim; p.a[on] *= 1 - k * .7; p.q[on] *= 1 - k * .7; return p
def put_person(c, who, x, y, L, flip=False, upend=False, dim=0, flat=0, **o):
    p, f = folk.person(who, flip, **o)
    if upend: p.upend()
    p.l -= dim; p.cx += x - 60; p.cy += y - 108; light(p, L, .42, 1.3, .55, .45); p.cx -= x - 60; p.cy -= y - 108; merge(p, flat, 0) if flat else None; c.over(p, x - 60, y - 108); return f
def draw(R=None, people=True, k=1.0):
    L = lamps(k); c, w = back(); light(w, L + [WARM], .55, 1.3, .6); corners(w, 1.1, MX); beam(w, .8 * k); c.over(w); pass
    # 后头掉着的：毛牛只来得及露出下半身，石头人已经倒插在行李里
    g = K()
    if people: put_person(g, "yak", 146, 150, L); g.m[:MY + 2] = 0
    m = K(); hose(m, [(104, -6), (106, 24), (122, 40), (142, 32)], 5); hose(m, [(352, -6), (348, 26), (330, 40), (310, 32)], 5); hose(m, [(78, -6), (72, 26), (50, 50), (44, 90), (46, 146)], 3); bell(m, MX, MY); 
    m.rect(MX - 103, MY, MX + 103, MY + 3, "warp", 8.6, 0); [m.put(m.area([(MX + a - w_, MY + 2), (MX + a + w_, MY + 2), (MX + a + w_ - 3, MY + 5), (MX + a - w_ + 3, MY + 5)]), "warp", 10.4, 0) for a, w_ in ((-62, 24), (0, 30), (62, 24))]
    m.rect(MX - 37, 21, MX + 37, 37, "iron", 1.4); m.rect(MX - 37, 21, MX + 37, 22, "brass", 6.6); m.rect(MX - 37, 36, MX + 37, 37, "brass", 3.6); words(m, "ZPB-r9015", MX, 22, "brass", 7.4, 12, 0, 0)
    light(m, [Light(MX, MY + 26, .9, 60, 30, "q", None, 1, 70), WARM], .25, 1.5, .4, .3); g.over(m)
    h = K(); 
    if people: put_person(h, "cairn", 293, 266, L, upend=True, dim=2)
    heap(h, 88, 322, FL, 184, 4); light(h, L, .4, 1.35, .5, .4); 
    fl = K(); front_floor(fl)
    for i in range(5): x = 402 + i * 18; y = FL + 8 + i * 8; fl.rect(x, y - 30, x + 2, y, "brass", 2.8)
    fl.line([(398, FL - 22), (404, FL - 22), (482, FL + 13)], "brass", 4.6, 2); light(fl, L + [WARM], .5, 1.1, .45); fl.shade(fl.box(96, FL + 3, 320, FL + 6), -1)
    s = K()
    for x, y, W_, H_, a, mt, sd, kd in ((112, 180, 26, 17, .7, "red", 1, "箱"), (204, 180, 24, 15, -.5, "teal", 6, "箱"), (344, 168, 20, 13, 1.1, "ochre", 2, "布")): q = K(); bag(q, x, y, W_, H_, a, mt, 4.6, sd, kd); light(q, L, .4, 1.35, .5); s.over(q)
    if people: put_person(s, "hermit", 314, 206, L, upend=True)
    
    q = K(); receipt_box(q, 350, FL); tape(q, [(350, FL - 22), (347, FL - 12), (338, FL - 7), (330, FL - 9), (324, FL - 3), (338, FL - 2), (360, FL - 3), (378, FL - 1)], 5); light(q, L + [WARM], .45, 1.3, .5); s.over(q)
    if people: put_person(s, "pangolin", 412, FL + 16, L + [WARM], True, shout=True)
    lm = K(); lm.rect(396, 108, 418, 110, "brass", 4.6); lm.line([(398, 118), (410, 110)], "brass", 3.4, 2); lamp(lm, 417, 117, 5); light(lm, [WARM], .3, 1, .3)
    for o in (g, h, fl, s, lm): c.over(o)
    im = c.image(R); 
    if people: H, (hx, hy) = HE.falling(); HE.paste(im, HE.lit(H, L, 232 - hx, 149 - hy, .7), 232 - hx, 149 - hy)
    T = (40, 84, 74); a = reflect(np.array(im), FL + 3, 270, [(146, 2, .4, T, 20), (163, 4, .5, T, 27), (188, 3, .55, T, 24), (209, 6, .75, T, 40), (231, 8, .95, T, 46), (252, 4, .7, T, 36), (274, 5, .55, T, 29), (303, 3, .4, T, 21)], .16, 0, 396); im = Image.fromarray(a)
    n = K(); trolley(n, -34, 272, 1.2); light(n, L, .05, .7, .35, .3); im.alpha_composite(n.image(R)); return motes(im, L)
def corners(c, d=1.2, x=240, y=130, only=("tile", "stone", "brass")):
    """离光远的四角沉下去，一档一档的"""
    u = np.sqrt(((c.cx - x) / 250) ** 2 + ((c.cy - y) / 170) ** 2); c.shade(c.m > 0, 0); b = np.isin(c.m, [M[n] for n in only]); c.l[b] -= (np.clip((u - .62) / .5, 0, 1) * d)[b]
def motes(im, L, n=26, seed=3):
    """光里飘着的细灰：单格的亮点，只在光里有"""
    r = rng(seed); a = np.array(im)
    for i in range(n):
        x, y = int(MX + r.normal(0, 50)), int(MY + 8 + r.uniform(0, 1) ** 1.5 * 130)
        if 0 <= x < 480 and y < 225: a[y, x, :3] = np.clip(a[y, x, :3].astype(int) + (50, 74, 66), 0, 255)
    return Image.fromarray(a)
