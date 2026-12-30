"""地铁窗外的商业城：黑天、贴着楼顶的一截粉红带金的光、退台带尖顶的金融楼、金楼、站台。由 oscar_metro_art.py 调用（mall）。

作者 2026-12-29：「背景应该是红黑色，红色像是城市的光晕，天空还是这颗星球的黑色」。结构照 art/city/：头顶黑，只有楼顶那一截有光。
2026-12-30 光晕从暗红改成粉红带金，和 docs/奥斯卡商业城/定调/ 是同一套：色板取 oscar_look/kit.py，楼直接用 oscar_look/city.py 的 block()。
金楼照定调广场那座：底下八根大柱，檐上站一排灯，往上九根壁柱一层、七根壁柱的楼身；广场上看不见的上半截照 docs/奥斯卡商业城/整张.png。
站台和它窗外的天、楼直接取 oscar_central_tone.py 的定稿，车停稳那一屏和站台开场一格不差。
天和楼存成档位：红 = 第几档 + 3，绿 = 第几扇窗，蓝 = 这扇窗暗一点。天那一层的档是 night（0 黑天，1..8 城市的光），楼那几层的档是 hull。
三站是同一片黑天，光的颜色不同，见 light()：商业城粉红带金、探监区灰、法务部冷灰绿。
"""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from oscar_look import city as look, kit


N = 12
A1 = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]])
A2 = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]])
SRC = {
    "sky": "1b1019 2d1620 431f2d 5b2b38 764045 955550 b56f5e d08c72 e6ad8a f5cfa6",
    "gold": "260c18 481623 70292a 984a31 bb6b39 d6904a e7b167 f2cf90 fbe6b8 fff7df",
    "amber": "4a1f1d 7c3b22 b0632b d98d3d f0b75c fbd98a ffeeb8 fffbe4",
    "glass": "181a2b 222a40 2f3e57 43586f 5f7a8a 8aa5ad bccfce e6eee2",
}
NAMES = ["none"] + list(SRC)
M = {n: i for i, n in enumerate(NAMES)}


def lab(c):
    c = np.asarray(c, float) / 255
    return np.cbrt(np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4) @ A1.T) @ A2.T


def unlab(o):
    c = np.clip((o @ np.linalg.inv(A2).T) ** 3 @ np.linalg.inv(A1).T, 0, 1)
    return np.floor(np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055) * 255 + .5)


RAMP = np.zeros((len(NAMES), N, 3))
for _n, _s in SRC.items():
    _a = np.array([lab([int(q[i:i + 2], 16) for i in (0, 2, 4)]) for q in _s.split()])
    RAMP[M[_n]] = unlab(np.stack([np.interp(np.linspace(0, len(_a) - 1, N), range(len(_a)), _a[:, i]) for i in range(3)], 1))


def rng(*k):
    h = 2166136261
    for v in k:
        h = ((h ^ (int(v * 13) & 0xffffffff)) * 16777619) & 0xffffffff
    return np.random.default_rng(h)


class K:
    """每格记材料和第几档（0..11，可以是小数，最后取整）。"""

    def __init__(s, w, h=270):
        s.w, s.h = w, h
        s.m, s.l = np.zeros((h, w), np.uint8), np.zeros((h, w))
        s.yy, s.xx = np.mgrid[:h, :w]

    def box(s, x0, y0, x1, y1):
        a = np.zeros((s.h, s.w), bool)
        a[max(0, round(y0)):max(0, round(y1)), max(0, round(x0)):max(0, round(x1))] = True
        return a

    def area(s, pts):
        im = Image.new("1", (s.w, s.h))
        ImageDraw.Draw(im).polygon([(round(x), round(y)) for x, y in pts], fill=1)
        return np.array(im)

    def put(s, a, m, l):
        s.m[a] = M[m]; s.l[a] = l[a] if isinstance(l, np.ndarray) else l

    def rect(s, x0, y0, x1, y1, m, l): s.put(s.box(x0, y0, x1, y1), m, l)
    def poly(s, pts, m, l): s.put(s.area(pts), m, l)
    def oval(s, cx, cy, rx, ry, m, l): s.put(((s.xx + .5 - cx) / rx) ** 2 + ((s.yy + .5 - cy) / ry) ** 2 <= 1, m, l)

    def shade(s, a, d, only=None):
        a = a & (s.m > 0)
        if only: a &= s.m == M[only]
        s.l[a] += d

    def level(s): return np.clip(np.floor(s.l + .5), 0, N - 1).astype(int)

    def rgba(s):
        a = np.zeros((s.h, s.w, 4), np.uint8)
        a[..., :3] = RAMP[s.m, s.level()]; a[..., 3] = np.where(s.m > 0, 255, 0); a[s.m == 0] = 0
        return a


