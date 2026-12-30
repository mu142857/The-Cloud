"""远处：天、最远的楼影、中远的楼、街后面的那排楼。越远越贴近雾的颜色，越近越黑。
LAYERS: 名字: (横着的速度, 竖着的速度)。图的大小正好够镜头走完全城。画面里的位置 = -round(镜头 × 速度)"""
import numpy as np
from .kit import Can, rng, M
from .parts import cable
from . import layout as L

LAYERS = {"天": (.03, .08), "远": (.12, .17), "中": (.30, .36), "后": (.62, .80)}
def size(n): sx, sy = LAYERS[n]; return round(480 + (L.W - 480) * sx) + 2, round(270 + (L.H - 270) * sy) + 2
STREET = 967                                   # 站在街上时镜头的 y
def row(n, screen): return round(STREET * LAYERS[n][1]) + screen      # 站在街上时屏幕第几行 → 图里第几行

def sky():
    """城里的光照在低云底上，一层层折边的云带；云后面一颗很暗的大卫星，被云切掉一半"""
    w, h = size("天"); c = Can(w, h); hz = row("天", 150); r = rng(3)
    c.rect(0, 0, w, h, "sky", .5)
    X, Y, R = 172, hz - 92, 58                                          # 卫星：只比天亮一档，左上一弯再亮一档，两块暗斑
    c.oval(X - R, Y - R, X + R, Y + R, "sky", 2.2); c.fill(crescent(c, X, Y, R), "sky", 3.4)
    for x, y, a, b in ((14, -8, 19, 8), (-6, 20, 13, 6), (30, 18, 9, 5)): c.oval(X + x - a, Y + y - b, X + x + a, Y + y + b, "sky", 1.5)
    def cloud(x, y, L, t, l):                                             # 一条云：底平一点、顶上鼓几包，底边吃光
        n = 7; up = [(x + L * i / n, y - t * (.35 + .65 * r.random()) * (1 - abs(i / n - .45) * 1.5)) for i in range(n + 1)]; dn = [(x + L * i / n, y + t * .18 * r.random()) for i in range(n, -1, -1)]
        c.poly(up + dn, "sky", l); c.poly([(x + L * .08, y - 1)] + [(x + L * i / n, y - t * .22 * r.random() - 1) for i in range(1, n)] + [(x + L * .95, y)] + dn[1:-1], "sky", l + .9)
    for y, L, t, l, n in ((-134, 150, 13, .9, 3), (-112, 190, 17, 1.2, 4), (-84, 220, 20, 1.6, 4)):
        for i in range(n): cloud(int(w * (i + r.uniform(-.2, .5)) / n), hz + y + int(r.integers(-8, 9)), L * r.uniform(.6, 1.2), t, l)
    for i, (y, l) in enumerate([(-66, 1.9), (-44, 2.5), (-22, 3.1), (-2, 3.8), (18, 4.4), (38, 4.9)]):
        pts = [(0, h)]; x = 0; yy = hz + y
        while x <= w + 60:
            pts.append((x, yy + r.integers(-7, 8))); x += int(r.integers(24, 80)); pts.append((x, pts[-1][1] + r.integers(-3, 4)))
        c.poly(pts + [(x, h)], "sky", l)
        for _ in range(5): cloud(int(r.integers(-30, w)), yy - int(r.integers(2, 12)), r.uniform(50, 150), r.uniform(5, 10), l - .4)
    return c

def crescent(c, x, y, r):
    b, a = c.mask([(x - r, y - r), (x + r, y + r)], "oval"); import numpy as np
    yy, xx = np.mgrid[b[0].start:b[0].stop, b[1].start:b[1].stop]; return b, a & ((xx - x - 17) ** 2 + (yy - y - 13) ** 2 > (r + 2) ** 2)

