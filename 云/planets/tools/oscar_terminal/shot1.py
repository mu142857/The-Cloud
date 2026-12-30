"""图一 · 接收机大厅：人和行李从光里落下来。世界坐标左上角 (180, 322)"""
import math, numpy as np
from PIL import Image
from .kit import *
from .kit import K as Canvas
from .parts import *
from .things import *
from .stuff import bevel
from .walls import column
from . import walls as V
from . import folk, hero as HE
FL = 238; MX, MY = 226, 74                                              # 楼面；喇叭口正中、口沿
def lamps(full=1.0): return [Light(MX, MY + 2, 2.7 * full, 60, 32, "q", 1.35, .06, 60), Light(MX, 196, .5 * full, 38, 20, "q", None, 1, 40)]
WARM, WARM2 = Light(418, 118, 1.5, 46, 22, "a"), Light(612, 118, 1.2, 46, 22, "a")
def beam(c, k=1.0, x=MX, y=MY, w=82, reach=96, seed=5, only=None):
    """看得见的那束光：口沿底下最亮，越往下越散、越暗；一缕缕长短不一，边上不齐，墙砖一直透得出来"""
    r = rng(seed); W = c.w; X = np.arange(W); n = np.zeros(W); i = 0
    while i < W: q = int(r.integers(2, 9)); n[i:i + q] = r.uniform(-1, 1); i += q
    d = np.clip(c.Y - y, 0, None); u = np.abs(c.X - x) / (w + d * .28); prof = np.clip(1.06 - u ** 2 * (1.0 + .2 * n[None]), 0, 1); L_ = reach * (1 + .34 * n); I = np.exp(-d / L_[None]) * prof * (c.Y >= y) * k; I = np.floor(I * 9 + .5) / 9
    on = c.m > 0
    if only is not None: on = on & only
    c.l[on] += (I * 5.6)[on]; c.q[on] = np.maximum(c.q, np.clip(I * 1.05, 0, .84))[on]
    h = I > .9; c.put(h & on, "warp", 9.4 + np.broadcast_to(n[None] > .2, h.shape) * .8, 0); return I
W1, H1 = 700, 278                                                      # 大厅画到电梯间门口为止，图的右边接着电梯间
def back():
    """一整面墙，从机器后头一直铺到电梯间。柱子右边离机器远，砖自己暗下来，只剩一盏壁灯"""
    w = V.sub(V.whole(2)[0], 0, W1, 0, H1); w.l[w.m > 0] -= (.5 * np.clip((w.X - 384) / 20, 0, 1) * np.clip((700 - w.X) / 190, 0, 1))[w.m > 0]      # 整面墙在 walls.whole() 里一次画好，电梯间接着用
    V.tiles(w, 35, 157, ((0, 0), (0, 0), (0, 1), (0, 2), (0, 3)), 1); V.tiles(w, 318, 86, ((2, 2), (1, 3), (2, 2)), 2); V.tiles(w, 398, 166, ((1, 1), (0, 2), (0, 2), (0, 3)), 3); V.crack(w, [(446, 0), (441, 19), (448, 38), (442, 57), (447, 74)], 4, ((2, (460, 50)),))
    [words(w, t, 88, y, "stone", 3, 12, g, 1.0, "m", 0) for t, y, g in (("接收", 74, 6), ("ARRIVALS", 94, 1), ("ARRIVÉES", 111, 1))]
    for x, y, n in ((52, 155, 44), (348, 114, 34), (444, 70, 66), (602, 60, 50)): V.seep(w, x, y, n, 5, x)
    column(w, 18, 0, FL, 30, 3, band=(142,)); column(w, 384, 0, FL, 26, 3, band=(142,)); column(w, 640, 0, FL, 26, 2.8, band=(142,)); V.fine(w); return w
def front_floor(c):
    """楼面：一条平地，从机器底下通到电梯门口。磨得发亮，映着上面的光"""
    c.over(V.sub(V.whole(2)[1], 0, W1, 0, H1))
