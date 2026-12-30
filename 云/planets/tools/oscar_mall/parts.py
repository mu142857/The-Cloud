"""零件：檐口、壁柱、窗、门、阳台、管子、灯、棚、台阶、栏杆。都是纯正面，厚度靠上亮下暗和投下来的影子。"""
import math
from .kit import Can, rng, M

def wall(c, x0, y0, x1, y1, m, l, top=0.0, bot=-1.0, seed=0, dens=.2, stain=1.0):
    c.rect(x0, y0, x1, y1, m, l)
    if top or bot: c.fall(x0, y0, x1, y1, top, bot, 4, seed)
    c.grain(x0, y0, x1, y1, .9, (12, 5), dens, seed); r = rng(seed, x0, 13)
    for _ in range(int((x1 - x0) * (y1 - y0) / 7000)):                # 掉了灰皮的地方露出几排砖：一小片，边是参差的
        a, b = int(r.integers(x0, max(x0 + 1, x1 - 30))), int(r.integers(y0, max(y0 + 1, y1 - 20))); n = int(r.integers(2, 6))
        for j in range(n):
            q = a + int(r.integers(0, 9)) + (j % 2) * 5
            for i in range(int(r.integers(1, 5))): e = q + i * 11; (e + 10 < x1 and b + j * 5 + 4 < y1) and (c.shade(e, b + j * 5, e + 10, b + j * 5 + 4, .75 if r.random() < .8 else 1.4), c.shade(e, b + j * 5 + 3, e + 10, b + j * 5 + 4, -.4))
    c.stains(x0, y0, x1, y1, int((x1 - x0) / 16 * stain), seed)

