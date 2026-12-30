"""商业城的背景重画（12-30 作者打回第一版以后）：天、城里的光、远楼、中楼、近楼、隔壁街，六张，倍率在 depth.py。
光有来处：最大一团在金楼那边，城西、城东各有一小团，别处的天是黑的。色和色之间用横着的碎格子化开，像雨雾，不要一圈圈等高线。
每一层先画实的东西，再按「离光多近、离地多高、隔了多少雾」往雾里沉。越往后越平、越靠雾的颜色。
每层的行、列按站在喷泉前那一屏来写：X(n, 镜头 x, 屏幕列)、Y(n, 屏幕行)。"""
import math, numpy as np
from functools import lru_cache
from PIL import Image, ImageDraw
from .kit import lab, rgb, hx, rng
from . import depth as D
RAMP = {k: np.array([lab(hx(q)) for q in v.split()]) for k, v in {
 "光": "090e11 0d1014 131118 1b151c 261b23 34232c 472d36 613a42 834b4f a95e5d d0756b f0957c ffc087 ffe09c",      # 黑天 → 偏灰的紫褐 → 粉 → 金
 "近": "100f17 17151f 201c28 2b2532 392f3b 4b3c45 624c50 80625d a27d6c c89f82",
 "邻": "10131d 181c29 212736 2b3344 384152 4b5260 64666f 857d7b ab9988 d2b89a",
 "体": "120e15 19131b 231a23 2e212b 3b2934 4b333c 604146 7b5450 9c6c60",
 "铜": "1b1219 2b1c20 402a2a 5b3b34 7c5240 a26e50 c89268 e6b888",
 "树": "0f1119 171a24 212530 2e323d 403f48 5b514f 7c6858 a3876a",
 "灯": "4a261f 7c3f26 ae6630 d8913f efb75f fad88c ffeebb fffbe4"}.items()}
MAT = {k: i for i, k in enumerate(RAMP)}
PANE = [None]                                                           # 平时是 None：画铺满全城的底图。window.py 画站台、地铁窗外那一小片时放 (宽, 高, 往上提几行, 光源)
def size(n): return PANE[0][:2] if PANE[0] else D.size(n)
def lights(): return PANE[0][3] if PANE[0] else SRC
def X(n, cam, x): return x if PANE[0] else round(cam * D.RATE[n]) + x
def Y(n, y): return y - PANE[0][2] if PANE[0] else D.row(n, y)
# 光从哪儿来：(镜头 x, 屏幕列, 屏幕行, 半宽, 半高, 多亮)
SRC = ((2160, 240, 146, 160, 56, 1.0), (1035, 264, 156, 48, 24, .73), (700, 112, 142, 130, 34, .44), (40, 60, 165, 30, 18, .34), (3560, 330, 156, 50, 30, .62), (4320, 330, 166, 34, 20, .36))

@lru_cache(None)
def fbm(w, h, sx, sy, seed, octs=4):
    """横着拉长的云雾纹，0-1"""
    o = np.zeros((h, w)); t = 0
    for k in range(octs):
        a, b = max(2, sx / 2 ** k), max(1.5, sy / 2 ** k); g = rng(seed, k, 5).random((int(h / b) + 3, int(w / a) + 3)); y, x = np.arange(h) / b, np.arange(w) / a; i, j = y.astype(int), x.astype(int); u, v = (y - i)[:, None], (x - j)[None]; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
        o += .5 ** k * ((g[i][:, j] * (1 - v) + g[i][:, j + 1] * v) * (1 - u) + (g[i + 1][:, j] * (1 - v) + g[i + 1][:, j + 1] * v) * u); t += .5 ** k
    return o / t
@lru_cache(None)
def grain(w, h, seed=1):
    """化开颜色用的碎格子：大大小小的横团，两三格到十来格宽、一两格高，不是一行一行各抖各的（那样像扫描线）"""
    q = fbm(w, h, 9, 2.6, seed + 40, 3) * .75 + fbm(w, h, 3, 1.6, seed + 90, 1) * .25; o = np.argsort(np.argsort(q[::1].ravel()[::7])); v = np.sort(q.ravel()[::7]); return np.interp(q, v, np.linspace(-.5, .5, len(v)))
def glow(n, wide=1.0, up=1.0, warp=True):
    """每一格离光多近（0-1）。中心在楼顶那一线，往上散得远，往下很快收"""
    w, h = size(n); y, x = np.mgrid[:h, :w].astype(float); o = np.zeros((h, w))
    if warp: q = fbm(w, h, 90, 16, 3) - .5; p = fbm(w, h, 34, 7, 8) - .5; x = x + q * 70 + p * 20; y = y + q * 34 + p * 14
    for cam, sx, sy, a, b, k in lights(): dx = (x - X(n, cam, sx)) / (a * wide); dy = (y - Y(n, sy)) / (b * up); dy = np.where(dy > 0, dy * .8, dy); o = np.maximum(o, 0) + k * np.exp(-np.abs(dx) ** 1.7) * np.exp(-np.abs(dy) ** 1.35)
    return np.minimum(o, 1)
def side(n, x):
    """这一列的光从哪边来：右边 1，左边 -1；和有多亮"""
    s = b = 0
    for cam, sx, sy, a, _, k in lights(): d = X(n, cam, sx) - x; v = k / (1 + (d / (a * 2.4)) ** 2); s += v * np.sign(d); b += v
    return (1 if s >= 0 else -1), min(1.0, b)
def paint(level, name="光"):
    r = RAMP[name]; return rgb(r[np.clip(level, 0, len(r) - 1).astype(int)])
def image(c, a): return Image.fromarray(np.dstack([np.floor(c + .5), a * 255.]).astype(np.uint8))

# ================================================================ 天和光
def sky():
    """几乎全黑，只有几缕很淡的高云"""
    w, h = size("天"); v = np.clip((fbm(w, h, 120, 13, 21) - .55) * 9, 0, 1.6) * np.clip(1.2 - np.arange(h) / 190, 0, 1)[:, None]; return image(paint(np.floor(v + grain(w, h, 4) * .7 + .5)), np.ones((h, w)))
def light():
    """城里的光漫上来：贴着楼顶是金的，往上往外化成灰粉、紫褐，再化进黑里。上头几缕薄云，云底被照亮"""
    w, h = size("光"); g = glow("光"); v = 14.4 * g ** .74; e = glow("光", 1.5, 1.7, False)                                  # e：云能吃到的光，散得更开
    d = fbm(w, h, 104, 25, 31, 6) * .72 + fbm(w, h, 30, 8, 37, 3) * .28; k = np.clip((d - .50) * 6.5, 0, 1); dn = np.clip((d - np.roll(d, -4, 0)) * 13 + .30, 0, 1); lit = k * (.30 + dn * .9) * e ** 1.05 * 7.4; band = np.clip((Y("光", 132) - np.arange(h)) / 46, 0, 1)[:, None]      # dn：云底，底下没有云挡着，城里的光照得到
    v = np.maximum(v - k * (1 - dn) * np.clip(v - 2, 0, 3.0) * .55, lit * band); v = v + (fbm(w, h, 26, 5, 13) - .5) * np.clip(v, 0, 4) * .7; v = np.floor(v + grain(w, h, 2) * np.clip(.35 + v * .09, 0, .95) + .5)
    return image(paint(v), v >= 1)

