"""坐电梯才遇得到的五位，和电梯里要用的姿势。画法、坐标和 folk.py 一样：脚底正中 (0,0)，x 往右、y 往上，脸朝右。"""
import math, contextlib, numpy as np
from . import folk
from .folk import F, CX, W
from .kit import K, M, rng, noise
from folk3d.stride import Bone
@contextlib.contextmanager
def tall(h):
    """临时换一块高画布：贴着天花板的那位绳子很长"""
    a = folk.H, folk.FY; folk.H, folk.FY = h + 4, h
    try: yield
    finally: folk.H, folk.FY = a
def snail(o):
    """雨林星：蜗牛。壳就是家，有窗有烟囱，出门连房子一起带走"""
    f = F(); c = f.c; e = o.get("eye", 0); k = o.get("smoke", 0); z = o.get("reach", 0); f.R([(-27, 0), (-30, 3), (-20, 8), (0, 9), (12, 10), (21, 6), (22, 0)], "moss", 3.8, 4)
    f.T([(9, 7), (17, 16), (18, 29)], 6.4, 5.4, "moss", 5, 5); h = f.R([(11, 28), (11, 37), (17, 42), (25, 40), (28, 34), (25, 28), (18, 26)], "moss", 5.6, 5); f.S([(13, 30), (20, 27), (27, 31), (22, 25)], -1, h)
    for x, y, d in ((16, 40, -2), (23, 39, 3)): h_ = 12 - o.get("shy", 0) * 3 + (z if d > 0 else -z); f.T([(x, y), (x + d * .4, y + h_ * .5), (x + d + e, y + h_ - 1)], 1.4, 1.1, "moss", 5.4, 1); f.O(x + d + e, y + h_, 2.6, 2.6, "bone", 8, 2); f.D(x + d + 1 + e * 1.4, y + h_, 1.3, 1.6 if not o.get("shy") else .8, "cloth", 0)
    f.L([(21, 31), (25, 32), (27, 34)], "moss", 1.6); f.D(17, 33, 2, 1.4, "shell", 6, .7)
    b = f.R([(-24, 9), (-29, 21), (-26, 36), (-14, 45), (1, 42), (9, 31), (8, 17), (1, 8), (-12, 6)], "ochre", 4.8, 9); f.L([(6, 18), (-3, 11), (-16, 13), (-22, 24), (-15, 36), (-3, 34), (2, 25), (-5, 18), (-13, 22), (-11, 29)], "ochre", 2.4, 1); f.L([(6, 19), (-3, 12), (-15, 14), (-21, 24), (-15, 35)], "ochre", 6.6, 1)
    f.R([(-8, 20), (-8, 28), (-4, 31), (0, 28), (0, 20)], "wood", 3, 2); f.R([(-7, 21), (-7, 27), (-4, 29.4), (-1, 27), (-1, 21)], "lamp" if not o.get("dark") else "night", 7.4 - o.get("dim", 0) if not o.get("dark") else 2, 1, .1); f.L([(-4, 21), (-4, 29)], "wood", 2.4); f.R([(-9, 20), (1, 20), (1, 18), (-9, 18)], "wood", 5, 1)
    f.R([(-21, 38), (-15, 41), (-15, 50), (-21, 50)], "rust", 4.4, 2); f.R([(-23, 51), (-13, 51), (-13, 49), (-23, 49)], "rust", 5.6, 1)
    f.R([(11, 24), (24, 24), (25, 20), (18, 18), (10, 20)], "red", 4.6, 2); f.R([(20, 21), (24, 20), (23, 9), (19, 10)], "red", 5, 2)
    if k: [f.O(-18 - (q + k) % 3 * .8, 53 + q * 5 + k % 4, 1.6 + q * .8, 1.5 + q * .7, "bone", 6.4 - q, 2, .6) for q in range(3) if q * 5 + k % 4 < k * 3]
    return f