def left_luggage(c, L):
    """行李处：靠墙一排旧木格子，塞着没人来领的东西。格子有大有小"""
    x0, y0 = 474, FL - 66; c.rect(x0, y0, x0 + 128, FL, "wood", 1.6)
    for x, y, w_, h in ((3, 4, 38, 26), (44, 4, 30, 26), (77, 4, 48, 26), (3, 33, 54, 29), (60, 33, 34, 29), (97, 33, 28, 29)): c.shade(c.box(x0 + x, y0 + y, x0 + x + w_, y0 + y + 5), -1); c.rect(x0 + x - 1, y0 + y + h, x0 + x + w_ + 1, y0 + y + h + 3, "wood", 4.4); c.ny[y0 + y + h, x0 + x - 1:x0 + x + w_ + 1] = -1
    for x in (0, 41, 74, 125): c.rect(x0 + x, y0 + 2, x0 + x + 3, y0 + 33, "wood", 3.8)
    for x in (0, 57, 94, 125): c.rect(x0 + x, y0 + 33, x0 + x + 3, FL, "wood", 3.8)
    c.rect(x0 - 3, y0 - 2, x0 + 131, y0 + 3, "wood", 5); c.ny[y0 - 2, x0 - 3:x0 + 131] = -1; c.rect(x0 - 3, y0 + 2, x0 + 131, y0 + 3, "wood", 2.4); n = noise(c.h, c.w, 30, 3, 5); q = c.box(x0 - 3, y0 - 2, x0 + 131, FL); c.shade(q & (n > .4), .6, "wood"); c.shade(q & (n < -.45), -.7, "wood")
    for x, y, w_, h, m, sd, kd in ((21, 21, 28, 17, "leather", 3, "箱"), (59, 22, 20, 15, "olive", 5, "布"), (97, 20, 26, 19, "teal", 8, "箱"), (27, 51, 34, 21, "rust", 9, "箱"), (111, 52, 20, 18, "ochre", 6, "布")): bag(c, x0 + x, y0 + y, w_, h, 0, m, 3.8, sd, kd, True, False)
    bag(c, x0 + 22, y0 - 11, 32, 18, .05, "cloth", 4, 12); bag(c, x0 + 52, y0 - 8, 24, 12, 0, "bone", 4.4, 7, "卷")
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
_h = {}
def hall(R=None, people=True, k=1.0, falling=True, hero=True):
    """整间，700×278。hero=False：主角自己在厅里走，中间掉的换成铜壶。falling=False：机器正空着，没人掉下来（坐电梯那段用）"""
    key = (id(R), people, k, falling, hero)
    if key in _h: return _h[key]
    K = lambda w=W1, h=H1: Canvas(w, h); L = lamps(k); c = back(); G = lamps(k); G[0].soft = True; [setattr(g, "end", W1) for g in G]; light(c, G + V.lamps(2), *V.FACE[2]); c_ = c.cx > 384; corners(c, 1.1, MX, end=W1); c_ &= c.m == M["plaster"]; c.l[c_] = np.maximum(c.l, 1.4)[c_]; beam(c, .8 * k)
    # 后头掉着的：毛牛只来得及露出下半身，石头人已经倒插在行李里
    g = K()
    fall = people and falling
    if fall: put_person(g, "yak", 146, 150, L); g.m[:MY + 2] = 0
    m = K(); hose(m, [(104, -6), (106, 24), (122, 40), (142, 32)], 5); hose(m, [(352, -6), (348, 26), (330, 40), (310, 32)], 5); hose(m, [(78, -6), (72, 26), (50, 50), (44, 90), (46, 134)], 3); m.rect(39, 132, 53, 143, "brass", 4); bevel(m, 39, 132, 53, 143, 1, False); m.rect(42, 130, 50, 133, "brass", 5); [m.rect(x, 140, x + 1, 141, "iron", 1) for x in (41, 50)]; bell(m, MX, MY); 
    m.rect(MX - 103, MY, MX + 103, MY + 3, "warp", 8.6, 0); [m.put(m.area([(MX + a - w_, MY + 2), (MX + a + w_, MY + 2), (MX + a + w_ - 3, MY + 5), (MX + a - w_ + 3, MY + 5)]), "warp", 10.4, 0) for a, w_ in ((-62, 24), (0, 30), (62, 24))]
    m.rect(MX - 37, 21, MX + 37, 37, "iron", 1.4); m.rect(MX - 37, 21, MX + 37, 22, "brass", 6.6); m.rect(MX - 37, 36, MX + 37, 37, "brass", 3.6); words(m, "ZPB-r9015", MX, 22, "brass", 7.4, 12, 0, 0)
    light(m, [Light(MX, MY + 26, .9, 60, 30, "q", None, 1, 70), WARM], .25, 1.5, .4, .3); g.over(m)
    h = K(); 
    if fall: put_person(h, "cairn", 293, 266, L, upend=True, dim=2)
    heap(h, 88, 322, FL, 184, 4); light(h, L, .4, 1.35, .5, .4); 
    fl = K(); front_floor(fl)
    light(fl, G + V.lamps(2), *V.FLOOR[2]); fl.shade(fl.box(96, FL + 3, 320, FL + 6), -1)
    s = K()
    for x, y, W_, H_, a, mt, sd, kd in ((112, 180, 26, 17, .7, "red", 1, "箱"), (204, 180, 24, 15, -.5, "teal", 6, "箱"), (344, 168, 20, 13, 1.1, "ochre", 2, "布")) if falling else (): q = K(); bag(q, x, y, W_, H_, a, mt, 4.6, sd, kd); light(q, L, .4, 1.35, .5); s.over(q)
    if fall: put_person(s, "hermit", 314, 206, L, upend=True)
    if fall and not hero: put_person(s, "kettle", 226, 190, L, upend=True)      # 主角在走的时候，中间掉的是别人
    
    q = K(); receipt_box(q, 350, FL); tape(q, [(350, FL - 22), (347, FL - 12), (338, FL - 7), (330, FL - 9), (324, FL - 3), (338, FL - 2), (360, FL - 3), (378, FL - 1)], 5); light(q, L + [WARM], .45, 1.3, .5); s.over(q); q = K(); left_luggage(q, L); light(q, L + [WARM, WARM2], .45, 1.2, .5); s.over(q)
    if people: put_person(s, "pangolin", 424, FL, L + [WARM], True, shout=True)
    lm = K(); V.sconce(lm, 417, 117, 1); V.sconce(lm, 606, 117, -1); light(lm, [WARM, WARM2], .3, 1, .3)
    for o in (g, h, fl, s, lm): c.over(o)
    im = c.image(R); 
    if fall and hero: H, (hx, hy) = HE.falling(); HE.paste(im, HE.lit(H, L, 232 - hx, 149 - hy, .7), 232 - hx, 149 - hy)
    T = (40, 84, 74); a = reflect(np.array(im), FL + 3, H1, [(146, 2, .4, T, 20), (163, 4, .5, T, 27), (188, 3, .55, T, 24), (209, 6, .75, T, 40), (231, 8, .95, T, 46), (252, 4, .7, T, 36), (274, 5, .55, T, 29), (303, 3, .4, T, 21), (414, 3, .5, (84, 58, 22), 22), (603, 3, .4, (84, 58, 22), 18)], .16); im = Image.fromarray(a); _h[key] = im; return im
