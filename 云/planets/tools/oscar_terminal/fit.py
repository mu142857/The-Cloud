"""整层里新添的家什和里屋。画法、料子都是前几轮的：石头走 walls.py，木头铜件走 stuff.py。每样都落在实处：挂着的有钉子，立着的有脚。"""
import math, numpy as np
from .stuff import *
from .walls import column, face, band, jamb, grain, dado, sconce
from .things import bag, hose
from . import walls as V
def pier(c, x0, x1, y0, y1, l=3, seed=0, base=14, bands=()):
    """墙头的石墩：正面一块，底下一块脚，影子落在旁边的墙上"""
    c.shade(c.box(x0 - 5, y0, x1 + 5, y1) & ~c.box(x0, y0, x1, y1), -.7); jamb(c, x0, y0, x1, y1, l, seed, 3)
    if base: jamb(c, x0 - 3, y1 - base, x1 + 3, y1, l + .3, seed + 1, 2); c.shade(c.box(x0, y1 - base - 2, x1, y1 - base), -.7)
    for y in bands: hbar(c, x0 - 2, x1 + 2, y, 4, 4.4); c.shade(c.box(x0, y + 4, x1, y + 6), -.8)
def words3(c, t, x, y, m="bone", l=6.4, dy=13, gaps=(3, 0, 0), deep=-1.6):
    for i, s in enumerate(t): words(c, s, x, y + i * dy + (i > 0) * 1, m, l - (i > 0) * .8, 12, gaps[i], .5, "m", deep)
def plate(c, x0, y0, x1, y1, rods=None):
    """搪瓷牌子：绿底，铜边。rods：从第几行吊下来"""
    if rods is not None: [(vbar(c, x, rods, y0 + 2, 2, 3.4, "iron"), c.rect(x - 1, y0 - 2, x + 3, y0 + 2, "brass", 4.6)) for x in (x0 + 10, x1 - 12)]
    c.shade(c.box(x0 + 2, y1, x1 + 2, y1 + 4), -.9); c.rect(x0, y0, x1, y1, "stone", 2.0); rough(c, c.box(x0, y0, x1, y1), .5, 24, 7, x0); bevel(c, x0, y0, x1, y1, 2, False); c.rect(x0, y0, x1, y0 + 1, "brass", 5); c.rect(x0, y1 - 1, x1, y1, "brass", 3)
def clock(c, x, y, r=15, t=(10, 9)):
    """站里的钟。螺丝钉在墙上的托臂"""
    c.shade(c.disc(x + 3, y + 3, r + 2, r + 2) & ~c.disc(x, y, r + 2, r + 2), -1); c.round(c.disc(x + .5, y + .5, r + 2, r + 2), "brass", 4, 3); c.put(c.disc(x + .5, y + .5, r - 1, r - 1), "bone", 5.4, .6); c.shade(c.disc(x + .5, y + .5, r - 1, r - 1) & ~c.disc(x + 1.5, y + 2, r - 1.4, r - 1.4), -1.4)
    for i in range(4): a = i * math.pi / 2; X, Y = round(x + math.sin(a) * (r - 4)), round(y - math.cos(a) * (r - 4)); c.rect(X, Y, X + 1 + (i % 2), Y + 1 + (i % 2 == 0), "iron", 1.4)
    for h, n in ((t[0] / 12, r * .45), (t[1] / 60, r * .68)): a = h * math.tau; c.line([(x, y), (x + math.sin(a) * n, y - math.cos(a) * n)], "iron", 1, 1 + (n < r * .5))