def moth(o):
    """夜面星：蛾子。翅膀收起来当斗篷，眼睛离不开灯"""
    f = F(); c = f.c; up = 2 if o.get("look") else 0
    for x, l in f.feet(((-4, 3), (5, 4)), "cloth", None, "leather", 3.6, 3.6, (2, 1.7, 1.5), w=2): f.L([(x, 14), (x, 4)], "cloth", l, 2, 1); f.R([(x - 3, 5), (x + 2, 5), (x + 7, 2), (x + 7, 0), (x - 3, 0)], "leather", l, 2)
    f.R([(-3, 50), (9, 50), (11, 34), (7, 16), (-2, 16)], "wool", 5, 4)
    for s, l in ((1, 3.4), (-1, 4.6)):
        p = [(0, 52), (-9, 48), (-17, 34), (-22, 14), (-15, 10, 1), (-10, 13), (-5, 8, 1), (-1, 16), (2, 36)] if s < 0 else [(6, 52), (13, 46), (17, 32), (19, 16), (13, 11, 1), (10, 15), (7, 26), (4, 40)]
        w = f.R(p, "plum", l, 5); f.S([(-20, 18), (-13, 15), (-5, 12), (-6, 18), (-14, 22)] if s < 0 else [(18, 20), (13, 15), (10, 19), (14, 24)], 1.6, w)
        if s < 0: f.O(-11, 30, 4.4, 5, "ochre", 5.4, 2); f.O(-11, 30, 2.4, 3, "cloth", .8, 1); f.D(-12, 31.4, .8, .8, "bone", 9); [f.L([(-3, 48), (x, y)], "plum", l - 1.4) for x, y in ((-13, 40), (-18, 24), (-9, 16))]
    q = f.R([(-8, 53), (-10, 47), (-3, 43), (6, 42), (13, 46), (12, 53), (3, 57)], "bone", 6, 4); f.fur(q, "bone", 3, 1, .16, 5)
    h = f.R([(-6, 55 + up), (-7, 64 + up), (0, 70 + up), (9, 69 + up), (14, 62 + up), (11, 54 + up), (3, 52 + up)], "wool", 6, 5); f.O(8, 61 + up, 4.6, 5.2, "cloth", .8, 3); f.D(6.6, 63.4 + up, 1.4, 1.5, "lamp", 9); f.D(10, 59 + up, .8, .8, "lamp", 6); f.O(-1, 62 + up, 2.2, 3.2, "cloth", 1, 2)
    for x, d in ((-1, -1), (6, 1)):
        P = [(x, 69 + up), (x + d * 5, 77 + up), (x + d * 12, 81 + up)]; f.L(P, "ochre", 5.4); [f.L([(x + d * (3 + i * 3), 74 + i * 2.4 + up), (x + d * (6 + i * 3), 72.6 + i * 2.4 + up)], "ochre", 6.4) for i in range(3)]
    folk.hold(f, 15, 27, "wool", 6.4); f.arm((6, 45), (13, 38), (15, 32), "wool", 5.4, (2.8, 2, 1.9, 1.4), None, 1, 5, 0, 1); folk.grip(f, 15, 27, 20, 14, "plum", 5, 9, ("ochre", 7)); folk.hold(f, 15, 27, "wool", 6.4, False); return f