def draw(R=None, people=True, k=1.0):
    L = lamps(k); im = hall(R, people, k).crop((0, 0, 480, 270)); n = K(); trolley(n, -34, 272, 1.2); light(n, L, .05, .7, .35, .3); im.alpha_composite(n.image(R)); return motes(im, L)
def corners(c, d=1.2, x=240, y=130, only=("tile", "stone", "plaster", "marble", "brass"), end=None):
    """离光远的四角沉下去，一档一档的"""
    u = np.sqrt(((c.cx - x) / 250) ** 2 + ((c.cy - y) / 170) ** 2); c.shade(c.m > 0, 0); b = np.isin(c.m, [M[n] for n in only]); c.l[b] -= (np.clip((u - .62) / .5, 0, 1) * d * (1 if end is None else np.clip((end - c.cx) / 190, 0, 1)))[b]      # end：这一头接着电梯间，慢慢收掉
def motes(im, L, n=26, seed=3):
    """光里飘着的细灰：单格的亮点，只在光里有"""
    r = rng(seed); a = np.array(im)
    for i in range(n):
        x, y = int(MX + r.normal(0, 50)), int(MY + 8 + r.uniform(0, 1) ** 1.5 * 130)
        if 0 <= x < 480 and y < 225: a[y, x, :3] = np.clip(a[y, x, :3].astype(int) + (50, 74, 66), 0, 255)
    return Image.fromarray(a)
