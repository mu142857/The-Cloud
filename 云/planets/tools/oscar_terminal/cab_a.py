"""第二版 · 甲：人在轿厢里。轿厢几乎占满一屏，后墙正中是铜栅门，井壁贴着门往下滑。
python -B -m oscar_terminal.cab_a"""
import sys
from .stuff import *
from . import lift as A, folk, folk2, hero as HE, sky as SK
from .things import bag
OUT = ROOT / "docs/奥斯卡折跃站/电梯/第二版"
FL, X0, X1, TOP = 238, 26, 454, 16                                         # 楼面、左右内壁、顶
G0, G1, GT = 158, 322, 68                                                  # 门洞左右、门洞顶
LX, LY = 388, 46                                                           # 亮着的那盏灯
P_ = 504; OPEN = 152                                                       # 井壁上下循环的一段；其中楼层开口多高
RATE = {"厅": .80, "井壁": .96, "轿厢": 1.0}
LAMP = Light(LX, LY + 18, 2.7, 58, 30, "a", 1.5, .5); POOL = Light(LX, 184, 3.0, 44, 30, "a", None, .18, 10)      # POOL：灯照下来，主角背后那块墙和脚下最亮
_c = {}
def back():
    """轿厢里不动的部分，没打光"""
    c = K(); wood(c, X0, 40, X1, FL, 3.2, 3)
    # 上半截墙：左右各两块板，一窄一宽
    for i, (a, b) in enumerate(((X0, 48), (48, 134), (134, 150), (330, 370), (370, 454))): panel(c, a, 48, b, 156, 3.3, 11 + i) if b - a > 26 else (wood(c, a, 48, b, 156, 3.3, 11 + i), bevel(c, a, 48, b, 156, 1, False))
    for i, (a, b) in enumerate(((X0, 88), (88, 150), (330, 392), (392, 454))): panel(c, a, 168, b, 228, 2.8 if i < 2 else 3.7, 31 + i, burr=False)
    c.shade(c.box(X0, 200, X1, 228), -.4)
    r = rng(8)
    for x, y, n in ((40, 190, 18), (58, 206, 25), (101, 212, 14), (117, 196, 20), (338, 208, 22), (366, 196, 13), (402, 214, 26), (431, 203, 15)):                       # 箱子角蹭的：露出浅木头，底下一道暗
        for i in range(n): y_ = y + i // 9; c.shade(c.box(x + i, y_, x + i + 1, y_ + 1), 1.5 if i % 7 else .6); c.shade(c.box(x + i, y_ + 1, x + i + 1, y_ + 2), -.8)
    tin(c, X0, TOP, X1, 40, 26, 3.5, 6); hbar(c, X0, X1, 40, 3, 3.8, "leather"); wood(c, X0, 43, X1, 48, 3.6, 5, up=False); bevel(c, X0, 43, X1, 48, 1, False); c.shade(c.box(X0, 48, X1, 52), -1.1); c.shade(c.box(X0, 48, X1, 50), -.6)
    for a, b in ((X0, 150), (330, X1)):                                    # 腰线和扶手
        wood(c, a, 156, b, 168, 3.6, a, up=False); bevel(c, a, 156, b, 168, 2, False); c.shade(c.box(a, 168, b, 171), -1.3)
    for a, b in ((34, 146), (366, 450)):
        c.shade(c.box(a, 164, b, 167), -1.2); [(c.rect(x, 157, x + 5, 166, "brass", 3.6), bevel(c, x, 157, x + 5, 166, 1, False)) for x in (a + 6, b - 11)]; hbar(c, a, b, 157, 5, 4.2)
        for x in (a - 1, b - 2): c.round(c.disc(x + 1, 159.5, 3.6, 3.6), "brass", 4.8, 2)
    c.rect(X0, 228, X1, FL, "brass", 2.6); bevel(c, X0, 228, X1, FL, 1, False); rough(c, c.box(X0, 229, X1, FL), .7, 16, 4, 4)
    mirror(c, 58, 66, 124, 138, (103, 78))
    # 门洞：木门套、铜边、门头半圆指针盘
    for a, b in ((146, G0), (G1, 334)): wood(c, a, 48, b, 230, 3.8, a); bevel(c, a, 48, b, 230, 3, False, .8)
    wood(c, 146, 48, 334, GT, 3.9, 44, up=False); bevel(c, 146, 48, 334, GT, 3, False, .8)
    for a, b in ((G0 - 2, G0), (G1, G1 + 2)): c.rect(a, GT, b, 230, "brass", 4)
    c.rect(G0 - 2, GT - 2, G1 + 2, GT, "brass", 4.6); A.dial_face(c, 240, GT - 3, 16)
    # 操作盘
    x, y = 340, 92; c.shade(c.box(x + 1, y + 2, x + 27, y + 62), -1.2); c.rect(x, y, x + 25, y + 60, "brass", 3.8); bevel(c, x, y, x + 25, y + 60, 2, False); rough(c, c.box(x + 2, y + 2, x + 23, y + 58), .5, 6, 8, 3)
    for i in range(6):
        f = 6 - i; v = y + 4 + i * 9; now = f == 4; c.rect(x + 4, v, x + 13, v + 8, "iron", 1, .3); c.rect(x + 5, v + 1, x + 12, v + 7, "lamp" if now else "iron" if f == 6 else "bone", 6.6 if now else 2 if f == 6 else 5.2, 0 if now else .5); A.digit(c, f, x + 7, v + 1, "wood", .3); c.put(c.disc(x + 18.5, v + 4, 2, 2), "warp" if now else "iron", 7 if now else 1, 0)
    A.needle(c, 240, GT - 3, 16, 3.55)
    c.m[c.box(G0, GT, G1, 230)] = 0; c.rect(G0, 230, G1, FL, "brass", 3.2); bevel(c, G0, 230, G1, FL, 2, False); rough(c, c.box(G0, 232, G1, FL - 1), .8, 14, 3, 14)
    # 地板：长木条，中间和门口踩白了；前沿一道铜，下头是钢梁
    for i, (a, b) in enumerate(((X0, 118), (118, 236), (236, 322), (322, X1))): wood(c, a, FL, b, 252, 4.4, 60 + i, "wood", False); c.shade(c.box(b - 1, FL, b, 252), -1.6)
    f = c.box(X0, FL, X1, 252); w = np.exp(-((c.X - 240) / 70) ** 2) * 1.7 + np.exp(-((c.X - 385) / 40) ** 2) * .8; n = noise(270, 480, 13, 3, 9); c.l[f] += np.round((w + n * .5) * 2)[f] / 2; c.ny[FL, X0:X1] = -1; c.ny[FL + 1, X0:X1] = -.6; c.shade(c.box(X0, 244, X1, 245), -.9); c.shade(c.box(X0, 251, X1, 252), -1.4)
    hbar(c, 20, 460, 252, 3, 3.6); c.rect(20, 255, 460, 264, "iron", 2.4); bevel(c, 20, 255, 460, 264, 1, False); rough(c, c.box(20, 256, 460, 263), .8, 20, 5, 12); [c.round(c.disc(x, 259.5, 2, 2), "iron", 3.6, 1) for x in (34, 122, 246, 361, 446)]; drip(c, 122, 259, 5, 4, 2, "锈"); drip(c, 361, 259, 5, 5, 3, "锈")
    # 左右两根厢框和顶梁：刷绿漆的铁，外侧是黑井缝
    for a, b in ((20, X0), (X1, 460)): c.rect(a, 0, b, 264, "stone", 2.8); bevel(c, a, 0, b, 264, 1, False); rough(c, c.box(a, 0, b, 264), .7, 4, 26, a)
    c.rect(20, 0, 460, TOP, "stone", 2.4); rough(c, c.box(20, 0, 460, TOP), .8, 26, 7, 5); hbar(c, X0, X1, TOP - 3, 3, 3.6); c.shade(c.box(20, 0, 460, 3), -.8); [c.round(c.disc(x, 7, 2.2, 2.2), "stone", 3.8, 1) for x in (44, 131, 243, 352, 437)]
    shade_lamp(c, LX, LY); return c