def cactus(o):
    """旱原星：种在盆里的仙人掌。一蹦一蹦地走，周围自动空出一圈"""
    f = F(); c = f.c; f.R([(-13, 19), (13, 19), (10, 2), (7, 0), (-7, 0), (-10, 2)], "rust", 4.6, 5); f.R([(-15, 23), (15, 23), (14, 18), (-14, 18)], "rust", 5.4, 3); f.L([(-11, 9), (0, 7), (11, 9)], "leather", 3, 2); c.rect(CX - 2, folk.FY - 10, CX + 3, folk.FY - 5, "brass", 7)
    f.R([(-12, 24), (12, 24), (9, 21), (-9, 21)], "leather", 1.8, 2)
    for p, l in (([(-10, 38), (-20, 38), (-22, 46), (-21, 54)], 4), ([(10, 33), (18, 33), (20, 41), (19, 47)], 5)): f.T(p, 4.8, 4.2, "olive", l, 4)
    b = f.R([(-10, 23), (-12, 40), (-11, 57), (-5, 66), (5, 66), (11, 57), (12, 40), (10, 23)], "olive", 5, 8)
    for x in (-7, 0, 7): f.L([(x, 24), (x * 1.1, 44), (x * .8, 63)], "olive", 3.4)
    r = rng(12); ys, xs = np.nonzero(c.m == M["olive"])
    for i in r.choice(len(ys), 46, replace=False):
        if abs(xs[i] - CX - 4) > 7 or not 46 < folk.FY - ys[i] < 58: c.rect(xs[i], ys[i], xs[i] + 1, ys[i] + 2, "bone", 7.4, .7)
    f.eye(1, 54, 1); f.eye(8, 54, 1); f.L([(3, 48), (6, 47), (9, 48)] if not o.get("smile") else [(2, 49), (6, 46), (10, 49)], "olive", 1); f.D(0, 50, 1.6, 1, "shell", 6, .6); f.D(10, 50, 1.2, 1, "shell", 6, .6)
    f.R([(-19, 63), (0, 68), (19, 63), (0, 60)], "ochre", 5.4, 3); f.R([(-9, 65), (-7, 74), (0, 76), (7, 74), (9, 65), (0, 67)], "ochre", 6, 4); f.L([(-9, 67), (0, 69), (9, 67)], "red", 4.6, 2); [f.O(-8 + a, 71 + d, 2, 2, "shell", 7, 1) for a, d in ((-2, 0), (1, 2), (1, -2))]; f.D(-8, 71, 1, 1, "lamp", 9); return f
def kettle(o):
    """锅炉星：一只铜壶。肚子里烧着火，壶嘴是鼻子，停站的时候会冒一口气"""
    f = F(); c = f.c; v = o.get("lid", 0); p = o.get("look", 0); w = o.get("fire", 0)      # lid：盖子顶起来；look：眼珠；fire：炉火；puff：冒到第几口
    for x, l in f.feet(((-8, 3), (7, 4)), "iron", None, "leather", 3.6, 3.6, (3, 2.8, 2.6), [(-4.4, .6), (-2, 2.6), (3, 2.6), (7, -.4), (7.6, -2.6), (-4.4, -2.6)], 5, 1.1): f.R([(x - 3, 14), (x + 3, 14), (x + 3, 4), (x - 3, 4)], "iron", l, 2); f.R([(x - 5, 5), (x + 4, 5), (x + 8, 2), (x + 8, 0), (x - 5, 0)], "leather", l, 2)
    f.T([(14, 32), (22, 35), (25, 44), (31, 46)], 4, 2.6, "brass", 5, 3)
    b = f.R([(-17, 14), (-21, 27), (-17, 42), (-7, 49), (7, 49), (17, 42), (21, 27), (17, 14), (6, 9), (-6, 9)], "brass", 4.6, 9); f.L([(-20, 25), (0, 22), (20, 25)], "brass", 2.8); f.L([(-20, 24), (0, 21), (20, 24)], "brass", 7)
    f.R([(-8, 11), (-8, 19), (0, 21), (8, 19), (8, 11)], "iron", 2, 2); f.R([(-6, 12), (-6, 17.6), (0, 19), (6, 17.6), (6, 12)], "lamp", 5.6, 1, 0); f.D(w - 1 if w else 0, 14 + w * .6, 3.6 - w * .5, 2 + w * .5, "lamp", 8 + w * .5, 0); [f.L([(x, 11), (x, 19)], "iron", 2) for x in (-4, 0, 4)]
    v and f.L([(-11, 47), (0, 45.6), (11, 47)], "iron", .8, 2); f.R([(-12, 47 + v), (-9, 54 + v), (0, 57 + v), (9, 54 + v), (12, 47 + v), (0, 45 + v)], "brass", 5.6, 4); f.L([(-12, 48 + v), (0, 46 + v), (12, 48 + v)], "brass", 2.4); f.O(0, 59 + v, 3, 3, "red", 5, 2)
    f.D(5, 37, 4.2, 4.2, "iron", 2.4); f.D(5, 37, 3.2, 3.2, "bone", 8); f.D(6.4 + p, 36.6, 1.4, 1.7, "cloth", 0); f.D(-5, 37, 3.6, 4.2, "iron", 2.4); f.D(-5, 37, 2.6, 3.2, "bone", 7.4); f.D(-3.8 + p, 36.6, 1.3, 1.7, "cloth", 0); o.get("blink") and [f.D(x, 37, 3.4, 3.4, "brass", 5) for x in (5, -5)] and [f.L([(x - 3, 36), (x + 3, 36)], "brass", 1.8) for x in (5, -5)]; f.L([(-2, 29), (4, 28), (9, 30)], "brass", 1.8)
    f.T([(-17, 36), (-24, 44), (-20, 55), (-9, 56)], 1.8, 1.8, "leather", 4, 1)
    with f.swing(1, -15, 33, 1.3): f.pix(-21, 17, (".565.", "56665", "5.5.5"), "iron", .7); f.arm((-15, 33), (-23, 25), (-20, 17), "iron", 4.6, (2.2, 1.9, 1.8, 1.5), None, 1, 3, .3, 1); f.D(-15.5, 32.4, 1.4, 1.4, "brass", 6.4, .6); f.D(-22.4, 26, 1.2, 1.2, "brass", 6, .6)
    n = noise(folk.H, W, 5, 5, 8); c.shade(b & (n > .4), .8, "brass"); c.shade(b & (n < -.45), -.9, "brass")
    k = o.get("puff", 0)
    for i in range(min(3, k)): f.O(33 + i * 4 + k, 49 + i * 5 + k * 2, 2 + i * .9, 1.8 + i * .8, "bone", 7 - i, 2, .6)
    return f
