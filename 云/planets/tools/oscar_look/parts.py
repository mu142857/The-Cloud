"""材料和构件：磨光石、柱子、檐口、铜框玻璃、水晶灯、花盆、路灯、扶手。都是正面。光从左上的天来（泛红），金楼和灯另外染金。"""
import math, numpy as np
from .kit import K, M, rng
yy, xx = np.mgrid[:270, :480].astype(float)
from .fx import note
def grid(w, h):
    """换一块画布的大小：几个模块里的坐标格一起换。画完一间换一间，不能同时开两间"""
    import sys
    a, b = np.mgrid[:h, :w].astype(float)
    for n, m in list(sys.modules.items()):
        if n.split('.')[0] == __name__.split('.')[0] and hasattr(m, 'yy') and hasattr(m, 'xx'): m.yy, m.xx = a, b
def room(w, h): grid(w, h); return K(w, h)

def stone(c, x0, y0, x1, y1, l=4.4, sw=46, sh=26, seed=0, fall=(.8, -.9), sheen=((0, 20), (74, 9), (170, 26)), m="stone", vein=.35, off=True, gap=1):
    """磨光石板墙。一块块大石板；斜着的反光横过整面墙，到每条石缝错开一点，所以看得出是一块一块拼的"""
    r = rng(seed, x0, y0); H = max(1, y1 - y0); a = c.box(x0, y0, x1, y1); lv = np.full((c.h, c.w), float(l)); y = y0; row = 0
    while y < y1:
        e = min(y1, y + sh); x = x0 - (sw // 2 if off and row % 2 else 0)
        while x < x1:
            z = x + sw; q = (slice(int(max(0, y)), int(max(0, e))), slice(int(max(0, x, x0)), int(max(0, min(z, x1))))); v = lv[q]
            if v.size:
                X, Y = xx[q], yy[q]; v += r.uniform(-.28, .28); j = r.uniform(-3.5, 3.5)
                for p, w in sheen:
                    d = (X - x0) + (Y - y0) * .72 - p + j; k = ((d % 236) < w); v += k * 1.05; k = ((d - w - 4) % 236) < max(2, w * .22); v += k * .8
                if r.random() < vein and v.shape[1] > 14:                    # 石纹：一条斜着走到头的，另带一条岔
                    p = r.uniform(.1, .9) * sw + x; s = r.uniform(-1.3, -.5); w = (X - p) - (Y - y) * s + 2.2 * np.sin(Y * .33 + p); v -= (np.abs(w) < .6) * .8
                    w = (X - p - 5) - (Y - y) * s * .35 + 1.5 * np.sin(Y * .4 + p * 2); v -= ((np.abs(w) < .6) & (Y > y + sh * .45)) * .55
                v[-gap:, :] -= 1.5; v[:, -gap:] -= 1.2
                if v.shape[0] > 6: v[0, :-gap] += .7
                if x > x0 and v.shape[1] > 6: v[1:-gap, 0] += .45
            x = z
        y = e; row += 1
    t = np.floor((yy - y0) / H * 5) / 4; lv += fall[0] + (fall[1] - fall[0]) * np.clip(t, 0, 1); c.put(a, m, lv)

def molding(c, x0, x1, y, rows, m="stone", ends=0, cast=6):
    """檐口线脚。rows = [(厚, 亮, 往外挑几格)]，从上往下；最后往墙上投一道影子"""
    t = y
    for h, l, o in rows:
        c.rect(x0 - o, t, x1 + o, t + h, m, l); c.rect(x0 - o, t, x1 + o, t + 1, m, l + 1.8); h > 2 and c.dim(x0 - o, t + h - 1, x1 + o, t + h, -1.3); t += h
    if cast:
        from . import plane
        if not plane.CITY[0]: c.shade(c.area([(x0, t), (x1, t), (x1 + 2, t + cast), (x0 + 4, t + cast)]), -1.7); c.shade(c.box(x0, t, x1, t + max(1, cast // 3)), -.8); return t
        plane.cast(c, x0, x1, t, cast)                  # 12-30：檐口的影子也走 plane，边高低不平，跨画布接得上
    return t

def dentil(c, x0, x1, y, m, l, w=4, gap=3, h=4):
    c.rect(x0, y, x1, y + h, m, l - 2.6)
    for x in range(int(x0) + 1, int(x1) - w + 1, w + gap): c.rect(x, y, x + w, y + h, m, l); c.rect(x, y, x + 1, y + h, m, l + 1.4); c.rect(x + w - 1, y + 1, x + w, y + h, m, l - 1.2)

def column(c, cx, y0, y1, w, m="stone", l=4.6, flute=True, cap="gold", r=.4, g=0.0, base=True, up=0.0):
    """圆柱：左边吃天光，亮带偏左，右边沉下去，最边上接一道反光。up：灯从下往上打，越往下越亮"""
    h = w / 2; B = max(4, round(w * .34)); C = max(6, round(w * .5)); t0, t1 = y0 + C, y1 - (B if base else 0); a = c.box(cx - h, t0, cx + h, t1); t = (xx + .5 - cx) / h
    v = np.select([t < -.82, t < -.58, t < -.3, t < -.08, t < .22, t < .5, t < .8], [l - .4, l + 1.3, l + 2.9, l + 1.6, l + .2, l - 1.2, l - 2.4], l - 1.2)
    if flute and w >= 12:
        p = np.floor((xx + .5 - cx + h) % 3); v = v - (p == 2) * 1.15 + (p == 0) * .35
    if up: k = np.clip((yy - t0) / max(1, t1 - t0), 0, 1); v = v + up * (np.floor(k * 5) / 4 - .45)
    v = v - 1.6 * (yy < t0 + 3) - .8 * (yy < t0 + 6); c.put(a, m, v); c.shade(a & (t < -.7), 0, r); c.shade(a & (t > .75), 0, r * .5, g)
    k = m if cap is None else cap                                          # 柱头：卷草斗、涡卷、方顶板
    c.poly([(cx - h - 3, y0 + 3), (cx + h + 2, y0 + 3), (cx + h - 1, t0 - 1), (cx - h, t0 - 1)], k, l + .2)
    for q in range(-2, 3): x = cx + q * h * .46; c.poly([(x - h * .24, t0 - 1), (x - h * .3, y0 + C * .5), (x, y0 + 3), (x + h * .24, y0 + C * .5), (x + h * .18, t0 - 1)], k, l + (1.9 if q < 0 else 1 if q == 0 else -.4)); c.line([(x + h * .22, y0 + C * .5), (x + h * .18, t0 - 1)], k, l - 1.8)
    c.rect(cx - h - 4, y0, cx + h + 4, y0 + 3, k, l + 1.5); c.rect(cx - h - 4, y0, cx + h + 4, y0 + 1, k, l + 3.6); c.rect(cx + h, y0 + 1, cx + h + 4, y0 + 3, k, l - .8); c.rect(cx - h, t0 - 1, cx + h, t0 + 1, k, l + 2); c.rect(cx + h * .3, t0 - 1, cx + h, t0 + 1, k, l - .8)
    if base:
        b = y1 - B; c.rect(cx - h - 1, b, cx + h + 1, b + B // 2, m, l + .6); c.rect(cx - h - 1, b, cx + h * .1, b + 1, m, l + 3); c.rect(cx + h * .3, b, cx + h + 1, b + B // 2, m, l - 1.6); c.rect(cx - h - 3, b + B // 2, cx + h + 3, y1, m, l + .3); c.rect(cx - h - 3, b + B // 2, cx + h + 3, b + B // 2 + 1, m, l + 2.4); c.rect(cx + h - 1, b + B // 2 + 1, cx + h + 3, y1, m, l - 1.4)

def pilaster(c, x, y0, y1, w, m="copper", l=5, seed=0, lines=True):
    """贴墙的方柱：左棱亮、正面一片、右侧面暗，柱身压两道槽"""
    c.rect(x, y0, x + w, y1, m, l); c.rect(x, y0, x + 1, y1, m, l + 2.6); c.rect(x + w - max(2, w // 5), y0, x + w, y1, m, l - 2.4)
    if lines and w >= 7:
        for q in range(x + 2, x + w - max(3, w // 5), 3): c.rect(q, y0 + 5, q + 1, y1 - 5, m, l - 1.7); c.rect(q + 1, y0 + 5, q + 2, y1 - 5, m, l + .7)
    s = (yy - y0) + (xx - x) * 1.4; a = c.box(x + 1, y0, x + w - 2, y1); c.shade(a & ((s % 120) < 15), 1.2)
    for q, h in ((y0, 5), (y1 - 6, 6)): c.rect(x - 1, q, x + w + 1, q + h, m, l + .6); c.rect(x - 1, q, x + w + 1, q + 1, m, l + 3); c.rect(x - 1, q + h - 1, x + w + 1, q + h, m, l - 2)

def frame(c, x0, y0, x1, y1, t=3, m="copper", l=5.4):
    """铜框：左边和上边亮，右边和下边暗，内沿一道黑影"""
    c.rect(x0, y0, x1, y1, m, l); c.rect(x0, y0, x1, y0 + 1, m, l + 3.4); c.rect(x0, y0, x0 + 1, y1, m, l + 2.4); c.rect(x1 - 1, y0 + 1, x1, y1, m, l - 2.2); c.rect(x0 + 1, y1 - 1, x1, y1, m, l - 2.4)
    c.rect(x0 + t - 1, y0 + t - 1, x1 - t + 1, y1 - t + 1, m, l - 3.4)

def gleam(c, x0, y0, x1, y1, seed=0, d=1.1, sl=.62):
    """玻璃上斜着的大块反光：一宽一窄"""
    r = rng(seed, x0, 5); W = x1 - x0; p = r.uniform(.05, .35) * W; a = c.box(x0, y0, x1, y1); s = (xx - x0) + (yy - y0) * sl
    for q, w in ((p, W * .2), (p + W * .28, max(2, W * .06)), (p + W * .8, W * .13)): c.shade(a & (s > q) & (s < q + w), d)

def chandelier(c, x, y, w=30, n=2, l=9):
    """水晶灯：一根链、两三圈铜托，圈上一颗颗亮的，底下垂一串"""
    c.shade(c.box(x, y - 14, x + 1, y), -3)
    for i in range(n):
        q = w * (1 - i * .38) / 2; z = y + i * 7; c.poly([(x - q, z), (x + q, z), (x + q * .7, z + 4), (x - q * .7, z + 4)], "gold", 6.5); c.rect(x - q, z, x + q + 1, z + 1, "gold", 9)
        for k in np.linspace(-q, q, max(3, int(q // 3) * 2 + 1)): c.rect(x + k, z - 3, x + k + 1, z, "amber", 11); c.rect(x + k, z + 4, x + k + 1, z + 6 + (2 if abs(k) < q * .5 else 0), "amber", 9.5)
    c.poly([(x - 3, y + n * 7 - 2), (x + 4, y + n * 7 - 2), (x + 1, y + n * 7 + 5)], "amber", l + 1)

def sconce(c, x, y, s=1.0, wall=True):
    """往上打的壁灯：铜托、一盏玻璃贝壳"""
    if wall: c.lamp(x, y - 2, 20 * s, 34 * s, 1.5, .7, None, False)
    c.poly([(x - 5 * s, y - 6 * s), (x + 5 * s, y - 6 * s), (x + 3 * s, y), (x - 3 * s, y)], "amber", 9.5); c.rect(x - 5 * s, y - 6 * s, x + 5 * s + 1, y - 6 * s + 1, "amber", 11); c.poly([(x - 3 * s, y), (x + 3 * s, y), (x + 1, y + 7 * s), (x - 1, y + 7 * s)], "gold", 6); c.rect(x - 3 * s, y, x + 1, y + 1, "gold", 9)

def lamppost(c, x, y, h=96, l=4.6, arms=1):
    """铜路灯：带线脚的基座、收分的杆、顶上一盏玻璃灯，两边各挑一盏小的"""
    t = y - h; c.poly([(x - 6, y), (x + 6, y), (x + 4, y - 5), (x - 4, y - 5)], "copper", l); c.rect(x - 4, y - 14, x + 4, y - 5, "copper", l + .4); c.rect(x - 4, y - 14, x - 2, y - 5, "copper", l + 2.4); c.rect(x + 2, y - 14, x + 4, y - 5, "copper", l - 1.8); c.rect(x - 5, y - 15, x + 5, y - 13, "copper", l + 2.6)
    c.rect(x - 1, t + 14, x + 2, y - 15, "copper", l + .2); c.rect(x - 1, t + 14, x, y - 15, "copper", l + 2.6); c.rect(x + 1, t + 14, x + 2, y - 15, "copper", l - 1.6); c.rect(x - 2, y - h * .45, x + 3, y - h * .45 + 2, "copper", l + 2.6)
    if arms:
        c.rect(x - 13, t + 21, x + 14, t + 23, "copper", l); c.rect(x - 13, t + 21, x + 14, t + 22, "copper", l + 3)
        for s in (-1, 1): c.line([(x + s, t + 30), (x + s * 4, t + 29), (x + s * 9, t + 22)], "copper", l + .6, 1); c.rect(x + s * 13 - (s > 0), t + 18, x + s * 13 + 1 + (s < 0), t + 22, "copper", l + 2); globe(c, x + s * 13, t + 13, 4)
    globe(c, x, t + 7, 6)
def cells(v, o, n):
    """把坐标归到一格一格：灯照亮的是一格书、一块玻璃，不是一圈圆"""
    return o + (np.floor((v - o) / n) + .5) * n
def globe(c, x, y, r):
    note("globe", x, y, r)
    c.oval(x + .5, y, r, r * 1.1, "amber", 8.6); c.oval(x - r * .15, y - r * .15, r * .66, r * .75, "amber", 11); c.rect(x - r * .6, y + r, x + r * .6 + 1, y + r + 2, "copper", 6); c.rect(x - 1, y - r * 1.1 - 3, x + 2, y - r * 1.1 + 1, "copper", 7)

def topiary(c, x, y, h=44, s=1.0, pot="stone"):
    """修成球的树，种在石花盆里。叶子是深酒红到铜红的"""
    r = rng(x, y); py = y - 15 * s; c.rect(x - 1, py - h * .5, x + 2, py, "wood", 4); c.rect(x - 1, py - h * .5, x, py, "wood", 6)
    for cy, R in ((py - h * .72, 14 * s), (py - h * .72 - 17 * s, 9 * s)):
        c.oval(x + .5, cy, R, R * .92, "leaf", 2.6, .1)
        for k in range(int(R * 1.9)): a, q = r.uniform(0, 6.28), R * math.sqrt(r.random()) * .86; u, v = x + math.cos(a) * q, cy + math.sin(a) * q; f = (-(u - x) * .6 - (v - cy)) / R; w = r.uniform(2, 3.6) * max(.8, s); c.poly([(u - w, v), (u, v - w * .8), (u + w, v), (u, v + w * .7)], "leaf", np.clip(4.2 + f * 4.4 + r.uniform(-.5, .5), 1.2, 9), .1)
    urn(c, x, y, s, pot)
def urn(c, x, y, s=1.0, m="stone", l=5):
    c.poly([(x - 11 * s, y - 15 * s), (x + 11 * s, y - 15 * s), (x + 7 * s, y - 4 * s), (x - 7 * s, y - 4 * s)], m, l); c.poly([(x - 9 * s, y - 13 * s), (x - 5 * s, y - 13 * s), (x - 3 * s, y - 4 * s), (x - 6 * s, y - 4 * s)], m, l + 2); c.poly([(x + 3 * s, y - 13 * s), (x + 10 * s, y - 13 * s), (x + 6 * s, y - 4 * s), (x + 2 * s, y - 4 * s)], m, l - 1.8)
    c.rect(x - 12 * s, y - 17 * s, x + 12 * s, y - 14 * s, m, l + 1); c.rect(x - 12 * s, y - 17 * s, x + 12 * s, y - 17 * s + 1, m, l + 3.4); c.rect(x - 8 * s, y - 4 * s, x + 8 * s, y, m, l - .6); c.rect(x - 8 * s, y - 4 * s, x + 8 * s, y - 4 * s + 1, m, l + 2); c.rect(x - 7 * s, y - 9 * s, x + 7 * s, y - 8 * s, "gold", 6.4)

def balustrade(c, x0, x1, y, h=20, m="stone", l=5.2, step=8, post=58):
    """石栏杆：一只只花瓶柱，底和面压两道"""
    c.rect(x0, y - 3, x1, y, m, l - .4); c.rect(x0, y - 3, x1, y - 2, m, l + 2)
    for x in range(int(x0) + 3, int(x1) - 4, step):
        for a, b, w in ((0, .18, 2), (.18, .62, 3), (.62, 1, 2)): t = y - h + 3 + (h - 6) * a; e = y - h + 3 + (h - 6) * b; c.rect(x + 2 - w / 2, t, x + 2 + w / 2 + .5, e, m, l - .4); c.rect(x + 2 - w / 2, t, x + 3 - w / 2, e, m, l + 1.8)
    c.rect(x0, y - h, x1, y - h + 3, m, l + .8); c.rect(x0, y - h, x1, y - h + 1, m, l + 3.6); c.rect(x0, y - h + 3, x1, y - h + 4, m, l - 2.6)
    n = max(1, math.ceil((x1 - x0 - 7) / post))                             # 两头一定各有一根收住，中间匀分；太短的只立一根
    for x in sorted({round(x0 + (x1 - x0 - 7) * i / n) for i in range(n + 1)} if x1 - x0 >= 22 else {int(x0)}): c.rect(x, y - h - 2, x + 7, y, m, l + .4); c.rect(x, y - h - 2, x + 1, y, m, l + 2.6); c.rect(x + 5, y - h, x + 7, y, m, l - 1.8); c.rect(x - 1, y - h - 3, x + 8, y - h - 1, m, l + 3)

def glassrail(c, x0, x1, y, h=20, post=34, g=.0):
    """铜扶手的玻璃栏板：后头的东西透得过来，玻璃上只有几道斜光"""
    a = c.box(x0, y - h + 3, x1, y); s = xx - yy * .8; k = c.m >= M["hull"]; c.shade(a & k, .5); c.shade(a & ((s % 94) < 9), 1); c.shade(a & k & (((s - 13) % 94) < 3), .8)
    for x in range(int(x0), int(x1), post): c.rect(x, y - h, x + 2, y, "copper", 5); c.rect(x, y - h, x + 1, y, "copper", 8)
    c.rect(x0, y - h, x1, y - h + 3, "copper", 6); c.rect(x0, y - h, x1, y - h + 1, "copper", 9.4); c.rect(x0, y - h + 2, x1, y - h + 3, "copper", 3)

def banner(c, x, y0, y1, w=14, m="wine", l=4, mark=True, seed=0):
    """长条旗：绒面，竖着几道软褶，底边金穗"""
    c.rect(x - 2, y0 - 2, x + w + 2, y0, "gold", 7); t = (xx - x) / w; v = l + np.select([t < .14, t < .32, t < .55, t < .74], [1.4, -.6, 1.0, -1.1], -.2) - (yy - y0) / max(1, y1 - y0) * .8; c.put(c.area([(x, y0), (x + w - 1, y0), (x + w - 1, y1 - 5), (x + w / 2, y1), (x, y1 - 5)]), m, v)
    for d in (0,): c.line([(x, y1 - 5), (x + w / 2, y1), (x + w - 1, y1 - 5)], "gold", 7.4)
    if mark: k = x + w / 2 - .5; q = y0 + (y1 - y0) * .34; c.poly([(k, q - 6), (k + 4, q), (k, q + 6), (k - 4, q)], "gold", 7.4); c.poly([(k, q - 3), (k + 2, q), (k, q + 3), (k - 2, q)], m, l - 1); c.rect(x + 1, y1 - 14, x + w - 1, y1 - 13, "gold", 6)

# ---------------------------------------------------------------- 金楼
def shaft(c, x0, x1, y0, y1, n, l=5.0, pw=9, floor=22, seed=0, up=2.4, lit=.5, m="gold"):
    """金楼的一段身子：n 道往上冲的金柱，中间凹进去的窗和窗下的金板。灯从这一段的脚下往上打，越往上越暗"""
    r = rng(seed, x0, y0); H = y1 - y0; k = np.clip((yy - y0) / H, 0, 1); lv = l - 1.2 + up * np.floor(k * 14) / 13; W = x1 - x0; c.put(c.box(x0, y0, x1, y1), m, lv - 2.4)
    gap = (W - pw) / n
    for i in range(n):
        a, b = round(x0 + i * gap + pw), round(x0 + (i + 1) * gap); y = y1 - floor
        while y > y0 - floor:
            t = max(y0, y + 6); e = min(y1, y + floor); y >= y0 and (c.shade(c.box(a, y, b, y + 6), .9), c.shade(c.box(a, y, b, y + 1), 1.8), c.shade(c.box(a, y + 5, b, y + 6), -1.6), c.poly([(a + 2, y + 5), ((a + b) / 2, y + 1), (b - 3, y + 5)], m, l + .4))
            if e > t:
                on = r.random() < lit; g = c.box(a + 1, t, b - 1, e); c.put(g, "amber" if on else "glass", (5.4 if on else 3.4) + (yy - t) / floor * (2.4 if on else .8), 0 if on else .4); c.shade(g & (yy < t + 3), -2.2); c.shade(g & (xx < a + 2), -1.6)
                gleam(c, a + 1, t, b - 1, e, seed + y, .9)
                q = (a + b) // 2; c.rect(q, t, q + 1, e, m, l - 1.8)
                if on and r.random() < .5: h = r.integers(4, 8); c.rect(a + 1, t, b - 1, t + h, "wine", 4.4); c.rect(a + 1, t + h - 1, b - 1, t + h, "gold", 7)
            y -= floor
    for i in range(n + 1):
        p = round(x0 + i * gap); a = c.box(p, y0, p + pw, y1); u = (xx - p) / pw; c.put(a, m, lv + np.select([u < .12, u < .4, u < .62, u < .8], [2.2, .6, 1.4, -.8], -2.6)); c.shade(c.box(p + pw, y0, p + pw + 3, y1), -1.2)

def coffer(c, x0, x1, y0, y1, seed=0, l=6.2):
    """大玻璃后面亮着的厅：顶上一排藻井灯、墙上的木壁板、地上的光"""
    top, c = c, K(c.w, c.h); H = y1 - y0; a = c.box(x0, y0, x1, y1); k = (yy - y0) / H; c.put(a, "amber", l - 2.6 + 3 * np.floor(k * 5) / 4); c.rect(x0, y0, x1, y0 + H * .1, "wood", 3.4)
    for x in range(int(x0), int(x1) - 10, 22): c.rect(x + 3, y0 + H * .1 - 2, x + 17, y0 + H * .1, "amber", 10); c.rect(x, y0 + H * .1, x + 3, y1 - H * .26, "wood", 6); c.rect(x, y0 + H * .1, x + 1, y1 - H * .26, "wood", 8); c.put(a & c.area([(x + 5, y0 + H * .1), (x + 15, y0 + H * .1), (x + 18, y0 + H * .4), (x + 4, y0 + H * .4)]), "amber", l + 1.4)
    c.rect(x0, y1 - H * .27, x1, y1, "wood", 5); c.rect(x0, y1 - H * .27, x1, y1 - H * .27 + 1, "gold", 8)
    for x in range(int(x0) + 4, int(x1) - 8, 15): c.rect(x, y1 - H * .22, x + 10, y1 - H * .05, "wood", 4); c.rect(x, y1 - H * .22, x + 10, y1 - H * .22 + 1, "wood", 2.4); c.rect(x + 1, y1 - H * .06, x + 10, y1 - H * .05, "wood", 7)
    c.m[~a] = 0; top.over(c)

# ---------------------------------------------------------------- 水
def water(c, x0, x1, y0, y1, seed=0, l=6.2, g=.08):
    """落下来的一片水：竖着的一股一股，贴着口沿最亮，散开以后变碎"""
    r = rng(seed, x0); x = x0
    while x < x1:
        w = int(r.integers(1, 4)); d = r.uniform(-1.6, 1.8); e = y1 - r.integers(0, 4); c.rect(x, y0, min(x1, x + w), e, "glass", l + d, .0, g)
        if d > .4: c.rect(x, y0, x + 1, y0 + (e - y0) * r.uniform(.3, .8), "glass", 11, 0, g)
        x += w + (r.random() < .3)
    for i in range(int((x1 - x0) / 5)): x = r.uniform(x0 - 3, x1 + 3); c.oval(x, y1 - 1, r.uniform(2, 4), r.uniform(1, 2.4), "glass", r.uniform(8, 10.6), 0, g)
def bowl(c, cx, y, hw, h, l=5.4, rim=4):
    """石水盘：盘沿一道亮，肚子是圆的，沿下包一圈金"""
    pts = [(cx - hw, y)] + [(cx - hw * math.cos(t), y + h * math.sin(t)) for t in np.linspace(0, math.pi, 13)] + [(cx + hw, y)]; a = c.area(pts); u = (xx - cx) / hw; v = l + np.select([u < -.7, u < -.4, u < -.1, u < .25, u < .6], [.6, 2.2, 1.2, 0, -1.2], -2.2) - (yy - y) / h * 1.6; c.put(a, "stone", v)
    for k in np.linspace(-.85, .85, 9): c.shade(c.path([(cx + hw * k, y + rim), (cx + hw * k * .35, y + h)], 1) & a, -1.1)
    c.rect(cx - hw - 2, y - 1, cx + hw + 2, y + rim - 1, "stone", l + 1.4); c.rect(cx - hw - 2, y - 1, cx + hw + 2, y, "stone", l + 4.4); c.rect(cx + hw * .4, y, cx + hw + 2, y + rim - 1, "stone", l - .6); c.rect(cx - hw, y + rim - 1, cx + hw, y + rim, "gold", 6.8); c.rect(cx + hw * .3, y + rim - 1, cx + hw, y + rim, "gold", 4)

# ---------------------------------------------------------------- 磨光的地和倒影
def floor(c, y, seed=0, l=3.6, x0=0, x1=480, y1=270, rows=(5, 8, 13, 22), wide=(34, 48, 66, 90), gold=(1,)):
    """磨光石板地：近处的板大、远处的板窄；第 gold 道缝镶铜条"""
    r = rng(seed, y); t = y; c.rect(x0, t, x1, t + 2, "stone", l + 4, .1); c.rect(x0, t + 1, x1, t + 2, "stone", l + 2.4, .1); t += 2
    for i, (h, w) in enumerate(zip(rows, wide)):
        e = min(y1, t + h); x = x0 - r.integers(0, w)
        while x < x1: c.rect(max(x0, x), t, min(x1, x + w), e, "stone", l + r.uniform(-.4, .4) - i * .32); c.rect(max(x0, x), t, max(x0, x + 1), e, "stone", l - 1.1 - i * .3); c.rect(max(x0, x + 1), t, max(x0, min(x1, x + w)), t + 1, "stone", l + 1.1 - i * .3); x += w
        c.rect(x0, e - 1, x1, e, "copper" if i in gold else "stone", 5.4 if i in gold else l - 1.4); t = e
def reflect(c, y, h, seed=0, k=2.0, drop=1.9, x0=0, x1=None, far=None, low=0):
    """把地面以上倒过来印在地上：离得越远越暗、越断；石缝不印"""
    r = rng(seed, 77)
    for i in range(1, h):
        s = int(round(y - 1 - i * k)); t = y + 1 + i
        if s < 0 or t >= c.h: break
        sh = int(round(math.sin(i // 3 * 1.7 + seed) * (.4 + i * .03))); src = {n: np.roll(getattr(c, n)[s], sh) for n in "mlrg"}; p = max(0, s - 2); src["l"] = np.roll(c.l[p:s + 1].max(0), sh); b = c.l[t]; v = src["l"] - drop - i / h * 1.6
        on = (v > b - .8) & (src["m"] > 0) & (np.arange(c.w) >= x0) & (np.arange(c.w) < (x1 or c.w)) & (v > low)
        if far is not None: on &= ~np.roll(far[s], sh)                   # 远处的小窗不印，印出来是一排点
        seam = (c.m[t] == M["copper"]) | (b < np.median(b) - .9); on &= ~seam
        if i % 7 == 6: on &= v > 6.4                                     # 隔几行一道浅浅的水平断口，只有最亮的穿过去
        e = np.flatnonzero(np.diff(np.concatenate(([0], on.astype(int), [0]))))
        for a, z in zip(e[::2], e[1::2]):
            if z - a < 4: on[a:z] = False                               # 太碎的不要
        for n in "mrg": getattr(c, n)[t][on] = src[n][on]
        c.l[t][on] = np.maximum(v[on], b[on] - .5)

from PIL import Image as _I, ImageDraw as _D, ImageFont as _F
from pathlib import Path as _P
FONT = _P(__file__).resolve().parents[3] / "fonts/PixelFont.ttf"
def text(c, s, x, y, m="gold", l=8.4, size=12, gap=2):
    """铜字：受光面一层，右下一格暗的厚度。x 是正中"""
    f = _F.truetype(str(FONT), size); w = [int(f.getlength(q)) for q in s]; X = round(x - (sum(w) + gap * (len(s) - 1)) / 2)
    for q, k in zip(s, w):
        im = _I.new("1", (c.w, c.h)); d = _D.Draw(im); d.fontmode = "1"; d.text((X, y), q, fill=1, font=f); a = np.array(im)
        if q == "I" and size == 12:                                       # 这个字库里小号的 I 缺左边一角，补成左右一样
            r0, x0 = np.nonzero(a.any(1))[0][0], np.nonzero(a.any(0))[0][0]; a[:] = False; a[r0:r0 + 7, x0:x0 + 2] = True; a[[r0, r0 + 6], x0 - 1:x0 + 3] = True
        b = np.roll(a, (1, 1), (0, 1)); c.shade(b & ~a, -2.4); c.put(a, m, l); X += k + gap

def boughs(c, x, y, R, n=60, seed=0, a0=3.3, a1=6.2, light=(1, -1), l=1.0):
    """贴着镜头的一丛叶子：一片片尖叶，朝光的几片镶一道边"""
    r = rng(seed, x, y); c.oval(x, y, R * .86, R * .84, "leaf", .5); q = math.hypot(*light); lx, ly = light[0] / q, light[1] / q; L_ = []
    for i in range(n): a = r.uniform(a0, a1); d = R * math.sqrt(r.uniform(.05, 1)); L_.append((d, x + math.cos(a) * d, y + math.sin(a) * d, a + r.uniform(-.8, .8), r.uniform(12, 21)))
    for d, u, v, a, s in sorted(L_, reverse=True):
        ax, ay = math.cos(a), math.sin(a); w = s * .34; f = ax * lx + ay * ly; k = l + (d / R) * 1.2 + f * .7; tip = (u + ax * s, v + ay * s); m = (u + ax * s * .45, v + ay * s * .45); A = (m[0] - ay * w, m[1] + ax * w); B = (m[0] + ay * w, m[1] - ax * w)
        if (A[0] - B[0]) * lx + (A[1] - B[1]) * ly < 0: A, B = B, A
        c.poly([(u, v), A, tip, B], "leaf", k); c.poly([(u, v), A, tip], "leaf", k + 1.1)
        if d > R * .72 and f > .1: c.line([A, tip], "leaf", k + 3.2, 1, 0, .4)

def hedge(c, x0, x1, top, seed=0, light=1, lamp=None):
    """贴着镜头的一排矮树篱：顶上修平、两头修圆，深色。叶子一簇簇叠上去，越靠顶越亮；只有靠近街灯 lamp 的那段顶边接到暖光"""
    GW = c.w; r = rng(seed, 21); R = 11; X = np.arange(GW); e = np.full(GW, 999.); lamp = lamp if lamp is not None else (x1 if light > 0 else x0)
    for x in range(max(0, x0), min(GW, x1)): d = min(x - x0, x1 - 1 - x); e[x] = top + (R - math.sqrt(max(0, R * R - (R - d) ** 2)) if d < R else 0)
    for x in range(max(0, x0 + 6), min(GW, x1 - 4), 1):                    # 顶边冒出来的几片叶尖
        if r.random() < .2: q = int(r.integers(1, 3)); e[x:x + q + 1] = np.minimum(e[x:x + q + 1], e[x] - r.integers(1, 3))
    a = yy >= e[None]; c.put(a, "hedge", 0 + (yy < e[None] + 26)); L_ = []
    for row in range(int((c.h + 2 - top) / 3.2)):                               # 一排排叶簇，像瓦一样上压下
        x = x0 + r.uniform(0, 6)
        while x < x1: L_.append((top + 2 + row * 3.2 + r.uniform(-1.2, 1.2), x)); x += r.uniform(4.5, 8)
    for Y, x in sorted(L_, reverse=True):
        j = int(np.clip(x, 0, c.w - 1)); d = max(0, Y - e[j]) if e[j] < 900 else 9; w = r.uniform(3, 4.6); k = np.clip(1.15 - abs(x - lamp) / (x1 - x0) * 1.05, 0, 1); v = np.clip(2.7 - d / 14 + r.uniform(-.9, .9), 1, 3); s = c.area([(x - w, Y + 1), (x - w * .4, Y - w * .5), (x + w * .5, Y - w * .5), (x + w, Y + 1), (x + w * .3, Y + w * .7), (x - w * .4, Y + w * .6)]) & a
        c.put(s, "hedge", max(0, v - 1)); u = s & np.roll(s, -2, 0); c.put(u, "hedge", v)
        if d < 5 and r.random() < .35 + .6 * k: c.put(s & ~np.roll(s, 1, 0), "hedge", 3 + k * (3.2 - d * .4))
def rag_edge(r, w=6, GW=480):
    o = np.zeros(GW); x = 0
    while x < GW: q = int(r.integers(w // 2 + 1, w * 2)); o[x:x + q] = r.uniform(-1, 1); x += q
    return o
def rosy(c, x0, y0, x1, y1, thr=5, l=6):
    """朝着天光的棱：被城市的粉红光擦亮一道"""
    a = c.box(x0, y0, x1, y1) & (c.m == M["stone"]) & (c.l > thr); c.m[a] = M["night"]; c.l[a] = l; c.r[a] = c.g[a] = 0
def wetglow(c, x0, x1, y, y1, seed=0):
    """湿地面上铺开的粉金天光：几道拉长的细水光，中间亮、两头收尖，越近越稀"""
    r = rng(seed, 5); t = y + 4
    while t < y1:
        u = (t - y) / (y1 - y); w = (x1 - x0) * r.uniform(.4, .8) * (1 - .35 * u); x = r.uniform(x0, max(x0 + 1, x1 - w)); s = c.m == M["stone"]
        T = int(t); X = int(x); W = int(w); line = lambda q0, q1, dy, l: c.put(c.box(X + int(W * q0), T + dy, X + int(W * q1), T + dy + 1) & s, "night", l)
        line(0, 1, 0, 4); line(.18, .7, 1, 4 if u < .6 else 3); line(.3, .8, 0, 6 - u)
        t += r.uniform(6, 10)
def gild(c, x0, y0, x1, y1, thr=6.4, d=-.6, m="gold", side=1):
    """朝着金楼的那一面：只把亮的棱换成金色，石头的大面不动，不会混成灰。side：金楼在右 1、在左 -1；离得越远要越亮的棱才接得到"""
    k = np.clip((x1 - xx) / (x1 - x0) if side > 0 else (xx - x0) / (x1 - x0), 0, 1); a = c.box(x0, y0, x1, y1) & (c.m == M["stone"]) & (c.l > thr + k * 2.6); c.m[a] = M[m]; c.l[a] += d; c.r[a] = 0

def glassway(c, x0, x1, y, h=78, bay=44, l=5.2, tail=(1, 1)):
    """玻璃连廊：铜肋、顶上一道玻璃天窗、玻璃上斜着的反光；底下是淡蓝石的拱身，镶金线"""
    t = y - h; W = x1 - x0
    for x in range(int(x0) + bay // 2, int(x1), bay): c.rect(x, t + 8, x + 2, y, "copper", 3)                       # 背后那一排肋
    c.rect(x0, y - 22, x1, y - 21, "copper", 3.4); g = c.box(x0, t + 6, x1, y); s = (xx - x0) + (yy - t) * .6; c.shade(g, .35)
    for p, w, d in ((8, 13, 1.2), (26, 3, 1), (84, 7, .9)): c.shade(g & ((s - p) % 132 < w), d)
    c.poly([(x0, t + 6), (x1, t + 6), (x1, t - 4), (x0, t - 4)], "glass", 4.6); c.shade(c.box(x0, t - 4, x1, t + 6) & ((xx - x0 + yy * 1.4) % 88 < 22), 2.2); c.shade(c.box(x0, t - 4, x1, t + 1), .9)
    for x in range(int(x0), int(x1), bay // 2): c.rect(x, t - 4, x + 1, t + 6, "copper", 6)
    molding(c, x0, x1, t - 8, ((2, 8.4, 2), (3, 5.6, 0)), "copper", cast=0); molding(c, x0, x1, t + 6, ((2, 8, 1), (3, 5, 0), (1, 3, 0)), "copper", cast=2)
    for x in range(int(x0), int(x1) + 1, bay):
        ends = (x <= x0, x + bay > x1)
        c.rect(x - 2, t + 6, x + 3, y, "copper", 5); c.rect(x - 2, t + 6, x - 1, y, "copper", 8.4); c.rect(x + 1, t + 6, x + 3, y, "copper", 3)
        for q in [q for q, e in zip((-1, 1), ends) if not e]: c.line([(x + q * 2, t + 26), (x + q * 4, t + 17), (x + q * 13, t + 12)], "copper", 7 if q < 0 else 5, 2)
        c.rect(x - 4, y - 7, x + 5, y, "copper", 5.6); c.rect(x - 4, y - 7, x + 5, y - 6, "copper", 8.8)
    c.rect(x0, y - 20, x1, y - 18, "copper", 5.6); c.rect(x0, y - 20, x1, y - 19, "copper", 9)
    z = molding(c, x0, x1, y, ((2, 8.6, 2), (4, 5.4, 1), (2, 7, 2)), cast=0); c.rect(x0, y + 4, x1, y + 5, "gold", 7.4)
    pts = [(x, z + 7 + 34 * abs((x - x0) / W * 2 - 1) ** 2.4 * tail[int(x > (x0 + x1) / 2)]) for x in np.linspace(x0, x1, 40)]; a = c.area([(x1, z), (x0, z)] + pts); d = yy - z; v = 4.6 - d * .04; c.put(a, "stone", v); c.shade(a & (d < 4), -1.6)
    for x in range(int(x0) + bay // 2, int(x1), bay): c.shade(a & (np.abs(xx - x) < 1), -1.5); c.shade(a & (xx == x + 1), .9)
    s = (xx - x0) + d * 1.2; c.shade(a & (s % 118 < 17), 1.2); c.shade(a & ((s - 22) % 118 < 4), .9); c.line(pts, "gold", 5.4, 3); c.line([(x, q - 1) for x, q in pts], "gold", 8, 1)