def landmarks(c, l):
    """最远处的几样大东西：煤气罐、三根大烟囱、一座断了一截的高架桥、一座电波塔。比楼群高出一截，走远了也认得路"""
    y = row("远", 0)
    x = 96; c.rect(x - 34, y + 44, x + 34, 486, "sky", l + .5); c.rect(x - 34, y + 44, x - 26, 486, "sky", l + 1.1); c.rect(x + 22, y + 44, x + 34, 486, "sky", l - .2)
    for q in range(-34, 35, 11): c.rect(x + q, y + 16, x + q + 1, y + 60, "sky", l + .2)
    for q in (16, 30, 46): c.rect(x - 35, y + q, x + 36, y + q + 1, "sky", l + .7)
    for x, h, w in ((330, 12, 9), (350, -8, 10), (372, 20, 8)):
        c.poly([(x - w * .5, y + h), (x + w * .5, y + h), (x + w * .8, 486), (x - w * .8, 486)], "sky", l + .4); c.poly([(x + w * .1, y + h), (x + w * .5, y + h), (x + w * .8, 486), (x + w * .2, 486)], "sky", l - .3); c.rect(x - w * .6, y + h, x + w * .6 + 1, y + h + 3, "sky", l + 1.1)
        U, D = [], []                                                     # 一股连着的烟：被风压着往右飘，越远越宽越淡，上沿一包一包鼓
        for k in range(15):
            t = k / 14; cx = x + t * 74; cy = y + h - 3 - 34 * t ** .7; q = 2.5 + t * 8 + (2.2 if k % 3 == 1 else 0) * (t > .1); U.append((cx, cy - q)); D.append((cx + 3, cy + q * .55))
        c.poly(U + [(x + 84, y + h - 38)] + D[::-1], "sky", l + .35); c.poly([(a, b + 2) for a, b in U[:9]] + [(a, b - 1) for a, b in D[:9]][::-1], "sky", l + .9)
    x = 640
    for k in range(-1, 12): c.poly([(x + k * 2, y + 190 - (k + 1) * 17), (x + 48 - k * 2, y + 190 - (k + 1) * 17), (x + 46 - k * 2, y + 190 - (k + 2) * 17), (x + 2 + k * 2, y + 190 - (k + 2) * 17)], "sky", l + .1) if k < 0 else (c.line([(x + k * 2, y + 173 - k * 17), (x + 46 - k * 2, y + 156 - k * 17)], "sky", l + .5), c.line([(x + 48 - k * 2, y + 173 - k * 17), (x + 2 + k * 2, y + 156 - k * 17)], "sky", l + .5), c.rect(x + k * 2, y + 156 - k * 17, x + 48 - k * 2, y + 157 - k * 17, "sky", l + .8))
    c.line([(x - 2, y + 190), (x + 24, y - 44)], "sky", l + 1, 2); c.line([(x + 50, y + 190), (x + 24, y - 44)], "sky", l, 2); c.rect(x + 23, y - 62, x + 25, y - 40, "sky", l + .8); c.rect(x + 23, y - 64, x + 26, y - 61, "amber", 8, True)
    for k in range(5): a = 770 + k * 44; c.rect(a, y + 60, a + 9, 486, "sky", l + .2); c.rect(a, y + 60, a + 2, 486, "sky", l + .9); c.fill(c.mask([(a + 9, y + 66), (a + 44, y + 96)], "oval"), "sky", l + .2) if False else None
    c.rect(764, y + 50, 914, y + 60, "sky", l + .5); c.rect(764, y + 50, 914, y + 51, "sky", l + 1.3); c.poly([(914, y + 50), (926, y + 52), (920, y + 57), (928, y + 60), (914, y + 60)], "sky", l + .5)