def bat(o):
    """洞穴星：蝙蝠。倒挂在车顶的横杆上睡着了，坐过了站（画的时候正着画，用的时候倒过来）"""
    f = F(); c = f.c; w = o.get("wake", 0); g = o.get("br", 0); q_ = o.get("ear", 0); p = o.get("look", 0)      # wake：1 睁一条缝，2 睁圆；br：肚子鼓一格；ear：耳朵抖
    for x in (-4, 4): f.T([(x, 12), (x, 5)], 1.6, 1.4, "hide", 4, 1); f.pix(x - 2, 5, (".565.", "46564", "36463", "35353", "2.2.2"), "hide", .6)      # 三根脚趾并着，从前头扣住铜杆
    b = f.R([(-9, 14), (-13 - g, 30), (-11, 45), (0, 50), (11, 45), (13 + g, 30), (9, 14), (0, 10)], "hide", 4.4, 6); f.fur(b, "hide", 4, .8, .1, 4)
    for s, l in ((-1, 3), (1, 3.8)): q = f.R([(s * 10, 46), (s * (16 + g), 36), (s * (15 + g), 20), (s * 9, 10), (s * 2, 9, 1), (s * 1, 24), (s * 3, 38)], "plum", l, 5); [f.L([(s * 9, 45), (s * a, d)], "plum", l + 1.6) for a, d in ((13, 22), (6, 12))]; f.O(s * 10, 46, 2, 2, "hide", 5, 1)
    f.R([(-6, 27), (6, 27), (6, 17), (-6, 17)], "leather", 4.8, 2); f.L([(-6, 23), (6, 23)], "leather", 2.4); c.rect(CX - 1, folk.FY - 24, CX + 2, folk.FY - 21, "brass", 8)
    for s, l in ((-1, 4), (1, 5)): f.R([(s * 3, 60), (s * 9, 58), (s * 15 + (q_ * 3 if s > 0 else 0), 70), (s * 12 + (q_ * 3 if s > 0 else 0), 74 - q_, 1), (s * 6, 68)], "hide", l, 3); f.R([(s * 6, 61), (s * 9, 60), (s * 13 + (q_ * 3 if s > 0 else 0), 70 - q_), (s * 9 + (q_ * 2 if s > 0 else 0), 68 - q_)], "shell", 5, 2)
    h = f.R([(-9, 48), (-11, 56), (-6, 63), (6, 63), (11, 56), (9, 48), (0, 45)], "hide", 5.2, 5); f.R([(-3, 52), (3, 52), (4, 49), (0, 47), (-4, 49)], "shell", 6, 2); f.D(-1.4, 50, .7, .8, "shell", 1); f.D(1.6, 50, .7, .8, "shell", 1)
    if w == 1: [(f.D(x, 55.6, 2.6, 1.3, "bone", 8), f.D(x, 55.4, 1, 1, "cloth", 0)) for x in (-5, 5)]
    elif w: [(f.D(x, 56, 3, 3.2, "bone", 8.6), f.D(x + p, 55.4, 1.4, 1.6, "cloth", 0)) for x in (-5, 5)]
    else: [f.L([(x - 2, 56), (x, 55), (x + 2, 56)], "hide", 1) for x in (-5, 5)]
    f.L([(-3, 47.6), (0, 47), (3, 47.6)], "hide", 1.4); f.R([(-7, 47), (7, 47), (8, 43), (0, 41), (-8, 43)], "ochre", 5, 2); return f