# ================================================================ 天和楼

WIDE = 960


GLOW = kit.SRC["night"].split()                                       # 从天顶到楼顶，和站台、定调图同一排
GREY = ["090e11", "0c0b10", "140b11", "210e15", "35131b", "4d1c22", "6b292a", "8a3932", "a64c3c"]      # 探监区、法务部的光多亮，只取明暗：那两站没有跟着换粉
VOID = [(4, 6, 9), (6, 10, 13)]                                       # 比黑天还暗的云，作者 art/city/sky.png 里就有


def hexes(row): return np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in row], float)


def light(name):
    """城市的光，从黑天到紧贴楼顶那一窄条，9 档。"""
    import oscar_metro_art as art
    if name == "central":
        return hexes(GLOW)
    shade = lab(hexes(GREY)); out = [hexes(GREY)[0]]; floor = shade[0, 0] + .006
    for i, l in enumerate(shade[1:, 0], 1):
        t = i / 8
        c, h = (.011 - .003 * t, 228) if name == "visit" else (.012 + .012 * t, 215 - 50 * t)
        out.append(np.array(art.lab(max(floor, l * (1 if name == "visit" else 1 - .1 * t)), art.ab(c, h)), float))
    return np.array(out)


def fog(c, y, h, d, seed):
    """一层霭：长长的折边，越往下越厚。头尾同一个高度，接得上。"""
    g = rng(seed, 3)
    for i in range(4):
        base = y + h * i / 4; pts, x = [(0, 275), (0, base)], g.uniform(24, 70)
        while x < WIDE - 30:
            v = base + g.uniform(-4, 4); w = g.uniform(24, 70)
            pts += [(x, v), (min(WIDE - 10, x + w), v + g.uniform(-1, 1))]; x += w
        c.shade(c.area(pts + [(WIDE, base), (WIDE, 275)]), d / 4)


def fold(t):
    """伸出右边的那栋楼接到左边去。"""
    o = kit.K(WIDE); o.m[:] = t.m[:, :WIDE]; o.l[:] = t.l[:, :WIDE]
    n = t.w - WIDE; on = t.m[:, WIDE:] > 0
    o.m[:, :n][on] = t.m[:, WIDE:][on]; o.l[:, :n][on] = t.l[:, WIDE:][on]
    return o


def row(tops, l, wide, win, groups, glow, rim, gap, seed, named=(), keep=()):
    """一排楼。named：点名的几栋 (x, 顶, 宽, 档, 种子)；别的楼绕开 keep 那几段。"""
    t = kit.K(WIDE + 200); r = rng(seed, 9); x, i = 0.0, 0
    while x < WIDE - 12:
        q = int(r.uniform(*wide)); y = r.uniform(*tops)
        if any(x < b and x + q > a for a, b in keep):
            x += 6; continue
        look.block(t, int(x), int(y), q, 270, l + r.uniform(-.2, .2), seed * 7 + i * 3, win, groups, glow, rim, i % 4 == 1)
        x += q + r.uniform(*gap); i += 1
    for a, y, q, v, sd in named:
        look.block(t, a, y, q, 270, v, sd, win, groups, glow, rim)
    return fold(t)