def gate(): c = K(); s = 23; lattice(c, G0, GT, 230, 7, s, ((84, 116), (178, 210))); hbar(c, G0, G1, GT, 3, 3.8); hbar(c, G0, G1, 226, 4, 3.6); vbar(c, 238, GT, 230, 5, 4.4); c.round(c.box(236, 142, 245, 158), "brass", 5, 2); c.rect(238, 146, 243, 154, "iron", 1); return c
def hall():
    """门外那一层：候车厅的电梯口。灯、瓷砖、两位等电梯的、行李"""
    W_, H_ = 190, 260; c = K(W_, H_); f = 200; from .parts import tiles, mould, slabs, lamp; tiles(c, 0, 0, W_, 160, 4.0, 15, 10, 31, fall=(-.4, .2)); c.rect(0, 118, W_, 125, "stone", 4); c.ny[118, :] = -.8; slabs(c, 0, 160, W_, f, 3, 40, 22, 5); mould(c, 0, W_, 157, [(2, 4.2, 0), (3, 3.2, 0)], "stone", 3)
    c.rect(116, 54, 166, 112, "iron", 2); c.rect(119, 57, 163, 109, "night", 2.2); [c.rect(x, y, x + 2, y + 2, "lamp", 6, 0) for x, y in ((126, 92), (131, 98), (147, 88), (154, 97))]; [c.rect(x, 57, x + 2, 109, "brass", 3) for x in (133, 148)]; c.rect(119, 80, 163, 82, "brass", 3.2); c.rect(112, 111, 170, 115, "stone", 4.6)      # 一扇看得见黑天的窗
    lamp(c, 84, 66, 6, True, 70); slabs(c, 0, f, W_, H_, 2.2, 60, 30, 9); c.rect(0, f, W_, f + 2, "stone", 5); c.rect(0, f + 2, W_, f + 3, "brass", 5)
    L = [Light(84, 70, 3.2, 60, 26, "a")]; light(c, L, .55, 1.3, .5)
    for w, x, fl, o in (("kettle", 74, False, {}), ("snail", 136, True, {})): p, _ = folk2.person(w, fl, **o); p.cx += x - 60; p.cy += f - 108; light(p, L, .5, 1.3, .5); p.cx -= x - 60; p.cy -= f - 108; c.over(p, x - 60, f - 108)
    q = K(W_, H_); bag(q, 106, f - 9, 26, 17, 0, "red", 4.4, 3); light(q, L, .5, 1.2, .5); c.over(q); return c.image()