# ================================================================ 画楼的画板
class B:
    """每格记：材料、明暗。lamp 的格子不吃明暗调整"""
    def __init__(s, n): s.n = n; s.w, s.h = size(n); s.m = np.full((s.h, s.w), -1, np.int8); s.l = np.zeros((s.h, s.w), np.float32); s.f = np.zeros((s.h, s.w), np.float32); s.warm = np.zeros((s.h, s.w), np.float32)      # warm：墙边额外吃到的光
    def sl(s, x0, y0, x1, y1): return slice(max(0, round(y0)), max(0, round(y1))), slice(max(0, round(x0)), max(0, round(x1)))
    def rect(s, x0, y0, x1, y1, l, m=None):
        q = s.sl(x0, y0, x1, y1); s.l[q] = l; s.m[q] = MAT[m or s.mat]; s.f[q] = s.fog
    def add(s, x0, y0, x1, y1, d): q = s.sl(x0, y0, x1, y1); s.l[q] += d * (s.m[q] != MAT["灯"])
    def poly(s, p, l, m=None):
        x0, y0 = min(a for a, _ in p), min(b for _, b in p); x0, y0 = math.floor(x0), math.floor(y0); W, H = round(max(a for a, _ in p)) - x0 + 1, round(max(b for _, b in p)) - y0 + 1; im = Image.new("1", (W, H)); ImageDraw.Draw(im).polygon([(round(a - x0), round(b - y0)) for a, b in p], fill=1); s.stamp(np.array(im), x0, y0, l, m)
    def stamp(s, a, x0, y0, l, m=None):
        y1, x1 = min(s.h, y0 + a.shape[0]), min(s.w, x0 + a.shape[1]); u, v = max(0, -y0), max(0, -x0)
        if y1 <= max(0, y0) or x1 <= max(0, x0): return
        q = (slice(max(0, y0), y1), slice(max(0, x0), x1)); a = a[u:u + y1 - max(0, y0), v:v + x1 - max(0, x0)]; s.l[q][a] = l; s.m[q][a] = MAT[m or s.mat]; s.f[q][a] = s.fog
    def oval(s, cx, cy, rx, ry, l, m=None, top=False):
        W, H = math.ceil(rx) * 2 + 3, math.ceil(ry) * 2 + 3; y, x = np.mgrid[:H, :W]; x0, y0 = math.floor(cx) - W // 2, math.floor(cy) - H // 2; a = ((x + x0 + .5 - cx) / rx) ** 2 + ((y + y0 + .5 - cy) / ry) ** 2 <= 1
        if top: a &= y + y0 < cy
        s.stamp(a, x0, y0, l, m)

def figure(c, x, y, s=1, l=1.0, arm=1, m=None):
    """屋顶上的石像：底座上站着的人，一只手举着"""
    q = lambda *p: c.poly([(x + a * s * arm, y - b * s) for a, b in p], l, m); q((-3, 0), (3, 0), (2, 7), (2.4, 11), (-2, 11), (-2.4, 6)); q((1.4, 10), (2.6, 9), (6, 15), (5, 16)); c.rect(x - 1, y - round(12.4 * s), x + 2, y - round(10 * s), l, m); c.oval(x + .5, y - 13 * s, 1.7 * s, 1.9 * s, l, m); q((-2, 10), (-3.4, 5), (-2.6, 4.4), (-1, 9)); e = lambda *p: c.poly([(x + a * s * arm, y - b * s) for a, b in p], l + 1.7, m); e((1.2, 0), (3, 0), (2, 7), (2.4, 11), (1, 10)); e((4.6, 14), (6, 15), (5, 16)); c.rect(x + arm, y - 14 * s, x + arm + 1, y - 12 * s, l + 1.7, m); c.poly([(x - 2 * s * arm, y), (x - .6 * s * arm, y), (x - .2 * s * arm, y - 7 * s)], l - 1.2, m)
def flag(c, x, y, h, l, d): c.rect(x, y - h, x + 1, y, l); c.poly([(x + d, y - h + 1), (x + d * 9, y - h + 2), (x + d * 8, y - h + 5), (x + d * 10, y - h + 7), (x + d, y - h + 6)], l + .6, "铜")

