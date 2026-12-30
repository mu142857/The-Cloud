"""图二 · 候车厅整间（世界横坐标 1080 到 1910），五层。定调图是镜头在 1290 的那一屏，走动预览（preview.py）用同一份 view()，所以两边不会不一样"""
from .shot1 import *
from .sky import far_layers, window
FL2 = 230; OX, HOME, WIDE = 1080, 1290, 830; D_ = HOME - OX                 # 画布左边在世界 1080；定调那一屏的镜头在 1290
RATE = {"天": .05, "城": .15, "墙": 1.0, "前": 1.25}                      # 从后往前。每层只有这一个数；另一间屋里的远厅是 .40
PAD = {"天": 32, "城": 32, "前": 260}
LAMP = Light(150 + D_, 84, 2.3, 60, 24, "a", 1.3, .22); FAR = Light(462 + D_, 40, .62, 60, 30, "a", 1.2, .2); NIGHT = Light(200 + D_, -60, .34, 160, 80, "q"); L = [LAMP, FAR, NIGHT]
QUEUE = (("cairn", 484, .85, 3.2), ("stilt", 446, .75, 2.6), ("yak", 408, .55, 2.0), ("trio", 366, .4, 1.4))      # 往右一位比一位暗、细节往一块儿并
def ground(x): return FL2 if x < 312 + D_ else FL2 - 6 * min(5, 1 + int((x - 312 - D_) // 12))
def bench(c, x, y):
    """计时椅：投一枚坐一会儿，时间到了椅面自己立起来。左边那张已经立起来了"""
    for i in range(3):
        X = x + i * 26; c.rect(X + 2, y - 8, X + 5, y, "iron", 3); c.rect(X + 19, y - 8, X + 22, y, "iron", 2.6); c.round(c.box(X, y - 34, X + 24, y - 19), "wood", 4.2, 2); [c.shade(c.box(X, y - 34 + k, X + 24, y - 33 + k), -1.2) for k in (5, 10)]
        if i: c.rect(X - 1, y - 14, X + 25, y - 9, "wood", 4.8); c.ny[y - 14, X - 1:X + 25] = -1; c.rect(X - 1, y - 10, X + 25, y - 9, "wood", 2.6)
        else: c.round(c.box(X + 1, y - 30, X + 23, y - 13), "wood", 3.6, 2); c.shade(c.box(X + 2, y - 22, X + 22, y - 21), -1.2)
        c.rect(X + 24, y - 30, X + 26, y, "iron", 4); c.round(c.box(X + 22, y - 40, X + 28, y - 29), "brass", 4.6, 2); c.rect(X + 23, y - 38, X + 27, y - 35, "iron", 1); c.rect(X + 23, y - 38, X + 24 + i, y - 35, "red" if not i else "warp", 6, 0)
def board(c, x, y, s="3071"):
    """前面还有几个人：一个小人、四个翻牌。不用字"""
    w = 82; [c.rect(x + q, -2, x + q + 1, y, "iron", 3) for q in (8, w - 9)]; c.rect(x, y, x + w, y + 24, "iron", 2); c.rect(x, y, x + w, y + 1, "brass", 5); c.rect(x, y + 23, x + w, y + 24, "brass", 3.4); c.put(c.disc(x + 9.5, y + 8, 2.6, 2.8), "bone", 6, .3); c.put(c.blob([(x + 5, y + 19), (x + 5, y + 14), (x + 9, y + 11.4), (x + 14, y + 14), (x + 14, y + 19)]), "bone", 6, .3)
    for i, q in enumerate(s): X = x + 19 + i * 15; c.rect(X, y + 4, X + 13, y + 20, "iron", .8); words(c, q, X + 7, y + 4, "bone", 7, 14, 0, .3, "m", 0); c.rect(X, y + 12, X + 13, y + 13, "iron", 1.4)
_c = {}
def layers(R=None, people=True):
    k = (id(R), people)
    if k in _c: return _c[k]
    o = {}; s, t = far_layers(480 + 64, 146, 4, 234 + 32); o["天"], o["城"] = s.image(R), t.image(R)
    w = K(WIDE); g = K(WIDE); g.rect(0, 0, WIDE, 270, "night", 1); tiles(w, 0, 0, WIDE, 206, 4.4, seed=23, fall=(-.6, .1)); w.rect(0, 163, WIDE, 171, "stone", 3.8); [w.rect(x, 163, x + 1, 171, "stone", 2.8) for x in range(12, WIDE, 15)]; w.rect(0, 171, WIDE, 172, "tile", 1.4)
    slabs(w, 0, 206, WIDE, FL2, 2.6, 52, 24, 5); mould(w, 0, WIDE, 200, [(2, 3.8, 0), (4, 2.8, 0)], "stone", 3); w.rect(0, 202, WIDE, 203, "brass", 4.2)
    for i in range(6): window(w, 50 + i * 124, 140 + i * 124, 0, 154, g, 3, (26, 92))
    glass = (w.k == 0) & (w.m == M["night"])
    for x, n in ((35, 34), (157, 22), (281, 30), (406, 44), (528, 26), (656, 38), (780, 24)): stain(w, x, 172, n, 3, x)
    light(w, L, .5, 1.2, .5); corners(w, .9, 190 + D_, 150); w.m[glass] = 0
    fl = K(WIDE); slabs(fl, 0, FL2 + 3, WIDE, 270, 1.8, 74, 38, 12, vein=.4); fl.rect(0, FL2, WIDE, FL2 + 2, "stone", 4.2); fl.ny[FL2:FL2 + 2] = -1; fl.rect(0, FL2 + 2, WIDE, FL2 + 3, "brass", 4.6)
    for i in range(5): steps(fl, 312 + D_ + i * 12, FL2 - 6 - i * 6, 1, 480 if i == 4 else 12, 6, FL2 + 3, 3.7)
    fl.rect(100, FL2 + 3, 196, 270, "stone", .4); steps(fl, 100, FL2 + 7, 5, 19, 8, 270, 2.6)                                             # 往下去地铁口的台阶
    for i in range(5): x = 104 + i * 19; fl.rect(x, FL2 - 22 + i * 8, x + 2, FL2 + 8 + i * 8, "brass", 2.8)
    fl.line([(100, FL2 - 22), (106, FL2 - 22), (200, FL2 + 18)], "brass", 4.6, 2); light(fl, L, .5, 1.1, .45)
    m = K(WIDE); board(m, 304 + D_, 34); X = 150 + D_; m.line([(X, -2), (X, 72)], "iron", 3); m.round(m.area([(X - 12, 82), (X - 7, 75), (X + 8, 75), (X + 13, 82)]), "stone", 4, 3); m.rect(X - 13, 82, X + 14, 84, "brass", 5.6); m.put(m.disc(X + .5, 85, 5, 4) & (m.Y > 84), "lamp", 10.4, 0); light(m, [LAMP], .3, 1, .3)
    b = K(WIDE); bench(b, 6 + D_, FL2); light(b, L, .45, 1.3, .5); w.over(m); w.over(b)
    if people:
        put_person(w, "puff", 48 + D_, FL2, L, dim=1.5, flat=.3)
        for n, x, f, d in (("trio", 592, .95, 3.8), ("angler", 558, .9, 3.6), ("yak", 524, .9, 3.5)) + QUEUE: put_person(fl, n, x + D_, 200, L, dim=d, flat=f)
        put_person(fl, "angler", 326 + D_, 218, L, dim=.3); put_person(fl, "hermit", 280 + D_, FL2, L, dim=.2)
        put_person(fl, "sloth", X, FL2, L); t = K(WIDE); words(t, "莫里", X + 8, FL2 - 108 + 4, "bone", 1.4, 12, 6, .2, "m", 0); words(t, "MORI", X + 8, FL2 - 108 + 17, "bone", 2, 12, 2, .2, "m", 0); fl.shade(np.roll(t.m > 0, 1, 1), -1.4); fl.over(t)
    w.over(fl); w.shade(w.box(196, FL2 + 3, 312 + D_, FL2 + 5), -.8); o["墙"] = w.image(R)
    a = np.zeros((270, WIDE, 4), np.uint8); q = glass & (((w.X + w.Y * .8) % 97) < 9); a[q] = (150, 190, 170, 16); o["反光"] = Image.fromarray(a)      # 玻璃上那道斜光长在窗上，跟墙走
    n = K(PAD["前"] + 480 + 150); column(n, 34, -4, 274, 50, 1.4, cap=False, base=False, band=(52, 58)); trolley(n, 378 + PAD["前"], 284, 1.8, seed=5); light(n, [Light(150 + PAD["前"], 84, 2.3, 60, 24, "a", 1.3, .22), Light(200 + PAD["前"], -60, .34, 160, 80, "q")], .1, 1.1, .3, .9); o["前"] = n.image(R); _c[k] = o; return o
def off(n, cam):
    """这层图的左边画在屏幕哪一列。只乘一个固定的数，最后取一次整"""
    return -round((cam - HOME) * RATE[n]) - PAD.get(n, D_)
RAYS = ((150, 2, .4, 25), (166, 3, .55, 33), (128, 2, .35, 22), (146, 6, .8, 42))
def view(cam, h=None, R=None, people=True):
    o = layers(R, people); im = Image.new("RGBA", (480, 270), (0, 0, 0, 255)); lay = lambda n, k: HE.paste(im, o[n], off(k, cam), 0)
    lay("天", "天"); lay("城", "城"); lay("墙", "墙"); lay("反光", "墙")
    if h: HE.put(im, h, L, .8, cam - OX)
    c = cam - OX; A = (92, 62, 24); rays = [(x + D_ - c, w, k, A, n) for x, w, k, n in RAYS] + [(462 + D_ - c, 3, .25, A, 20), (484 + D_ - c, 2, .2, A, 15)]
    im = Image.fromarray(reflect(np.array(im), FL2 + 3, 270, rays, .2, max(0, min(480, 200 - c)))); HE.paste(im, o["前"], off("前", cam), 0); return im
def draw(R=None, people=True): return view(HOME, HE.stand(222 + D_, FL2, True, ground) if people else None, R, people)