def wall():
    """门外滑过去的那一段井壁，P_ 一循环。从上往下：楼层开口、楼板断面、楼层数字、砖、下一层的过梁"""
    c = K(G1 - G0, P_ + 40); W_ = c.w; bricks(c, 0, OPEN + 20, W_, P_, "cloth", 3.4, 22, 10, 5)
    s = OPEN; c.rect(0, s, W_, s + 2, "brass", 4.8); c.ny[s, :] = -1; c.rect(0, s + 2, W_, s + 11, "stone", 3); rough(c, c.box(0, s + 2, W_, s + 11), .9, 12, 4, 7); c.shade(c.box(0, s + 2, W_, s + 3), .8); c.rect(0, s + 11, W_, s + 20, "iron", 2.6); bevel(c, 0, s + 11, W_, s + 20, 2, False); [c.round(c.disc(x, s + 15.5, 2, 2), "iron", 3.8, 1) for x in (48, 101, 150)]; c.shade(c.box(0, s + 20, W_, s + 26), -1); c.shade(c.box(0, s + 20, W_, s + 23), -.8)
    for x, n, w in ((49, 34, 5), (150, 52, 6)): drip(c, x, s + 18, n, w, x, "锈")
    drip(c, 118, s + 24, 120, 9, 4, "水"); drip(c, 84, 330, 70, 6, 9, "水")
    from .tower import GLYPH                                               # 刷在砖上的大号层数，漆旧了，砖缝里吃进去
    n = noise(c.h, c.w, 4, 3, 6); b = np.zeros((c.h, c.w), bool); [b.__setitem__((slice(s + 42 + v0 * 2, s + 42 + v1 * 2), slice(54 + u0 * 2, 54 + u1 * 2)), True) for u0, v0, u1, v1 in GLYPH[4]]; b &= n > -.8; c.m[b] = M["bone"]; c.l[b] += 2.6
    for y in (300, 410): c.rect(34, y, W_, y + 5, "iron", 2.8); hbar(c, 34, W_, y, 5, 2.8, "iron"); drip(c, 70 + y % 40, y + 5, 26, 7, y, "锈")                              # 横着的旧线管
    c.rect(0, P_ - 14, W_, P_, "iron", 2.8); bevel(c, 0, P_ - 14, W_, P_, 2, False); c.shade(c.box(0, P_ - 14, W_, P_ - 13), .8); drip(c, 140, P_ - 12, 11, 5, 5, "锈")
    c.l[OPEN + 20:P_ - 14] -= (np.clip(np.abs(c.X - 100) / 150, 0, 1) * .8)[OPEN + 20:P_ - 14]; return c