def tower_block(c, x, y0, y1, w, m, l, style, seed, floor=9, lit=.02, glow=7, haze=None, u=1.0):
    """一栋楼：立面全靠一层层规整的窗格，窗和墙只差一两档。haze = (最亮在哪一行, 多宽, 加几档)"""
    r = rng(seed, x, w); r2 = rng(seed, x, 5); c.rect(x, y0, x + w, y1, m, l)
    c.rect(x, y0, x + max(1, int(2 * u)), y1, m, l + .6); c.rect(x + w - max(2, int(4 * u)), y0, x + w, y1, m, l - .7)
    ww, gap = max(2, int(floor * .5)), max(1, int(floor * .22)); mg = max(3, int(5 * u)); y = y0 + floor
    cell = ww * 2 + 1 + gap * 3; n = max(1, (w - mg * 2) // cell); off = x + (w - n * cell) // 2
    bal = {i for i in range(n) if r.random() < .3}; blank = {i for i in range(n) if r.random() < (.12 if n > 3 else 0)}
    while y < y1:
        if style != "rib": c.rect(x, y - 2, x + w, y - 1, m, l + .7); c.rect(x, y - 1, x + w, y, m, l - 1)
        for i in range(n):
            q = off + i * cell + gap
            if style != "rib" and (i in blank or floor > 9 and r2.random() < .2): continue                # 有的窗早就砌死了
            on = r.random() < lit; h = floor - 5 if style != "rib" else floor - 2
            if style == "rib": c.rect(q, y, q + ww * 2 + 1, y + h, m, l - .75); r2.random() < .42 and c.rect(q, y, q + ww * 2 + 1, y + int(r2.integers(2, max(3, h))), m, l - .2); c.rect(q - gap, y - 2, q - gap + 1, y + floor, m, l + .8)
            else:
                for k in (0, ww + 1): c.rect(q + k, y + 1, q + k + ww, y + 1 + h, m, l - 1.3)
                c.rect(q - 1, y + 1 + h, q + ww * 2 + 2, y + 2 + h, m, l + .5)
                if i in bal: c.rect(q - 2, y + h - 2, q + ww * 2 + 3, y + h + 2, m, l + .9); c.rect(q - 2, y + h + 2, q + ww * 2 + 3, y + h + 3, m, l - 1.2)
                elif r.random() < .22 and floor > 9: c.rect(q + ww, y + h + 2, q + ww + 5, y + h + 5, m, l + .8); c.rect(q + ww, y + h + 5, q + ww + 5, y + h + 6, m, l - 1)
            if on:
                k = 0 if r.random() < .5 else ww + 1; c.rect(q + k, y + 1, q + k + ww, y + 1 + h, "amber", glow, True)
                if ww > 3: c.rect(q + k, y + 1 + h // 2, q + k + ww, y + 1 + h, "amber", glow - 1.3, True)
        y += floor
    c.stains(x, y0, x + w, y1, int(w / 9), seed, -.7, (6, int(26 * u + 12)))
    if haze:                                   # 雾一段段漫上来，边是折的
        mid, wide, d = haze
        for f in (1, .66, .34): c.shade(x, mid - wide * f + int(r.integers(-3, 4)), x + w, mid + wide * f * .8 + int(r.integers(-3, 4)), d / 3)

def roof(c, x, y, w, m, l, seed, u=1.0):
    """屋顶上过日子的东西：水箱、天线、楼梯间、晾衣架、烟囱"""
    r = rng(seed, x, 77); a = x + int(w * .1)
    c.rect(x - 1, y - int(3 * u) - 1, x + w + 1, y, m, l + .4); c.rect(x - 1, y - int(3 * u) - 1, x + w + 1, y - int(3 * u), m, l + 1.2)
    while a < x + w * .85:
        k = r.choice(["tank", "mast", "hut", "none", "stack", "none"]); s = u * r.uniform(.8, 1.3); y2 = y - int(3 * u)
        if k == "tank":
            q, h = int(13 * s), int(12 * s); c.rect(a + 1, y2 - h * 1.5, a + 2, y2, m, l); c.rect(a + q - 2, y2 - h * 1.5, a + q - 1, y2, m, l); c.rect(a, y2 - h * 1.5, a + q, y2 - h * .5, m, l + .2); c.rect(a, y2 - h * 1.5, a + 2, y2 - h * .5, m, l + 1); c.poly([(a - 1, y2 - h * 1.5), (a + q / 2, y2 - h * 2), (a + q, y2 - h * 1.5)], m, l + .5); a += q + 4
        elif k == "mast": h = int(26 * s); c.rect(a, y2 - h, a + 1, y2, m, l); c.rect(a - 3, y2 - h * .8, a + 4, y2 - h * .8 + 1, m, l); c.rect(a - 2, y2 - h * .6, a + 3, y2 - h * .6 + 1, m, l); a += 9
        elif k == "hut": q, h = int(18 * s), int(12 * s); c.rect(a, y2 - h, a + q, y2, m, l); c.rect(a - 1, y2 - h - 1, a + q + 1, y2 - h + 1, m, l + 1); c.rect(a + q * .5, y2 - h * .6, a + q * .75, y2, m, l - 1.2); a += q + 5
        elif k == "stack": q, h = max(2, int(4 * s)), int(17 * s); c.rect(a, y2 - h, a + q, y2, m, l); c.rect(a - 1, y2 - h, a + q + 1, y2 - h + 2, m, l + .8); a += q + 5
        else: a += int(16 * s)

def skyline(name, l, seed, tops, widths, floor, u, mats, lit, glow, haze, clear=None, first=None):
    w, h = size(name); c = Can(w, h); first and first(c, l); r = rng(seed); x = -int(r.integers(0, 20)); k = 0
    while x < w:
        q = int(r.integers(*widths)); y = row(name, 0) + int(r.integers(*tops)); k += 1
        if clear and clear[0] < x + q / 2 < clear[1]: y = row(name, 0) + clear[2] + int(r.integers(0, 40))
        st = "rib" if r.random() < .22 else "home"; m = str(r.choice(mats)); d = r.uniform(-.35, .35)
        if q > widths[0] * 1.5 and r.random() < .5:                # 高低两截，不是一个方块
            a = int(q * r.uniform(.45, .7)); dx = 0 if r.random() < .5 else q - a; up = int(r.integers(20, 60) * u)
            tower_block(c, x + dx, y - up, h, a, m, l + d - .2, st, seed + k, floor, lit, glow, haze, u); roof(c, x + dx, y - up, a, m, l + d, seed + k + 9, u)
        tower_block(c, x, y, h, q, m, l + d, st, seed + k * 3, floor, lit, glow, haze, u); roof(c, x, y, q, m, l + d, seed + k, u)
        x += q + (int(r.integers(4, 26) * u) if r.random() < .45 else -int(r.integers(0, 6)))
    return c

def draw():
    out = {"天": sky()}
    out["远"] = skyline("远", 3.0, 11, (62, 134), (22, 58), 6, .55, ["sky", "sky", "plum"], .012, 6.4, (row("远", 158), 80, 2.6), None, landmarks)
    out["中"] = skyline("中", 2.0, 23, (-60, 90), (46, 110), 10, .9, ["plum", "stone", "sky", "wood"], .016, 7.4, (row("中", 150), 170, 4.2))
    out["后"] = rear()
    return out

def rear():
    """街正后面的一排楼：两头高、中间让开，露出金楼和广场上的天"""
    w, h = size("后"); c = Can(w, h); base = row("后", 212); r = rng(41); hz = (row("后", 190), 120, 1.5)
    mid = round(L.MID * .62 + 240 * .38); x = -10; k = 0
    while x < w:
        q = int(r.integers(84, 170)); gap = abs(x + q / 2 - mid)
        if gap < 330: x += 40; continue
        k += 1; high = int(np.interp(gap, [330, 520, 900, 1500], [70, 170, 215, 190]) + r.integers(-50, 60)); y = base - high; m = ["stone", "iron", "wood", "stone", "iron"][k % 5]; l = 1.4 + r.uniform(-.2, .3)
        st = "rib" if k % 4 == 2 else "home"
        if k % 2: a = int(q * .6); tower_block(c, x + (q - a if k % 4 == 1 else 0), y - 60, h, a, m, l - .1, st, 60 + k, 17, .02, 8, hz, 1.6); roof(c, x + (q - a if k % 4 == 1 else 0), y - 60, a, m, l, k, 1.7)
        tower_block(c, x, y, h, q, m, l, st, 90 + k, 17, .022, 8, hz, 1.6); roof(c, x, y, q, m, l, k + 5, 1.7)
        if r.random() < .6: cable(c, x + 6, y + 30, x + q + int(r.integers(40, 120)), y + int(r.integers(20, 80)), 16, "iron", .4)
        x += q + int(r.integers(34, 118))
    return c