def pack(c, seed=1):
    """画板 → 档位图。窗：一扇一个号，小号先亮；屋檐的灯条和塔尖的灯一直亮着。"""
    import oscar_metro_art as art
    r = np.random.default_rng(seed)
    lv = np.clip(np.floor(c.l + .5) + 3, 1, 11).astype(int); a = np.zeros((270, WIDE, 4), np.uint8); a[..., 0] = lv * 16 + 8
    am = c.m == kit.M["amber"]; g, n = art.groups(am)
    for i, (sy, sx) in enumerate(_boxes(g, n), 1):
        m = g[sy, sx] == i; h, w = m.shape
        if h == 1:                                                    # 灯条、塔尖
            a[sy, sx, 0][m] = 15 * 16 + 8 if w == 1 else 8
            continue
        left = lv[sy.start, max(0, sx.start - 1)]
        a[sy, sx, 0][m] = max(1, min(13, left - 1)) * 16 + 8
        a[sy, sx, 1][m] = r.integers(2, 118); a[sy, sx, 2][m] = 255 if c.l[sy, sx][m].mean() < 6 else 0
    a[..., 3] = np.where(c.m > 0, 255, 0); a[c.m == 0] = 0
    return a


def _boxes(g, n):
    lo = np.full((n + 1, 2), 9999); hi = np.zeros((n + 1, 2), int)
    ys, xs = np.nonzero(g); k = g[ys, xs]
    for d, v in ((0, ys), (1, xs)):
        np.minimum.at(lo[:, d], k, v); np.maximum.at(hi[:, d], k, v)
    return [(slice(lo[i, 0], hi[i, 0] + 1), slice(lo[i, 1], hi[i, 1] + 1)) for i in range(1, n + 1)]


def bridge(c, x0, x1, y):
    """两栋楼之间的空中连廊：一排亮窗，上下各一道檐。"""
    c.rect(x0, y, x1, y + 8, "amber", 7)
    for x in range(x0 + 3, x1, 4): c.rect(x, y, x + 1, y + 8, "hull", 1)
    c.rect(x0 - 2, y - 2, x1 + 2, y, "hull", 3.4); c.rect(x0 - 2, y + 8, x1 + 2, y + 11, "hull", 1.6); c.rect(x0 - 2, y + 8, x1 + 2, y + 9, "hull", 3)


CAM = 280                                                            # 站台开场那一屏的左沿（oscar_central_tone.py 的 view(a, 280)）
STOP = 420                                                           # 车停稳时屏幕左沿在站台长图里的位置


def tone():
    """站台定稿的画法。每次现取，那边改了，重跑一次就跟上。"""
    import oscar_central_tone as t
    return t


def scenery():
    """定稿里窗外的三层：天、远楼、近楼，按档位取出来，每层 960 宽；第 0 列就是车停稳时屏幕的左沿。
    换场景时窗里的天和楼一格不差，全靠这三层。金楼夹在远楼和近楼之间。"""
    t = tone(); roll = lambda a: np.roll(np.pad(a, ((0, 0), (0, WIDE - a.shape[1]))), t.K - CAM, 1); out = []
    for i, p in enumerate(t.city()):
        v = np.clip(np.round(p.v), 0, 8).astype(int) + 3
        if i: v = np.minimum(v, 10); v[p.m == t.LAMP] = np.where(p.v[p.m == t.LAMP] > 5.5, 13, 14)      # 远楼亮着的窗：亮的、暗一点的
        if i == 2:                                                   # 近楼的小灯是单独一张表（游戏里会明灭），照刚进站时亮着的那些画上，三档
            for x, y, lamp, k in t.windows():
                if lamp: v[y:y + 2, x:x + 2] = (14, 13, 1)[k]
        a = np.zeros((270, WIDE, 4), np.uint8); k = roll((p.m > 0).astype(int)) > 0
        a[..., 0] = np.where(k, roll(v) * 16 + 8, 0); a[..., 3] = np.where(k, 255, 0); out.append(a)
    return out


def city(save):
    """站台那一屏里的楼照定稿；进站以前、离站以后才看得见的那几段，是自己另画的。"""
    s, far, near = scenery()
    save(s, "mall_sky")
    under = lambda a, b: np.where(a[..., 3:] > 0, a, b)
    save(np.zeros((270, WIDE, 4), np.uint8), "mall_ridge")           # 定稿没有这一层，留空
    a = row((54, 90), 3., (20, 34), (1, 2, 2, 2), 6, 6.2, 1.9, (-4, 6), 11, keep=((-60, 372), (892, 990)), named=((560, 44, 40, 3., 8),)); fog(a, 112, 80, 1.2, 7)
    save(under(far, pack(a, 3)), "mall_far")
    a = row((76, 112), 1.7, (30, 52), (2, 3, 2, 3), 6, 6.8, 1.6, (2, 26), 23, keep=((-90, 376), (752, 990)), named=((762, 62, 56, 1.8, 77), (842, 68, 44, 2., 13)))
    bridge(a, 817, 842, 92); fog(a, 112, 80, .9, 8)
    own = pack(a, 4); own[..., 0] = np.where((own[..., 3] > 0) & (own[..., 0] < 40) & (own[..., 0] > 15), 40, own[..., 0])      # 档位 1 留给最亮的小灯
    save(under(near, own), "mall_midfar")
    a = row((92, 150), 1., (56, 92), (3, 5, 3, 4), 5, 7, 1.3, (14, 60), 31, keep=((-90, 392), (850, 990)))
    save(pack(a, 5), "mall_mid")