def pipe():
    c = K(34, P_); a = K(34, P_); u = np.abs(a.X - 17) / 15; a.put(u < 1, "warp", 3.4 - np.round(u * 3) / 3 * 1.6, 0); r = rng(3); [a.shade(a.box(x, y, x + 2, y + n), .8) for x, y, n in ((9, 40, 130), (14, 260, 170), (21, 120, 90), (24, 330, 120))]
    vbar(c, 0, 0, P_, 3, 3.4, "iron"); vbar(c, 31, 0, P_, 3, 3.6, "brass")
    for y in range(30, P_, 125): c.rect(0, y, 34, y + 8, "iron", 3.2); bevel(c, 0, y, 34, y + 8, 2, False); c.rect(0, y + 3, 34, y + 5, "brass", 4.6)
    light(c, [Light(17, 250, .6, 400, 40, "q")], .3, 1, .4); g = np.array(c.image()); e = g[..., 3] == 0; e[:, [i for i in range(34) if not 6 <= i < 9]] = False; g[e] = (190, 236, 220, 60); return a.image(), Image.fromarray(g)
def assets():
    if not _c:
        w = wall(); L = [Light(82, y, 1.3, 46, 26, "a") for y in (OPEN - 40, P_ + 100, -400)]; q = [Light(17, y, .55, 26, 14, "q") for y in range(60, P_, 60)]; light(w, L + q, .4, 1.3, .55); w.m[:OPEN] = 0; w.m[P_:] = 0; _c.update(back=back(), gate=gate(), hall=hall(), wall=w.image().crop((0, 0, w.w, P_)), pipe=pipe())
    return _c
def dup(c):
    o = K.__new__(K); o.w, o.h, o.X, o.Y = c.w, c.h, c.X, c.Y
    for n in ("m", "l", "q", "a", "nx", "ny", "k", "j", "t", "cx", "cy"): setattr(o, n, getattr(c, n).copy())
    return o
def outside(z, t):
    """门洞里看见的。z：轿厢已经往上走了多少格（井壁往下滑）；t：秒"""
    a = assets(); im = Image.new("RGBA", (480, 270), (4, 7, 6, 255)); w = G1 - G0
    for n in (-1, 0, 1):
        o = (z % P_) + n * P_                                              # 这一层开口的顶在屏幕第几行（平层时 = FL-OPEN）
        y = FL - OPEN + round(o); d = o
        if -OPEN - 40 < y < 270: h = a["hall"]; hy = FL - 200 + round(d * RATE["厅"] / RATE["井壁"]); q = h.crop((13, max(0, y - hy), 13 + w, max(0, min(h.height, y - hy + OPEN)))); HE.paste(im, q, G0, y + max(0, hy - y))
    for n in (-2, -1, 0, 1): HE.paste(im, a["wall"], G0, FL - OPEN + round(z % P_) + n * P_)
    pa, pb = a["pipe"]
    for n in (-1, 0, 1): HE.paste(im, pa, G0 + 1, round(z % P_) + n * P_)
    for who, k, v in FALL: y = round((v * t + k) % 882) - 130; HE.paste(im, who().crop((43, 0, 75, 112)), G0 + 2, y)
    for n in (-1, 0, 1): HE.paste(im, pb, G0 + 1, round(z % P_) + n * P_)
    return im
def _f(w):
    def g():
        if w not in _c: c, _ = folk2.person(w, hang=True); light(c, [Light(60, 60, 1.1, 90, 40, "q")], .5, 1.2, .5); _c[w] = c.image()
        return _c[w]
    return g
FALL = [(_f("cactus"), 210, 350)]                                       # 一循环 63 帧，每帧 14 格，正好接上
def glow(z):
    """外头那一层的光有多少正对着门洞：返回灯，从开口露出来的那一截往里照"""
    L = []
    for n in (-1, 0): y0 = FL - OPEN + (z % P_) + n * P_; a, b = max(GT, y0), min(FL, y0 + OPEN); f = max(0, b - a) / OPEN; f > .02 and L.append(Light(240, (a + b) / 2, 2.6 * f ** .7, 60, 16, "a", None, 1, 46))
    return L
