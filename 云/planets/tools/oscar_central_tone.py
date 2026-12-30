"""商业城站台 · 红金定调图（2026-12-29）。只出图给作者看，不写游戏用的图层。

    "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" -B planets/tools/oscar_central_tone.py

作者：「这个泛红非常非常的重要，就是泛红的背景，然后呢，还有就是淡蓝色的墙壁和金色」「车厢就是之前的颜色就行了，因为它是同一列车」。
作者又定：「出站的门里面的东西不合适，比例也不对，背景应该是红黑色，红色像是城市的光晕，天空还是这颗星球的黑色」。
2026-12-30：光晕从暗红改成粉红带金，和 docs/奥斯卡商业城/定调/ 是同一片天：颜色取 oscar_look/kit.py 的 night、hull、amber，楼直接用 oscar_look/city.py 的 block()。
光只在窗外贴着楼顶的一截，头顶是黑的；淡蓝是石头，金是铜件和灯。列车直接贴 art/flashback/train_car.png，不改色。
配色和亮度参考 art/oscar/central.png（Codex，只读），不用它的同心光圈和软渐变。

站台宽 760。从左到右：
  0–203    出站的大拱门，中线 x=110，净宽 100、净高 142。里头一小间门厅：四级一样宽的台阶、一块平台、后墙，楼梯在平台左头拐走。
  203–290  靠墙放自动售票机（脚下中点 x=248），上面一扇窄拱窗；右沿一根壁柱，列车从它后面露出来。
  290–652  铁轨对面：两扇大拱窗。列车挡住下半截。
  672–758  行情板，嵌在同一面石墙里。
hall()、side_wall()、city()、front() 里写的是门加宽之前的坐标，拼图时一起往右移 K=60。
光：窗外的城光只给窗洞里沿染一点点红，壁灯往上打，出站门里有一道暖光从楼梯拐角斜着落下来。圆的东西亮在左前。
墙上的壁灯光和石纹都按石板算：石纹是低对比的斜片，灯光的明暗边跟着石纹走，到石缝就断开。
每样东西只记「材料 + 第几档」，灯 = 把一块地方抬几档，最后才换成颜色；没有软渐变。
"""
from pathlib import Path
import json
import sys

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "planets/tools"))
import oscar_station_art as old  # noqa: E402  只借多边形、行情板的字和人
import oscar_station_preview as pv  # noqa: E402
from oscar_look import city as look, kit  # noqa: E402  定调图的色板和楼

W, H, FLOOR = 760, 270, 218
K = 60                                        # 出站门加宽以后，门右边的东西一起往右让这么多；下面 hall/side_wall/city 里写的还是让之前的坐标
Y, X = np.mgrid[0:H, 0:W]


# ---------------------------------------------------------------- 颜色

def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)


def to_ok(c):
    c = np.asarray(c, float) / 255
    c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
    m = c @ np.array([[.4122214708, .2119034982, .0883024619], [.5363325363, .6806995451, .2817188376], [.0514459929, .1073969566, .6299787005]])
    return np.cbrt(m) @ np.array([[.2104542553, 1.9779984951, .0259040371], [.7936177850, -2.4285922050, .7827717662], [-.0040720468, .4505937099, -.8086757660]])


def from_ok(o):
    m = (np.asarray(o) @ np.array([[1, 1, 1], [.3963377774, -.1055613458, -.0894841775], [.2158037573, -.0638541728, -1.2914855480]])) ** 3
    c = m @ np.array([[4.0767416621, -1.2684380046, -.0041960863], [-3.3077115913, 2.6097574011, -.7034186147], [.2309699292, -.3413193965, 1.7076147010]])
    c = np.clip(c, 0, 1)
    return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055) * 255


def grad(hexes, n=17):
    """按明度均匀取 n 档。"""
    o = np.array([to_ok(rgb(h)) for h in hexes])
    ls = np.linspace(o[0, 0], o[-1, 0], n)
    return np.round(from_ok(np.stack([np.interp(ls, o[:, 0], o[:, i]) for i in range(3)], 1)))


MARBLE, COPPER, STONE, COOL, SKY, WOOD, ROPE, HULL, LAMP = 1, 2, 3, 4, 5, 6, 7, 8, 9
RAMP = {
    MARBLE: grad(["#131626", "#202739", "#2f3b4d", "#3b5163", "#4f697b", "#6d899b", "#96afbb", "#c6d2d0", "#f4e8cc"]),
    COPPER: grad(["#1a1520", "#38252a", "#653f31", "#935f3a", "#bd8646", "#d9a859", "#efc680", "#fbe6b8"]),
    STONE: grad(["#161828", "#262c3e", "#3d4456", "#62586a", "#957264", "#c99a62", "#efc680", "#fbe6b8"]),
    COOL: grad(["#12121d", "#1b1f2d", "#263043", "#344b55", "#56707a", "#8f9c98", "#d8c8a8", "#fbe6b8"]),
    SKY: np.array([rgb("#" + h) for h in kit.SRC["night"].split()]),           # 0 天顶 … 8 贴着楼顶
    HULL: np.array([rgb("#" + h) for h in kit.SRC["hull"].split()]),           # 楼：0 近黑 … 7 朝光的棱
    LAMP: np.floor(kit.rgb(kit.RAMP[kit.M["amber"]]) + .5),                    # 窗里的灯
    ROPE: grad(["#1f1424", "#371c2d", "#572a38", "#7e3f42", "#a45a4e", "#c27a60", "#dba27c", "#f0c98c"]),
    WOOD: grad(["#0f0e17", "#171522", "#232131", "#3b3038", "#6b4a35", "#b5803f", "#dcab5e", "#fbe6b8"]),
}
RED, GOLD = "#" + kit.SRC["night"].split()[4], "#eaa552"                      # 窗洞朝外的那圈石头染的是窗外那片粉


class Pic:
    def __init__(s):
        s.m = np.zeros((H, W), int)
        s.v = np.zeros((H, W))
        s.red = np.zeros((H, W)); s.gold = np.zeros((H, W))      # 石头上染了几成暮色、几成灯光
        s.lit = np.zeros((H, W), bool)       # 自己发光，不受灯影响

    def fill(s, k, mat, v, lit=False):
        s.m[k] = mat
        s.red[k] = 0; s.gold[k] = 0
        s.v[k] = v[k] if isinstance(v, np.ndarray) else v
        s.lit[k] = lit

    def r(s, x, y, w, h, mat, v, lit=False):
        a, b, c, d = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
        if a < c and b < d:
            s.red[b:d, a:c] = 0; s.gold[b:d, a:c] = 0; s.m[b:d, a:c] = mat; s.v[b:d, a:c] = v; s.lit[b:d, a:c] = lit

    def poly(s, pts, mat, v, lit=False):
        s.fill(mask(pts), mat, v, lit)

    def line(s, x0, y0, x1, y1, mat, v, n=1):
        k = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(k + 1):
            s.r(round(x0 + (x1 - x0) * i / k), round(y0 + (y1 - y0) * i / k), n, 1, mat, v)

    def shade(s, k, d, only=None):
        k = k & (s.m > 0) & ~s.lit
        if only:
            k &= np.isin(s.m, only)
        s.v[k] += d

    def cut(s, k):
        s.m[k] = 0

    def moved(s, dx=K):
        for n in ("m", "v", "red", "gold", "lit"):
            a = np.roll(getattr(s, n), dx, 1); a[:, :dx] = 0; setattr(s, n, a)
        return s

    def onto(s, img):
        for m, ramp in RAMP.items():
            k = s.m == m
            img[k] = ramp[np.clip(np.round(s.v[k]), 0, len(ramp) - 1).astype(int)]
        for w, c in ((s.red, RED), (s.gold, GOLD)):
            k = (s.m > 0) & (w > 0) & ~s.lit
            base = img[k]; a = w[k][:, None]
            hue = rgb(c) * (base @ np.array([.3, .59, .11]))[:, None] / (rgb(c) @ np.array([.3, .59, .11]))      # 只换颜色，不改明暗
            img[k] = np.minimum(255, base * (1 - a) + hue * a)
        return img


