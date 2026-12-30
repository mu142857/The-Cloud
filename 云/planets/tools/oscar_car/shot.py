"""拼一屏：窗外（oscar_metro_preview.outside，和游戏同一套公式）→ 玻璃 → 车厢 → 人 → 主角 → 拉环 → 地上的反光 → 近景。
光只有两种：棚顶的暖灯（不动，可以一盏盏灭），车外的灯（跟着 outside 的 lamps 走）。都在档位上加，最后查色阶，和以后游戏里的 shader 同一个算法。"""
import math, sys, numpy as np
from pathlib import Path
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import oscar_metro_preview as mp
from oscar_terminal import hero as HE
from .kit import *
from . import shell as S, folk as F
OUT = ROOT / "docs/奥斯卡地铁/车厢重画"; C0, MAIN = 240, 130             # 镜头左沿在 240 时，窗外和站台开场那一屏对齐；定调图站在 130
AMB, NEAR = 2.0, 1.35                                                    # 没有灯的地方比原色暗几档；近景比车厢快多少
LOW = {"wood": 1.6, "iron": 1.7, "floor": 1.6, "brass": 1.5, "leather": 1.6, "glass": 1.3, "rust": 1.6}      # 背光也不许掉到近黑
FIELDS = ("m", "l", "q", "a", "nx", "ny", "k", "j", "cx", "cy")
def dup(c): o = K(c.w, c.h); [setattr(o, n, getattr(c, n).copy()) for n in FIELDS]; o.cold = c.cold; return o
def warm(c, k=1.0, face=.62, side=1.2, amb=AMB, L=None):
    """棚顶的灯。k 是电压：过道岔时一闪一闪往下掉"""
    on = (c.m > 0) & (c.k > .15); c.l[on] -= amb; light(c, S.lamps(k) if L is None else L, face, side, .30, .5)
    for n, v in LOW.items(): q = (c.m == M[n]) & (c.l < v + 1.3); c.l[q] = np.maximum(v + 1.3 - (v + 1.3 - c.l) * .42, v - .25)[q]
    return c
def gate(x):
    x = np.clip(x, 0, S.W - 1).astype(int); g = np.zeros(S.W, bool)
    for a, b in S.WINS: g[a + 5:b - 5] = True
    for d in S.DOORS: g[d - 20:d + 20] = True
    return g[x]
def outer(c, near, cam, k=1.0, floor=True):
    """车外的灯照进来：朝窗的边、窗台、椅面接光；地上是一格格窗影，灯往后退，窗影往前走"""
    G = np.zeros((c.h, c.w), np.float32); on = c.m > 0; k = k * (1.0 if c.cold == "tunnel" else 1.7)                                      # 站台灯在数据里只有 0.4
    for lx, p, _ in near:
        x = lx + cam; dx = x - c.cx; e = np.clip(1 - np.abs(dx) / 118, 0, 1) * p * k; t = c.nx * np.sign(dx) * np.clip(np.abs(dx) / 30, 0, 1) - np.minimum(c.ny, 0) * .8; f = np.clip(t, 0, 1) + (.10 if c.cold == "tunnel" else .0)
        if floor: s = .22 + (c.Y - S.FL) * .011; th = (c.X + s * x) / (1 + s); fl = (c.Y >= S.FL + 3) & ((c.m == M["floor"]) | (c.Y > S.FL + 3)); f = np.where(fl, gate(th) * np.clip(1.15 - (c.Y - S.FL) / 60, 0, 1), f)
        G = np.maximum(G, e * f)
    G = np.floor(np.clip(G, 0, 1.3) * 5 + .5) / 5; c.l[on] += (G * 2.5 * np.minimum(1, c.k))[on]; c.q[on] = np.maximum(c.q, np.clip(G * .62, 0, .72) * (c.k > .15))[on]; return c
_c = {}
def car(sign, open_, k):
    key = (sign, open_, round(k, 2))
    if key not in _c: a = warm(S.build(sign, open_), k); a.over(warm(S.seats(K(S.W, S.H)), k)); _c[key] = a
    return _c[key]
def near_layer(k):
    if ("近", k) not in _c:
        o = []
        for f in (F.near_left, F.near_right): c = K(760, 270); f(c); L = [Light(133, 60, 1.5 * k, 110, 40, "a"), Light(262, 60, 1.8 * k, 110, 40, "a"), Light(507, 60, 1.2 * k, 110, 40, "a")]; o.append(warm(c, k, .10, 1.25, 1.6, L))
        o[0].over(o[1]); _c["近", k] = o[0]
    return _c["近", k]