def band(c, x0, x1, y, h, m, l, shadow=5, lip=2):
    """横着凸出来的一道：上沿受光、下沿压暗，再往墙上投一道影子"""
    c.shade(x0 + 2, y + h, x1 + 2, y + h + shadow, -1.1); c.shade(x0 + 2, y + h, x1 - 2, y + h + shadow // 2, -.9)
    c.rect(x0, y, x1, y + h, m, l); c.rect(x0, y, x1, y + 1, m, l + lip)
    if h > 5:
        c.rect(x0, y + h // 2, x1, y + h // 2 + 1, m, l - 1); c.rect(x0, y + h // 2 + 1, x1, y + h // 2 + 2, m, l + .7)
    c.rect(x0, y + h - 1, x1, y + h, m, l - 2)
    c.grain(x0, y + 1, x1, y + h, .7, (12, 3), .2, int(x0 + y))

def pier(c, x, y0, y1, w, m, l, cap=8, base=10, flute=False):
    """壁柱：左边一条亮棱、右边一条暗面，影子落在右边墙上"""
    c.shade(x + w, y0, x + w + 4, y1, -1.2)
    c.rect(x, y0, x + w, y1, m, l); e = max(1, w // 6)
    c.rect(x, y0, x + e, y1, m, l + 1); c.rect(x + w - e * 2, y0, x + w, y1, m, l - 1); c.rect(x + w - e, y0, x + w, y1, m, l - 1.8)
    if flute:
        for i in range(x + e + 2, x + w - e * 2 - 1, 5): c.rect(i, y0 + cap + 3, i + 1, y1 - base - 3, m, l - 1.2); c.rect(i + 1, y0 + cap + 3, i + 2, y1 - base - 3, m, l + .6)
    c.grain(x, y0, x + w, y1, .7, (5, 12), .16, int(x))
    if cap:
        c.rect(x - 2, y0, x + w + 2, y0 + cap, m, l + .4); c.rect(x - 2, y0, x + w + 2, y0 + 1, m, l + 2); c.rect(x - 1, y0 + cap - 1, x + w + 1, y0 + cap, m, l - 2)
        c.rect(x, y0 + cap + 1, x + w, y0 + cap + 2, m, l - 1)
    if base: c.rect(x - 2, y1 - base, x + w + 2, y1, m, l - .4); c.rect(x - 2, y1 - base, x + w + 2, y1 - base + 1, m, l + 1.6)

def glass(c, x, y, w, h, lit=0, seed=0, m="amber", inside=None):
    """窗里：黑着的有一道斜的反光；亮着的分上下两块光，再放点屋里的东西"""
    r = rng(seed, x, y)
    if not lit:
        c.rect(x, y, x + w, y + h, "iron", 1); c.poly([(x, y), (x + w * .55, y), (x + w * .15, y + h - 1), (x, y + h - 1)], "iron", 1.8)
        c.rect(x, y, x + w, y + 2, "iron", 0)
        if r.random() < .4: c.rect(x, y, x + max(2, w // 3), y + h, "cloth", 2)
        return
    c.rect(x, y, x + w, y + h, m, lit, True)
    c.poly([(x, y), (x + w, y), (x + w, y + h * .30), (x, y + h * .42)], m, lit + 1.4, True)
    c.rect(x, y + h - max(2, h // 5), x + w, y + h, m, lit - 1.2, True)
    k = inside or r.choice(["curtain", "blind", "plant", "shelf", "person", "none"])
    dk = lit - 4.5
    if k == "curtain":
        for i in range(0, max(3, w // 4)): c.rect(x + i, y, x + i + 1, y + h - (i % 3), m, dk + 1.6 + (i % 3) * .7, True); c.rect(x + w - i - 1, y, x + w - i, y + h - (i % 3), m, dk + 1 + (i % 3) * .7, True)
    elif k == "blind":
        t = int(h * r.uniform(.35, .7)); c.rect(x, y, x + w, y + t, m, dk + 2, True); c.rect(x, y + t, x + w, y + t + 1, m, dk, True)
        for i in range(4, t, 5): c.rect(x, y + i, x + w, y + i + 1, m, dk + 1.2, True)
    elif k == "plant":
        px = x + int(w * r.uniform(.3, .7)); c.rect(px - 2, y + h - 4, px + 3, y + h, m, dk, True)
        for a, b in [(-4, -9), (0, -12), (4, -8), (-2, -11)]: c.line([(px, y + h - 4), (px + a, y + h + b)], m, dk, 1, True); c.rect(px + a - 1, y + h + b, px + a + 2, y + h + b + 2, m, dk, True)
    elif k == "shelf":
        for j in range(y + h // 3, y + h, max(6, h // 4)):
            c.rect(x, j, x + w, j + 1, m, dk, True); i = x + 1
            while i < x + w - 2: q = int(r.integers(2, 5)); t = int(r.integers(2, 6)); (r.random() < .75) and c.rect(i, j - t, min(i + q, x + w), j, m, dk + r.uniform(0, 2), True); i += q + 1
    elif k == "person":
        px = x + w * r.uniform(.35, .65); a = min(w, h) * .2
        c.oval(px - a, y + h * .30, px + a, y + h * .30 + a * 2, m, dk - .5, True); c.poly([(px - a * 1.9, y + h), (px - a * 1.5, y + h * .62), (px, y + h * .52), (px + a * 1.5, y + h * .62), (px + a * 1.9, y + h)], m, dk - .5, True)

def window(c, x, y, w, h, m, l, lit=0, seed=0, bars=(1, 1), glow="amber", inside=None, sill=True, arch=False):
    """凿进墙里的窗：上边和左边是洞口的影子，窗台挑出来接光，下面拖水印"""
    c.rect(x - 2, y - 2, x + w + 2, y + h + 1, m, l - 1.4); c.rect(x - 2, y - 2, x + w + 2, y - 1, m, l + 1)
    glass(c, x, y, w, h, lit, seed, glow, inside)
    if not lit: c.shade(x, y, x + w, y + 3, -.8)
    f = l - 1.6 if not lit else max(1, l - 1.5)
    for i in range(1, bars[0] + 1): q = x + w * i // (bars[0] + 1); c.rect(q, y, q + 1, y + h, m, f)
    for i in range(1, bars[1] + 1): q = y + h * i // (bars[1] + 1); c.rect(x, q, x + w, q + 1, m, f)
    if sill:
        c.rect(x - 3, y + h, x + w + 3, y + h + 2, m, l + 1.3); c.rect(x - 3, y + h + 2, x + w + 3, y + h + 3, m, l - 1.8)
        c.stains(x - 2, y + h + 3, x + w + 2, y + h + 20, 2, seed + x, -.7, (5, 16))
    if lit: c.cone(x + w / 2, y + h + 3, y + h + 12, w / 2, w / 2 + 3, .8, 1)

def ac(c, x, y, l=3):
    c.shade(x + 2, y + 10, x + 16, y + 14, -1); c.rect(x, y, x + 14, y + 10, "stone", l); c.rect(x, y, x + 14, y + 1, "stone", l + 1.6); c.rect(x, y + 9, x + 14, y + 10, "stone", l - 2)
    c.oval(x + 2, y + 2, x + 8, y + 8, "stone", l - 1.6); c.rect(x + 4, y + 4, x + 6, y + 6, "stone", l - .4); c.rect(x + 10, y + 3, x + 12, y + 8, "stone", l - 1)
    c.line([(x + 1, y + 10), (x + 1, y + 13)], "iron", 1); c.line([(x + 12, y + 10), (x + 12, y + 13)], "iron", 1)

def pipe(c, x, y0, y1, w=4, m="iron", l=3, joints=46):
    c.shade(x + w, y0, x + w + 3, y1, -1); c.rect(x, y0, x + w, y1, m, l); c.rect(x + w - max(1, w // 3), y0, x + w, y1, m, l - 1.4)
    c.rect(x + w // 4, y0, x + w // 4 + 1, y1, m, l + 1.3)
    y = y0 + (x * 7) % joints
    while y < y1 - 4: c.rect(x - 1, y, x + w + 1, y + 3, m, l + .6); c.rect(x - 1, y + 3, x + w + 1, y + 4, m, l - 1.8); y += joints
def hpipe(c, x0, x1, y, w=4, m="iron", l=3, joints=70):
    c.shade(x0, y + w, x1, y + w + 3, -1); c.rect(x0, y, x1, y + w, m, l); c.rect(x0, y + w - max(1, w // 3), x1, y + w, m, l - 1.4); c.rect(x0, y + w // 5, x1, y + w // 5 + 1, m, l + 1.3)
    x = x0 + (y * 5) % joints
    while x < x1 - 4: c.rect(x, y - 1, x + 3, y + w + 1, m, l + .6); c.rect(x + 3, y - 1, x + 4, y + w + 1, m, l - 1.8); x += joints

def cable(c, x0, y0, x1, y1, sag=10, m="iron", l=1, w=1):
    n = max(6, int(abs(x1 - x0) / 6)); c.line([(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n + sag * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)], m, l, w)

def balcony(c, x, y, w, l=3, seed=0, m="iron"):
    """阳台：台板、栏板、晾的衣服、花盆。y 是台板上沿"""
    r = rng(seed, x, y)
    c.shade(x + 2, y + 5, x + w + 3, y + 14, -1.2); c.rect(x, y, x + w, y + 5, "stone", l); c.rect(x, y, x + w, y + 1, "stone", l + 1.5); c.rect(x, y + 4, x + w, y + 5, "stone", l - 2)
    k = r.choice(["bars", "panel", "bars"])
    if k == "panel": c.rect(x + 1, y - 16, x + w - 1, y, m, l - .6); c.grain(x + 1, y - 16, x + w - 1, y, .8, (7, 4), .3, seed)
    else:
        for i in range(x + 1, x + w, 4): c.rect(i, y - 16, i + 1, y, m, l - .8)
    c.rect(x, y - 17, x + w, y - 15, m, l + .8)
    i = x + 3
    while i < x + w - 9 and r.random() < .8:
        t = r.random()
        if t < .5:
            q, h = int(r.integers(6, 11)), int(r.integers(8, 17)); mm = str(r.choice(["cloth", "plum", "stone", "wood"])); v = l + r.uniform(-.5, 1.6)
            c.poly([(i, y - 15), (i + q, y - 15), (i + q - 1, y - 15 + h), (i + q // 2, y - 14 + h), (i + 1, y - 16 + h)], mm, v); c.rect(i + q - 3, y - 14, i + q - 1, y - 16 + h, mm, v - 1); i += q + 2
        elif t < .75:
            c.poly([(i, y - 21), (i + 8, y - 21), (i + 6, y - 16), (i + 2, y - 16)], "clay", l)
            for a in range(-2, 11, 2): c.line([(i + 4, y - 21), (i + a, y - 25 - int(r.integers(0, 6)))], "moss", l + r.uniform(-1, .8))
            i += 12
        else: i += 9

def awning(c, x0, x1, y, d, m="plum", l=4, stripe="wood", sag=0, seed=0):
    """布棚：一幅一幅的布往下垂，幅和幅之间有折，下沿是垂下来的小弧，棚底是黑的"""
    r = rng(seed, x0); w = 16; n = max(2, round((x1 - x0) / w)); w = (x1 - x0) / n
    c.shade(x0 + 3, y + d, x1 + 3, y + d + 16, -1.4)
    for i in range(n):
        a, b = x0 + w * i, x0 + w * (i + 1); mm = m if i % 2 == 0 or stripe is None else stripe; v = l + (0 if i % 2 == 0 else .9) + r.uniform(-.4, .4)
        o = r.uniform(-1, 1.5)
        c.poly([(a - (2 if i == 0 else 0), y + d - 6), (a + (2 if i == 0 else 0), y), (b - (2 if i == n - 1 else 0), y), (b + (2 if i == n - 1 else 0), y + d - 6), (b - 1, y + d - 2 + o), ((a + b) / 2, y + d + 1 + o), (a + 1, y + d - 2 + o)], mm, v)
        c.poly([(b - 4, y + 1), (b, y + 1), (b, y + d - 5), (b - 2, y + d - 4)], mm, v - 1.1); c.poly([(a + 1, y + 2), (a + 3, y + 2), (a + 2, y + d - 6)], mm, v + .9)
        c.poly([(a, y + d - 7), (b, y + d - 7), (b - 1, y + d - 2 + o), ((a + b) / 2, y + d + 1 + o), (a + 1, y + d - 2 + o)], mm, v - .9)
    c.rect(x0 + 1, y - 2, x1 - 1, y, "iron", l + .5); c.rect(x0 + 1, y - 2, x1 - 1, y - 1, "iron", l + 2)

def lantern(c, x, y, h=16, m="copper", big=False, glow=13):
    """挂灯：吊杆、罩、一小块真正的光"""
    w = 5 if not big else 8
    c.rect(x, y, x + 1, y + h, "iron", 2); c.poly([(x - 2, y + h), (x + 2, y + h), (x + w, y + h + 5), (x - w, y + h + 5)], m, 5); c.line([(x - 2, y + h), (x - w, y + h + 5)], m, 7)
    c.rect(x - w + 1, y + h + 5, x + w, y + h + 7, "amber", glow, True); c.rect(x - w + 3, y + h + 7, x + w - 2, y + h + 8, "amber", glow - 3, True)
    return x, y + h + 8

def globe_post(c, x, y, h, l=3, arms=1, glow=12, m="iron"):
    """街灯：铸铁座、收分的杆、罩子朝下"""
    c.poly([(x - 7, y), (x - 5, y - 10), (x - 3, y - 14), (x + 4, y - 14), (x + 6, y - 10), (x + 8, y)], m, l); c.rect(x - 5, y - 10, x + 6, y - 9, m, l + 1.6); c.rect(x + 3, y - 9, x + 6, y, m, l - 1.3)
    c.rect(x - 2, y - h, x + 3, y - 14, m, l); c.rect(x - 2, y - h, x - 1, y - 14, m, l + 1.6); c.rect(x + 1, y - h, x + 3, y - 14, m, l - 1.3)
    for q in (.33, .7): c.rect(x - 4, y - int(h * q), x + 5, y - int(h * q) + 3, m, l + .6); c.rect(x - 4, y - int(h * q) + 3, x + 5, y - int(h * q) + 4, m, l - 1.5)
    spots = []
    for sgn in ([1] if arms == 1 else [-1, 1]):
        a = 20; c.line([(x, y - h + 6), (x + sgn * 7, y - h - 2), (x + sgn * a, y - h - 3)], m, l + .4, 2)
        q = x + sgn * a; c.poly([(q - 3, y - h - 5), (q + 3, y - h - 5), (q + 9, y - h + 2), (q - 9, y - h + 2)], m, l); c.line([(q - 3, y - h - 5), (q - 9, y - h + 2)], m, l + 1.6)
        c.rect(q - 7, y - h + 2, q + 8, y - h + 4, "amber", glow, True); c.rect(q - 5, y - h + 4, q + 6, y - h + 5, "amber", glow - 3, True); spots.append((q, y - h + 5))
    return spots

def rail(c, x0, y0, x1, y1, h=26, m="iron", l=2, step=22, fill="bars"):
    """栏杆：可以斜着走。扶手上沿接光"""
    n = max(1, round(abs(x1 - x0) / step)); f = lambda x: y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    if fill == "bars":
        i = x0 + 4
        while i < x1: c.rect(i, f(i) - h + 2, i + 1, f(i) - 3, m, l - .7); i += 6
    elif fill == "cross":
        for k in range(n):
            a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n; c.line([(a, f(a) - h + 2), (b, f(b) - 4)], m, l - .6); c.line([(a, f(a) - 4), (b, f(b) - h + 2)], m, l - .6)
    elif fill == "glass":
        c.poly([(x0, y0 - h + 3), (x1, y1 - h + 3), (x1, y1 - 3), (x0, y0 - 3)], "pale", l - .5)
    c.line([(x0, y0 - 3), (x1, y1 - 3)], m, l - .3)
    for k in range(n + 1):
        i = int(x0 + (x1 - x0) * k / n); c.rect(i - 1, f(i) - h, i + 2, f(i), m, l); c.rect(i - 1, f(i) - h, i, f(i), m, l + 1)
    c.line([(x0 - 2, y0 - h), (x1 + 2, y1 - h)], m, l + 1.8); c.line([(x0 - 2, y0 - h + 1), (x1 + 2, y1 - h + 1)], m, l)

def baluster(c, x0, x1, y, h=26, m="stone", l=4, gap=11):
    """石栏杆：一个个鼓肚的小柱，上面压一道厚石条"""
    c.rect(x0, y - 4, x1, y, m, l - .3); c.rect(x0, y - 4, x1, y - 3, m, l + 1)
    i = x0 + 5
    while i < x1 - 6:
        c.rect(i, y - h + 6, i + 5, y - 4, m, l - .8); c.rect(i - 1, y - h // 2 - 1, i + 6, y - 7, m, l - .4); c.rect(i, y - h + 6, i + 1, y - 4, m, l + .8); c.rect(i + 4, y - h // 2 - 1, i + 6, y - 7, m, l - 1.8); i += gap
    c.rect(x0 - 2, y - h, x1 + 2, y - h + 6, m, l + .3); c.rect(x0 - 2, y - h, x1 + 2, y - h + 1, m, l + 2.2); c.rect(x0 - 2, y - h + 5, x1 + 2, y - h + 6, m, l - 1.8)

def steps(c, a, b, kind, l=4, m="stone"):
    """台阶。a 低 b 高。step 石头实心的，grand 大台阶，iron 铁梯，斜梁空着"""
    (x0, y0), (x1, y1) = a, b; s = 1 if x1 > x0 else -1; W, H = abs(x1 - x0), y0 - y1
    n = max(2, round(H / (8 if kind != "iron" else 9))); tw, th = W / n, H / n
    if kind == "iron":
        for k in range(n):
            x = x0 + s * tw * k; y = y0 - th * k; xa, xb = sorted((x, x + s * tw)); q = round(y - th * .5)
            c.rect(xa - 1, q, xb + 2, q + 2, m, l); c.rect(xa - 1, q, xb + 2, q + 1, m, l + 1.8)
        for o, v in ((3, l - 1), (4, l - .6), (5, l - 1.4), (6, l - 2)): c.line([(x0, y0 + o), (x1, y1 + o)], m, v)
        return
    for k in range(n):
        x = x0 + s * tw * k; y = y0 - th * (k + 1); xa, xb = sorted((x, x + s * tw)); xa, xb = round(xa), round(xb) + 1
        bot = y0 + 12
        c.rect(xa, round(y + th * .5), xb, bot, m, l - 1.6)
        c.rect(xa, round(y + th * .5), xb, round(y + th * .5) + 2, m, l + 1.2); c.rect(xa, round(y + th * .5) + 2, xb, round(y + th * .5) + 3, m, l - 2.4)
        e = xa if s > 0 else xb - 2; c.rect(e, round(y + th * .5) + 1, e + 2, round(y + th * 1.5), m, l - .3)

def street(c, x0, x1, y, m="stone", l=3, deep=24, kerb=8, seed=0, back=8):
    """街面：人脚前后都有一条湿地（倒影由着色器叠上去），前面是路缘石"""
    c.rect(x0, y - back, x1, y + deep, m, l); r = rng(seed, x0, y)
    c.rect(x0, y - back, x1, y - back + 2, m, l - 1.6)
    i = x0 + int(r.integers(20, 60))
    while i < x1:                                    # 石板：缝只有零星几条、只暗一档，一段一段长短不同
        t = int(r.integers(5, deep)); c.rect(i, y - back + 2, i + 1, y - back + 2 + t, m, l - .8)
        if r.random() < .5: w = int(r.integers(18, 60)); q = y - back + 2 + t; c.rect(i, q, min(i + w, x1), q + 1, m, l - .8)
        i += int(r.integers(26, 90))
    c.grain(x0, y - back + 2, x1, y + deep, .8, (20, 3), .5, seed)
    c.rect(x0, y + deep, x1, y + deep + kerb, m, l - .6); c.rect(x0, y + deep, x1, y + deep + 1, m, l + 1.6); c.rect(x0, y + deep + kerb - 2, x1, y + deep + kerb, m, l - 2.4)
    i = x0 + 30
    while i < x1: c.rect(i, y + deep + 1, i + 1, y + deep + kerb - 1, m, l - 1.8); i += int(r.integers(48, 80))

def deck(c, x0, x1, y, m="iron", l=3, h=16, bracket=90, seed=0, skip=()):
    """挑出来的走廊板：上沿受光，板边有厚度，底下一排牛腿，再下面是影子"""
    c.shade(x0, y + h, x1, y + h + 22, -1.5); c.shade(x0, y + h, x1, y + h + 9, -.9)
    c.rect(x0, y - 3, x1, y + h, m, l); c.rect(x0, y - 3, x1, y, m, l + .6); c.rect(x0, y - 3, x1, y - 2, m, l - .6); c.rect(x0, y, x1, y + 1, m, l + 2)
    c.rect(x0, y + 5, x1, y + 6, m, l - 1.4); c.rect(x0, y + 6, x1, y + 7, m, l + .6); c.rect(x0, y + h - 3, x1, y + h, m, l - 1.8)
    c.grain(x0, y + 1, x1, y + h - 2, .9, (14, 4), .3, seed); c.stains(x0, y + 6, x1, y + h, int((x1 - x0) / 24), seed, -.7, (4, 10))
    i = x0 + bracket // 2
    while bracket and i < x1 - 8:
        if any(a < i + 9 and i < b for a, b in skip): i += bracket; continue
        c.poly([(i, y + h), (i + 9, y + h), (i + 9, y + h + 5), (i + 5, y + h + 16), (i + 1, y + h + 18)], m, l - .6); c.line([(i, y + h), (i + 1, y + h + 18)], m, l + .8); i += bracket

def post(c, x, y0, y1, w=10, m="iron", l=3):
    """工字钢柱"""
    c.rect(x, y0, x + w, y1, m, l - 1.5); c.rect(x, y0, x + 2, y1, m, l + 1); c.rect(x + w - 2, y0, x + w, y1, m, l - .4); c.rect(x + 2, y0, x + 4, y1, m, l - 2.4)
    c.rect(x - 3, y1 - 6, x + w + 3, y1, m, l); c.rect(x - 3, y1 - 6, x + w + 3, y1 - 5, m, l + 1.6); c.rect(x - 3, y0, x + w + 3, y0 + 5, m, l + .3)

def mass(c, x0, y0, x1, y1, seed=0, l=1.55, m="stone"):
    """地底下实心的部分：大块的老基础、封死的旧拱、埋着的管子和墩子。很暗，只差一档，看久了才看出来"""
    import math
    c.rect(x0, y0, x1, y1, m, l); r = rng(seed, x0, y0); W, H = x1 - x0, y1 - y0
    c.grain(x0, y0, x1, y1, .9, (34, 13), .4, seed)
    if H < 60: return
    y = y0 + int(r.integers(20, 40))
    while y < y1:                                                        # 一层层不同年头的石头：层和层之间一道错开的缝
        x = x0
        while x < x1: w = int(r.integers(40, 170)); c.rect(x, y + int(r.integers(-1, 2)), min(x + w, x1), y + 2, m, l - 1); r.random() < .5 and c.shade(x, y + 2, min(x + w, x1), y + int(r.integers(10, 26)), .6); x += w
        y += int(r.integers(26, 52))
    for _ in range(W // 420):                                            # 封死的旧拱
        w = int(r.integers(60, 110)); x, y = int(r.integers(x0, max(x0 + 1, x1 - w))), int(r.integers(y0 + 20, max(y0 + 21, y1 - 70))); pts = lambda k: [(x + k, y + 60)] + [(x + w / 2 - (w / 2 - k) * math.cos(math.pi * i / 14), y + 34 - (30 - k) * math.sin(math.pi * i / 14)) for i in range(15)] + [(x + w - k, y + 60)]
        c.poly(pts(0), "wood", l + 1.1); c.poly(pts(6), "wood", l - .5)
        for j in range(5): 
            for i in range(0, w - 20, 13): r.random() < .6 and c.shade(x + 9 + i + (j % 2) * 6, y + 30 + j * 6, x + 19 + i + (j % 2) * 6, y + 35 + j * 6, .7)
    for _ in range(int(W * H / 30000)):                                 # 管子：横着走一段、拐下去
        y = int(r.integers(y0 + 8, max(y0 + 9, y1 - 30))); a = int(r.integers(x0, x1)); b = min(x1, a + int(r.integers(60, 240))); w = int(r.integers(4, 8)); mm = "copper" if r.random() < .3 else "iron"; hpipe(c, a, b, y, w, mm, l + 1)
        if r.random() < .6 and b < x1 - 8: pipe(c, b - w, y, min(y1, y + int(r.integers(20, 70))), w, mm, l + 1)

def crate(c, x, y, w, h, l=4, m="wood", seed=0):
    r = rng(seed, x, y); c.rect(x, y - h, x + w, y, m, l); c.grain(x, y - h, x + w, y, .8, (12, 3), .4, seed)
    c.rect(x, y - h, x + w, y - h + 1, m, l + 1.8); c.rect(x + w - 3, y - h + 1, x + w, y, m, l - 1.2)
    for q in (x + 1, x + w - 6): c.rect(q, y - h + 1, q + 4, y, m, l + .5); c.rect(q + 4, y - h + 1, q + 5, y, m, l - 1.6)
    for q in range(y - h + 7, y - 3, 8): c.rect(x + 6, q, x + w - 6, q + 1, m, l - 1.2)
    c.rect(x, y - 2, x + w, y, m, l - 2)
def sack(c, x, y, w, h, m="wood", l=3):
    c.poly([(x, y), (x + 1, y - h * .6), (x + w * .3, y - h * .9), (x + w * .45, y - h), (x + w * .6, y - h), (x + w * .7, y - h * .88), (x + w - 1, y - h * .55), (x + w, y)], m, l)
    c.poly([(x + w * .6, y), (x + w * .72, y - h * .8), (x + w - 1, y - h * .55), (x + w, y)], m, l - 1.1); c.line([(x + 2, y - h * .6), (x + w * .34, y - h * .88)], m, l + 1.4); c.rect(x + w * .42, y - h * .86, x + w * .64, y - h * .82, m, l - 1.6)