def mask(pts):
    return old.ca._poly_mask(H, W, pts)


def box(x, y, w, h):
    return (X >= x) & (X < x + w) & (Y >= y) & (Y < y + h)


def arch(cx, spring, r):
    """拱形里每一点离中心线多远：起拱线以上按圆，以下按直边。"""
    return np.where(Y < spring, np.hypot(X + .5 - cx, Y + .5 - spring), np.abs(X + .5 - cx))


# ---------------------------------------------------------------- 材料

def glow(lamps):
    """壁灯照在墙上有多亮：只往上打，越高越散、越淡；碗底下漏一点。"""
    v = np.zeros((H, W))
    for cx, cy, reach, half, power in lamps:
        d = cy - Y; x = X + .5 - cx
        up = np.clip(1 - d / reach, 0, 1) ** 1.1 * np.exp(-(np.abs(x) / (half * (.5 + .8 * np.maximum(d, 0) / reach))) ** 2.4)
        v += power * np.where(d >= 0, up, .2 * np.exp(-(x / half) ** 2 - (d / 14) ** 2))
    return v


def marble(p, xs, ys, base, rng, lamps=(), slope=.7, lit=None):
    """磨光石板。每块自己深浅不同，自己有几片斜的石纹，到石缝就断；整面墙的斜反光到了缝上错开几格。
    灯光也按石板走：一块板顺着石纹分成几片，每片按离灯多远整片抬几档。"""
    lit = glow(lamps) if lit is None else lit
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            a, b, c, d = xs[i], ys[j], xs[i + 1], ys[j + 1]
            w, h = c - a, d - b
            k = box(a, b, w, h)
            p.fill(k, MARBLE, base + rng.uniform(-.5, .5))
            s = slope * rng.uniform(.8, 1.25)
            u = (X - a) + (Y - b) * s + 1.4 * np.sin((Y - b) * .33 + rng.uniform(0, 6)) + .8 * np.sin((X - a) * .5 + rng.uniform(0, 6))
            full = w + h * s
            # 石纹：宽窄不一的斜片，只差一档
            e = -rng.uniform(0, 8); n = 0
            while e < full:
                n += 1; wide = rng.uniform(4, 13)
                if n % 2:
                    p.shade(k & (u >= e) & (u < e + wide), rng.choice((.9, .9, -.8)))
                e += wide
            off = rng.uniform(-4, 4)
            p.shade(k & ((X + Y * .62 + off) % 118 < 30), 1)
            # 灯：每块板接到的光自己错开一点，明暗的边顺着石纹走，过了石缝就对不上
            if lit.any():
                cuts = [-99] + [full * q + rng.uniform(-3, 3) for q in ((.34, .67) if w * h > 300 else (.5,))] + [9999]
                near = lit * .6 + rng.uniform(-.35, .35)
                for q0, q1 in zip(cuts, cuts[1:]):
                    f = k & (u >= q0) & (u < q1)
                    if f.any():
                        near[f] += .4 * lit[f].mean()
                g = np.round(np.where(k & (lit > .3), np.maximum(near, 0), 0))
                p.v[k] += g[k]; p.gold[k] = np.clip(g[k] * .12 - .08, 0, .62)
            p.shade(box(c - 1, b, 1, h), -1)
            p.shade(box(a, d - 1, w, 1), -1)
            p.shade(box(a, b, w - 1, 1), .8)


ROUND = ((-.82, 0), (-.5, 2.6), (-.18, 5.2), (.12, 3), (.45, .6), (.8, -1.8), (2, -.6))


def column(p, x, w, y0, y1, base=4.6, mat=COPPER):
    """圆的壁柱：左前最亮，往右沉下去，最右一道反光。"""
    for k in range(w):
        u = (k + .5) / w * 2 - 1
        p.r(x + k, y0, 1, y1 - y0, mat, base + next(v for t, v in ROUND if u < t))


def moulding(p, x0, x1, y, rows, mat=COPPER):
    for v in rows:
        p.r(x0, y, x1 - x0, 1, mat, v); y += 1
    return y


