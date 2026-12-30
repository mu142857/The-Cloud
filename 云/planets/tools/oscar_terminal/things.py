"""行李、机器、手推车这些零碎。歪着的箱子按歪的样子直接画，不转图。"""
import math, numpy as np
from .kit import K, M, rng, noise, words
from .parts import ring, rivets
def quad(x, y, w, h, a):
    """歪了 a 弧度的一个方框，(x, y) 是正中"""
    ca, sa = math.cos(a), math.sin(a); return lambda u, v: (x + (u - .5) * w * ca - (v - .5) * h * sa, y + (u - .5) * w * sa + (v - .5) * h * ca)
def bag(c, x, y, w, h, a=0.0, m="leather", l=4.4, seed=0, kind="箱", tag=True, strap=True):
    """一件行李。箱：皮带、铜角、锁、贴纸；布：软包，鼓着；卷：铺盖卷"""
    r = rng(seed, 11); q = quad(x, y, w, h, a); n = noise(c.h, c.w, 7, 6, seed + 1) * .6
    if kind == "布":
        P = [q(.06, .3), q(.2, .04), q(.5, .0), q(.8, .05), q(.95, .3), q(1, .75), q(.86, 1), q(.5, 1.02), q(.14, 1), q(0, .75)]; b = c.round(c.blob(P), m, l, max(3, h // 4)); c.shade(b & (n > .2), .6); c.shade(b & (n < -.3), -.8)
        for u in (.3, .62): c.shade(c.path([q(u, .1), q(u - .05, .5), q(u + .04, .9)], 1, True) & b, -1.2)
        if strap: c.line([q(.32, .06), q(.4, -.18), q(.6, -.18), q(.68, .06)], "leather", 3, 2, .8, True); return b
    if kind == "卷":
        b = c.round(c.blob([q(.03, .2), q(.1, 0), q(.9, 0), q(.97, .2), q(.97, .8), q(.9, 1), q(.1, 1), q(.03, .8)]), m, l, max(3, h // 3)); e = c.blob([q(.02, .2), q(.1, .03), q(.2, .2), q(.2, .8), q(.1, .97), q(.02, .8)]); c.shade(e & b, 1); c.shade(c.path([q(.07, .4), q(.12, .3), q(.15, .5), q(.11, .7), q(.07, .6)], 1, True) & b, -2)
        for u in (.36, .74): c.line([q(u, .02), q(u, .98)], "leather", 2.6, 2)
        return b
    b = c.area([q(0, .06), q(.04, 0), q(.96, 0), q(1, .06), q(1, .94), q(.96, 1), q(.04, 1), q(0, .94)]); c.round(b, m, l, 3); c.shade(b & (n > .24), .6); c.shade(b & (n < -.3), -.7)
    c.line([q(.03, .3), q(.97, .3)], m, l - 2.4); c.shade(c.area([q(.03, .32), q(.97, .32), q(.97, .4), q(.03, .4)]) & b, .7); c.shade(c.area([q(.03, .8), q(.97, .8), q(.97, 1), q(.03, 1)]) & b, -.7)
    for u in (.17, .77): c.put(c.area([q(u, .02), q(u + .07, .02), q(u + .07, .98), q(u, .98)]) & b, m, l - 1.9); X, Y = q(u + .035, .34); c.rect(X - 1, Y - 1, X + 2, Y + 2, "brass", 7)
    for u, v in ((.03, .06), (.97, .06), (.03, .94), (.97, .94)): X, Y = q(u, v); c.put(c.disc(X, Y, 2, 2) & b, "brass", 5 + (v < .5) * 1.6)
    if strap: c.line([q(.4, 0), q(.41, -3.4 / h), q(.59, -3.4 / h), q(.6, 0)], "leather", 2.8, 2, .8)
    if tag and w > 18:
        u, v = r.uniform(.3, .4), r.uniform(.5, .58); t = c.area([q(u, v), q(u + .2, v), q(u + .2, v + .26), q(u, v + .26)]) & b; c.put(t, ("bone", "teal", "ochre", "red")[seed % 4], 6.4, .8); c.shade(c.area([q(u, v + .16), q(u + .2, v + .16), q(u + .2, v + .26), q(u, v + .26)]) & t, -1.6)
    return b
KINDS = [("leather", 4.6, "箱"), ("olive", 4, "布"), ("leather", 3.6, "箱"), ("cloth", 4, "箱"), ("teal", 4.2, "箱"), ("ochre", 4.6, "布"), ("wood", 5, "箱"), ("cloth", 3.4, "布"), ("bone", 5, "卷"), ("rust", 4.6, "箱"), ("wood", 4, "布"), ("iron", 4.4, "箱")]
def heap(c, x0, x1, y, top, seed=0, skew=.45):
    """行李山：从后往前、从上往下一件件码，越往前越大。每件都压着下面的"""
    r = rng(seed, 2); f = lambda x: y - (y - top) * max(0, 1 - abs((x - (x0 + (x1 - x0) * skew)) / ((x1 - x0) * (skew if x < x0 + (x1 - x0) * skew else 1 - skew)))) ** .85; k = 0
    for row in range(6):
        t = row / 5; x = x0 + 6 + r.uniform(0, 14)
        while x < x1 - 6:
            m, l, kd = KINDS[(k * 5 + seed) % 12]; w = r.uniform(22, 34) * (.85 + .3 * t); h = w * r.uniform(.52, .72) * (.62 if kd == "卷" else 1); s = f(x); Y = s + (y - s) * t + h * .32 - (row == 5) * h * .82; k += 1
            if y - s > 4 + t * 6: bag(c, x, min(Y, y - h * .45), w, h, r.uniform(-.42, .42) * (1 - t * .72), m, l - .3, k + seed, kd, True, row > 3 or k % 3 == 0)
            x += w * r.uniform(.62, .86)
def drum(c, x, y0, y1, w0, w1, m, l, tilt=0.0, n=6):
    """机器上的一节：圆筒或喇叭口。按弯面分带，上沿吃光，下沿压暗"""
    y0, y1 = round(y0), round(y1)
    for y in range(max(0, y0), y1):
        h = (w0 + (w1 - w0) * ((y - y0) / max(1, y1 - y0)) ** 1.4) / 2; q = c.box(x - h, y, x + h, y + 1); st = np.round(np.clip((c.X - x) / h, -1, 1) * n) / n; c.put(q, m, l); c.nx[q] = (st * .95)[q]; c.ny[q] = -.9 if y == y0 else tilt
        if y == y1 - 1: c.shade(q, -1.4)
    c.shade(c.box(x - w1 / 2, y1, x + w1 / 2, y1 + 2), -.9)
def bell(c, x, y, w=206):
    """接收机的下半截：绕铜线的颈子、挂铭牌的鼓、一圈漏光的百叶、最底下那道厚铜箍。一节比一节宽"""
    Y = lambda d: y - d; drum(c, x, Y(130), Y(60), 92, 92, "iron", 3)
    for i in range(16): d = 126 - i * 4.4; drum(c, x, Y(d), Y(d - 3), 100, 100, "brass", 3.2 + (i % 4 == 1) * .6, 0)
    drum(c, x, Y(60), Y(54), 134, 134, "brass", 4.4); drum(c, x, Y(54), Y(34), 124, 124, "stone", 4); drum(c, x, Y(34), Y(28), 144, 144, "brass", 4.2)
    for d, a, b in ((28, 134, 146), (21, 152, 166), (14, 174, 192)):          # 一圈圈往外撑开的铁裙，圈与圈之间漏出一线光
        drum(c, x, Y(d), Y(d - 6), a, b, "iron", 3.4, .3); q = c.box(x - b / 2 + 3, Y(d - 6), x + b / 2 - 3, Y(d - 7)); u = np.abs(c.X - x) / (b / 2); c.put(q, "warp", 6.6 - np.floor(u * 4) * 1.1, 0)
    drum(c, x, Y(8), Y(0), w, w, "brass", 4.6)
    for R, d, us in ((100, 6, (-.95, -.62, -.2, .26, .66, .95)), (66, 32, (-.9, .9)), (62, 58, (-.92, -.3, .34, .92))):      # 大螺帽，几颗，不排成一溜
        for u in us: X = round(x + u * R); c.rect(X - 1, Y(d), X + 3, Y(d) + 3, "brass", 2.4); c.rect(X - 1, Y(d) - 1, X + 2, Y(d) + 2, "brass", 6); c.rect(X - 1, Y(d) - 1, X + 1, Y(d), "brass", 8.4)
    for s in (-1, 1):                                                        # 两边的吊臂、阀轮、压力表
        X = x + s * 62; c.line([(X, Y(50)), (X + s * 24, Y(50)), (X + s * 24, Y(34))], "brass", 4.4, 3); c.round(c.disc(X + s * 24, Y(42), 5, 5), "red" if s > 0 else "brass", 4.6, 2); c.put(c.disc(X + s * 24, Y(42), 2, 2), "iron", 1.6)
    n = noise(c.h, c.w, 9, 5, 21); q = c.box(x - w / 2, Y(130), x + w / 2, y); c.shade(q & (n > .35), .5, ("stone", "iron")); c.shade(q & (n < -.4), -.7, ("stone", "brass", "iron"))
    [c.shade(c.path([(x + d, Y(28)), (x + d + 1, Y(28) + 9)]), -.8) for d in (-50, 34)]
def hose(c, p, r=4, m="iron", l=3):
    """一节节的粗软管"""
    b = c.round(c.tube(p, r, r, 16), m, l, r); from .kit import curve
    q = curve(p, False, 26)
    for i in range(0, len(q) - 1, 3): x, y = q[i]; c.shade(c.disc(x, y, r + .5, r + .5) & ~c.disc(x + 1, y + .6, r + .6, r + .6) & b, -1.3)
def receipt_box(c, x, y):
    """吐收据的小机器：绿漆铁柜、铜嘴、一条吐个没完的纸"""
    c.round(c.area([(x - 14, y - 46), (x - 12, y - 49), (x + 12, y - 49), (x + 14, y - 46), (x + 14, y), (x - 14, y)]), "stone", 4.6, 5); n = noise(c.h, c.w, 5, 6, 4); c.shade(c.box(x - 14, y - 48, x + 14, y) & (n < -.4), -.8, "stone"); c.rect(x - 16, y - 4, x + 16, y, "iron", 3.4); c.rect(x - 16, y - 4, x + 16, y - 3, "iron", 5.6)
    ring(c, x, y - 52, 32, 4, "brass", 5); c.rect(x - 12, y - 44, x + 12, y - 31, "iron", 1.4); words(c, "15%", x + 1, y - 44, "warp", 7.5, 12, 0, 0, deep=0); c.rect(x - 7, y - 26, x + 7, y - 22, "brass", 5.6); c.rect(x - 5, y - 24, x + 5, y - 22, "iron", .6)
    [c.rect(x - 6 + i * 5, y - 14, x - 4 + i * 5, y - 7, "stone", 2.4) for i in range(3)]
def tape(c, p, w=6, l=8):
    """收据的纸带：正反面一段亮一段暗，边上接得上"""
    from .kit import curve
    q = curve(p, False, 10)
    for i in range(len(q) - 1):
        (a, b), (d, e) = q[i], q[i + 1]; t = math.atan2(e - b, d - a); k = l - 1.5 * abs(math.sin(t * 1.0 + .5)); c.put(c.area([(a, b), (d, e), (d + w * .2, e + w * .5), (a + w * .2, b + w * .5)]) | c.path([(a, b), (d, e)], 2), "bone", k, .9)
def trolley(c, x, y, l=1.4, load=True, seed=3):
    """站里的行李车：铁架、两只大轮，近景用，压暗"""
    if load: bag(c, x + 34, y - 36, 46, 28, 0, "leather", l + .4, seed); bag(c, x + 30, y - 58, 34, 17, -.06, "cloth", l + .3, seed + 2); bag(c, x + 66, y - 33, 24, 20, .0, "olive", l, seed + 4, "布")
    c.rect(x, y - 22, x + 84, y - 18, "iron", l + 2.4); c.ny[y - 22:y - 21, max(0, x):x + 84] = -1; c.line([(x + 1, y - 20), (x - 7, y - 66), (x - 14, y - 68)], "iron", l + 2, 3)
    for q in (18, 66): c.put(c.disc(x + q, y - 10, 11, 11), "iron", l); c.round(c.disc(x + q, y - 10, 11, 11) & ~c.disc(x + q, y - 10, 8, 8), "iron", l + .8, 2); c.put(c.disc(x + q, y - 10, 8, 8), "iron", .2, 0); [c.line([(x + q - math.cos(a) * 8, y - 10 - math.sin(a) * 8), (x + q + math.cos(a) * 8, y - 10 + math.sin(a) * 8)], "iron", l + .4) for a in (.3, 1.35, 2.4)]; c.put(c.disc(x + q, y - 10, 2, 2), "brass", l + 2)
def coatrack(c, x, y, l=1.6):
    """近景：没人来取的衣帽架。木杆、铜钩，一件大衣挂在领子上，两只袖子空垂着，旁边一把伞，顶上一顶帽子"""
    c.round(c.tube([(x, y + 8), (x, y - 60), (x, y - 152)], 2.6, 2.2, 90), "wood", l + 2, 2); c.round(c.disc(x + .5, y - 153, 4, 4), "wood", l + 2.6, 2)
    for s in (-1, 1): c.round(c.tube([(x, y - 134), (x + s * 9, y - 134), (x + s * 15, y - 139), (x + s * 16, y - 145)], 1.5, 1.3, 16), "brass", l + 2.8, 1)
    n = noise(c.h, c.w, 5, 26, 3); X = x + 15; Y = y - 138
    c.round(c.tube([(X + 11, Y + 16), (X + 17, Y + 42), (X + 15, Y + 70)], 6, 4.6, 40), "olive", l + .5, 4)                             # 后头那只袖子
    b = c.round(c.blob([(X - 4, Y + 2), (X - 15, Y + 9), (X - 19, Y + 30), (X - 20, Y + 70), (X - 24, Y + 112, 1), (X - 8, Y + 117), (X + 6, Y + 115), (X + 21, Y + 111, 1), (X + 16, Y + 66), (X + 15, Y + 26), (X + 12, Y + 8), (X + 4, Y + 1)]), "olive", l + .9, 7); c.shade(b & (n > .3), .5); c.shade(b & (n < -.3), -.6)
    for a, e in ((-10, -14), (9, 13)): q = c.area([(X + a - 1, Y + 40), (X + a + 1, Y + 40), (X + e + 3, Y + 114), (X + e - 3, Y + 114)]) & b; c.shade(q, -1); c.shade(np.roll(q, 1, 1) & ~q & b, 1)
    c.line([(X, Y + 14), (X + 1, Y + 60), (X - 1, Y + 115)], "olive", l - .6, 1); c.round(c.blob([(X - 3, Y), (X - 10, Y + 6), (X - 6, Y + 22), (X, Y + 12)]), "olive", l + 2, 2); c.round(c.blob([(X + 3, Y), (X + 9, Y + 6), (X + 6, Y + 22), (X, Y + 12)]), "olive", l + 1.2, 2)
    s_ = c.round(c.tube([(X - 14, Y + 14), (X - 21, Y + 40), (X - 19, Y + 72)], 6.4, 5, 40), "olive", l + 1.1, 4); c.shade(c.box(X - 26, Y + 66, X - 12, Y + 67) & s_, -1.2)
    for yy in (34, 54, 74): c.put(c.disc(X + 4, Y + yy, 1.5, 1.5), "brass", l + 4)
    U = x - 16; c.round(c.blob([(U - 2, y - 118), (U - 6, y - 100), (U - 5, y - 60), (U, y - 40, 1), (U + 5, y - 60), (U + 6, y - 100), (U + 2, y - 118)]), "red", l + .8, 4); c.line([(U, y - 116), (U - 1, y - 80), (U, y - 42)], "red", l - .4, 1); c.round(c.tube([(U, y - 118), (U, y - 136), (U + 1, y - 143), (U + 5, y - 141)], 1.5, 1.4, 20), "wood", l + 2.6, 1)
    c.round(c.blob([(x - 15, y - 155), (x - 12, y - 163), (x - 7, y - 171), (x, y - 169), (x + 6, y - 171), (x + 11, y - 163), (x + 15, y - 155)]), "leather", l + 1.2, 4); c.round(c.blob([(x - 23, y - 153), (x, y - 158), (x + 23, y - 154), (x, y - 150)]), "leather", l + 1.8, 2); c.shade(c.box(x - 12, y - 161, x + 12, y - 158) & (c.m == M["leather"]), -1.6)