def curtain(c, x0, x1, y0, y1, m="teal", l=3.2, seed=0, wide=1.0, glow=None):
    """布帘：褶子有宽有窄，上头收在铜环里，下摆不齐。glow：帘子后头有灯"""
    r = rng(seed, x0); hem = np.round(noise(3, c.w, 9, 9, seed)[1] * 2.4).astype(int); b = c.box(x0, y0, x1, y1 + 4) & (c.Y < y1 + hem[None]); c.put(b, m, l); x = x0; E = []
    while x < x1:
        w = int(r.integers(5, 13) * wide); u = np.clip((c.X - x) / w, 0, 1); q = b & (c.X >= x) & (c.X < x + w); lean = np.round(noise(c.h, 3, 9, 40, seed + x)[:, 1] * 1.6)[:, None]; u = np.clip((c.X - x + lean) / w, 0, 1); c.nx[q] = (np.sin(u * math.pi * 2 - 1.57) * .1 + (u - .5) * 1.5)[q] * .9; c.l[q] += (np.where(u < .22, -1.1, np.where(u > .8, -.7, .35)))[q]; E.append(x); x += w
    n = noise(c.h, c.w, 7, 30, seed + 5); c.l[b] += (np.round(n * 2) / 2 * .5)[b]; c.l[b & (c.Y > y1 - 5)] -= .5; c.shade(np.roll(b, 3, 1) & ~b, -.8)
    if glow:
        gx, gy, R = glow; d = np.hypot((c.X - gx) * .8, (c.Y - gy) * .9) + noise(c.h, c.w, 6, 30, seed + 8) * 9 + noise(c.h, c.w, 17, 13, seed + 9) * 7; v = np.clip(1.1 - d / R, 0, 1); who = c.disc(gx - 17, gy + 6, 7, 8) | c.blob([(gx - 30, y1), (gx - 27, gy + 15), (gx - 17, gy + 12), (gx - 8, gy + 17), (gx - 4, y1)]) | c.area([(gx - 9, gy + 10), (gx + 5, gy + 4), (gx + 7, gy + 14), (gx - 7, gy + 20)]); v = np.where(who, v * .25, v); v = np.round(v * 5) / 5; c.l[b] += (v * 2.0)[b]; c.a[b] = np.maximum(c.a, v * .42)[b]
    hbar(c, x0 - 4, x1 + 4, y0 - 3, 3, 4.6); [c.rect(X + 2, y0 - 2, X + 4, y0 + 2, "brass", 5.2) for X in E]
    for X in (x0 - 5, x1 + 2): c.round(c.box(X, y0 - 4, X + 4, y0 + 1), "brass", 4.8, 1)
def sleeper(c, a, b, y, m, face_="hide", flip=False, seed=0):
    """铺上睡着的一位：枕头、脑袋、毯子鼓起来的一条"""
    o = K(b - a, 40); u, Y = 8, 34; o.round(o.blob([(u, Y), (u + 1, Y - 9), (u + 13, Y - 10), (u + 15, Y)]), "bone", 5.4, 3); w = b - a - 14; q = o.blob([(u + 12, Y), (u + 14, Y - 13), (u + 32, Y - 19), (u + w * .6, Y - 14), (u + w * .8, Y - 11), (u + w, Y)]) & o.box(0, 0, o.w, Y); o.round(q, m, 3.4, 5)
    [o.shade(o.path([(u + v, Y - 14), (u + v + 6, Y)], 2) & q, -1) for v in (24, 40 + seed % 5, 58)]; o.round(o.disc(u + 10, Y - 12, 7, 6), face_, 4.6, 3); o.line([(u + 5, Y - 12), (u + 8, Y - 11)], "wood", 1)
    if flip: o.flip()
    c.over(o, a, y - 34)
def berth(c, a, b, fl, who=(("red", "hide"), ("teal", "gill")), top=108, flip=False):
    """两层铺：立柱、铺板、板底下的影子"""
    wood(c, a, fl - top, b, fl, 1.7, a, "leather"); [c.shade(c.box(v, fl - top, v + 1, fl), -.7) for v in (a + 27, a + 49, a + 74)]; c.shade(c.box(a, fl - top, b, fl - top + 9), -.7)
    for i, (y, w) in enumerate(zip((fl - 16, fl - 66), who)):
        c.shade(c.box(a, y - 5, b, y), .7); w and sleeper(c, a + 2, b - 4, y, *w, flip=flip ^ (i == 1 and a % 2), seed=a); not w and c.round(c.blob([(a + 9, y), (a + 10, y - 8), (a + 26, y - 9), (a + 29, y)]), "bone", 5, 3)
        wood(c, a, y, b, y + 6, 4, y, "wood", False); c.ny[y, a:b] = -1; c.shade(c.box(a, y + 6, b, y + 12), -1.2)
    for v in (a, b - 5): vbar(c, v, fl - top - 2, fl, 5, 3.4, "leather"); c.round(c.box(v - 1, fl - top - 6, v + 6, fl - top), "wood", 4.4, 2)