def pilaster(p, x, w, y0, y1, base=5.2):
    """柱头三级、柱身、柱脚三级；柱身在右边墙上投一条影子。"""
    p.shade(box(x + w, y0 + 6, 4, y1 - y0 - 6), -1.6, (MARBLE,))
    column(p, x, w, y0, y1, base, MARBLE)
    # 柱身三道凹槽：右边一条暗，紧挨着一条亮
    for u in (.3, .55, .78):
        p.shade(box(x + round(w * u), y0 + 14, 1, y1 - y0 - 30), -1.6)
    p.shade(box(x, y0 + 11, w, 3), -2)
    def block(o, yy, h, v):
        a, n = x - o, w + 2 * o
        p.r(a, yy, n, h, COPPER, v); p.r(a, yy, max(2, n // 4), h, COPPER, v + 2); p.r(a + n - n // 4, yy, n // 4, h, COPPER, v - 2)
        p.r(a, yy, n, 1, COPPER, v + 5); p.r(a, yy + h - 1, n, 1, COPPER, v - 3)
    block(3, y0, 4, base + 1.6); block(1, y0 + 4, 5, base + .6); block(2, y0 + 9, 2, base + 2)
    block(1, y1 - 16, 3, base + 2); block(2, y1 - 13, 5, base + .4); block(4, y1 - 8, 8, base + .2)


def sconce(p, cx, y):
    """壁灯的铜碗。墙上的光在 marble() 里按石板算。"""
    p.r(cx - 6, y - 1, 13, 1, COPPER, 16, True)
    p.r(cx - 8, y, 17, 1, COPPER, 13)
    for i, (o, h) in enumerate(((7, 2), (6, 2), (4, 1), (2, 2), (1, 3))):
        yy = y + 1 + (0, 2, 4, 5, 7)[i]
        column(p, cx - o, 2 * o + 1, yy, yy + h, 6)


def cornice(p, x0, x1):
    """顶上的檐口：整座站台一条，高低和线脚都一样；底下压一道影子。"""
    p.r(x0, 0, x1 - x0, 11, MARBLE, 1)
    for y, m, v in ((0, MARBLE, 2), (1, MARBLE, 4), (2, MARBLE, 1), (3, COPPER, 5), (4, COPPER, 11), (5, COPPER, 7), (6, COPPER, 5), (7, COPPER, 2), (8, MARBLE, 8), (9, MARBLE, 5), (10, COPPER, 3)):
        p.r(x0, y, x1 - x0, 1, m, v)
    p.shade(box(x0, 11, x1 - x0, 4), -2, (MARBLE,)); p.shade(box(x0, 15, x1 - x0, 3), -1, (MARBLE,))


def window(p, cx, spring, r, y1, step=27, rail=None):
    """拱窗：外圈石线脚，一道金线，往里退的窗洞，细铁棂。玻璃是挖空的，越大越好。窗洞朝外的面被暮色染红。"""
    d = arch(cx, spring, r)
    up = np.where(Y < spring, -(Y + .5 - spring) / np.maximum(1, d), 0)       # 1 = 拱顶
    side = np.where(Y < spring, (X + .5 - cx) / np.maximum(1, d), np.sign(X + .5 - cx))
    k = Y < y1
    p.fill(k & (d <= r + 5) & (d > r + 4), MARBLE, 2.)
    p.fill(k & (d <= r + 4) & (d > r + 1), MARBLE, np.round(7.6 + 1.6 * up - 1.6 * side))
    p.fill(k & (d <= r + 1) & (d > r - 1), COPPER, np.round(8.6 + 3 * up - 2.6 * side))
    p.fill(k & (d <= r - 1) & (d > r - 2), COPPER, 2.)
    z = k & (d <= r - 2) & (d > r - 7)
    p.fill(z, MARBLE, np.round(4.6 - 2.2 * up + 1.6 * side)); p.red[z] = .16
    z = k & (d <= r - 6) & (d > r - 7)
    p.fill(z, MARBLE, np.round(7 - 1.6 * up + 1.8 * side)); p.red[z] = .3
    q = r - 7
    g = k & (d <= q)
    p.cut(g)
    bars = np.zeros((H, W), bool); lip = bars.copy()
    n = int(q // step)
    for i in range(-n, n + 1):
        o = round(cx + i * step)
        bars |= box(o - 1, 0, 2, H); lip |= box(o, 0, 1, H)
    for y in rail or ():
        bars |= box(cx - q, y, 2 * q, 2); lip |= box(cx - q, y + 1, 2 * q, 1)
    p.fill(g & bars, MARBLE, 2.6); p.fill(g & lip, MARBLE, 5.); p.red[g & lip] = .2


# ---------------------------------------------------------------- 一件一件

# 每栋 (x, 宽, 顶)。远楼有高有低，矮的地方才露得出贴着楼顶的那一截金；金楼背后的都压低，盔顶对着黑天。
FAR = ((138, 26, 86), (160, 22, 70), (180, 30, 92), (206, 24, 76), (228, 26, 90), (250, 22, 62), (270, 26, 84), (292, 30, 54), (320, 22, 80), (340, 28, 66), (366, 22, 90), (386, 30, 72), (414, 20, 88), (432, 22, 64), (452, 34, 92), (484, 34, 96),
       (516, 24, 90), (538, 22, 68), (558, 28, 86), (584, 24, 58), (606, 26, 84), (630, 30, 66), (658, 22, 88), (678, 28, 60), (704, 26, 82), (728, 32, 72))
# 金楼前面空着：镜头从头走到尾，近楼相对金楼错开 28，(443, 524) 这一段一栋都不放，金楼只会被窗框切掉。
NEAR = ((144, 34, 104), (182, 26, 92), (210, 28, 112), (238, 34, 82), (276, 26, 102), (304, 36, 76), (344, 26, 106), (374, 34, 86), (412, 30, 98),
        (525, 30, 84), (558, 24, 106), (586, 36, 78), (626, 28, 104), (658, 38, 86), (702, 30, 100))
ROOF = 78                                                                     # 光最亮的那一行：楼顶大概在这儿
BUMPS = ((186, 20, .6), (258, 20, .55), (318, 28, .95), (392, 18, .5), (438, 14, .7), (556, 16, .8), (612, 26, .9), (690, 24, .7))      # 哪里楼密 (x, 宽, 多亮)


def ragged(r, amp, w):
    """一条参差的边：几种长短的平台叠在一起。和 look.rag 一样，画布宽。"""
    o = np.zeros(W)
    for s, k in ((1, 1), (.45, .5), (.2, .3)):
        x = -int(r.integers(0, 9)); v = r.uniform(-1, 1)
        while x < W:
            q = max(2, int(r.uniform(.4, 1.6) * w * s)); v = .4 * v + r.uniform(-1, 1); o[max(0, x):max(0, x + q)] += v * amp * k; x += q
    return o


def heavens():
    """天：look.sky 的画法铺满 760 宽。头顶黑，光从楼缝里映上来，楼密的地方高、亮；过了楼顶往下又一档档收回去。"""
    r = kit.rng(9); xs = np.arange(W); d = np.full(W, .1)
    for x, w, k in BUMPS: d += k * .8 * np.exp(-((xs - x) / (w * 1.7)) ** 2)
    d = np.clip(d, 0, 1); h = 12 + 26 * d; top = 3.4 + 4.8 * d; roof = ROOF + ragged(r, 1, 60); lv = np.zeros((H, W))
    for k in range(1, 9):
        lv[Y >= (roof - h * 1.25 * (1 - (k / top) ** .95) + ragged(r, 1.2 + 2 * (1 - k / 9), 44 - k * 3))[None]] = k
    for k in range(1, 6): lv -= Y >= (roof + 8 + k * 13 + ragged(r, 3, 40))[None]
    for x, y, w, hh, near in ((262, 47, 58, 9, .8), (330, 36, 74, 10, 1), (520, 44, 70, 9, 1), (408, 45, 44, 7, .8), (150, 52, 60, 8, .7), (610, 38, 80, 10, 1)):      # 低云：上头融进黑天，云底一层层亮起来
        for part in range(3):
            px, pw = x + w * (0, .3, .1)[part] + r.uniform(-3, 3), w * (.8, .7, .5)[part]; bot = y + (0, .42, .78)[part] * hh + np.round(ragged(r, .8, 18)); ph = hh * (.75, .6, .4)[part]
            q = (X - px) / pw; k = np.clip(np.sin(np.pi * np.clip(q, 0, 1)), 0, 1) ** .7; up = bot - ph * k * (.75 + .25 * np.sin(q * 11 + part))
            b = (Y > up) & (Y <= bot) & (q > 0) & (q < 1); u = np.clip((bot - Y) / np.maximum(1, bot - up), 0, 1)
            v = 1 + np.floor((1 - u) ** 1.5 * (3.6 * near * k + 1)); lv[b] = np.maximum(np.minimum(lv, 2), v)[b]
    p = Pic(); p.fill(np.ones((H, W), bool), SKY, np.clip(lv, 0, 8)); return p


def towers(spots, l, win, glow, rim, seed, groups):
    """一排楼，用定调图的 block()：退台、竖槽、朝光的棱、成组亮着的窗。楼脚下漫着街上的红光。"""
    c = kit.K(W, H)
    for i, (x, w, top) in enumerate(spots):
        look.block(c, x, top, w, H, l + (.2 if i % 3 else -.2), seed * 7 + i * 3, win, groups, glow, rim, i % 4 == 1)
    r = kit.rng(seed, 3)
    for i in range(4): c.shade(Y >= (ROOF + 34 + 30 * i + np.round(ragged(r, 1.6, 50)))[None], (.4, .3)[l < 2], only="hull")
    p = Pic(); p.v[:] = np.clip(np.floor(c.l + .5), 0, 11)
    p.m[c.m == kit.M["hull"]] = HULL; p.v[p.m == HULL] = np.minimum(7, p.v[p.m == HULL]); p.m[c.m == kit.M["amber"]] = LAMP; p.lit = p.m == LAMP
    return p


def city():
    """窗外三层：天、远楼、近楼。近楼不带灯，灯在 windows()，游戏里一盏一盏明灭。"""
    near = towers(NEAR, 1.7, (2, 3, 2, 3), 6.8, 1.6, 23, 0); near.fill(near.m == LAMP, HULL, 3)
    return heavens(), towers(FAR, 3., (1, 2, 2, 2), 6.2, 1.9, 11, 5), near


def windows():
    """近楼亮着的小窗，写进 windows.json，游戏里一盏一盏画，偶尔灭一两盏、亮一两盏。每条 [x, y, 亮不亮, 第几档]。"""
    near = city()[2]; rng = np.random.default_rng(23); out = []; body = near.m == HULL
    for x, w, top in NEAR:
        cols = (w - 6) // 4; ox = x + (w - cols * 4 + 2) // 2; rows = (160 - top) // 5
        lit = np.zeros((cols, rows), bool)
        for g in range(5):                                                    # 一栋五组，和定调图一样成片；头一组总在楼顶下面，车挡不住
            i, j = int(rng.integers(0, max(1, cols - 1))), int(rng.integers(1, 4) if g == 0 else rng.integers(3, max(4, rows - 1)))
            lit[i:i + int(rng.integers(2, 5)), j:j + int(rng.integers(1, 4))] = True
        for i, j in zip(*np.nonzero(lit)):
            a, b = ox + int(i) * 4, top + 4 + int(j) * 5
            if a > x + 1 and a + 3 < x + w and body[b - 3:b + 2, a - 1:a + 3].all():
                out.append([a, b, int(rng.random() < .74), int(rng.choice((0, 1, 2, 2)))])
    return out


AMBER = tuple("#%02x%02x%02x" % tuple(int(v) for v in RAMP[LAMP][i]) for i in (5, 6, 7))      # oscar_hall.gd 的 AMBER 和这三个一样


def glints(p_img, dx=0):
    for x, y, on, v in windows():
        if on:
            a = x + dx
            if 0 <= a < p_img.shape[1] - 1:
                p_img[y:y + 2, a:a + 2, :3] = rgb(AMBER[v])


def gold(img, cx=497, y=25):
    """窗外那座金楼：art/oscar/metro/gold.png，商业城里的同一座，颜色不改。"""
    put(img, pv.load("planets/art/oscar/metro/gold.png"), cx + K - 76, y)


def hall():
    """铁轨对面：两扇大拱窗，石头只剩拱肩、中间一根石墩和右边一段墙。"""
    p = Pic(); rng = np.random.default_rng(21)
    xs = [222, 257, 292, 327, 361, 394, 429, 462, 497, 531, 565, 600, 635, 670, 700]
    marble(p, xs, [11, 32, 53, 75, 98], 4.8, rng, [(411, 71, 72, 30, 6.2)])
    marble(p, xs, [98, 126, 154, 182, 208], 4.2, rng)
    for cx in (322, 500):
        window(p, cx, 98, 82, 168, 25, (57,))
    p.r(222, 166, 366, 42, MARBLE, 2.6); moulding(p, 222, 590, 164, (9, 6, 3, 1))
    cornice(p, 222, W)
    sconce(p, 411, 71)
    p.r(574, 186, 20, 22, WOOD, 2); p.r(574, 199, 20, 1, COPPER, 7); p.r(574, 205, 20, 1, COPPER, 5)
    pilaster(p, 593, 14, 11, 208)
    board(p)
    return p


def board(p):
    """行情板：铜框嵌进石墙，黑瓷面。行和字的位置照旧，整体右移 220。"""
    p.shade(box(612, 190, 90, 4), -1.5)
    # 上下两盏灯把石墙照亮，板子有厚度，影子往右下落
    p.shade(mask([(616, 190), (696, 190), (710, 212), (602, 212)]), 2)
    x0, y0, x1, y1 = 613, 28, 699, 160
    p.r(x0 - 1, y0 - 1, x1 - x0 + 2, y1 - y0 + 3, MARBLE, 1.6)
    p.r(x0, y0, x1 - x0, y1 - y0, COPPER, 7)
    p.r(x0, y0, x1 - x0, 1, COPPER, 14); p.r(x0, y0, 1, y1 - y0, COPPER, 12)
    p.r(x0, y1 - 1, x1 - x0, 1, COPPER, 3); p.r(x1 - 1, y0, 1, y1 - y0, COPPER, 4)
    p.r(x0 + 3, y0 + 3, x1 - x0 - 6, y1 - y0 - 6, COPPER, 3); p.r(x0 + 4, y0 + 4, x1 - x0 - 8, y1 - y0 - 8, COOL, 1.6)
    p.r(x0 + 4, y0 + 4, x1 - x0 - 8, 2, COOL, 0); p.r(x0 + 4, y1 - 5, x1 - x0 - 8, 1, COPPER, 10)
    # 板子上头的扇形铜饰
    for i, (o, top) in enumerate(((-14, 24), (-10, 21), (-6, 18), (-2, 15), (3, 18), (7, 21), (11, 24))):
        p.r(655 + o, top, 3, 28 - top, COPPER, 8 - i * .5); p.r(655 + o, top, 1, 28 - top, COPPER, 12 - i * .6); p.r(655 + o, top, 3, 1, COPPER, 14)
        p.r(658 + o, top + 1, 1, 27 - top, COPPER, 2)
    p.poly([(626, 34), (650, 34), (620, 154), (617, 154), (617, 70)], COOL, 2.7)


def side_wall():
    """售票机那一段墙：上头开一扇窄拱窗，墙角立一根壁柱，列车从它后面开出来。写的是门加宽之前的坐标，只用 x≥143 的部分。"""
    p = Pic(); rng = np.random.default_rng(8)
    xs = [0, 17, 44, 68, 92, 117, 143, 172, 204, 230]
    lamps = [(30, 106, 98, 34, 7), (130, 106, 98, 34, 7)]
    marble(p, xs, [11, 30, 50, 70, 90, 111], 4.5, rng, lamps)
    marble(p, xs, [111, 139, 167, 196], 4., rng, lamps)
    p.r(0, 110, 230, 1, COPPER, 8); p.r(0, 111, 230, 1, COPPER, 4); p.shade(box(0, 112, 230, 1), -1.4)      # 嵌在石缝里的金条
    window(p, 188, 68, 25, 132, 12, (68, 100))
    moulding(p, 158, 219, 132, (12, 8, 5, 2)); p.shade(box(160, 136, 58, 4), -1.6)
    skirting(p, 120, 230)
    for x, w in ((143, 13), (219, 12)):
        pilaster(p, x, w, 11, 208)
    cornice(p, 0, 234)
    p.shade(box(206, 150, 6, 58), -1.8, (MARBLE,))                             # 售票机的影子
    p.cut(X < 140)
    return p.moved()


def skirting(p, a, b):
    p.shade(box(a, 193, b - a, 3), -1.4)
    p.r(a, 196, b - a, 12, MARBLE, 2.6); moulding(p, a, b, 196, (9, 6, 3)); p.r(a, 206, b - a, 2, MARBLE, .6)


DOOR, SPRING, HALF = 110, 116, 50          # 出站门：中线、起拱线、净宽的一半。净宽 100 = 主角整个宽度（49）的两倍，净高 142 = 主角（67）的 2.1 倍
STEP, TREAD, STEPS = 11, 4, 4              # 每级台阶一样高、一样宽
LAND = 208 - STEP * STEPS                  # 平台前沿的 y


def exit_wall():
    """最左边一段墙：出站的大拱门。"""
    p = Pic(); rng = np.random.default_rng(8)
    xs = [0, 17, 43, 69, 96, 124, 151, 177, 204]
    lamps = [(30, 106, 98, 34, 7), (190, 106, 98, 34, 7)]
    marble(p, xs, [11, 30, 50, 70, 90, 111], 4.5, rng, lamps)
    marble(p, xs, [111, 139, 167, 196], 4., rng, lamps)
    p.r(0, 110, 204, 1, COPPER, 8); p.r(0, 111, 204, 1, COPPER, 4); p.shade(box(0, 112, 204, 1), -1.4)
    for x in (30, 190):
        sconce(p, x, 106)
    skirting(p, 0, 204)
    for x in (4, 203):                                                         # 右边这根和 side_wall 是同一根，这里只留它往左探出来的柱头柱脚
        pilaster(p, x, 13, 11, 208)
    p.cut(X >= 203)
    cornice(p, 0, 203)
    clock(p, 171, 36)
    doorway(p)
    return p


def clock(p, cx, cy):
    """金钟，挂在出站的牌子上头。"""
    d = np.hypot(X + .5 - cx, Y + .5 - cy); n = ((X + .5 - cx) * .6 + (Y + .5 - cy) * .8) / np.maximum(1, d)
    p.shade(np.hypot(X + .5 - cx - 3, Y + .5 - cy - 4) < 15.5, -2)
    p.fill(d < 15.5, COPPER, 3.); p.fill(d < 14.6, COPPER, np.round(9 - 4 * n)); p.fill(d < 12.4, COPPER, 3.); p.fill(d < 11.6, COPPER, 14.)
    p.fill((d < 11.6) & (X - cx + Y - cy > 4), COPPER, 13.)
    for a in range(0, 360, 30):
        e = np.radians(a); r0 = 7 if a % 90 == 0 else 9
        p.line(round(cx + np.sin(e) * r0 - .5), round(cy - np.cos(e) * r0 - .5), round(cx + np.sin(e) * 10 - .5), round(cy - np.cos(e) * 10 - .5), COPPER, 4)
    p.line(cx, cy, cx - 5, cy - 4, COPPER, 1, 2); p.line(cx, cy, cx + 5, cy - 7, COPPER, 1); p.r(cx - 1, cy - 1, 3, 3, COPPER, 4)


def kiosk(img, x=188 + K, frame=0):
    """自动售票机：贴 art/oscar/metro/kiosk.png，摆法照 scripts/oscar_metro/kiosk.gd（position 是脚下的中点）。"""
    img[FLOOR, x - 22:x + 22] *= .4
    put(img, pv.load("planets/art/oscar/metro/kiosk.png")[:, frame * 52:frame * 52 + 52], x - 26, FLOOR - 78)


def doorway(p):
    """出站门里是一小间门厅：四级宽台阶，一块平台，后墙；楼梯在平台左头拐走，只有暖光从那边斜着落进来。"""
    cx, q, rng = DOOR, HALF, np.random.default_rng(5)
    r = q + 13
    d = arch(cx, SPRING, r)
    up = np.where(Y < SPRING, -(Y + .5 - SPRING) / np.maximum(1, d), 0)
    side = np.where(Y < SPRING, (X + .5 - cx) / np.maximum(1, d), np.sign(X + .5 - cx))
    k = Y < 208
    inn = k & (d <= q)
    L = cx - q
    # 暖光：从左上的拐角进来，落在后墙上是斜斜的一片，中间更亮；到了右下就散了
    g = L + 29
    a, b = X - g + 6, Y - 84
    along = a * .62 + b * .785; off = a * .785 - b * .62 + 1.6 * np.sin(along * .13)      # 顺着光走多远、偏开多少
    lit = 8.4 * np.clip(1.06 - along / 190, 0, 1) * np.exp(-(np.abs(off - 1) / (10 + .13 * np.maximum(along, 0))) ** 3.4) * (X >= g) * (Y > 82)
    # 后墙：和外头一样的石板，暗两档
    room = Pic()
    marble(room, [L - 4, 88, 113, 138, 164], [60, 82, 104, 126, 150], 2.3, rng, lit=lit + glow([(145, 112, 34, 11, 4.4)]))
    room.gold = np.minimum(.8, room.gold * 1.45)
    room.shade(arch(cx, SPRING, r) > q - 5, -1); room.shade(Y < 74, -.8)       # 拱顶底下最暗
    room.r(L, 150, 2 * q, 8, MARBLE, 1.6); moulding(room, L, cx + q, 150, (7, 4, 2)); room.r(L, 157, 2 * q, 1, MARBLE, 0)
    for x0, x1, v in ((104, 154, 1.6), (114, 146, 1.8)):                          # 踢脚也接到光
        f = box(x0, 150, x1 - x0, 7); room.shade(f, v); f = f & (Y >= 153); room.gold[f] += .3
    # 拐角：后墙到这里为止，楼梯从平台左头往左上去。只看得见头几级的侧影和被照亮的墙
    n = g - L
    room.r(L, 84, n, 74, STONE, 10.2)
    room.shade(mask([(L, 84), (g - 6, 84), (L, 128)]), 2.6); room.shade(mask([(L, 84), (L + 12, 84), (L, 106)]), 1.6)      # 光从上头下来
    for y in (100, 118, 136):
        room.shade(box(L, y, n, 1), -.9)
    room.shade(box(L + 13, 84, 1, 16) | box(L + 20, 101, 1, 17) | box(L + 13, 119, 1, 17), -.8)
    for i in range(4):
        x, y = g - 4 - 7 * i, 150 - 8 * i
        room.r(L, y, x - L, 158 - y, STONE, 4.6); room.r(L, y, x - L, 2, STONE, 13.6); room.r(L, y + 2, x - L, 1, STONE, 3); room.r(x - 1, y + 2, 1, 6, STONE, 6.4)
    for i in range(n - 3):                                                      # 那段楼梯自己的扶手，跟着往左上走
        x = g - 4 - i; y = round(132 - i * 8 / 7)
        room.r(x, y, 1, 3, COPPER, 3); room.r(x, y, 1, 2, COPPER, 8); room.r(x, y, 1, 1, COPPER, 14)
    room.r(g - 5, 130, 3, 28, COPPER, 6); room.r(g - 5, 130, 1, 28, COPPER, 12); room.r(g - 6, 128, 5, 2, COPPER, 14)
    # 墙角的厚度：朝光的那条边最亮
    room.r(g, 81, 5, 77, MARBLE, 4); room.r(g, 81, 1, 77, STONE, 13); room.r(g + 1, 81, 1, 77, STONE, 9.4); room.r(g + 4, 81, 1, 77, MARBLE, 1.4)
    room.r(L, 79, n + 5, 5, MARBLE, 4.4); room.r(L, 79, n + 5, 1, COPPER, 10); room.r(L, 83, n + 5, 1, STONE, 8)
    sconce(room, 144, 112)
    arrow(room, 101, 92)
    for n in ("m", "v", "red", "gold", "lit"):
        getattr(p, n)[inn] = getattr(room, n)[inn]
    # 平台和台阶。光接着往下淌，一级比一级往右错
    def pool(i):
        return 3.2 * ((X >= 88 + 5 * i) & (X < 163 + 3 * i)) + 3.4 * ((X >= 101 + 6 * i) & (X < 148 + 4 * i))
    fade = lambda i: 1 - .13 * i
    warm = np.round(pool(0) + 2.4 * (X < g))                                   # 平台左头紧挨着光
    p.fill(inn & (Y >= 158), STONE, 3.6 + warm); p.fill(inn & (Y == 158), STONE, 2.); p.fill(inn & (Y == LAND - 1), STONE, 6.4 + warm)
    for i in range(STEPS):
        y = LAND + STEP * i; w0, w1 = np.round(pool(i) * fade(i)), np.round(pool(i + 1) * fade(i + 1))
        p.fill(inn & (Y >= y) & (Y < y + STEP), STONE, 2. + w0 * .5)                                 # 立面：正对着人，只蹭到一点光
        p.fill(inn & (Y == y), STONE, .6 + w0 * .3)                                                  # 上一级的沿压下来的影子
        for x in (cx - 26 + 9 * (i % 2), cx + 14 + 9 * (i % 2)):
            p.shade(inn & (X == x) & (Y > y) & (Y < y + STEP - TREAD), -.8)                          # 石块之间的缝
        if i < STEPS - 1:
            p.fill(inn & (Y >= y + STEP - TREAD) & (Y < y + STEP), STONE, 4.4 + w1)                  # 下一级的踏面
            p.fill(inn & (Y == y + STEP - 1), STONE, 7 + w1)                                         # 踏面的前沿
    before = p.m.copy(), p.v.copy()
    # 铜扶手：贴着台阶两侧，正面看是竖直的一根，上下各一个柱头
    for s in (-1, 1):
        x = cx + s * (q - 4) - 2
        p.shade(inn & (np.abs(X + .5 - x - 2) < 5) & (Y >= 134), -1.4, (STONE, MARBLE))
        column(p, x + 1, 3, 136, 208, 6.4)
        for y, h in ((132, 32), (178, 30)):
            column(p, x, 5, y + 3, y + h, 6.6); p.r(x - 1, y + 1, 7, 2, COPPER, 12); p.r(x, y, 5, 1, COPPER, 15); p.r(x - 1, y + h - 3, 7, 3, COPPER, 5); p.r(x - 1, y + h - 3, 7, 1, COPPER, 10)
    p.rail = (p.m == COPPER) & ((before[0] != p.m) | (before[1] != p.v)); p.inside = inn
    # 门洞的厚度：石头侧壁一块一块砌过去。左边背着光，右边正对拐角来的光
    z = k & (d <= q + 8) & (d > q)
    ang = np.where(Y < SPRING, np.degrees(np.arctan2(X + .5 - cx, SPRING - Y - .5)), np.sign(X - cx) * (90 + (Y - SPRING)))
    p.fill(z, MARBLE, np.round(3. - 1.3 * up + 1.2 * side + .8 * (d > q + 4)))
    p.shade(z & (np.abs(ang) % 24 < 1.6), -1)
    p.fill(z & (d <= q + 1), MARBLE, np.round(5 - 1.6 * up + 1.8 * side))
    # 右边的侧壁正对拐角，接到斜着过来的一截光
    for a, b, v in ((120, 184, 1.4), (134, 174, 1.8)):
        f = z & (X > cx) & (Y > SPRING) & (Y > a + (X - cx - q) * 1.4) & (Y < b + (X - cx - q) * 1.4)
        p.shade(f, v); p.gold[f] = .4 if v < 1.5 else .66
    # 门框：外圈石线脚，两道铜
    f = k & (d > q + 8)
    p.fill(f & (d <= r + 5), MARBLE, 2.)
    p.fill(f & (d <= r + 4), MARBLE, np.round(8 + 1.4 * up - 1.6 * side))
    p.fill(f & (d <= r + 1), COPPER, 3.)
    p.fill(f & (d <= r), COPPER, np.round(9 + 3 * up - 2.6 * side))
    p.fill(f & (d <= r - 2), COPPER, np.round(5.6 - 1.2 * up + 1.4 * side))
    p.fill(f & (d <= r - 4), COPPER, 2.)
    # 门头的铜牌
    a, b, w, h = cx - 27, 23, 54, 18
    p.shade(box(a + 2, b + h, w, 3), -2.4)
    p.r(a, b, w, h, COPPER, 8); p.r(a, b, w, 1, COPPER, 15); p.r(a, b, 1, h, COPPER, 12); p.r(a, b + h - 1, w, 1, COPPER, 3); p.r(a + w - 1, b, 1, h, COPPER, 4)
    p.r(a + 2, b + 2, w - 4, h - 4, COPPER, 3); p.r(a + 3, b + 3, w - 6, h - 6, MARBLE, 2)


def arrow(p, x, y):
    """后墙上的铜牌：一个连着的箭头，指向楼梯拐走的那边。"""
    w, h = 26, 14
    p.shade(box(x + 1, y + h, w, 2), -1.4)
    p.r(x, y, w, h, COPPER, 6); p.r(x, y, w, 1, COPPER, 13); p.r(x, y, 1, h, COPPER, 11); p.r(x, y + h - 1, w, 1, COPPER, 2); p.r(x + w - 1, y, 1, h, COPPER, 3)
    p.r(x + 2, y + 2, w - 4, h - 4, MARBLE, 1.4)
    for i in range(5):
        p.r(x + 5 + i, y + 6 - i, 2, 1, COPPER, 13); p.r(x + 5 + i, y + 6 + i, 2, 1, COPPER, 13)
    p.r(x + 6, y + 6, 15, 1, COPPER, 13); p.r(x + 6, y + 7, 15, 1, COPPER, 9)


def floor():
    """磨光石板：站台边一条受光的沿，下面的大板往前铺。倒影另外叠。"""
    p = Pic()
    p.r(0, 208, W, 10, STONE, 3)
    p.r(0, 208, W, 1, STONE, 1); p.r(0, 209, W, 2, STONE, 3); p.r(0, 214, W, 4, STONE, 4)
    for x in range(-20, W, 46):
        p.line(x + 6, 209, x, 217, STONE, 2.6)
    p.r(0, FLOOR, W, 1, STONE, 8); p.r(0, FLOOR + 1, W, 1, STONE, 2); p.r(0, FLOOR + 2, W, 60, STONE, 5)
    for v, a, b in ((1.8, 220, 233), (1.4, 233, 250), (1, 250, 270)):
        p.r(0, a, W, b - a, STONE, v)
    # 门里淌出来的光
    p.shade(mask([(78, 208), (160, 208), (190, 222), (66, 222)]), 2.4)
    p.shade(mask([(108, 208), (156, 208), (178, 222), (106, 222)]), 2.4)
    p.shade(mask([(76, 222), (182, 222), (212, 252), (62, 252)]), 2)
    p.shade(mask([(568, 218), (616, 218), (632, 246), (552, 246)]), 2.4)
    p.shade(mask([(676, 208), (756, 208), (766, 236), (660, 236)]), 1.5)
    p.shade(mask([(230, 212), (266, 212), (274, 224), (222, 224)]), 1.4)
    for a in (310, 488):
        for b, c, w in ((0, 156, .04),):
            k = mask([(a + b, 219), (a + b + c, 219), (a + b + c + 14, 270), (a + b - 14, 270)])
            p.shade(k, .3); p.red[k] += w
    for pts in ([(78, 208), (160, 208), (212, 252), (62, 252)], [(568, 218), (616, 218), (632, 246), (552, 246)], [(676, 208), (756, 208), (766, 236), (660, 236)]):
        k = mask(pts); p.red[k] = 0; p.gold[k] = .55
    return p


# ---------------------------------------------------------------- 合成

def put(img, t, x, y):
    h, w = t.shape[:2]
    a, b, c, d = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if a < c and b < d:
        q = t[b - y:d - y, a - x:c - x].astype(float); al = q[..., 3:] / 255
        img[b:d, a:c] = img[b:d, a:c] * (1 - al) + q[..., :3] * al


def text(img, s, cx, cy, col, dx=0):
    m = Image.new("L", (W, H)); d = ImageDraw.Draw(m); d.fontmode = "1"
    d.text((cx, cy), s, font=pv.FONT, fill=255, anchor="mm")
    img[np.asarray(m) > 0] = col


def train(img, x):
    """作者的车，颜色一个像素不改。墙角以左看不见。"""
    c = pv.load("art/flashback/train_car.png")[:, ::-1].copy()
    c[:, :231 + K - x, 3] = 0
    put(img, c, x, 85)


def dye(t, stops, rim, glow="#efc680"):
    g = t[..., 0].astype(float)
    k = np.clip((g - 30) / 146, 0, 1)
    c = np.stack([np.interp(k, np.linspace(0, 1, len(stops)), [rgb(s)[i] for s in stops]) for i in range(3)], -1)
    c[g > 190] = (rgb(stops[-1]) + rgb(rim)) / 2; c[g > 225] = rgb(glow); c[g > 248] = rgb(rim)
    return np.dstack([c, t[..., 3]])


def person(img, who, x, feet, way, light, stops, rim, frame=0, sheet="wait"):
    row = pv.Folk.WAIT[who][0] if sheet == "wait" else pv.Folk.WALK[who][0]
    wide = pv.Folk.WAIT[who][1] if sheet == "wait" else pv.Folk.WALK[who][2]
    t = pv.load(pv.D + f"people/{sheet}.png")[row * 100:row * 100 + 100, frame * 112:frame * 112 + 112]
    m = light if way > 0 else 1 - light
    q = dye(t, stops, rim) * (1 - m) + dye(t[..., [1, 1, 1, 3]], stops, rim) * m
    img[feet + 1:feet + 3, x - wide // 2:x + wide // 2] *= .5
    put(img, q if way > 0 else q[:, ::-1], x - 56, feet - 99)


def hero(img, x, y=218, left=False):
    v = pv.View(); v.a[:] = -1
    pv.hero(v, 100, left)
    k = v.a[..., 0] >= 0
    q = np.dstack([np.maximum(v.a, 0), k * 255.])
    q[..., :3] *= np.array([1.12, 1.0, .92])
    put(img, q, x - 100, y - 218)


def sign(p):
    """吊牌：铜框，深色瓷面。"""
    for x in (362, 458):
        p.r(x, 11, 3, 9, COPPER, 5); p.r(x, 11, 1, 9, COPPER, 9)
        p.r(x - 3, 18, 9, 3, COPPER, 7); p.r(x - 3, 18, 9, 1, COPPER, 12)
    x, y, w, h = 342, 21, 138, 25
    p.r(x, y, w, h, COPPER, 7); p.r(x, y, w, 1, COPPER, 13); p.r(x, y, 1, h, COPPER, 11); p.r(x, y + h - 1, w, 1, COPPER, 2); p.r(x + w - 1, y, 1, h, COPPER, 4)
    p.r(x + 2, y + 2, w - 4, h - 4, COPPER, 3); p.r(x + 3, y + 3, w - 6, h - 6, COOL, 3)
    p.poly([(x + 60, y + 3), (x + 84, y + 3), (x + 70, y + h - 3), (x + 46, y + h - 3)], COOL, 3.9)
    p.r(x + 3, y + 3, w - 6, 1, COOL, 1); p.r(x + 25, y + 3, 1, h - 6, COPPER, 8)


def lamp(p, x):
    p.r(x, 11, 2, 50, COPPER, 5); p.r(x, 11, 1, 50, COPPER, 9)
    for i, (o, h) in enumerate(((2, 3), (4, 2), (8, 3))):
        column(p, x + 1 - o, 2 * o, 58 + (0, 3, 5)[i], 58 + (0, 3, 5)[i] + h, 7)
    p.r(x - 6, 66, 14, 1, COPPER, 16, True)


def reflect(img, near=.38, far=.2):
    """磨光石板的倒影：竖直照下来，越远越淡，只轻轻晃一格。"""
    src = img.copy()
    for y in range(FLOOR + 1, H):
        d = y - FLOOR; k = near + (far - near) * d / (H - FLOOR)
        sy = max(0, FLOOR - round(d * 1.55))
        off = int(round(np.sin(d // 3 * 1.9) * .8))
        row = np.roll(src[sy], off, 0)
        img[y] = src[y] * (1 - k * .55) + row * k * np.array([.9, .86, .86])
    # 石板的缝在倒影上面，才像有一层实的地
    for y, xs in ((233, range(-14, W, 92)), (250, range(30, W, 92))):
        img[y] *= .72; img[y + 1] = img[y + 1] * .94 + np.array([7, 9, 11])
        for x in xs:
            a, b = (FLOOR + 3, 233) if y == 233 else (234, 250)
            if x >= 0:
                img[a:b, x] *= .74
    img[251:, 60::92] *= .76


def front(p):
    """前景：近黑，只有朝上的边吃到一道金。避开门洞和车门。"""
    def slab(x, y, w, r=3):
        for i in range(H - y):
            o = max(0, r - i); p.r(x + o, y + i, w - 2 * o, 1, WOOD, .6)
        p.r(x + r, y, w - 2 * r, 1, WOOD, 11); p.r(x + r - 1, y + 1, w - 2 * r + 2, 1, WOOD, 5); p.r(x, y + r, 1, H, WOOD, 4)
    # 摞着的行李
    x, y = 438, 226
    slab(x + 8, y, 34, 2); p.r(x + 22, y - 4, 1, 4, WOOD, 8); p.r(x + 27, y - 4, 1, 4, WOOD, 8); p.r(x + 22, y - 5, 6, 1, WOOD, 10)
    slab(x + 2, y + 13, 58); slab(x - 6, y + 29, 82, 4)
    for u, yy in ((10, 14), (46, 14), (4, 30), (62, 30)):
        p.r(x + u, y + yy, 4, 20, WOOD, 2); p.r(x + u, y + yy, 1, 20, WOOD, 6); p.r(x + u, y + yy + 4, 4, 2, COPPER, 10)
    # 排队的铜柱和绒绳
    posts = (258, 306, 354)
    for a, b in zip(posts, posts[1:]):
        last = None
        for xx in range(a + 3, b + 3):
            t = (xx - a - 3) / (b - a); yy = round(242 + 4 * 13 * t * (1 - t))
            p.r(xx, yy, 1, 4, ROPE, 1.6); p.r(xx, yy, 1, 1, ROPE, 5)
    for a in posts:
        column(p, a, 6, 240, H, 1); p.shade(box(a, 240, 6, 40), -1.4)
        column(p, a - 2, 10, 236, 240, 3); p.r(a - 1, 235, 8, 1, COPPER, 11)


def scene(hx=190, hy=218, people=True, left=False):
    img = np.zeros((H, W, 3))
    sky, far, near = city(); sky.moved().onto(img); far.moved().onto(img); gold(img); near.moved().onto(img); glints(img, K); floor().onto(img)
    h = hall(); sign(h); lamp(h, 531); h.moved().onto(img)
    text(img, "02", 355 + K, 34, rgb("#d9a859")); text(img, "商业城", 423 + K, 33, rgb("#efc680"))
    numbers(img)
    img[11:85, 231 + K:238 + K] *= .66
    train(img, 174 + K)
    side_wall().onto(img); exit_wall().onto(img); kiosk(img)
    text(img, "出站", DOOR, 32, rgb("#fbe6b8"))
    if people:
        red = "#efc680"
        person(img, "walrus", 360, 214, 1, 1, ["#1c1219", "#332029", "#573638", "#7d5748"], red, 2, "walk")
        person(img, "ibex", 484, 215, 1, 1, ["#1a141f", "#2b2434", "#46394a", "#6f5a5a"], red)
        person(img, "toad_up", 677, 215, 1, 1, ["#1c151b", "#332929", "#554338", "#846648"], "#fbe6b8")
        person(img, "heron_up", 743, 214, -1, 0, ["#1c1520", "#332837", "#594853", "#8a7066"], "#fbe6b8")
    if hx is not None:
        img[218:220, hx - 20:hx + 20] *= .6 if hy == 218 else 1
        hero(img, hx, hy, left)
    reflect(img)
    f = Pic(); front(f); f.moved().onto(img)
    return np.clip(img, 0, 255)


OUT = "planets/art/oscar/station/central/"
END = W - 480                                                                 # 镜头最左 0，最右 END
FAR_RATE, GOLD_RATE, NEAR_RATE, FRONT_RATE = .12, .16, .26, 1.32              # 和 oscar_hall.gd 里的一样


def rgba(p):
    img = np.zeros((H, W, 3)); p.onto(img)
    return np.dstack([img, (p.m > 0) * 255.])


def slide(a, rate, base):
    """把按「镜头在最右边」摆好的一层，挪成游戏里视差层的图：图里第 u 列在屏幕 u - 镜头 × rate。base 是这一层已经往右挪过多少。"""
    dx = round(END * rate) - END + K - base; w = 480 + round(END * rate)
    out = np.zeros((H, w, 4)); s0, d0 = max(0, -dx), max(0, dx); n = min(a.shape[1] - s0, w - d0)
    out[:, d0:d0 + n] = a[:, s0:s0 + n]
    return out, dx


def layers():
    """按游戏的前后写图层。天、远楼和红光、（金楼）、近楼、对面的墙和地、（列车）、这边的墙、门框和扶手、前景。"""
    def save(name, a):
        Image.fromarray(np.clip(a, 0, 255).round().astype(np.uint8)).save(ROOT / OUT / (name + ".png"))
    air, far, near = city(); full = rgba(air); k = far.m > 0; full[k] = rgba(far)[k]
    sky = np.zeros((H, 480, 4)); sky[:] = [*RAMP[SKY][0], 255]
    save("sky", sky)
    save("far", slide(full, FAR_RATE, 0)[0])
    a, dx = slide(rgba(near), NEAR_RATE, 0); save("block", a)
    (ROOT / OUT / "windows.json").write_text(json.dumps([[x + dx, y, on, v] for x, y, on, v in windows() if 0 <= x + dx < a.shape[1] - 1]))
    h = hall(); sign(h); lamp(h, 531); h = rgba(h.moved()); img = h[..., :3].copy()
    text(img, "02", 355 + K, 34, rgb("#d9a859")); numbers(img); img[11:85, 231 + K:238 + K] *= .66
    f = floor()
    for y, xs in ((233, range(-14, W, 92)), (250, range(30, W, 92))):          # 石板的缝
        f.shade(box(0, y, W, 1), -1); f.shade(box(0, y + 1, W, 1), .8)
        for x in xs:
            f.shade(box(x, 221 if y == 233 else 234, 1, 12 if y == 233 else 16), -1)
    f = rgba(f); k = f[..., 3] > 0
    img[k] = f[k][:, :3]; save("stage", np.dstack([img, np.maximum(h[..., 3], f[..., 3])]))
    e = exit_wall(); s = rgba(side_wall()); a = rgba(e); k = a[..., 3] > 0; s[k] = a[k]
    save("wall", s[:, :300])
    a[..., 3] *= (~e.inside | e.rail) & (X < 203) & (Y >= 46); save("door", a[:, :204])                 # 主角在门厅里时，这一张盖在主角前面
    p = Pic(); front(p); save("front", slide(rgba(p), FRONT_RATE, 0)[0])


def numbers(img):
    """行情板的内容：直接拿现在的板子，整体右移，冷光换成铜和琥珀。"""
    b = old.Art(480); old.board(b)
    t = b.a[36:158, 396:476].copy()
    lum = t[..., :3].max(-1)
    t[lum < 46, 3] = 0
    t = t.astype(float); t[..., :3] = np.minimum(255, t[..., :3] * np.array([1.12, 1.05, .98]))
    put(img, t, 616 + K, 36)


def view(img, cam):
    a = img[:, cam:cam + 480].copy()
    y, x = np.mgrid[:270, :480]; v = np.clip((np.hypot(((x + .5) / 240 - 1) * 1.2, (y + .5) / 135 - 1) - .8) / 1., 0, 1)
    a *= 1 - .36 * (v * v * (3 - 2 * v))[..., None]
    return Image.fromarray(a.round().astype(np.uint8))


def big(m, k):
    return m.resize((m.width * k, m.height * k), 0)


def sheet(full, codex):
    """上面 Codex，下面新的，都放大 3 倍。右上空着的地方放色板。"""
    k = 3
    o = Image.new("RGB", (W * k, 2 * (H * k + 28)), (22, 20, 24)); d = ImageDraw.Draw(o); d.fontmode = "1"
    for y, name, m in ((0, "Codex  480×270", codex), (H * k + 28, f"新的  {W}×270", full)):
        d.text((8, y + 14), name, font=pv.FONT, fill=(225, 215, 200), anchor="lm"); o.paste(big(m, k), (0, y + 28))
    for i, (name, m) in enumerate((("窗外的天", SKY), ("淡蓝石头", MARBLE), ("金", COPPER), ("石阶和地面", STONE), ("瓷面", COOL))):
        y = 60 + i * 120
        d.text((1480, y), name, font=pv.FONT, fill=(225, 215, 200), anchor="lm")
        for j, c in enumerate(RAMP[m]):
            d.rectangle((1480 + j * 24, y + 14, 1480 + j * 24 + 23, y + 70), fill=tuple(int(v) for v in c))
    o.save(ROOT / "planets/docs/奥斯卡商业城站台_红金定调.png")


def closeup(*ms):
    """出口和售票机放大 4 倍，看比例：空着的门，站在门外，走到第二级台阶，走到平台上往拐角去。"""
    k = 4; o = Image.new("RGB", (2 * (296 * k + 12) - 12, 2 * (252 * k + 12) - 12), (22, 20, 24))
    for i, m in enumerate(ms):
        o.paste(big(m.crop((0, 0, 296, 252)), k), (i % 2 * (296 * k + 12), i // 2 * (252 * k + 12)))
    o.save(ROOT / "planets/docs/奥斯卡商业城站台_红金定调_出口.png")


def main():
    if "--layers" in sys.argv:
        return layers()
    pic = lambda *a: Image.fromarray(scene(*a).round().astype(np.uint8))
    full = pic(190); codex = Image.open(ROOT / "planets/art/oscar/central.png").convert("RGB")
    a = np.asarray(full).astype(float)
    for n, m in (("Codex", codex), ("开场那屏", view(a, 280)), ("出站那屏", view(a, 0)), ("全长", full)):
        g = np.asarray(m.convert("L")); print(n, "中位", np.median(g), "最亮 2%", np.percentile(g, 98), "近黑 %", round((g < 16).mean() * 100, 1))
    sheet(full, codex); closeup(pic(None), pic(DOOR), pic(DOOR, 208 - 2 * STEP + 3), pic(DOOR - 12, LAND - 2, True, True))
    if len(sys.argv) > 1:
        s = Path(sys.argv[1]); o = Image.new("RGB", (1520, 1080)); o.paste(big(codex, 2), (0, 0)); o.paste(big(full, 2), (0, 540)); o.save(s / "cmp.png")
        big(full.crop((286, 0, 646, 100)), 5).save(s / "win.png"); big(full.crop((520, 0, 760, 270)), 4).save(s / "right.png"); big(pic(None).crop((0, 0, 220, 225)), 7).save(s / "stair.png")


if __name__ == "__main__":
    main()