# ---------------------------------------------------------------- 主角
class Stand:
    """站着、走着：触手照 hero.gd 走"""
    def __init__(s, x, left=False): s.h = HE.stand(x, S.FL, left)
    def image(s, t): return HE.pose(s.h)
    def step(s, d, n=2): s.h.dir = d; [s.h.step(1 / 48) for _ in range(n)]; return s
class Sit:
    """坐在长椅中间：下摆搭在椅面上，触手从椅沿垂下来，跟着车慢慢晃"""
    def __init__(s, x): s.x = x
    def image(s, t):
        im = np.zeros((150, 184, 4), np.uint8); X, Y = 92, 92; w = lambda i, a: a * math.sin(t * 2.1 + i * 1.3)
        for far, p in ((1, [(-7, 0), (-12, 6), (-14, 15), (-12 + w(0, 1), 24), (-15 + w(0, 2), 30)]), (1, [(6, 0), (13, 5), (16, 14), (15 + w(1, 1), 22), (19 + w(1, 2), 27)]), (1, [(0, 0), (4, 8), (5, 17), (8 + w(2, 1), 25), (5 + w(2, 2), 31)]),
                       (0, [(-8, 0), (-17, 3), (-22, 12), (-20 + w(3, 1), 22), (-25 + w(3, 2), 29), (-31 + w(3, 2), 27)]), (0, [(8, 0), (17, 3), (23, 10), (24 + w(4, 1), 18), (22 + w(4, 2), 25), (26 + w(4, 2), 30)]), (0, [(-1, 0), (-4, 9), (-5, 18), (-2 + w(5, 1), 27), (-6 + w(5, 2), 32)])): HE.limb(im, [(X + a, Y + b) for a, b in p], far, 4.4, top=1)
        h = np.array(Image.open(ROOT / "art/characters/hero/hero_small.png").convert("RGBA"))[:72, :80]; on = h[..., 3] > 0; b = np.nonzero(on.any(1))[0][-1]; y0, x0 = Y + 3 - b, X - 38; im[y0:y0 + 72, x0:x0 + 80][on] = h[on]; return im, (int(s.x) - X, S.SEAT - Y)
def hero_lit(im, at, near, cam, k, cold):
    L = [Light(g.x, g.y, g.p * .82, g.r, g.z, "a", g.cone, g.spill) for g in S.lamps(k)] + [Light(lx + cam, 110, p * 1.2, 60, 14, "q" if cold == "rain" else "a") for lx, p, _ in near]
    a = np.array(HE.lit(im, L, at[0], at[1], .78)); return a