RIDERS = (("cairn", 86, False, {}), ("hermit_sit", 290, True, {}))
def people(c, L, G, riders=RIDERS):
    for w, x, fl, o in riders:
        p, fy = folk2.person(w, fl, **o); s = np.zeros((270, 480), bool); y0 = FL + 2 - fy; ys, xs = np.nonzero(p.m > 0); xs2, ys2 = xs + x - 60, ys + y0; ok = (xs2 >= 0) & (xs2 < 480) & (ys2 < 270); s[ys2[ok], xs2[ok]] = True; shadow(c, s & (c.Y < FL), int(np.sign(x - LX)) * 7, 5, -1.0)
        c.shade(c.disc(x, FL + 3, 24, 2.6), -1.3); p.cx += x - 60; p.cy += y0; light(p, L + G, .4, 1.4, .5, .4); p.cx -= x - 60; p.cy -= y0; c.over(p, x - 60, y0)
def frame(z, t=0., riders=RIDERS, hero=None, R=None):
    a = assets(); im = outside(z, t); G = glow(z); g = dup(a["gate"]); light(g, [LAMP] + [Light(240, q.y, q.p * .5, q.r, 10, "a", None, 1, 60) for q in G], .35, 1.2, .5); HE.paste(im, g.image(), 0, 0); c = dup(a["back"]); hx = 392; h = hero or HE.stand(hx, FL + 2, True); spr, (sx, sy) = HE.pose(h); on = np.array(spr)[..., 3] > 0; s = np.zeros((270, 480), bool); ys, xs = np.nonzero(on); ok = (xs + sx < 480) & (ys + sy < 270); s[ys[ok] + sy, xs[ok] + sx] = True
    light(c, [LAMP, POOL], .5, 1.35, .5); f = [Light(q.x, q.y, q.p, q.r, 8, "a", None, 1, 46) for q in G]; b = np.isin(c.m, [M["wood"]]) & (c.Y > FL - 1)
    if f: k = dup(c); light(k, f, .12, .9, .4); c.l = np.where(c.k > 0, np.maximum(c.l, k.l), c.l); c.a = np.maximum(c.a, k.a * (c.k > 0)); d = c.box(G0 - 16, FL, G1 + 16, 252); bars = ((c.X - G0) % 23 < 3) & c.box(G0, FL, G1, 252); c.l[d] += sum(q.p for q in f) * .5; c.l[bars] -= sum(q.p for q in f) * .55
    shadow(c, s & (c.Y < FL), 5, 6, -1.0); c.shade(c.disc(hx, FL + 3, 27, 2.6), -1.3); people(c, [LAMP], f, riders); n = c.m > 0; o = c.image(R); im.alpha_composite(o)
    im.paste((5, 7, 6, 255), (20, 264, 460, 270))
    HE.paste(im, HE.lit(np.array(spr), [LAMP] + f, sx, sy, .74), sx, sy); return slit(im, z)
def slit(im, z):
    """左右两条井缝：黑的，里头一根导轨，隔一段一个托架"""
    c = K(20, P_)
    c.put(c.box(0, 0, 20, P_), "night", 1); bricks(c, 0, 0, 7, P_, "cloth", 1.4, 22, 10, 9); vbar(c, 10, 0, P_, 5, 3.0, "iron"); c.shade(c.box(14, 0, 16, P_), -1)
    for y in (60, 310): c.rect(0, y, 16, y + 9, "iron", 3); bevel(c, 0, y, 16, y + 9, 2, False); drip(c, 5, y + 9, 40, 5, y, "锈")
    if "slit" not in _c: light(c, [Light(30, 150, .5, 300, 40, "a")], .3, 1, .2); _c["slit"] = c.image(), c.flip().image()
    for n in (-1, 0): HE.paste(im, _c["slit"][0], 0, round(z % P_) + n * P_); HE.paste(im, _c["slit"][1], 460, round(z % P_) + n * P_)
    return im
if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True); im = frame(Z := 440, .1).convert("RGB"); im.save(OUT / "甲_人在轿厢里.png"); im.resize((1920, 1080), 0).save(OUT / "甲_人在轿厢里_4倍.png")