def hermit_sit(o):
    """寄居蟹把箱子放平，坐在上头"""
    f = F(); c = f.c; w = o.get("shy", 0); w = 3 if w is True else w; p = o.get("look", 0); L_ = o.get("clawl", 0); R_ = o.get("clawr", 0); X, Y = CX - 19, folk.FY - 23; b = c.box(X, Y, X + 38, Y + 23); [b.__setitem__((d, a), False) for a in (X, X + 37) for d in (Y, Y + 22)]; c.round(b, "leather", 4.8, 4); n = noise(folk.H, W, 6, 5, 2); c.shade(b & (n > .3), .7); c.shade(b & (n < -.4), -.7); c.rect(X, Y + 7, X + 38, Y + 8, "leather", 2.2); c.rect(X, Y + 8, X + 38, Y + 9, "leather", 6.2)
    for q in (7, 28): c.rect(X + q, Y, X + q + 4, Y + 23, "leather", 2.8); c.rect(X + q + 1, Y + 6, X + q + 3, Y + 10, "brass", 7)
    c.rect(X + 13, Y + 12, X + 21, Y + 18, "bone", 7, .8); c.rect(X + 14, Y + 13, X + 17, Y + 15, "red", 5, .8); [c.rect(a, d, a + 3, d + 3, "brass", 5.6) for a in (X, X + 35) for d in (Y + 1, Y + 19)]
    for d, l in ((-9, 3.4), (-3, 4), (5, 4.4)): f.T([(d, 27), (d + (5 if d > 0 else -4), 25), (d + (7 if d > 0 else -6), 17)], 1.9, 1, "shell", l, 1)
    f.R([(-10, 23), (-12, 32), (-6, 39), (5, 39), (11, 32), (9, 23), (0, 22)], "shell", 5, 5); r = rng(6); [f.D(x, y, 1, .9, "shell", l, .8) for x, y, l in ((-5, 35, 7), (0, 37, 6.6), (-3, 29, 3.6), (4, 33, 7))]
    for x, y, e in ((-1, 37, 47 - w * 2.6), (5, 36, 45 - w * 2.4)): f.T([(x, y), (x + 1, e - 5), (x + 2, e)], 1.4, 1.1, "shell", 5, 1); f.O(x + 2, e + 1, 2.8, 2.8, "bone", 8, 2); f.D(x + 3 + p, e + 1, 1.3, 1.5 if w < 2 else .6, "cloth", 0)
    f.L([(1, 26), (4, 25), (7, 27)], "shell", 2)
    for x, l, u, op in ((-13, 4, L_, 0), (13, 6, R_, R_ > 1)): f.T([(x * .6, 30), (x, 28 + u)], 2.4, 2.2, "shell", l - 1, 2); f.R([(x - 5, 23 + u), (x - 6, 29 + u), (x - 1, 33 + u + op), (x + 5, 31 + u + op * 2), (x + 2, 28 + u, 1), (x + 6, 26 + u - op), (x + 3, 22 + u)], "shell", l, 4)
    return f