def table(name):
    """商业城这一套图在某一站的光里是什么颜色：档位直接就是那一站的光，不按高度变。返回 270×(16×6)。"""
    out = np.zeros((270, 16 * 6, 4), np.uint8); out[..., 3] = 255
    s, g = light(name), kit.rgb(kit.RAMP[kit.M["amber"]]) + .5; body = hexes(kit.SRC["hull"].split())
    if name != "central":                                             # 楼在那两站的光里：还是那几档明暗，褪成那边的灰
        k = lab(s); l = lab(body)[:, 0] * .74; body = np.array([unlab(np.array([v, np.interp(v, k[:, 0], k[:, 1]), np.interp(v, k[:, 0], k[:, 2])])) for v in l])
    dark = hexes(GREY) if name == "central" else s
    lit = {"central": (g[7], g[5]), "visit": ((158, 172, 176), (112, 122, 126)), "law": ((132, 164, 148), (84, 104, 95))}[name]
    for i in range(6):
        for v in range(16):
            if i in (2, 3) and v in (13, 14) or i == 3 and v == 1:     # 定稿里亮着的窗：站台那边是哪档，这里就是哪档
                a = [tuple(int(c[n:n + 2], 16) for n in (1, 3, 5)) for c in tone().AMBER]
                out[:, i * 16 + v, :3] = {13: a[1], 14: a[0], 1: a[2]}[v] if name == "central" else lit[1]
                continue
            q, k = (s, v - 3) if i == 0 else (body, v - 3) if i < 5 else (dark, (v - 4) // 3)      # 路边的电杆、桥栏：最近，几乎是黑的
            out[:, i * 16 + v, :3] = lit[0] if v == 15 else lit[1] if v == 0 else q[min(len(q) - 1, k)] if k >= 0 else VOID[max(0, k + 2)]
    return out


# ================================================================ 金楼

GOLD_C = 76                                                           # 中线在图里的 x


def gold(save):
    """商业城正中那座楼，隔着几条街看见的样子：石台基、两层柱廊、两级通高的竖线条楼身、灯笼层、盔顶、尖。
    墙是实的，窗在柱子之间；每一级檐口上站一排灯，往上照，所以每一段都是脚下亮、往上暗。"""
    c = K(2 * GOLD_C + 1, 200); C = GOLD_C; r = rng(41)

    def col(x0, x1, y0, y1, v, up=2.0):
        """一根柱子或一片墙：左边受光，右边背光。"""
        n = x1 - x0
        for i in range(n):
            u = (i + .5) / n
            d = (1.8 if i == 0 else .5 if u < .45 else 0 if u < .7 else -1.6) if n > 2 else (1.2 if i == 0 else -.8)
            for y in range(y0, y1):
                c.m[y, x0 + i] = M["gold"]; c.l[y, x0 + i] = v + d + up * math.floor((y - y0) / max(1, y1 - y0) * 6) / 5

    def panes(x0, x1, y0, y1, floor, on=.55):
        """一列窗：窗、窗下的金板，一层一层。亮的多，成片。"""
        lit = r.random() < on; y = y1
        while y > y0:
            t = max(y0, y - floor)
            if r.random() < .4: lit = r.random() < on
            c.rect(x0, t, x1, y, "gold", 1.4 + 1.2 * (y - y0) / (y1 - y0))
            c.rect(x0, t + 1, x1, t + 2, "gold", 3.4)
            if y - t > 4:                                             # 窗下那块金板比窗暗，窗才是一扇一扇竖着的
                c.rect(x0, t + 3, x1, y, "amber" if lit else "glass", 5.8 + (r.random() < .4) if lit else 2.4)
                if lit: c.rect(x0, t + 3, x1, t + (6 if floor > 9 and r.random() < .5 else 4), "amber", 1.6)      # 有的帘子放下来一截
                if x1 - x0 > 3: c.rect(x0 + 2, t + 3, x0 + 3, y, "gold", 3.4)      # 窗中间一根细梃
            y = t

    def ledge(hw, y, lamps=0, thick=4):
        """檐口：一道亮边、一道面、一道暗，底下压影子。上头站一排灯。"""
        a, b = C - hw - 2, C + hw + 3
        c.rect(a, y, b, y + 1, "gold", 10); c.rect(a, y + 1, b, y + thick - 1, "gold", 7); c.rect(a + 1, y + thick - 1, b - 1, y + thick, "gold", 3)
        c.shade(c.box(a + 2, y + thick, b - 2, y + thick + 2), -1.6)
        c.shade(c.box(b - 5, y, b, y + thick), -1.4)
        for i in range(lamps):
            x = round(C - hw + 1 + i * (2 * hw - 2) / (lamps - 1))
            c.rect(x - 1, y - 2, x + 2, y - 1, "amber", 10); c.rect(x, y - 1, x + 1, y, "gold", 6)

    def shaft(y0, y1, hw, plan, floor, v):
        """楼身：plan 从中线往外排 (从, 到, w 窗 / p 柱)。"""
        c.rect(C - hw, y0, C + hw + 1, y1, "gold", 2.4)
        for a, b, kind in plan:
            for s in (-1, 1):
                x0, x1 = (C + a, C + b) if s > 0 else (C - b + 1, C - a + 1)
                if kind == "w": panes(x0, x1, y0, y1, floor)
                else: col(x0, x1, y0, y1, v + (.4 if s < 0 else -.5))
        col(C - 2, C + 3, y0, y1, v)

    # 底下八根大柱，檐上站一排灯，再一层九根壁柱：和定调广场上看见的一样
    for y0, y1, hw, n, v in ((118, 140, 50, 9, 4.6), (145, 200, 68, 8, 4.6)):
        c.rect(C - hw, y0, C + hw + 1, y1, "gold", 2)
        gap = (2 * hw + 1 - 5) / (n - 1)
        for i in range(n - 1):
            x0, x1 = round(C - hw + i * gap + 5), round(C - hw + (i + 1) * gap)
            c.rect(x0, y0, x1, y1, "gold", 1.6)
            m = c.box(x0 + 1, y0 + 3, x1 - 1, y1); c.put(m, "amber", 5.2 + 1.6 * (c.yy > (y0 + y1) / 2)); c.rect(x0 + 1, y0 + 3, x1 - 1, y0 + 4, "amber", 3)
            q = (x0 + x1) // 2; c.rect(q, y0 + 3, q + 1, y1, "gold", 2.4)
            if y1 - y0 > 30: c.rect(x0 + 1, y0 + 14, x1 - 1, y0 + 15, "gold", 3)
        for i in range(n):
            x = round(C - hw + i * gap); col(x, x + 5, y0, y1, v - 1.6 * (i / (n - 1)) + .8, 1.2)
            c.rect(x - 1, y0, x + 6, y0 + 2, "gold", 7.5 - 1.4 * i / (n - 1))
    ledge(68, 140, 9, 5)
    # 楼身：下面一段七根壁柱，两边的塔矮一截；上面一段窄
    lower = ((3, 7, "w"), (7, 12, "p"), (12, 16, "w"), (16, 21, "p"), (21, 25, "w"), (25, 30, "p"))
    shaft(60, 116, 29, lower, 14, 4.4)
    for s in (-1, 1):                                                 # 矮的角塔：顶上两级
        x0 = C + 20 if s > 0 else C - 29
        c.m[56:66, x0 + (s > 0):x0 + 9 + (s > 0)] = 0
        c.rect(x0 + 3, 58, x0 + 7, 61, "gold", 8 if s < 0 else 6); c.rect(x0 + 1, 61, x0 + 9, 66, "gold", 6 if s < 0 else 4.4); c.rect(x0 + 1, 61, x0 + 9, 62, "gold", 9 if s < 0 else 7)
        c.rect(x0, 66, x0 + 10, 67, "gold", 10 if s < 0 else 8); c.shade(c.box(x0, 67, x0 + 10, 69), -1.4)
    ledge(50, 113, 7, 5)
    upper = ((3, 7, "w"), (7, 12, "p"), (12, 16, "w"), (16, 21, "p"))
    shaft(37, 58, 20, upper, 10, 4.8); ledge(22, 57, 5, 3)
    # 灯笼层
    c.rect(C - 15, 27, C + 16, 36, "gold", 2)
    for i in range(5):
        x = C - 15 + i * 7; col(x, x + 3, 27, 35, 5.4 - .4 * i, 1)
        if i < 4: c.rect(x + 3, 29, x + 7, 35, "amber", 6.4); c.rect(x + 3, 29, x + 7, 30, "amber", 4); c.rect(x + 5, 29, x + 6, 35, "gold", 3)
    ledge(17, 34, 4, 3)
    for s in (-1, 1):
        x = C - 17 if s < 0 else C + 15
        c.rect(x, 24, x + 3, 27, "gold", 7 if s < 0 else 5); c.rect(x, 23, x + 3, 24, "gold", 10)
    # 盔顶：一片片竖着的棱，往中间越来越高，正中一扇拱窗
    for i in range(-12, 13):
        h = [22, 22, 21, 20, 19, 18, 17, 15, 14, 12, 11, 8, 5][abs(i)]
        rib = abs(i) % 3
        v = (7.4 if i < 0 else 5.4) - (1.8 if rib == 1 else 0) + (.8 if rib == 0 else 0) - max(0, i) * .12
        c.rect(C + i, 27 - h, C + i + 1, 27, "gold", v); c.rect(C + i, 27 - h, C + i + 1, 28 - h, "gold", min(10.4, v + 2.4))
    c.rect(C - 3, 12, C + 4, 26, "gold", 3); c.rect(C - 2, 11, C + 3, 12, "gold", 3); c.rect(C - 2, 13, C + 3, 25, "amber", 8); c.rect(C - 1, 12, C + 2, 13, "amber", 8)
    c.rect(C, 12, C + 1, 25, "gold", 5); c.rect(C - 2, 19, C + 3, 20, "gold", 5); c.rect(C - 14, 26, C + 15, 27, "gold", 9)
    c.rect(C - 1, 4, C + 2, 7, "gold", 7); c.rect(C - 1, 4, C, 7, "gold", 9)
    c.rect(C, 0, C + 1, 4, "gold", 9)
    a = c.rgba(); air = RAMP[M["sky"]][5]                              # 隔着霭：越往下越厚，三档，只掺一点
    for y0, y1, k in ((0, 96, .05), (96, 126, .1), (126, 200, .16)):
        m = a[y0:y1, :, 3] > 0; q = a[y0:y1][m].astype(float); q[:, :3] = q[:, :3] * (1 - k) + air * k; a[y0:y1][m] = q.astype(np.uint8)
    save(a, "gold")


# ================================================================ 站台

ARCH = [130, 308]                                                     # 定稿那一屏左边接出来的一段：还是两扇大拱窗夹一盏壁灯
SCONCE = [219, 411 + 60 + STOP - CAM]
HANG = [339, 531 + 60 + STOP - CAM]
SIGN = [(62, 21), (342 + 60 + STOP - CAM, 21)]                        # 两块吊牌正好隔 480


def platform(save, people):
    """从车里看出去的商业城站台。车停稳时看见的那一屏，石墙、窗、吊灯、吊牌、行情板都直接取定稿；左右两头照同一套画法接出去。"""
    t = tone()
    h = t.hall(); t.sign(h); t.lamp(h, 531); h = h.moved(); side = t.side_wall()
    img = np.zeros((t.H, t.W, 3)); h.onto(img); t.text(img, "02", 355 + t.K, 34, t.rgb("#d9a859")); t.numbers(img)
    img[11:85, 231 + t.K:238 + t.K] *= .66; side.onto(img)
    still = np.dstack([np.clip(img, 0, 255), np.where((h.m > 0) | (side.m > 0), 255, 0)]).round().astype(np.uint8)[:208, CAM - 1:]
    keep = t.W, t.X, t.Y
    try:                                                             # 同一套函数，画布换成 960 宽
        t.W = 960; t.Y, t.X = np.mgrid[0:270, 0:960]
        p = _wall(t)
        a = np.zeros((270, 960, 3)); p.onto(a)
        a = np.dstack([a, np.where(p.m > 0, 255, 0)]).round().astype(np.uint8)
    finally:
        t.W, t.X, t.Y = keep
    number(a, "02", SIGN[0][0] + 3, SIGN[0][1] + 5)
    a[p.m == 0] = 0
    a[:208, STOP - 1:STOP - 1 + still.shape[1]] = still
    people(a)
    a[:208, :10] = 0; a[:208, 950:] = 0
    save(a, "stop_central")


def _wall(t):
    p = t.Pic(); g = np.random.default_rng(21); B, C, S = t.box, t.COPPER, t.STONE
    lamps = [(SCONCE[0], 71, 72, 30, 6.2)]; edge = [14, 43, 85, 130, 175, 219, 264, 308, 352, 395, 419]
    for e in (edge, [880, 900, 923, 946]):
        t.marble(p, e, [11, 32, 53, 75, 98], 4.8, g, lamps); t.marble(p, e, [98, 126, 154, 182, 208], 4.2, g)
    for x in ARCH: t.window(p, x, 98, 82, 168, 25, (57,))
    p.r(14, 166, 405, 42, t.MARBLE, 2.6); t.moulding(p, 14, 419, 164, (9, 6, 3, 1))
    t.cornice(p, 10, 950); t.sconce(p, SCONCE[0], 71)
    for x in (14, 934): t.pilaster(p, x, 12, 11, 208)                 # 两头各收一根柱子
    # 地面：磨光石，一道铜的安全线，横缝越近越宽
    p.r(0, 208, 960, 62, S, 2.6); p.r(0, 208, 960, 1, S, 6); p.r(0, 209, 960, 2, S, 1.4)
    for y in (214, 221): p.r(0, y, 960, 1, S, 1.6); p.r(0, y + 1, 960, 1, S, 3.6)
    for x in range(-20, 960, 48): p.line(x, 211, x - 14, 226, S, 1.6)
    for x in SCONCE: p.shade(t.mask([(x - 14, 210), (x + 14, 210), (x + 22, 226), (x - 22, 226)]), 2); p.gold[B(x - 22, 210, 44, 16)] = .4
    p.r(0, 226, 960, 1, C, 10); p.r(0, 227, 960, 1, C, 6); p.r(0, 228, 960, 42, t.MARBLE, .6)
    t.lamp(p, HANG[0]); sign(p, *SIGN[0])
    return p


def sign(p, x, y, w=138, h=25):
    """吊牌：铜框、深色瓷面、左边一格站号。和站台定调图同一块。"""
    C, F = tone().COPPER, tone().COOL
    for q in (x + 20, x + w - 23):
        p.r(q, 11, 3, y - 11, C, 5); p.r(q, 11, 1, y - 11, C, 9); p.r(q - 3, y - 3, 9, 3, C, 7); p.r(q - 3, y - 3, 9, 1, C, 12)
    p.r(x, y, w, h, C, 7); p.r(x, y, w, 1, C, 13); p.r(x, y, 1, h, C, 11); p.r(x, y + h - 1, w, 1, C, 2); p.r(x + w - 1, y, 1, h, C, 4)
    p.r(x + 2, y + 2, w - 4, h - 4, C, 3); p.r(x + 3, y + 3, w - 6, h - 6, F, 3)
    p.poly([(x + 60, y + 3), (x + 84, y + 3), (x + 70, y + h - 3), (x + 46, y + h - 3)], F, 3.9)
    p.r(x + 3, y + 3, w - 6, 1, F, 1); p.r(x + 25, y + 3, 1, h - 6, C, 8)


def number(a, s, x, y):
    import oscar_metro_art as art
    f = ImageFont.truetype(str(art.ROOT / "fonts/PixelFont_ui.ttf"), 14); im = Image.new("1", (22, 20)); d = ImageDraw.Draw(im); d.fontmode = "1"
    d.text(((22 - f.getlength(s)) // 2, 0), s, font=f, fill=1)
    m = np.asarray(im); a[y:y + 20, x:x + 22, :3][m] = (217, 168, 89)
