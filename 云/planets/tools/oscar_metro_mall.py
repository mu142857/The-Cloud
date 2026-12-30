"""地铁窗外的商业城：黑天、贴着楼顶的一截粉红带金的光、退台带尖顶的金融楼、金楼、站台。由 oscar_metro_art.py 调用（mall）。

作者 2026-12-29：「背景应该是红黑色，红色像是城市的光晕，天空还是这颗星球的黑色」。结构照 art/city/：头顶黑，只有楼顶那一截有光。
2026-12-30 光晕从暗红改成粉红带金，和 docs/奥斯卡商业城/定调/ 是同一套：2026-12-30 晚街上的背景重画，这里跟着换。
金楼照定调广场那座：底下八根大柱，檐上站一排灯，往上九根壁柱一层、七根壁柱的楼身；广场上看不见的上半截照 docs/奥斯卡商业城/整张.png。
站台和它窗外的天、楼直接取 oscar_central_tone.py 的定稿，车停稳那一屏和站台开场一格不差。
天和楼在 oscar_look/window.py（和街上的背景同一套画法、同一片天），这里存成档位：红 = 第几档，颜色在 lut_*.png 右半边。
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


CAM = 280                                                            # 站台开场那一屏的左沿（oscar_central_tone.py 的 view(a, 280)）
STOP = 420                                                           # 车停稳时屏幕左沿在站台长图里的位置


def tone():
    """站台定稿的画法。每次现取，那边改了，重跑一次就跟上。"""
    import oscar_central_tone as t
    return t


LAYER = {"mall_sky": "天", "mall_ridge": "远", "mall_far": "中", "mall_midfar": "近", "mall_mid": "贴"}      # 地铁的五层 ← oscar_look/window.py 的五层


def city(save):
    """窗外的五层直接取 oscar_look/window.py，那边和街上的背景是同一套画法；商业城站台也用它，所以车停稳那一屏一格不差。
    红 = 第几档。灯：0、1、13、14、15 五档，都画死，不再一扇扇明灭；站台那几盏会灭的，照刚进站时亮着的样子画上。"""
    from oscar_look import window
    for file, n in LAYER.items():
        lv = window.layers()[n][0].copy()
        if n == "近":
            for x, y, on, k in tone().windows():
                if on: lv[y:y + 2, x:x + 2] = (14, 13, 15)[k]
        a = np.zeros((270, WIDE, 4), np.uint8); a[..., 0] = np.where(lv >= 0, np.maximum(lv, 0) * 16 + 8, 0); a[..., 3] = np.where(lv >= 0, 255, 0); save(a, file)


def table(name):
    """商业城这一套图在某一站的光里是什么颜色，每层 16 档，不按高度变。返回 270×(16×6)。
    商业城自己：oscar_look/window.py 画的时候是什么颜色就是什么颜色。另外两站：明暗照旧，颜色换成那一站的光。"""
    from oscar_look import window
    out = np.zeros((270, 16 * 6, 4), np.uint8); out[..., 3] = 255; s = light(name)
    lit = {"visit": ((158, 172, 176), (112, 122, 126)), "law": ((132, 164, 148), (84, 104, 95)), "central": None}[name]; k = lab(s)
    for i, n in enumerate(LAYER.values()):
        pal = window.layers()[n][1]
        if name != "central":
            l = lab(pal)[:, 0]
            if n == "天": l = k[0, 0] + (l - l[0]) * (k[-1, 0] - k[0, 0]) / (l[-1] - l[0])
            else: l = l * .74
            pal = np.array([unlab(np.array([v, np.interp(v, k[:, 0], k[:, 1]), np.interp(v, k[:, 0], k[:, 2])])) for v in l])
            if n in ("中", "近", "贴"): pal[[15, 13]] = lit[0]; pal[[14, 1, 0]] = lit[1]
        out[:, i * 16:i * 16 + 16, :3] = np.clip(np.floor(pal + .5), 0, 255)
    dark = hexes(GREY) if name == "central" else s; g = kit.rgb(kit.RAMP[kit.M["amber"]]) + .5; lamp = lit or (g[7], g[5])      # 路边的电杆、桥栏：最近，几乎是黑的
    for v in range(16): j = (v - 4) // 3; out[:, 80 + v, :3] = lamp[0] if v == 15 else lamp[1] if v == 0 else dark[min(8, j)] if j >= 0 else VOID[1]
    return out


# ================================================================ 金楼

GOLD_C = 76                                                           # 中线在图里的 x


def gold(save):
    """商业城正中那座楼，隔着几条街看见的样子：照 oscar_look/gold.py 那座缩小重画（不是把图缩小）。长针、盔顶里亮着一扇窗、
    两道带灯的檐、一根细高的楼身。窗在柱子之间；每一级檐口上站一排灯，往上照，所以每一段都是脚下亮、往上暗。"""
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

    # 楼身：三段一样宽，最上一段窄；每段七根壁柱，窗凹在柱子之间。再往下被站台的墙挡着
    wide = ((2, 5, "w"), (5, 8, "p"), (8, 11, "w"), (11, 14, "p"), (14, 17, "w"), (17, 20, "p")); slim = wide[:4]
    for y0, y1 in ((86, 119), (123, 156), (160, 200)): shaft(y0, y1, 19, wide, 9, 4.4)
    for y in (156, 119): ledge(20, y, 6, 4)
    shaft(57, 83, 13, slim, 9, 4.8)
    for s in (-1, 1):                                                 # 窄的那段两边，各站一只矮墩子
        x0 = C + 14 if s > 0 else C - 19
        c.rect(x0, 73, x0 + 6, 82, "gold", 5.4 if s < 0 else 3.6); c.rect(x0, 73, x0 + 6, 74, "gold", 9 if s < 0 else 7); c.rect(x0, 73, x0 + 1, 82, "gold", 7 if s < 0 else 5)
    ledge(20, 82, 6, 4)
    ledge(15, 53, 5, 4); c.rect(C - 13, 49, C + 14, 53, "gold", 3.4); ledge(13, 46, 0, 3)
    for i in range(5): x = C - 12 + i * 6; c.rect(x - 1, 50, x + 2, 51, "amber", 10); c.rect(x, 51, x + 1, 52, "gold", 7)
    # 盔顶：一瓣一瓣往上收，左边吃天光；正中一扇高窗亮着
    for y in range(18, 46):
        v = (y + 1 - 18) / 28; w = 12.4 * math.sin(min(1, v) * math.pi / 2) ** .8
        for i in range(-13, 14):
            if abs(i) <= w:
                u = i / max(1, w); rib = min(4, int((u + 1) * 2.5)); c.m[y, C + i] = M["gold"]; edge = abs(i) + 1 > w
                c.l[y, C + i] = (7.4, 6.4, 5.6, 4.6, 3.4)[rib] + .9 * (v > .55) + (1.6 if edge and i < 0 else 0) - 1.6 * (abs((u + 1) * 2.5 - rib) < .16 and rib > 0 and w > 5)
    c.rect(C - 3, 29, C + 4, 44, "gold", 3); c.rect(C - 2, 28, C + 3, 29, "gold", 3); c.rect(C - 2, 30, C + 3, 44, "amber", 8.6); c.rect(C - 1, 29, C + 2, 30, "amber", 8.6); c.rect(C, 29, C + 1, 44, "gold", 6); c.rect(C - 2, 36, C + 3, 37, "gold", 6)
    c.rect(C - 2, 17, C + 3, 18, "gold", 9); c.rect(C - 1, 13, C + 2, 17, "gold", 6); c.rect(C - 1, 13, C, 17, "gold", 9); c.rect(C - 2, 12, C + 3, 13, "gold", 10); c.rect(C - 1, 11, C + 2, 12, "gold", 8); c.rect(C, 0, C + 1, 11, "gold", 8)
    from oscar_look import light                                      # 隔着几条街的雾，和街上金楼离远了罩的是同一层，越往下越厚
    a = c.rgba()
    for y0, y1, k in ((0, 57, .14), (57, 86, .18), (86, 123, .24), (123, 200, .30)):
        m = a[y0:y1, :, 3] > 0; q = kit.lab(a[y0:y1][m][:, :3].astype(float)); q = np.floor(kit.rgb(q * (1 - k) + light.FOG * k) + .5); z = a[y0:y1][m]; z[:, :3] = q; a[y0:y1][m] = z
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