NEW = dict(snail=snail, moth=moth, cactus=cactus, kettle=kettle, bat=bat); POSE = dict(hermit_sit=hermit_sit)
NAME = dict(snail="雨林星 背着房子", moth="夜面星 离不开灯", cactus="旱原星 种在盆里", kettle="锅炉星 一肚子火", bat="洞穴星 坐过了站", hermit_sit="潮滩星 坐在箱子上")
folk.WHO.update(NEW); ALL = {**folk.WHO, **POSE}
# 走路：骨架见 planets/tools/folk3d/，参数同 bones.Gait。stride 一只脚踩着地往后走多远；top 肩高，再往上头稳着；hem 衣服从多高往下被腿顶着、拖着
GAIT = dict(
    stilt=dict(hip=37, stride=19, lift=7, bob=1.3, sway=.8, lean=2, twist=8, swing=20, back=True, wide=2, foot=2, toe=7, top=62),
    yak=dict(hip=14, stride=11, lift=3, bob=1.3, sway=2.2, lean=1, twist=7, swing=8, roll=4.4, soft=1.2, wide=6, foot=3, toe=6, top=46, hem=28),
    angler=dict(hip=20, stride=12, lift=4, bob=1.4, sway=1.8, lean=2, twist=7, swing=16, roll=2.4, wide=5, foot=3, toe=8, top=44),
    trio=dict(hip=12, stride=11, lift=3.6, bob=1.3, sway=1.4, lean=2, twist=8, swing=16, roll=2.4, wide=4, foot=2.6, toe=8, top=62, hem=34),
    cairn=dict(hip=15, stride=12, lift=4, bob=1.4, sway=2.2, lean=0, twist=8, swing=22, roll=3.4, wide=6, foot=4, toe=7, top=41),
    moth=dict(hip=19, stride=13, lift=4.4, bob=1.4, sway=.9, lean=2, twist=8, swing=10, wide=2, foot=2.4, toe=6, top=52, hem=40),
    kettle=dict(hip=15, stride=11, lift=4.2, bob=1.5, sway=1.8, lean=0, twist=8, swing=20, roll=4, wide=5, foot=2.6, toe=7, top=99))
HIP = GAIT; N = 12                                                         # 一圈几帧
CYCLE = {**{k: v["stride"] / .6 for k, v in GAIT.items()}, "cactus": 13, "snail": 14}      # 走一圈往前几格。仙人掌一蹦 13 格，和 rider.gd 一样
STEP = {k: round(v / 4, 3) for k, v in CYCLE.items()}
def crawl(t):
    """蜗牛：肚子底下一道波从尾巴推到头，身子一伸一缩，壳慢半拍"""
    s = lambda q: math.sin(math.tau * (t - q)); return lambda x, y: ((s(0) * 2.2 * max(-1, min(1, x / 24)) if y < 12 else s(0) * 2.2 * max(0, min(1, (x - 6) / 10)) + s(.18) * 1.0 * (x <= 6)), (max(0, math.sin(math.tau * (x / 26 - t))) * 1.4 if y < 9 else (s(.2) * .7 if x <= 9 else s(.05) * .9)))
def hop(t):
    """仙人掌：落地压扁、腾空拉长，盆是硬的；帽子和两条胳膊晚一拍。t=0 落地"""
    a = -math.cos(math.tau * t); b = -math.cos(math.tau * (t - .14)); return lambda x, y: (0, 0) if y < 23 else (-a * x * .05, a * (y - 23) * .05 + (b * 1.1 if abs(x) > 13 or y > 60 else 0))
_k = {}
def person(who, flip=False, phase=None, hang=False, high=0, **o):
    """一位旅客的画布（没打光）。phase：走到第几步（0 到 1）；hang：倒挂；high：高画布"""
    n = None if phase is None or who not in CYCLE else int(phase * N) % N; key = (who, flip, n, hang, high, tuple(sorted(o.items())))
    if key not in _k:
        with (tall(high) if high else contextlib.nullcontext()):
            fy = folk.FY
            if n is not None and who in GAIT:
                g = dict(GAIT[who]); top, hem = g.pop("top"), g.pop("hem", None); folk.BONE = b = Bone(g, n / N); b.top = top
                try: c = ALL[who](o).walked(hem)
                finally: folk.BONE = None
            else:
                c = ALL[who](o).c
                if n is not None: c = folk.move(c, (crawl if who == "snail" else hop)(n / N))
            if hang: c.upend()
            if flip: c.flip()
        _k[key] = (c, fy)
    c, fy = _k[key]; o_ = K(c.w, c.h)
    for n in ("m", "l", "q", "a", "nx", "ny", "k", "j"): setattr(o_, n, getattr(c, n).copy())
    return o_, fy