def window(c, x, y, w, h, l, kind, r, d, arch=False):
    """一扇窗：窗套一圈浅石、窗台、玻璃凹进去。kind：dark / curtain / lit / lamp（看得见吊灯）/ man（有个人影）"""
    c.rect(x - 1, y - 2, x + w + 1, y, l + 1.7); c.rect(x - 1 if d < 0 else x + w, y, x if d < 0 else x + w + 1, y + h, l + 1.1); c.rect(x - 1 if d > 0 else x + w, y, x if d > 0 else x + w + 1, y + h, l - 1); c.rect(x - 2, y + h, x + w + 2, y + h + 1, l + 2.2); c.rect(x - 1, y + h + 1, x + w + 1, y + h + 2, l - 1.2)
    on = kind in ("lit", "lamp", "man"); v = 2.6 + r.uniform(-.5, .6)
    if arch: c.oval(x + w / 2, y + .5, w / 2 + 1, w / 2 + 1, l + 1.7, top=True); c.oval(x + w / 2, y + 1, w / 2, w / 2, v if on else l - 1.8, "灯" if on else None, True)
    c.rect(x, y, x + w, y + h, v if on else l - 1.9, "灯" if on else None)
    if not on:
        c.rect(x, y, x + w, y + 1, l - 2.6)
        if kind == "curtain": c.rect(x, y + 1, x + w, y + h * r.uniform(.3, .6), l - .9)
        elif r.random() < .4: k = r.uniform(.2, .6) * h; c.poly([(x, y + k + w * .8), (x, y + k), (x + w - 1, y + k - w * .7), (x + w - 1, y + k)], l - .7)
    else:
        c.rect(x, y, x + w, y + 1, v - 1.2, "灯"); c.rect(x, y + h * .62, x + w, y + h, v - .7, "灯")
        if kind == "lamp" and w > 5: m = x + w // 2; c.rect(m, y, m + 1, y + 3, .4, "灯"); c.rect(m - 1, y + 3, m + 2, y + 5, 6.4, "灯"); c.rect(m - 2, y + 5, m + 3, y + 6, 4.6, "灯")
        if kind == "man": m = x + r.integers(1, max(2, w - 4)); t = y + h - h * .62; c.rect(m, t, m + 3, t + 3, .2, "灯"); c.rect(m - 1, t + 3, m + 4, y + h, .2, "灯")
    if w > 5 and kind != "lamp": c.rect(x + w // 2, y, x + w // 2 + 1, y + h, (.8, "灯")[0] if on else l - .6, "灯" if on else None)
    if h > 11: c.rect(x, y + h // 3, x + w, y + h // 3 + 1, .9 if on else l - .6, "灯" if on else None)
def cornice(c, x0, x1, y, l, big=1, d=1):
    """檐口：一道吃光的沿、一道压着影子的底、底下一排托脚"""
    o = 1 + big; c.rect(x0 - o, y, x1 + o, y + 1, l + 2.9); c.rect(x0 - o, y + 1, x1 + o, y + 1 + big, l + 1.3); c.rect(x0 - o + 1, y + 1 + big, x1 + o - 1, y + 2 + big, l - .6); c.rect(x0, y + 2 + big, x1, y + 4 + big, l - 2)
    if big > 1: [c.rect(q, y + 2 + big, q + 2, y + 4 + big, l + .4) for q in range(round(x0) + 1, round(x1) - 2, 5)]
def wallface(c, x0, x1, y0, y1, l, r, d, quoin=3, rough=1.0):
    """一面石墙：整块底色，朝光那头亮，背光那头沉；几块石头深浅不一；墙角的石头一长一短"""
    W = x1 - x0; c.rect(x0, y0, x1, y1, l)
    for i, (a, v) in enumerate(((.0, .55), (.62, -.25), (.84, -.8))): p = x0 + W * a if d < 0 else x1 - W * a; q = x0 + W * ((.0, .62, .84, 1)[i + 1]) if d < 0 else x1 - W * ((.0, .62, .84, 1)[i + 1]); c.add(min(p, q), y0, max(p, q), y1, v)
    for _ in range(int(W * (y1 - y0) / 420 * rough)): a, b = r.uniform(x0, x1 - 8), y0 + 6 * int(r.uniform(0, (y1 - y0) / 6)); c.add(a, b, min(x1, a + r.uniform(6, 15)), b + 6, r.uniform(-.7, .55))
    if quoin:
        for j, y in enumerate(range(round(y0), round(y1), 6)): k = quoin + (j % 2) * 2; e = (x0, x0 + k) if d < 0 else (x1 - k, x1); c.add(e[0], y, e[1], y + 5, 1.5); e = (x1 - k, x1) if d < 0 else (x0, x0 + k); c.add(e[0], y, e[1], y + 5, -.5)
def house(c, x, w, top, seed, l=3.0, fh=28, ww=8, wh=14, tiers=(), roof="flat", gap=8, lit=.15, bottom=None, big=2, pil=False, arch=0, group=0):
    """一栋石头楼，正面。tiers：上头退进去的几段 [(宽占几成, 高)]，从下往上。roof：flat 平顶栏杆 / mansard 折坡老虎窗 / dome 穹顶 / gable 山花 / spire 尖顶 / drum 小圆亭
    arch：最上头一层用拱窗；pil：窗和窗之间起通高的壁柱；group：窗两扇、三扇一组"""
    r = rng(seed, 11); cx = x + w / 2; d, b = side(c.n, cx); bottom = bottom or c.h; segs = [(x, x + w, top, bottom)]; t = top
    for k, h in tiers: q = w * k / 2; segs.append((round(cx - q), round(cx + q), t - h, t)); t -= h
    top_of = segs[-1]
    for i, (x0, x1, y0, y1) in reversed(list(enumerate(segs))):
        W = x1 - x0; wallface(c, x0, x1, y0, y1, l, r, d, 3 if W > 34 else 2); n = max(1, int((W - 8) // (ww + gap))); pitch = (W - 8) / n; f = 0; y = y0 + 11
        cornice(c, x0, x1, y0, l, big if i == 0 else 1, d)
        while y + wh < y1 - 4 and y < c.h:
            a = arch and f == 0; [window(c, round(x0 + 4 + pitch * (k + .5) - ww / 2), round(y + (2 if a else 0)), ww, wh, l + (.4 if (x0 + pitch * k > cx) == (d > 0) else -.3), kind(r, lit), r, d, a) for k in range(n) if not group or k % (group + 1) < group or n < group]
            f += 1; y += fh
            if f % 4 == 1 and y1 - y > fh: c.rect(x0 - 1, y - 7, x1 + 1, y - 6, l + 2); c.rect(x0, y - 6, x1, y - 4, l - 1.3)
        if pil and W > 40:
            for k in range(n + 1): p = round(x0 + 4 + pitch * k); c.rect(p - 1, y0 + 9, p + 2, min(y1, y0 + 9 + fh * 5), l + 1.1); c.rect(p + (1 if d < 0 else -1), y0 + 9, p + (2 if d < 0 else 0), min(y1, y0 + 9 + fh * 5), l - 1); c.rect(p - 2, y0 + 8, p + 3, y0 + 10, l + 2.2)
    for (x0, x1, y0, _), (a0, a1, _, _) in zip(segs, segs[1:]): balus(c, x0 + 1, a0 - 2, y0, l); balus(c, a1 + 2, x1 - 1, y0, l)
    x0, x1, y0, _ = top_of; W = x1 - x0; cap(c, roof, x0, x1, y0, l, r, d, W, cx); return x0, x1, y0
def kind(r, lit): v = r.random(); return "lamp" if v < lit * .45 else "man" if v < lit * .65 else "lit" if v < lit else "curtain" if v < lit + .3 else "dark"
def balus(c, x0, x1, y, l, h=5):
    if x1 - x0 < 6: return
    c.rect(x0, y - h, x1, y - h + 1, l + 2.4); c.rect(x0, y - h + 1, x1, y - h + 2, l + .3); c.rect(x0, y - 1, x1, y, l + .6); [c.rect(q, y - h + 2, q + 1, y - 1, l + .8) for q in range(round(x0) + 2, round(x1) - 1, 3)]; [c.rect(q, y - h - 1, q + 3, y, l + 1.2) for q in (round(x0), round(x1) - 3)]
def cap(c, roof, x0, x1, y, l, r, d, W, cx):
    if roof == "flat": balus(c, x0, x1, y, l); r.random() < .6 and flag(c, round(cx + r.uniform(-.3, .3) * W), y - 4, 24, l + 1, d)
    elif roof == "mansard":                                              # 折坡：铜皮屋面，底下一排老虎窗，顶上一道铁花
        h = min(34, W * .42); k = h * .32; a = [(x0, y), (x0 + k, y - h), (x1 - k, y - h), (x1, y)]; c.poly(a, 2.2, "铜"); s = (x0, x0 + k, x0 + k + W * .22) if d < 0 else (x1, x1 - k, x1 - k - W * .22); c.poly([(s[0], y), (s[1], y - h), (s[2], y - h), (s[0] + (s[2] - s[1]) * .9, y)], 3.6, "铜")
        for q in range(round(x0 + k) + 4, round(x1 - k), 9): c.rect(q, y - h + 1, q + 1, y - 1, 1.5, "铜")
        c.rect(x0 + k - 1, y - h - 1, x1 - k + 1, y - h + 1, 5, "铜"); [c.rect(q, y - h - 4, q + 1, y - h - 1, 3, "铜") for q in range(round(x0 + k), round(x1 - k), 3)]; n = max(1, int(W // 26))
        for i in range(n):
            q = round(x0 + W * (i + .5) / n); on = r.random() < .3; c.rect(q - 6, y - 17, q + 6, y - 1, l + 1); c.rect(q - 6 if d < 0 else q + 4, y - 17, q - 4 if d < 0 else q + 6, y - 1, l + 2.2); c.rect(q - 3, y - 14, q + 3, y - 2, 3.4 if on else l - 1.6, "灯" if on else None); c.rect(q, y - 14, q + 1, y - 2, 1 if on else l - .4, "灯" if on else None); c.poly([(q - 8, y - 17), (q, y - 24), (q + 7, y - 17)], l + 2.4); c.poly([(q - 5, y - 18), (q, y - 22), (q + 4, y - 18)], l)
        for q in (x0 + W * .2, x1 - W * .24): c.rect(q, y - h - 11, q + 7, y - h, l + .4); c.rect(q - 1, y - h - 12, q + 8, y - h - 10, l + 2)
    elif roof == "dome":
        w = W * .40; H = w * 1.05; t = y - 15; c.rect(cx - w - 1, t, cx + w + 1, y, l + .5); [c.rect(q, t + 3, q + 2, y - 2, 2.8, "灯") if r.random() < .75 else c.rect(q, t + 3, q + 2, y - 2, l - 1.6) for q in range(round(cx - w) + 2, round(cx + w) - 2, 6)]; cornice(c, cx - w - 1, cx + w + 1, t - 1, l, 1, d)
        for i in range(math.ceil(H)):                                    # 一瓣一瓣的铜皮
            v = i / H; hw = w * math.sqrt(max(0, 1 - v ** 2.1)); yy = t - 1 - i
            for a, b_, lv in ((-1, -.72, 3.4), (-.72, -.3, 4.6), (-.3, .12, 3.2), (.12, .55, 2.2), (.55, 1, 1.2)): a, b_ = (a, b_) if d < 0 else (-b_, -a); c.rect(cx + hw * a, yy, cx + hw * b_, yy + 1, lv, "铜")
        z = t - H; c.rect(cx - 5, z - 10, cx + 6, z + 1, l + 1); c.rect(cx - 2, z - 8, cx + 3, z - 1, 4.4, "灯"); c.rect(cx - 6, z - 11, cx + 7, z - 9, l + 2.6); c.poly([(cx - 5, z - 11), (cx + .5, z - 19), (cx + 6, z - 11)], 3.2, "铜"); c.rect(cx, z - 30, cx + 1, z - 17, l + 1.4)
    elif roof == "gable":                                                # 山花，尖上站一个石像
        h = W * .2; c.poly([(x0 - 2, y), (cx, y - h), (x1 + 2, y)], l + 2.7); c.poly([(x0 + 6, y - 1), (cx, y - h + 3), (x1 - 6, y - 1)], l - .3); c.oval(cx, y - h * .38, h * .22, h * .22, *((3.8, "灯") if W > 100 else (l - 1.6, None))); c.rect(cx - 5, y - h - 5, cx + 6, y - h + 2, l + 1.6); figure(c, round(cx), y - h - 5, 1.2, l + 1.8, d); [figure(c, round(q), y - 1, .8, l + 1.2, d) for q in (x0 + 3, x1 - 4)]
    elif roof == "spire":                                                # 四方的钟室，上头一座瘦尖顶：几道箍、几只小天窗、四角小尖
        w = W * .34; k = w * 1.1; c.rect(cx - w, y - 24, cx + w, y, l + .2); c.rect(cx - w if d < 0 else cx + w - 4, y - 24, cx - w + 4 if d < 0 else cx + w, y, l + 1.6); [(c.rect(cx + q - 3, y - 17, cx + q + 4, y - 2, 2.8, "灯"), c.oval(cx + q + .5, y - 17, 3.5, 3.5, 2.8, "灯", True), c.rect(cx + q, y - 20, cx + q + 1, y - 2, l - 1)) for q in ((-w * .45, w * .45) if w > 13 else (0,))]; cornice(c, cx - w, cx + w, y - 25, l, 1, d); balus(c, x0, round(cx - w - 1), y, l); balus(c, round(cx + w + 1), x1, y, l); t = y - 26; h = w * 3.4
        for q in (-w, w - 1): c.poly([(cx + q - 2, t), (cx + q + .5, t - 11), (cx + q + 3, t)], 3.2, "铜")
        for i in range(math.ceil(h)):
            v = i / h; z = (w - 3) * (1 - v) ** 1.12
            for a, b_, lv in ((-1, -.55, 4.2), (-.55, .05, 3.0), (.05, .6, 2.0), (.6, 1, 1.2)): a, b_ = (a, b_) if d < 0 else (-b_, -a); c.rect(cx + z * a, t - i - 1, cx + z * b_ + 1, t - i, lv - (1.2 if i % 13 == 12 else 0) + (1.0 if i % 13 == 0 and i else 0), "铜")
        for v in (.12, .40): z = t - h * v; c.rect(cx - 2, z - 8, cx + 3, z - 1, 3.4, "灯"); c.poly([(cx - 4, z - 8), (cx + .5, z - 14), (cx + 5, z - 8)], 5, "铜")
        c.rect(cx, t - h - 13, cx + 1, t - h + 3, l + 2); c.rect(cx - 2, t - h - 8, cx + 3, t - h - 7, l + 2)
    elif roof == "twin":                                                 # 大饭店：两头各一座小圆顶的角楼，中间一段矮山花，插两面旗
        for q, k in ((x0 + 13, 11), (x1 - 13, 11)):
            c.rect(q - k, y - 24, q + k, y, l + .3); c.rect(q - k if d < 0 else q + k - 3, y - 24, q - k + 3 if d < 0 else q + k, y, l + 1.7); [(c.rect(q + z - 2, y - 17, q + z + 2, y - 3, 2.6, "灯"), c.oval(q + z, y - 17, 2, 2.4, 2.6, "灯", True)) for z in (-4, 5)]; cornice(c, q - k, q + k, y - 25, l, 1, d)
            for i in range(17): v = i / 17; z = (k + 1) * math.sqrt(max(0, 1 - v ** 2)); [c.rect(q + z * a, y - 26 - i, q + z * b_, y - 25 - i, lv, "铜") for a, b_, lv in (((-1, -.3, 4), (-.3, .4, 2.8), (.4, 1, 1.4)) if d < 0 else ((-1, -.4, 1.4), (-.4, .3, 2.8), (.3, 1, 4)))]
            c.rect(q, y - 53, q + 1, y - 42, l + 1.6)
        h = 13; a, b_ = x0 + 28, x1 - 28; balus(c, a - 3, b_ + 3, y, l); c.poly([(a, y - 5), (cx, y - 5 - h), (b_, y - 5)], l + 2.2); c.poly([(a + 5, y - 6), (cx, y - 3 - h), (b_ - 5, y - 6)], l); flag(c, round(cx), y - 5 - h, 22, l + 1, d)
    elif roof == "glass":                                                # 冬园：一整个玻璃拱顶，里头点着灯，暗暗地透出来
        h = W * .36; balus(c, x0, x1, y, l)
        for i in range(math.ceil(h)): v = i / h; z = (W * .46) * math.sqrt(max(0, 1 - v ** 2)); c.rect(cx - z, y - i - 4, cx + z, y - i - 3, 1.1 - v * 1.1, "灯"); c.rect(cx - z, y - i - 4, cx - z + 1, y - i - 3, 4.2, "铜"); c.rect(cx + z - 1, y - i - 4, cx + z, y - i - 3, 3, "铜")
        for q in np.linspace(-1, 1, 9)[1:-1]:                              # 铁骨：几道弧，底下疏、顶上收拢
            for i in range(math.ceil(h)): v = i / h; z = (W * .46) * math.sqrt(max(0, 1 - v ** 2)) * q; c.rect(cx + z, y - i - 4, cx + z + 1, y - i - 3, 1.6, "铜")
        v = .5; z = (W * .46) * math.sqrt(1 - v * v); c.rect(cx - z, y - h * v - 4, cx + z, y - h * v - 3, 2, "铜"); c.rect(cx - 8, y - h - 9, cx + 9, y - h - 3, 3, "铜"); c.rect(cx - 9, y - h - 10, cx + 10, y - h - 9, 5, "铜")
    elif roof == "lantern":                                              # 台阶楼的顶：一间亮着的小屋，铜尖，一根长针
        w = W * .34; c.rect(cx - w, y - 16, cx + w, y, l + .4); [c.rect(q, y - 13, q + 2, y - 2, 3.4, "灯") for q in range(round(cx - w) + 2, round(cx + w) - 2, 4)]; cornice(c, cx - w, cx + w, y - 17, l + .4, 1, d); c.poly([(cx - w, y - 17), (cx + .5, y - 40), (cx + w, y - 17)], 2, "铜"); c.poly([(cx - w, y - 17), (cx + .5, y - 40), (cx - w * .1, y - 17)] if d < 0 else [(cx + w, y - 17), (cx + .5, y - 40), (cx + w * .1, y - 17)], 3.8, "铜"); c.rect(cx, y - 62, cx + 1, y - 36, l + 1.6)
    elif roof == "drum":                                                 # 一圈柱子的小圆亭
        w = W * .3; c.rect(cx - w, y - 26, cx + w, y, l - 1.4); c.rect(cx - w * .5, y - 24, cx + w * .5, y, 2.4, "灯"); [c.rect(cx + q - 1, y - 24, cx + q + 2, y, l + 1.6 - (q * d < 0) * 1.4) for q in np.linspace(-w + 1, w - 2, 5)]; cornice(c, cx - w, cx + w, y - 27, l + .4, 1, d); c.oval(cx, y - 27, w * .9, w * .62, 2.8, "铜", True); c.oval(cx + d * w * .3, y - 28, w * .5, w * .42, 4.2, "铜", True); figure(c, round(cx), y - 27 - w * .6, 1, l + 1.4, d)
def tree(c, x, y, h, seed, l=1.7):
    """一棵行道树：几根枝子撑着，叶子一小簇一小簇，外沿是碎的；朝光那边和顶上的簇亮"""
    r = rng(seed, 3); d, b = side(c.n, x); c.poly([(x - 2, y), (x - 1, y - h * .5), (x + 1, y - h * .5), (x + 3, y)], l - .4, "树"); lobes = [(r.uniform(-.34, .34) * h, r.uniform(.46, .84) * h, h * r.uniform(.13, .21)) for _ in range(7)]
    for a, v, k in lobes: c.poly([(x - 1, y - h * .4), (x + a - 1, y - v), (x + a + 1, y - v), (x + 1, y - h * .36)], l - .6, "树")
    q = [(a + r.normal() * k * .62, v + r.normal() * k * .5, a, v, k) for a, v, k in lobes for _ in range(34)]; q.sort(key=lambda z: (z[0] - z[2]) * d + (z[1] - z[3]) * 1.1)
    for u, v, a, w, k in q:
        z = ((u - a) * d + (v - w) * 1.2) / k; e = l + np.clip(z, -1.1, 1.5) * 1.5 + r.uniform(-.4, .4); n = r.uniform(1.8, 3.6); t = r.uniform(0, 6.28); c.poly([(x + u + math.cos(t + i * 1.257) * n * r.uniform(.6, 1.25), y - v + math.sin(t + i * 1.257) * n * .75 * r.uniform(.6, 1.2)) for i in range(5)], e, "树")
def finish(c, base, down, y0, y1, tint, seed, rim=1.6, posts=()):
    """往雾里沉。base：这一层整个隔着多少雾；down：到地面再厚多少；y0-y1：从哪一行开始变厚；tint：光照到的雾有多亮"""
    n, (w, h) = c.n, (c.w, c.h); a = c.m >= 0; g = glow(n, 1.25, 1.5); e = glow(n, 1.0, 1.0); y = np.arange(h)[:, None]; k = np.clip((y - y0) / (y1 - y0), 0, 1); k = k * k * (3 - 2 * k); f = fbm(w, h, 80, 12, seed) - .5
    # 朝光的棱：顶上和靠光那一侧，挨着空地方的一格
    up = a & ~np.roll(a, 1, 0); dx = np.array([side(n, x)[0] for x in range(0, w, 8)]).repeat(8)[:w] > 0; br = np.array([side(n, x)[1] for x in range(0, w, 8)]).repeat(8)[:w]
    edge = np.where(dx[None], a & ~np.roll(a, -1, 1), a & ~np.roll(a, 1, 1)); lv = c.l + (up * 1.0 + edge * 1.3) * rim * br[None] * (.35 + g); lv = lv + (c.m != MAT["灯"]) * (g * 1.3 - .35)
    col = np.zeros((h, w, 3)); gr = grain(w, h, seed)
    for q, r in RAMP.items(): s = c.m == MAT[q]; col[s] = r[np.clip(np.floor(lv[s] + .5), 0, len(r) - 1).astype(int)]
    halo = np.zeros((h, w)); yy, xx = np.mgrid[:h, :w]
    for px, py in posts: s_ = np.s_[max(0, py - 120):py + 80, max(0, px - 80):px + 80]; halo[s_] = np.maximum(halo[s_], np.exp(-(((xx[s_] - px) / 34) ** 2 + ((yy[s_] - py + 44) / 40) ** 2)))
    gr = gr * ~(c.m == MAT["灯"]); fogl = 3.6 * halo + 1.7 + tint * (e ** .8) * 7.5 + k * 1.0 + f * 1.4; F = RAMP["光"][np.clip(np.floor(fogl + gr * .55 + .5), 0, 13).astype(int)]; t = np.clip(base + c.f + down * k + f * .5 * (base + down * k) + g * tint * .30 + halo * .30, 0, .96); lamp = c.m == MAT["灯"]; t = np.where(lamp, t * .62, t); t = np.clip(np.floor(t * 12 + gr * .6 * ~lamp + .5) / 12, 0, 1)[..., None]; W = RAMP["光"][11]; q = (np.where(edge, .34, 0) + np.where(up & ~edge, .20, 0) + (lv > np.median(c.l[a]) + .8) * .10) * br[None] * (.30 + g) * (c.m != MAT["灯"]) * rim / 1.6 + c.warm * (c.m != MAT["灯"]); q = np.floor(np.clip(q, 0, .5) * 12 + .5)[..., None] / 12; col = col * (1 - q) + (W * np.array([.0, 1, 1]) + np.array([1, 0, 0]) * np.minimum(W[0], col[..., :1] + .2)) * q
    return image(rgb(col * (1 - t) + F * t), a)

# ================================================================ 四层楼
def near():
    """近楼：石头的，看得清檐口、墙角、窗套、老虎窗、穹顶、石像。前后两排叠着，后排多隔一层雾"""
    c = B("近"); c.mat = "近"; T = lambda y: Y("近", y); r = rng(5, 5); used = []
    def put(row, x, w, top, seed, **k): c.fog = .26 if row else 0.; house(c, x, w, T(top), seed, l=2.9 if row else 3.5, **k); used.append((x, x + w))
    back = [(470, 70, 196, "flat"), (660, 62, 176, "spire"), (690, 48, 226, "flat"), (806, 60, 178, "flat"), (946, 66, 186, "mansard"), (1010, 54, 178, "flat"), (1080, 60, 150, "flat"), (1300, 70, 140, "flat"), (1370, 40, 118, "spire")]
    front = [(318, 88, 206, dict(roof="mansard", arch=1)), (424, 58, 176, dict(roof="drum", tiers=((.72, 26),), pil=True)), (504, 104, 224, dict(roof="gable", arch=1, group=2)),
             (596, 74, 170, dict(roof="flat", tiers=((.7, 24), (.42, 20)), pil=True)), (804, 104, 204, dict(roof="dome", tiers=((.80, 22),), arch=1, pil=True, gap=9)), (944, 60, 232, dict(roof="mansard", arch=1)), (1002, 80, 232, dict(roof="gable", arch=1, group=2)),
             (1080, 58, 172, dict(roof="flat", tiers=((.66, 22),))), (1138, 214, 226, dict(roof="flat")), (1390, 78, 146, dict(roof="mansard", arch=1, pil=True)), (1474, 60, 186, dict(roof="flat", tiers=((.6, 18),)))]
    # 西头：住宅区，矮、平，没有地标，天最空
    back += [(-6, 60, 178, "flat"), (150, 54, 168, "flat"), (222, 50, 182, "mansard")]
    front += [(-14, 78, 222, dict(roof="mansard")), (60, 70, 208, dict(roof="flat")), (126, 62, 236, dict(roof="gable", arch=1)), (184, 66, 200, dict(roof="flat", tiers=((.7, 20),), pil=True)), (246, 74, 232, dict(roof="flat", arch=1))]
    # 东边：交易所街背后是双塔的大饭店和一间玻璃顶的冬园；最东头只有一座台阶楼高出来，别的都让着它
    back += [(1560, 58, 172, "flat"), (1650, 52, 184, "flat"), (1812, 60, 176, "mansard"), (1902, 50, 190, "flat"), (2092, 54, 192, "flat"), (2216, 60, 198, "mansard"), (2352, 56, 188, "flat")]
    front += [(1540, 104, 202, dict(roof="twin", arch=1, group=2)), (1642, 62, 232, dict(roof="mansard", arch=1)), (1708, 92, 236, dict(roof="glass", arch=1, pil=True)), (1800, 58, 206, dict(roof="flat", tiers=((.66, 20),))), (1856, 76, 236, dict(roof="gable", arch=1)), (1930, 56, 216, dict(roof="flat")),
              (1984, 92, 204, dict(roof="lantern", tiers=((.76, 24), (.54, 22), (.34, 26)), pil=True, gap=9)), (2076, 72, 238, dict(roof="mansard", arch=1)), (2146, 104, 246, dict(roof="gable", arch=1, group=2)), (2250, 58, 222, dict(roof="flat", tiers=((.6, 16),))), (2308, 82, 240, dict(roof="mansard", arch=1)), (2392, 90, 218, dict(roof="flat", pil=True))]
    for x, w, y, f in back: put(1, x, w, y, x, roof=f)
    for x, w, y, k in front: put(0, x, w, y, x + 1, **k)
    for x, d in ((737, -1), (804, 1)):                                    # 店街那条楼缝：两边的墙角被缝里的光擦亮，越往下越弱
        for j, v in enumerate((.50, .42, .30, .24, .14, .08)):
            y0, y1 = T(196), T(318); u = np.clip(1.15 - np.arange(y1 - y0) / (y1 - y0), 0, 1); c.warm[y0:y1, x + d * j] = v * u
    return finish(c, .16, .80, T(250), T(500), .9, 61, 1.9)

def next_door():
    """隔壁街：就在栏杆外头那一条。比街暗一档、平一档，颜色在街的蓝石头和雾之间：屋顶、烟道、天桥、树冠。留着街口，看得穿"""
    c = B("隔壁"); c.mat = "邻"; T = lambda y: Y("隔壁", y); r = rng(9, 2); c.fog = 0.
    big = dict(fh=40, ww=11, wh=20, gap=11, lit=.13)
    def bridge(x0, x1, y):                                               # 两栋楼之间的天桥，两头搭在墙里
        c.rect(x0, y, x1, y + 5, 3.0); c.rect(x0, y, x1, y + 1, 5.6); c.rect(x0, y + 5, x1, y + 7, 1.2); balus(c, x0, x1, y, 2.6, 8); [c.poly([(q, y + 7), (q + s * 14, y + 7), (q, y + 20)], 2.2) for q, s in ((x0, 1), (x1, -1))]
    def stacks(x, y): [(c.rect(x + q, y - h, x + q + 6, y, 2.8), c.rect(x + q - 1, y - h - 1, x + q + 7, y - h + 1, 5)) for q, h in ((0, 15), (9, 10))]
    rows = [(470, 118, 300, dict(roof="flat")), (640, 92, 268, dict(roof="mansard", arch=1)), (738, 106, 262, dict(roof="flat", arch=1, pil=True)), (1016, 126, 268, dict(roof="gable", arch=1, group=2)), (1180, 110, 288, dict(roof="flat")), (1330, 74, 206, dict(roof="flat")), (1768, 84, 200, dict(roof="flat"))]
    rows += [(-12, 122, 290, dict(roof="flat")), (124, 96, 300, dict(roof="mansard", arch=1)), (238, 128, 286, dict(roof="flat", arch=1, pil=True)), (388, 82, 310, dict(roof="flat")),
             (1884, 112, 300, dict(roof="flat")), (2010, 92, 284, dict(roof="mansard", arch=1)), (2164, 124, 290, dict(roof="gable", arch=1, group=2)), (2296, 84, 306, dict(roof="flat")), (2384, 118, 276, dict(roof="flat", arch=1, pil=True)), (2508, 86, 296, dict(roof="mansard", arch=1)),
             (2654, 120, 280, dict(roof="flat")), (2784, 94, 298, dict(roof="mansard", arch=1)), (2888, 128, 306, dict(roof="flat", arch=1, pil=True)), (3026, 140, 284, dict(roof="flat"))]
    for x, w, y, k in rows: house(c, x, w, T(y), x + 7, l=3.3, **big, **k); k["roof"] == "flat" and stacks(x + w * .62, T(y))
    bridge(844, 1016, T(330)); bridge(588, 640, T(352)); bridge(1142, 1180, T(330)); bridge(366, 388, T(344)); bridge(2102, 2164, T(338)); bridge(2594, 2654, T(346))
    # 树都种在两栋楼中间的矮屋顶上：女儿墙、几扇窗，一直落到雾里
    for x0, x1, y in ((588, 640, 418), (844, 1016, 446), (1142, 1180, 400), (1404, 1424, 262), (1750, 1768, 262), (1852, 1884, 278), (220, 238, 420), (366, 388, 430), (1996, 2010, 420), (2102, 2164, 434), (2594, 2654, 434), (2878, 2888, 424), (3016, 3026, 420)):
        y = T(y); w = x1 - x0; c.rect(x0, y, x1, c.h, 2.2); balus(c, x0, x1, y, 2.2, 8)
        [(c.rect(q, v, q + 11, v + 20, 1.0), c.rect(q, v + 20, q + 11, v + 21, 3.4)) for v in range(round(y) + 16, c.h - 24, 40) for q in range(x0 + 8, x1 - 16, 22)]
    for x, y, h in ((868, 446, 84), (1000, 440, 92), (752, 256, 40), (612, 420, 100), (1160, 400, 112), (1316, 262, 78), (1356, 262, 56), (1758, 262, 82), (1866, 280, 90), (228, 420, 96), (376, 430, 84), (2002, 420, 92), (2116, 436, 108), (2146, 428, 82), (2606, 430, 112), (2640, 438, 86), (2880, 424, 98), (3018, 420, 90)): tree(c, x, T(y), h, x)
    posts = []; q = 24                                                   # 路灯：疏疏密密，隔着雾一团光
    while q < c.w:
        if not 1420 < q < 1740: posts.append((q, T(476) + int(r.integers(-4, 5))))
        q += int(r.choice([64, 150, 190, 230, 96]))
    for x, y in posts:
        c.fog = -.3; c.rect(x, y - 44, x + 2, y + 70, .1); c.rect(x - 1, y - 20, x + 3, y - 18, .1); c.fog = -.5      # 杆子比墙暗，背着自己那团光才看得见，灯不飘
        c.rect(x - 3, y - 45, x + 5, y - 43, .1); c.oval(x + 1, y - 49, 3.4, 4, 6, "灯"); c.rect(x - 3, y - 54, x + 5, y - 52, .1); c.rect(x - 1, y - 56, x + 3, y - 54, .1)
        c.fog = 0.
    return finish(c, .08, .86, T(300), T(620), .6, 67, 1.6, posts)

def mass(c, x, w, top, seed, l, steps=2, crown="flat", band=0, d=None):
    """中楼：只留体块。退台、一侧亮一侧暗、几条窗带。band：0 竖的窗槽，1 横的窗带"""
    r = rng(seed, 21); cx = x + w / 2; d = d or side(c.n, cx)[0]; q = w; y = top; segs = []
    for i in range(steps, -1, -1): k = w * (1 - i * r.uniform(.14, .24)); segs.append((round(cx - k / 2), round(cx + k / 2), y)); y += r.uniform(12, 30)
    for i, (x0, x1, y0) in enumerate(segs):
        W = x1 - x0; c.rect(x0, y0, x1, c.h, l); a = max(2, W // 7); c.rect(*((x0, y0, x0 + a, c.h) if d < 0 else (x1 - a, y0, x1, c.h)), l + 1.1); b = max(3, W // 4); c.rect(*((x1 - b, y0, x1, c.h) if d < 0 else (x0, y0, x0 + b, c.h)), l - .9); c.rect(x0 - 1, y0, x1 + 1, y0 + 1, l + 2); c.rect(x0, y0 + 2, x1, y0 + 4, l - 1)
    x0, x1, y0 = segs[-1]; W = x1 - x0
    if band: [c.rect(x0 + 3, yy, x1 - 3, yy + 3, l - 1) for yy in range(round(y0) + 9, c.h, 9)]
    else: [c.rect(xx, y0 + 6, xx + 2, c.h, l - .9) for xx in range(x0 + W // 6, x1 - W // 6, 6)]
    for _ in range(int(r.integers(2, 6))):                                # 亮着的几层：一小片一小片，不匀着撒
        yy = round(y0 + 9 + 9 * r.integers(0, 16)); a = x0 + 3 + 6 * int(r.integers(0, max(1, W // 6 - 2))); n = int(r.integers(1, 5))
        for k in range(n):
            for j in range(int(r.integers(1, 4))): p = a + k * (4 if band else 6); p < x1 - 4 and r.random() < .8 and c.rect(p, yy + j * 9, p + (3 if band else 2), yy + j * 9 + 3, r.uniform(1.8, 3.4), "灯")
    a, b, t = segs[0]; W = b - a
    if crown == "pyramid": c.poly([(a, t), (cx, t - W * .8), (b, t)], l - .4); c.poly([(a, t), (cx, t - W * .8), (cx - 2, t)] if d < 0 else [(b, t), (cx, t - W * .8), (cx + 2, t)], l + 1.2); c.rect(cx, t - W * .8 - 16, cx + 1, t - W * .8 + 2, l + 1)
    elif crown == "dome": c.rect(a + 2, t - 8, b - 2, t, l - .3); c.oval(cx, t - 8, W * .42, W * .40, l + .1, None, True); c.oval(cx + d * W * .14, t - 9, W * .22, W * .28, l + 1.2, None, True); c.rect(cx, t - W * .4 - 20, cx + 1, t - W * .4 - 6, l + 1)
    elif crown == "mast": c.rect(cx - 3, t - 8, cx + 4, t, l); c.rect(cx, t - 34, cx + 1, t - 8, l + .8); c.rect(cx - 2, t - 20, cx + 3, t - 19, l + .8)
    elif crown == "clock": c.rect(a, t - 26, b, t, l); c.rect(*((a, t - 26, a + 2, t) if d < 0 else (b - 2, t - 26, b, t)), l + 1.6); R = W * .30; c.oval(cx, t - 13, R + 1.5, R + 1.5, l + 1.6); c.oval(cx, t - 13, R, R, 4.4, "灯"); c.rect(cx, t - 13 - R * .7, cx + 1, t - 12, .4, "灯"); c.rect(cx, t - 13, cx + R * .6, t - 12, .4, "灯"); c.rect(a - 2, t - 28, b + 2, t - 26, l + 2); c.poly([(a, t - 28), (cx, t - 28 - W * .9), (b, t - 28)], l - .5); c.poly([(a, t - 28), (cx, t - 28 - W * .9), (cx - 2, t - 28)] if d < 0 else [(b, t - 28), (cx, t - 28 - W * .9), (cx + 2, t - 28)], l + 1.2)
def roofs(c, x, w, y, kind, l, win=1):
    """一栋远处的小楼，靠屋顶认：gable 尖山墙、hip 坡顶、spire 细尖塔、tank 屋顶水箱、stack 两根烟囱、dome 小圆顶"""
    d = side(c.n, x + w / 2)[0]; c.rect(x, y, x + w, c.h, l); m = x + w / 2; e = max(1, w // 7); c.rect(*((x, y, x + e, c.h) if d < 0 else (x + w - e, y, x + w, c.h)), l + .9)
    if kind == "gable": h = round(w * .55); c.poly([(x - 1, y), (m - .5, y - h), (x + w, y)], l + .2); c.rect(x + w * .74, y - h, x + w * .74 + 2, y, l)
    elif kind == "hip": h = round(w * .30); c.poly([(x - 1, y), (x + w * .22, y - h), (x + w * .78, y - h), (x + w, y)], l + .4); [c.rect(q, y - h - 5, q + 2, y - h + 2, l) for q in (round(x + w * .3), round(x + w * .62))]; c.rect(m - 1, y - h + 2, m + 1, y - 1, 2.4, "灯")
    elif kind == "spire": h = round(w * 1.9); c.rect(x - 1, y, x + w + 1, y + 1, l + .8); c.poly([(x, y), (m - .5, y - h), (x + w - 1, y)], l); c.rect(m - .5, y - h - 5, m + .5, y - h + 2, l)
    elif kind == "tank":                                                 # 四条腿架着一只木桶，尖盖子
        q = round(m); [c.rect(q + k, y - 4, q + k + 1, y, l) for k in (-4, 0, 3)]; c.poly([(q - 4, y - 1), (q + 3, y - 4), (q + 3, y - 3), (q - 4, y)], l); c.rect(q - 4, y - 10, q + 4, y - 4, l + .3); c.poly([(q - 5, y - 10), (q - .5, y - 14), (q + 4, y - 10)], l + .3)
    elif kind == "stack": [(c.rect(x + q, y - h, x + q + 3, y, l), c.rect(x + q - 1, y - h, x + q + 4, y - h + 1, l + .8)) for q, h in ((2, 13), (w - 7, 8))]
    elif kind == "dome": c.oval(m, y, w * .42, w * .46, l + .2, None, True); c.rect(m - .5, y - w * .46 - 5, m + .5, y - w * .4, l)
    r = rng(int(x), 31)
    for j in range(2 * win): a, b = x + 2 + 3 * int(r.integers(0, max(1, (w - 3) // 3))), y + 4 + 5 * int(r.integers(0, 4)); c.rect(a, b, a + win, b + win + 1, 2.6, "灯")
def mid():
    """中楼：大块体，两三排叠着。记得住的几座：钟楼、一座穹顶、一对连着桥的楼"""
    c = B("中"); c.mat = "体"; T = lambda y: Y("中", y); r = rng(14, 6); G = glow("中", 1.7, 9, False)[T(150)]
    for row, fog, l in ((0, .22, 2.6), (1, .08, 2.9)):
        c.fog = fog; x = -20; i = 0
        while x < c.w:
            if 562 < x + 14 < 664: x += 12; continue
            k = G[min(c.w - 1, max(0, x + 20))]; w = int(r.choice([22, 28, 36, 50, 68], p=[.2, .25, .25, .2, .1])); y = (150 if row else 132) + k * 22 + (1 - k) * 44 + r.uniform(-22, 26)
            mass(c, x, w, T(y), row * 100 + i, l, int(r.integers(0, 4)), str(r.choice(["flat", "flat", "mast", "pyramid", "dome"], p=[.34, .2, .2, .18, .08])), int(r.random() < .4)); x += w + int(r.choice([-9, -5, -2, 0, 9, 22])); i += 1
    c.fog = 0.
    mass(c, 738, 30, T(112), 3, 3, 0, "clock"); mass(c, 508, 44, T(128), 5, 3, 3, "pyramid"); mass(c, 1096, 56, T(140), 8, 3, 1, "dome"); mass(c, 668, 24, T(136), 12, 3, 1, "flat"); mass(c, 706, 24, T(144), 13, 3, 1, "mast"); c.rect(690, T(186), 708, T(194), 3); c.rect(690, T(186), 708, T(187), 5); c.rect(692, T(189), 706, T(192), 3, "灯")
    for x, w, y, k in ((560, 26, 212, "gable"), (584, 20, 203, "tank"), (602, 30, 216, "hip"), (630, 18, 206, "gable"), (646, 22, 211, "stack")): roofs(c, x, w, T(y), k, 2.7, 2)
    return finish(c, .40, .56, T(190), T(400), 1.0, 71, 1.3)
def far():
    """远楼：只剩轮廓和零星的灯，脚全在雾里"""
    c = B("远"); c.mat = "体"; T = lambda y: Y("远", y); r = rng(23, 6); G = glow("远", 1.9, 9, False)[T(150)]
    for row, fog, l in ((0, .18, 2.2), (1, .08, 2.4), (2, 0., 2.6)):
        c.fog = fog; x = -10
        while x < c.w:
            if 455 < x < 556: x += 7; continue
            k = G[min(c.w - 1, max(0, x + 10))]; w = int(r.choice([7, 11, 15, 21, 30], p=[.2, .28, .27, .17, .08])); y = T(142 + row * 9 + k * 17 + (1 - k) * 34 + r.normal() * 12); c.rect(x, y, x + w, c.h, l)
            if w > 10: roofs(c, x, w, y, str(r.choice(["gable", "hip", "tank", "stack", "spire", "dome", "flat"], p=[.2, .2, .12, .16, .08 if w < 20 else 0, .08, .16 if w < 20 else .24])), l, 1)
            elif r.random() < .5: c.poly([(x, y), (x + w / 2 - .5, y - w * 1.4), (x + w - 1, y)], l)
            for _ in range(int(r.integers(0, 5) * (row > 0))): a, b, n = x + 2 + 3 * int(r.integers(0, max(1, w // 3 - 1))), y + 5 + 5 * int(r.integers(0, 14)), int(r.integers(1, 4)); [c.rect(a, b + j * 5, a + 1, b + j * 5 + 2, 2.2, "灯") for j in range(n)]
            x += w + int(r.choice([-4, -2, 0, 3, 9]))
    c.fog = -.20; x = 452                                                  # 店街楼缝里看出去的那一段：一座座认得出来的屋顶
    for w, y, k in ((15, 164, "hip"), (12, 158, "stack"), (14, 163, "gable"), (13, 161, "stack"), (10, 158, "spire"), (15, 163, "tank"), (18, 160, "hip"), (11, 155, "gable"), (14, 165, "dome")): roofs(c, x, w, T(y), k, 2.6, 1); x += w - 1
    return finish(c, .62, .36, T(165), T(300), 1.0, 73, .6)
def draw(): return {"天": sky(), "光": light(), "远": far(), "中": mid(), "近": near(), "隔壁": next_door()}