# ---------------------------------------------------------------- 玻璃
def holes(): return _c.setdefault("洞", car("", (0., 0.), 1.0).m == 0)
def glass(o, cam, t, wet, dark, v, way, ghosts, k):
    """玻璃：外头越黑，映出来的车里越清楚。每扇窗的雨珠、淌痕各是各的"""
    h = np.zeros((270, 480), bool); H_ = holes()[:, cam:cam + 480]; h[:, :H_.shape[1]] = H_; h &= np.arange(270)[:, None] < 162; o[h] = o[h] * (.96 - .34 * dark) + np.array((4, 6, 6))
    a = .15 + .40 * dark; g = ghosts[..., 3:] / 255. * a; o[h] = (o * (1 - g * .55) + ghosts[..., :3] * g)[h]
    if wet > .05:
        for i, (x0, x1) in enumerate(S.WINS):
            r = rng(300, i); W_ = x1 - x0; n = int(W_ * .95)
            for j in range(n):                                               # 停在玻璃上的珠子：底下亮，大小不一，靠边靠下的多
                x = x0 + 5 + int(r.beta(.8, .8) * (W_ - 11)) - cam; y = 63 + int(r.beta(1.5, .95) * 97); big = r.random() < .22; lv = r.uniform(.14, .4) * wet
                if not (1 <= x < 479) or not h[y, x]: continue
                o[y, x] += (np.array((150, 182, 170)) - o[y, x]) * lv
                if big and y < 160: o[y + 1, x:x + 2] += (np.array((190, 214, 204)) - o[y + 1, x:x + 2]) * min(.75, lv * 2); o[y, x:x + 2] *= .8
            for j in range(W_ // 9):                                        # 一道道往后淌的水
                sp = r.uniform(12, 30); L_ = int(r.integers(5, 15)); y = (r.uniform(0, 130) + t * sp) % 130 + 48; le = .12 + .9 * v * way * r.uniform(.7, 1.1); x = x0 + r.uniform(-10, W_ + 40) - (y - 60) * le * .5 - cam
                for q in range(L_):
                    X, Y = int(round(x + q * le)), int(round(y - q))
                    if 0 <= X < 480 and 60 <= Y < 162 and h[Y, X] and x0 + 5 <= X + cam < x1 - 5: o[Y, X] += (np.array((168, 198, 186)) - o[Y, X]) * (.62 if q == 0 else .30 * (1 - q / L_)) * wet
def back_of(h):
    """主角的后脑勺：眼睛、嘴、领口换成头的颜色"""
    h = h[:, ::-1].copy(); y0 = np.nonzero((h[..., 3] > 0).any(1))[0][0]; q = h[y0 + 17:y0 + 34]; on = q[..., 3] > 0; r, g_, b = (q[..., i].astype(int) for i in range(3)); skin = on & (r > g_ * 1.25)
    if skin.any(): m = np.array([np.median(q[..., i][skin]) for i in range(3)]); X = np.arange(q.shape[1])[None]; c = m[None, None] * (1.12 - .012 * np.abs(X - 92 - 4))[..., None]; q[..., :3][skin] = np.clip(np.floor(c / 12) * 12, 0, 255)[0][None].repeat(q.shape[0], 0)[skin]
    return h
def ghosts(folk, hero, at, cam, k):
    """玻璃里映出来的：人往旁边错开、高一点；棚顶几盏灯；对面那排窗的木框"""
    g = np.zeros((270, 480, 4)); X = np.arange(480) + cam
    for p, q in ((60, 74), (188, 200), (312, 326), (452, 464), (572, 584)): b = (X >= p) & (X < q); g[60:162, b] = (66, 46, 28, 130)
    g[118:121] = (74, 52, 32, 120)
    def put(a, dx, dy, dim, al):
        h_, w_ = a.shape[:2]; x0, y0, x1, y1 = max(0, dx), max(0, dy), min(480, dx + w_), min(270, dy + h_)
        if x1 > x0 and y1 > y0: s = a[y0 - dy:y1 - dy, x0 - dx:x1 - dx]; on = s[..., 3] > 0; g[y0:y1, x0:x1][on] = np.concatenate([s[..., :3][on] * dim, np.full((on.sum(), 1), al)], 1)
    put(folk[:, ::-1] if 0 else folk, 19 - cam, -13, 1.15, 235); put(back_of(hero), at[0] - cam + 25, at[1] - 13, .95, 235)
    for x, p in S.LAMPS:
        if p <= 0: continue
        x = x - cam + 16
        for rx, ry, col, al in ((15, 12, (120, 74, 32), 150), (10, 8, (206, 146, 74), 210), (6, 5, (250, 220, 160), 255)):
            yy, xx = np.mgrid[:270, :480]; e = ((xx - x) / rx) ** 2 + ((yy - 70) / ry) ** 2 <= 1; g[e] = (*[c * k for c in col], al)
    return g
# ---------------------------------------------------------------- 地上
def shine(a, cam, k, wetx=(), t=0.):
    """磨亮的地板：把上面的东西倒着映出来，越远越淡，一段段错开一格；灯底下拉成几条长光。湿的地方映得更清"""
    s = a.astype(float); y0 = S.FL + 3; X = np.arange(480) + cam + .5; ker = np.array([1, 2, 3, 2, 1]) / 9; base = s[y0:, :].copy(); lum = lambda q: q @ np.array([.3, .59, .11])
    for d in range(270 - y0):
        o = (0, 1, 0, -1)[(d // 5) % 4] * (d > 4); row = np.stack([np.convolve(s[S.FL - 2 - d, :, i], ker, "same") for i in range(3)], 1); row = np.roll(row, o, 0); f = .30 * (1 - d / 58); w = np.zeros(480)
        for wx, hw, hd in wetx: w = np.maximum(w, (((X - wx) / hw) ** 2 + ((d - hd) / (hw * .2)) ** 2 < 1) * .42)
        m = np.maximum(f, w)[:, None]; t_ = base[d] * (1 - m * .9) + np.floor(row * m / 5 + .5) * 5
        for i, (x, p) in enumerate(S.LAMPS):
            for dx, h, v, L_ in ((0, 7, .50, 38), (-13, 2.5, .30, 24), (15, 3, .34, 29)):
                if p <= 0 or d >= L_: continue
                u = d / L_; b = h * (1 - .25 * u) + (.5, 0, .7, 0)[(d // 5 + i) % 4]; e = np.abs(X - x - dx - o); I = np.where(e < b * .45, v, np.where(e < b, v * .5, 0)) * (1 - u) ** .8 * p * k; t_ += np.floor(I * 8 + .5)[:, None] / 8 * np.array((112, 74, 34))
        a[y0 + d] = np.clip(t_, 0, 255)
    return a
_d = mp.distance
def frame(t, cam=MAIN, who=None, a="central", b="law", sign=None, k=1.0, near_on=True, parts=False):
    sign = sign or "下一站  " + mp.NAMES[b][1]; who = who or Sit(S.HERO); way = mp.heading(a, b); tt = min(max(t, 0), mp.D["total"]); mp.distance = lambda q: _d(q) + (cam - C0) * way; bg, past, v, mx, near = mp.outside(a, b, tt); mp.distance = _d
    o = bg.copy(); late = mp.D["right" if way > 0 else "left"]["late"]; dk = mp.D["dark"]; dark = min(1, max(0, (past - dk[0] - 120) / 160)) * min(1, max(0, (dk[1] - past) / 200)); wet = (1 - mx if a == "law" else 0) + (mx if b == "law" else 0); cold = "tunnel" if dark > .3 else "rain"; pull = mp.pull(tt, way); clock = max(0, tt - 1); f = way * int(clock * 10) % 16; op = (1 - mp.ss(-.7, -.15, t)) if t < 0 else mp.ss(mp.D["total"] + .2, mp.D["total"] + .75, t)
    ck = K(S.W, S.H); fk = warm(F.crowd(f, t), k, .42, 1.3); [setattr(c, "cold", cold) for c in (ck, fk)]; c = dup(car(sign, (0., round(op * 12) / 12), k)); c.cold = cold; fa = dup(fk); outer(fa, near, cam); img, at = who.image(t); him = hero_lit(img, at, near, cam, k, cold)
    outer(c, near, cam); bk = dup(fk); bk.l = F.behind(fk); g = ghosts(bk.arr(), him, at, cam, k); glass(o, cam, t, wet, dark, v, way, g, k)
    if parts: return dict(bg=bg, glass=o, car=c, folk=fa)
    def lay(q, dx=0, dy=0): mp.over(o, q, dx, dy)
    lay(c.arr(), -cam); lay(fa.arr(), -cam); lay(him, at[0] - cam, at[1]); s = S.straps(K(S.W, S.H), clock, pull, way); s.cold = cold; lay(outer(warm(s, k), near, cam, 1, False).arr(), -cam)
    o = np.clip(o, 0, 255); foot = int(at[0] + 92 - cam); shadow(o, [(x - cam, w) for x, w in ((66, 26), (118, 15), (232, 30), (291, 30), (490, 28), (606, 15), (660, 28), (390, 52))] + ([] if isinstance(who, Sit) else [(foot, 30)]))
    P = [(F.DRIP[0], 17, 9), (62, 15, 8), (600, 12, 14)]; shine(o, cam, k, P, t); drip(o, cam, t)
    if near_on: n = dup(near_layer(k)); n.cold = cold; n.cx += MAIN; outer(n, near, cam, .8, False); lay(n.arr(), -round((cam - MAIN) * NEAR))
    return Image.fromarray(np.clip(o, 0, 255).astype(np.uint8))
def shadow(o, L):
    for x, w in L:
        for y, q in ((S.FL + 1, 1), (S.FL + 2, .9), (S.FL + 3, .8), (S.FL + 4, .5)): p0, p1 = max(0, int(x - w * q)), min(480, int(x + w * q)); o[y, p0:p1] *= .62 if p1 > p0 else 1
def drip(o, cam, t):
    """伞尖的水：攒一滴、掉下去、地上一圈"""
    x = F.DRIP[0] - cam; u = (t * 1.0) % 1.15; y0, y1 = F.DRIP[2], S.FL + 9
    if not 2 < x < 476: return
    y = y0 + (u - .55) ** 2 * 900 if u > .55 else y0; col = np.array((186, 214, 204))
    if y < y1: o[int(y):int(y) + (1 if u < .55 else 3), x] = col * .9
    elif u < 1.1: w = 3 + int((u - .72) * 22); [o.__setitem__((y1 + dy, slice(max(0, x - q), x + q + 1)), np.clip(o[y1 + dy, max(0, x - q):x + q + 1] * .5 + col * .36, 0, 255)) for dy, q in ((-1, max(1, w - 4)), (1, w - 1))]
if __name__ == "__main__":
    t, cam = float(sys.argv[2]), int(sys.argv[3]); frame(t, cam).resize((1920, 1080), 0).save(sys.argv[1])