def rope(c, xs, fl, h=34, m="red", l=3.6, r=1.9):
    """排队的绳子：铜柱有底座有圆头，绳子中间坠下来，两头扣在柱头上的铜钩里"""
    for a, b in zip(xs, xs[1:]): d = (b - a) * .24; q = c.round(c.tube([(a, fl - h + 6), (a + (b - a) * .22, fl - h + 6 + d * .78), ((a + b) / 2, fl - h + 6 + d), (b - (b - a) * .22, fl - h + 6 + d * .78), (b, fl - h + 6)], r, r, 24), m, l, 2, 1, False)
    for x in xs: c.round(c.disc(x + .5, fl - 1, 9, 3) & (c.Y < fl), "brass", 3.4, 2); vbar(c, x - 1, fl - h, fl - 3, 3, 3.8); c.round(c.disc(x + .5, fl - h - 2, 3.6, 3.6), "brass", 5, 2); c.rect(x - 3, fl - h + 4, x + 4, fl - h + 8, "brass", 4.6); c.shade(c.box(x + 9, fl - 2, x + 15, fl), -.8)
def shutter(c, x0, y0, x1, y1, seed=0, down=1.0):
    """收了摊的卷帘：旧木条，底下一根铜杆，拉到哪算哪；没盖住的地方是黑的里屋"""
    e = round(y0 + (y1 - y0) * down); c.rect(x0, y0, x1, y1, "wood", .8); r = rng(seed, x0); y = y0; i = 0
    while y < e - 3: h = min(int(r.integers(6, 9)), e - 3 - y); wood(c, x0, y, x1, y + h, 2.6 + r.normal(0, .16), seed + i, "wood", False); c.shade(c.box(x0, y, x1, y + 1), .5); c.shade(c.box(x0, y + h - 1, x1, y + h), -.8); y += h; i += 1
    hbar(c, x0, x1, e - 3, 3, 4); c.round(c.box((x0 + x1) // 2 - 5, e - 4, (x0 + x1) // 2 + 5, e + 1), "brass", 4.6, 1); c.shade(c.box(x0, y0, x1, y0 + 4), -.9); c.shade(c.box(x0, e, x1, e + 5), -.5)
def frame(c, x0, y0, x1, y1, l=3.8):
    """窗口的铜框"""
    for a, b, d, e in ((x0 - 4, y0 - 4, x1 + 4, y0), (x0 - 4, y1, x1 + 4, y1 + 2), (x0 - 4, y0, x0, y1), (x1, y0, x1 + 4, y1)): c.rect(a, b, d, e, "brass", l)
    c.ny[y0 - 4, x0 - 4:x1 + 4] = -1; c.nx[y0 - 3:y1, x0 - 4] = -.9; c.l[y0:y1, x0 - 1] -= 1; c.l[y0:y1, x1 + 3] -= 1; c.l[y0 - 1, x0:x1] -= 1
def mail(c, x0, x1, y, drops, m="brass", hide=None):
    """气送管：两根铜管顺着墙走，隔一段一只托架钉在墙上，每个窗口拐下来一根"""
    c.shade(c.box(x0, y + 3, x1, y + 23), -.5)
    for x, y1, k in drops:
        vbar(c, x, y + 6 + k * 11, y1, 5, 3.9); c.rect(x - 2, y1 - 6, x + 7, y1, m, 4.6); bevel(c, x - 2, y1 - 6, x + 7, y1, 1, False)
    for i in range(2): hbar(c, x0, x1, y + i * 11, 6, 4.0 - i * .3); c.cx[y + i * 11:y + i * 11 + 6, x0:x1] = c.X[y + i * 11:y + i * 11 + 6, x0:x1]
    for x, _, k in drops: c.round(c.box(x - 3, y - 1 + k * 11, x + 8, y + 8 + k * 11), m, 4.8, 2)      # 三通：管子从这只铜盒子里拐下来
    r = rng(x0, 8); x = x0 + 26
    while x < x1 - 20:
        if not (hide and hide[0] < x < hide[1]): c.rect(x, y - 3, x + 5, y + 20, "iron", 2.8); bevel(c, x, y - 3, x + 5, y + 20, 1, False); [c.rect(x + 2, v, x + 3, v + 1, "iron", 5) for v in (y - 2, y + 18)]      # hide：牌子盖着的那一段不钉托架，免得从牌子底下露个头
        x += int(r.integers(70, 128))
def paper(c, x, y):
    """柜员在看报：只看得见帽子和两只手"""
    c.round(c.blob([(x - 11, y - 27), (x - 9, y - 35), (x + 9, y - 35), (x + 11, y - 27)]), "olive", 3.6, 3); c.rect(x - 11, y - 28, x + 12, y - 26, "brass", 4.6)
    for s in (-1, 1):
        b = c.area([(x, y - 27), (x + s * 21, y - 30), (x + s * 22, y - 1), (x, y + 2)]); c.put(b, "bone", 5.2 - (s > 0) * .9, .8); c.nx[b] = -s * .4
        c.rect(*sorted((x + s * 4, x + s * 17))[:1], y - 24, sorted((x + s * 4, x + s * 17))[1], y - 21, "cloth", 2.6, .4); c.rect(*sorted((x + s * 4, x + s * 10))[:1], y - 18, sorted((x + s * 4, x + s * 10))[1], y - 9, "cloth", 3.6 + (s > 0) * .4, .4); c.shade(c.box(*(lambda q: (q[0], y - 18, q[1], y - 5))(sorted((x + s * 12, x + s * 17)))), -.7)
        c.round(c.disc(x + s * 21, y - 13, 3, 4), "gill", 4.6, 2)
    c.shade(c.box(x, y - 27, x + 1, y + 2), -1.2)
def mapboard(c, x0, y0, x1, y1):
    """线路图：木框、玻璃底下一张旧图。四个站、六段线，照 scripts/oscar_metro/panel.gd 的 NODES 和 WAYS 缩小，斜角还是四十五度；不写字，红圈是这一站（折跃站）"""
    c.shade(c.box(x0 + 3, y1, x1 + 5, y1 + 5), -1); wood(c, x0 - 5, y0 - 5, x1 + 5, y1 + 5, 3.6, x0, "leather", False); bevel(c, x0 - 5, y0 - 5, x1 + 5, y1 + 5, 3, False); b = c.box(x0, y0, x1, y1); c.put(b, "bone", 5.2, .8); rough(c, b, .8, 19, 12, 5); m = (x0 + x1) // 2; at_ = lambda dx, y: (m + dx, y0 + y)
    T, C, S_, W_ = (0, 10), (0, 29), (-30, 49), (30, 49)                  # 折跃站、金融街、探监区、法务街
    ways = [(T, C), (S_, W_)] + [[(k * u, v) for u, v in p] for k in (-1, 1) for p in ((T, (38, 10), (43, 15), (43, 44), (38, 49), (30, 49)), (C, (24, 29), (30, 35), (30, 49)))]
    for p in ways: z = c.path([at_(*q) for q in p], 2); c.put(z & b, "teal", 3.2, .5)
    for q in (C, S_, W_): X, Y_ = at_(*q); c.put(c.disc(X + .5, Y_ + .5, 4, 4) & b, "iron", 1, .3); c.put(c.disc(X + .5, Y_ + .5, 2.4, 2.4) & b, "bone", 7, .3)
    X, Y_ = at_(*T); c.put(c.disc(X + .5, Y_ + .5, 5.4, 5.4), "red", 4.6, .3); c.put(c.disc(X + .5, Y_ + .5, 2.8, 2.8), "bone", 7, .3); g = b & (((c.X + c.Y * .8) % 61) < 7); c.shade(g, .7); c.shade(c.box(x0, y0, x1, y0 + 2), -1.6); c.shade(c.box(x0, y0, x0 + 2, y1), -1)
def ticketbox(c, a, fl):
    """售票机，和栅门外那台是一台"""
    c.shade(c.box(a + 36, fl - 70, a + 42, fl), -.9); c.round(c.box(a, fl - 74, a + 36, fl), "stone", 4.2, 4); rough(c, c.box(a + 2, fl - 70, a + 34, fl - 4), .5, 9, 14, 3, "stone"); c.rect(a - 1, fl - 5, a + 37, fl, "iron", 2.6); c.rect(a, fl - 74, a + 36, fl - 71, "brass", 5); c.rect(a + 5, fl - 64, a + 31, fl - 46, "iron", 1.2); c.rect(a + 7, fl - 62, a + 29, fl - 48, "warp", 5.6, 0); [c.rect(a + 7, fl - 59 + i * 4, a + 29 - i * 5, fl - 58 + i * 4, "iron", 1, 0) for i in range(3)]; c.rect(a + 8, fl - 40, a + 28, fl - 37, "iron", .8); c.rect(a + 11, fl - 38, a + 20, fl - 32, "bone", 6.4); [c.rect(a + 8 + i * 7, fl - 26, a + 12 + i * 7, fl - 22, "brass", 5.4) for i in range(3)]
def turnstile(c, x, fl):
    """进站的转杆：一只铁墩子，三根铜臂，一根横着拦路"""
    c.shade(c.box(x + 13, fl - 30, x + 18, fl), -.8); c.round(c.box(x, fl - 38, x + 13, fl), "stone", 3.8, 4); c.rect(x - 1, fl - 41, x + 14, fl - 37, "brass", 5); c.ny[fl - 41, x - 1:x + 14] = -1; c.rect(x - 1, fl - 4, x + 14, fl, "iron", 2.8); hbar(c, x + 11, x + 38, fl - 28, 3, 4.6); c.round(c.box(x + 36, fl - 29, x + 40, fl - 24), "brass", 5.4, 1); c.round(c.disc(x + 12, fl - 26, 5, 5), "brass", 4, 2); q = c.path([(x + 12, fl - 24), (x + 20, fl - 9)], 3); c.put(q, "brass", 3.4); c.rect(x + 4, fl - 34, x + 9, fl - 32, "iron", .8)
def pillows(c, x0, x1, fl, top=104):
    """寄存的枕头：一架子格子，方的圆的长的都有，系着小牌。底下一截小柜台，一只铃"""
    y0 = fl - top; c.shade(c.box(x1, y0 + 4, x1 + 6, fl), -.9); c.rect(x0, y0, x1, fl, "wood", 1.3); r = rng(x0, 3); rows = ((0, 30, (38, 30, 44)), (33, 25, (28, 48, 36)), (61, 43, (50, 34, 28))); k = 0
    for a, h, ws in rows:
        s = (x1 - x0) / sum(ws); x = x0
        for w in ws:
            w = round(w * s); w = min(w, x1 - x); y = y0 + a + h - 2; c.shade(c.box(x, y0 + a, x + w, y0 + a + 6), -.8)
            for i in range(1 + (h > 28)):
                W_ = min(w - 8, int(r.integers(20, 34))); H_ = int(r.integers(8, 12)); X = x + 4 + int(r.integers(0, max(1, w - 8 - W_ + 1))); m = ("bone", "wool", "teal", "cloth", "red", "ochre", "plum")[(k * 3 + i) % 7]; b = c.blob([(X, y - 1), (X - 1, y - H_ * .6), (X + 2, y - H_), (X + W_ * .5, y - H_ - 1), (X + W_ - 2, y - H_), (X + W_ + 1, y - H_ * .5), (X + W_, y - 1), (X + W_ * .5, y)]); c.round(b, m, 4.4 - i * .3, 4); c.shade(c.path([(X + 4, y - H_ + 3), (X + W_ * .4, y - H_ * .5)]) & b, -.8)
                if i == 0: c.rect(X + W_ - 7, y - H_ + 4, X + W_ - 3, y - H_ + 8, "bone", 6.6); c.line([(X + W_ - 5, y - H_ + 1), (X + W_ - 5, y - H_ + 4)], "wood", 1)
                y -= H_ - 1
            k += 1; x += w; x < x1 - 3 and (c.rect(x - 2, y0 + a, x + 1, y0 + a + h, "wood", 3.6))
        c.rect(x0 - 2, y0 + a + h - 1, x1 + 2, y0 + a + h + 2, "wood", 4.4); c.ny[y0 + a + h - 1, x0 - 2:x1 + 2] = -1; c.shade(c.box(x0, y0 + a + h + 2, x1, y0 + a + h + 5), -1)
    for x in (x0 - 3, x1 - 1): vbar(c, x, y0 - 2, fl, 4, 3.6, "wood")
    wood(c, x0 - 5, y0 - 5, x1 + 5, y0, 4.8, 4, "wood", False); c.ny[y0 - 5, x0 - 5:x1 + 5] = -1
def bell_(c, x, y): c.round(c.disc(x + .5, y - 1, 5, 5) & (c.Y < y), "brass", 5, 2); c.rect(x, y - 8, x + 2, y - 6, "brass", 6.6); c.rect(x - 6, y - 1, x + 7, y, "iron", 2)
def rolled(c, x, y, r, m, l, seed=0):
    """一卷铺盖，头冲着我们：一圈圈卷进去，外头勒一道带子"""
    b = c.round(c.disc(x + .5, y - r + .5, r, r), m, l, 3)
    for i, k in enumerate((.68, .36)): q = c.disc(x + .5 + (i % 2) * .6, y - r + .5, r * k, r * k); c.shade(q & ~c.disc(x + 1 + (i % 2) * .6, y - r + 1.1, r * k - 1, r * k - 1), -1.3)
    c.shade(b & (c.Y > y - 2), -.6)
def folded(c, x, y, w, m, l, h=8):
    """叠了三折的毯子：折口圆的，侧面露着两道缝，边上一条镶边"""
    b = c.round(c.blob([(x, y - 1), (x - 1, y - h * .5), (x + 1, y - h + 1), (x + w * .5, y - h - (w % 2)), (x + w - 1, y - h + 1), (x + w, y - h * .5), (x + w - 2, y)]), m, l, 3); e = c.box(x + 2, y - h * .62, x + w * .7, y - h * .62 + 1) & b; c.shade(e, -.9); c.shade(c.box(x + 2, y - h * .3, x + w * .82, y - h * .3 + 1) & b, -.9); q = c.box(x + w * .22, y - h, x + w * .22 + 4, y) & b; c.shade(q, 1.1)
def loft(c, x0, x1, y, seed=0):
    """廊顶上那层：一根大横梁，梁上堆着铺盖卷、毯子、箱子，后头是暗的木板。比底下的人暗，不抢"""
    wood(c, x0, 0, x1, y, 1.0, seed + 40, "leather"); r = rng(seed, 5); x = x0 + 14; k = 0; M_ = ("teal", "wool", "red", "olive", "bone", "plum", "ochre")
    while x < x1:
        v = int(r.integers(70, 120)); c.shade(c.box(x, 0, x + 1, y), -.8); x += v
    x = x0 + 16
    while x < x1 - 44:
        t = r.random(); w = int(r.integers(30, 44))
        if t < .4:
            n = 2 + int(r.integers(0, 2)); q = [(x + 8 + i * 15 + i % 2, y, 8 - (i + k) % 2) for i in range(n)]; [rolled(c, a, b, z, M_[(k + i * 3) % 7], 3.3, k + i) for i, (a, b, z) in enumerate(q)]; r.random() < .75 and rolled(c, x + 16, y - 13, 7, M_[(k + 4) % 7], 3.4, k + 9); w = n * 15 + 3
        elif t < .62: bag(c, x + w / 2, y - 10, w, 19, 0, ("leather", "rust", "cloth")[k % 3], 3.2, k, "箱"); (k % 2) and folded(c, x + 4, y - 19, w - 10, M_[k % 7], 3.4)
        elif t < .88: [folded(c, x + (i * 5) % 4, y - i * 8, w - (i * 7) % 6, M_[(k * 2 + i * 3) % 7], 3.3) for i in range(2 + k % 2)]
        x += w + int(r.integers(4, 10)) + (44 if t > .8 else 0); k += 1
    wood(c, x0, y, x1, y + 14, 3.6, seed, "leather", False); bevel(c, x0, y, x1, y + 14, 3, False); c.shade(c.box(x0, y + 14, x1, y + 22), -.8); c.shade(c.box(x0, y + 14, x1, y + 17), -.6)
def bracket(c, x, y, s):
    """梁底下的木托：一头顶着柱子，一头顶着梁"""
    for i in range(16): w = 16 - i; a, b = sorted((x, x + s * w)); c.rect(a, y + i, b, y + i + 1, "leather", 3.4 - i * .05); e = x + s * w - (s > 0); c.rect(e, y + i, e + 1, y + i + 1, "leather", 4.6 if s < 0 else 2.2)
# ---- 里屋（倍率 .40，隔着窗口、门洞看见）----
def office(w=300, h=110):
    """票务室：一格格票，一盏吊灯，一摞摞没人领的回程票。整间暖"""
    c = K(w, h); c.rect(0, 0, w, h, "lamp", 4.6, .3); c.l += noise(h, w, 11, 34, 5) * .8 + noise(h, w, 40, 16, 6) * .7; r = rng(7); x = 2
    while x < w - 30:
        n = int(r.integers(38, 58)); t = int(r.integers(6, 30)); c.rect(x, t, x + n, h, "wood", 4.4, .4); y = t + 4
        while y < h - 10:
            q = int(r.integers(12, 19)); c.rect(x + 3, y, x + n - 3, y + q - 2, "wood", 2.6, .3); c.rect(x + 3, y, x + n - 3, y + 2, "wood", 1.8, .3); u = x + 4
            while u < x + n - 7: v = int(r.integers(4, 10)); z = int(r.integers(q - 9, q - 4)); r.random() < .82 and c.rect(u, y + q - 2 - z, min(u + v, x + n - 4), y + q - 2, ("bone", "ochre", "leather", "bone", "red", "bone")[int(r.integers(0, 6))], 5.4 - r.random() * 1.6, .25); u += v + (r.random() < .3) * 4
            c.rect(x + 2, y + q - 2, x + n - 2, y + q, "wood", 5.2, .4); y += q
        c.rect(x, t, x + 2, h, "wood", 5, .4); c.rect(x - 1, t - 2, x + n + 1, t + 1, "wood", 5.8, .4); x += n + int(r.integers(6, 22))
    for x in (w // 2 + 4, w // 2 - 96, w // 2 + 108): c.rect(x, 0, x + 1, 14, "iron", 2, 0); c.put(c.area([(x - 3, 14), (x + 4, 14), (x + 11, 22), (x - 10, 22)]), "stone", 3, 0); c.rect(x - 6, 22, x + 7, 25, "lamp", 11, 0)
    c.a[:] = np.maximum(c.a, .3); return light(c, [Light(w // 2 + 4, 34, 2.6, 80, 30, "a", None, 1, 30)], .5, 1, .5).image()
def sorting(w=420, h=120):
    """分拣间：一条传送带，箱子搁在上头，后头几根柱子、一排货架、两盏灯"""
    c = K(w, h); face(c, 0, 0, w, h, 2.7, 4, w=70, fall=(-.6, .3)); r = rng(3)
    for a, b in ((58, 136), (166, 250), (286, 366)):
        for y in (h - 78, h - 54): c.rect(a, y, b, y + 3, "wood", 3.6); x = a + 6; [(q := int(r.integers(15, 27)), z := int(r.integers(9, 17)), t := int(r.integers(0, 8)), x + q < b - 3 and t < 7 and bag(c, x + q / 2, y - z / 2, q, z, 0, ("cloth", "leather", "olive", "rust", "bone", "teal", "leather")[t], 3, x + y, "箱" if t % 3 else "布", False, False), x := x + q + int(r.integers(1, 5))) for _ in range(5)]
        [c.rect(v, h - 92, v + 3, h, "wood", 3) for v in (a, b - 3)]
    [column(c, x, 0, h, 16, 2.6, cap=False, base=False) for x in (40, 150, 268, 380)]; y = h - 34
    for x, m, k in ((30, "leather", "箱"), (66, "olive", "布"), (118, "red", "箱"), (176, "teal", "箱"), (204, "bone", "卷"), (246, "rust", "箱"), (300, "ochre", "布"), (338, "leather", "箱"), (398, "cloth", "箱")): q = 24 + (x * 7) % 9; bag(c, x, y - 9, q, 17, 0, m, 4.4, x, k)
    hbar(c, 0, w, y, 3, 4.4, "iron"); c.rect(0, y + 3, w, y + 9, "iron", 2.2); hbar(c, 0, w, y + 9, 2, 3.6, "iron"); [vbar(c, x, y + 11, h, 4, 3, "iron") for x in (22, 96, 190, 262, 350)]; L = []
    for x in (110, 214, 318): c.rect(x, 0, x + 1, 12, "iron", 2.4); c.put(c.area([(x - 3, 12), (x + 4, 12), (x + 10, 19), (x - 9, 19)]), "stone", 3); c.rect(x - 5, 19, x + 6, 22, "lamp", 11, 0); L.append(Light(x, 32, 1.3, 40, 26, "a"))
    c.shade(c.m != M["lamp"], -.9); light(c, L, .5, 1.2, .5); V.fine(c); return c.image()
def platform(w=460, h=150):
    """地铁站台，隔着轨道看对面：奶白的墙、绿石柱子、一排暖灯、对面的站台边、黑的轨道沟，近处是这边的站台。车和窗外的图以后从地铁那边接"""
    c = K(w, h); a, b, e = h - 62, h - 50, h - 24; face(c, 0, 0, w, a, 3.0, 5, w=60, fall=(-.8, .2)); band(c, 0, w, a - 24, 5, 3, 6); face(c, 0, a - 14, w, a, 2.4, 7, "marble"); u = c.Y < 34; ar = np.zeros_like(u)
    for x in range(46, w, 92): ar |= c.disc(x, 42, 42, 34)
    c.put(u & ~ar, "marble", 2.6); c.shade(u & ~ar & np.roll(ar, -1, 0), 1.2); c.shade(ar & np.roll(~ar, 3, 0) & u, -.6)
    for x in (92, 276): c.shade(c.box(x + 27, a - 36, x + 67, a - 34), -.9); c.rect(x + 26, a - 48, x + 66, a - 36, "stone", 2); c.rect(x + 26, a - 48, x + 66, a - 47, "brass", 5); c.rect(x + 29, a - 44, x + 63, a - 40, "bone", 5.4)          # 站名牌，字留给地铁那边
    [column(c, x, 0, a, 12, 2.8, cap=False, band=(a - 24,)) for x in (0, 92, 184, 276, 368, 460)]; L = []
    for x in (46, 138, 230, 322, 414): c.rect(x, 8, x + 1, 24, "iron", 2); c.put(c.area([(x - 3, 24), (x + 4, 24), (x + 9, 30), (x - 8, 30)]), "brass", 3.6); c.rect(x - 4, 30, x + 5, 33, "lamp", 11, 0); L.append(Light(x, 40, 1.6, 44, 26, "a"))
    for x in (118, 210, 304): wood(c, x, a - 11, x + 36, a - 8, 4.4, x, "wood", False); [c.rect(x + v, a - 8, x + v + 3, a, "iron", 2.6) for v in (4, 29)]
    c.rect(0, a, w, a + 2, "marble", 5); c.ny[a] = -1; c.rect(0, a + 2, w, a + 4, "ochre", 4.6); face(c, 0, a + 4, w, b, 2.0, 8, "marble"); c.rect(0, b, w, e, "iron", .7); rough(c, c.box(0, b, w, e), .5, 26, 5, 3); hbar(c, 0, w, b + 6, 2, 3.6, "iron"); hbar(c, 0, w, e - 8, 2, 4.6, "iron"); [c.shade(c.box(x, b + 9, x + 9, e - 9), .5) for x in range(6, w, 31)]
    c.rect(0, e, w, e + 3, "ochre", 5); c.ny[e] = -1; c.rect(0, e + 3, w, h, "marble", 2.6); rough(c, c.box(0, e + 3, w, h), .7, 30, 5, 9); light(c, L + [Light(230, e + 10, 1.2, 60, 40, "a", None, 1, 90)], .55, 1.2, .5); V.fine(c); return c.image()
def kiosk(c, x0, x1, y0, fl):
    """收了摊的报亭：木框、卷帘、一截柜台，地上一捆没拆的报纸"""
    c.shade(c.box(x1, y0, x1 + 5, fl), -.8); panel(c, x0, fl - 44, x1, fl, 3, x0, "leather", False); shutter(c, x0 + 4, y0 + 12, x1 - 4, fl - 48, 5, .97); [(wood(c, v, y0 + 8, v + 5, fl - 44, 3.6, v, "leather"), bevel(c, v, y0 + 8, v + 5, fl - 44, 1, False)) for v in (x0, x1 - 5)]
    wood(c, x0 - 5, y0, x1 + 5, y0 + 12, 4, 6, "leather", False); bevel(c, x0 - 5, y0, x1 + 5, y0 + 12, 2, False); wood(c, x0 - 4, fl - 49, x1 + 4, fl - 44, 4.8, 7, "wood", False); c.ny[fl - 49, x0 - 4:x1 + 4] = -1; c.shade(c.box(x0, fl - 44, x1, fl - 40), -.9)
    X = x0 - 26; [c.round(c.box(X + (i * 3) % 2, fl - 4 - i * 4, X + 22 - (i * 5) % 3, fl - i * 4), "bone", 4.6 - (i % 2) * .5, 1, 1, False) for i in range(5)]; c.rect(X + 9, fl - 21, X + 11, fl, "leather", 2.8)
