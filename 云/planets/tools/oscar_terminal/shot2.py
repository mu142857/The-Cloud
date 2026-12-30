"""图二 · 候车厅整间（世界横坐标 1080 到 2010，右头接着电梯间），五层。定调图是镜头在 1290 的那一屏，走动预览（preview.py）用同一份 view()，所以两边不会不一样"""
from .shot1 import *
from .sky import far_layers, window
from . import folk2                                                        # 队尾三位是新补的旅客
FL2 = 230; OX, HOME, WIDE = 1080, 1290, 930; D_ = HOME - OX                 # 画布左边在世界 1080；定调那一屏的镜头在 1290
RATE = {"天": .05, "城": .15, "墙": 1.0, "前": 1.25}                      # 从后往前。每层只有这一个数；另一间屋里的远厅是 .40
PAD = {"天": 32, "城": 32, "前": 260}
LAMP = Light(150 + D_, 84, 2.3, 60, 24, "a", 1.3, .22); FAR = Light(462 + D_, 40, .62, 60, 30, "a", 1.2, .2); NIGHT = Light(200 + D_, -60, .34, 160, 80, "q"); LIFT = Light(634 + D_, 70, 1.1, 60, 24, "a", 1.3, .22); L = [LAMP, FAR, NIGHT, LIFT]
QUEUE = (("cairn", 484, .7, 2.2), ("stilt", 446, .7, 2.2), ("yak", 408, .55, 2.0), ("trio", 366, .4, 1.4))      # 往右一位比一位暗、细节往一块儿并
V.share(4, [Light(g.x, g.y + 8, g.p, g.r, g.z, g.tint, g.cone, g.spill, g.wide) for g in L] + [Light(WIDE + 120, 74, 2.8, 58, 26, "a"), Light(WIDE + 372, 42, 1.6, 50, 24, "a")])      # 后两盏是电梯间的吊灯
def ground(x): return FL2                                                  # 整层一条平地，队伍也站在平地上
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
SIGN = None                                                               # 接机牌上写谁。名字没定，牌面空着；游戏里由 names.gd 写上去，这里给 ("中文", "ABC") 就能预览
SIGN_AT = (150 + D_ + 8, FL2 - 108 + 4)                                    # 名字写在哪：正中一列、第一行的顶
def written(c, two):
    if not two: return
    t = K(c.w, c.h); [words(t, q, SIGN_AT[0], SIGN_AT[1] + i * 13, "bone", 1.4 + i * .6, 12, (6, 2)[i], .2, "m", 0) for i, q in enumerate(two)]; c.shade(np.roll(t.m > 0, 1, 1), -1.4); c.over(t)
_c = {}
def layers(R=None, people=True):
    k = (id(R), people)
    if k in _c: return _c[k]
    o = {}; s, t = far_layers(480 + 64, 146, 4, 234 + 32); o["天"], o["城"] = s.image(R), t.image(R)
    w = V.sub(V.whole(4)[0], 0, WIDE, 8); g = K(WIDE); g.rect(0, 0, WIDE, 270, "night", 1); V.tiles(w, D_ + 21, 60, ((0, 1), (0, 1), (0, 2), (0, 1)), 1); V.tiles(w, D_ + 120, 173, ((0, 2), (0, 3), (1, 3)), 2); V.tiles(w, D_ + 284, 20, ((0, 1), (0, 2), (0, 1)), 3); V.tiles(w, D_ + 400, 173, ((1, 1), (0, 3), (0, 4)), 4)
    for i in range(6): window(w, 50 + i * 124, 140 + i * 124, 0, 154, g, 3, (26, 92))
    glass = (w.k == 0) & (w.m == M["night"])
    for x, y, n in ((157, 0, 90), (281, 172, 28), (406, 0, 70), (656, 172, 30), (780, 30, 90)): V.seep(w, x, y, n, 5, x)
    V.fine(w)
    light(w, V.lamps(4, 0, 8), *V.FACE[4]); corners(w, .9, 190 + D_, 150, end=WIDE); w.m[glass] = 0
    fl = V.sub(V.whole(4)[1], 0, WIDE, 8)
    light(fl, V.lamps(4, 0, 8), *V.FLOOR[4])
    m = K(WIDE); board(m, 304 + D_, 34); X = 150 + D_; m.line([(X, -2), (X, 77)], "iron", 3); m.round(m.area([(X - 12, 82), (X - 7, 75), (X + 8, 75), (X + 13, 82)]), "stone", 4, 3); m.rect(X - 13, 82, X + 14, 84, "brass", 5.6); m.put(m.disc(X + .5, 85, 5, 4) & (m.Y > 84), "lamp", 10.4, 0); m.line([(634 + D_, -2), (634 + D_, 60)], "iron", 3); lamp(m, 634 + D_, 66, 5); light(m, [LAMP, LIFT], .3, 1, .3)
    b = K(WIDE); bench(b, 6 + D_, FL2); light(b, L, .45, 1.3, .5); w.over(m); w.over(b)
    if people:
        put_person(w, "puff", 48 + D_, FL2, L, dim=1.5, flat=.3)
        for n, x, f, d in (("kettle", 598, .3, 1.0), ("snail", 560, .4, 1.4), ("cactus", 524, .6, 1.9)) + QUEUE: put_person(fl, n, x + D_, FL2, L, dim=d, flat=f)
        put_person(fl, "angler", 326 + D_, FL2, L, dim=.3); put_person(fl, "hermit", 280 + D_, FL2, L, dim=.2)
        put_person(fl, "sloth", X, FL2, L); written(fl, SIGN)
    w.over(fl); o["墙"] = w.image(R)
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
    im = Image.fromarray(reflect(np.array(im), FL2 + 3, 270, rays, .2)); HE.paste(im, o["前"], off("前", cam), 0); return im
def draw(R=None, people=True): return view(HOME, HE.stand(222 + D_, FL2, True, ground) if people else None, R, people)
