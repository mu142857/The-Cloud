"""擦鞋那一家的四位客人：腿、脚、鞋头上照出来的脸，还有拿布的两条触手。
脚的原点都在鞋跟正底下。每种脚给两张：灰的、擦亮的，和一块能擦的形状、一块照得出人的形状。"""
from .board import *
from . import shoes as S

yy, xx = np.mgrid[:H, :W]
SPAN = 37                     # 两只手离布中间多远


def at(x, y, s): return lambda q: [(x + a * s, y + b * s) for a, b in q]


# ---------------------------------------------------------------- 照出来的脸

def mug(k, who, x, y, a, z=1.0, lid=0.0, look=(0, 0), grin=0.0, dim=0.0):
    """鞋头是弯的，脸照在上头两边往后收。a 是照得出人的那块。z 多大。dim 还没照清楚，压暗几档。"""
    b = B(k.w, k.h); T = at(x, y, z); p = lambda q, m, lo, hi, r=5: b.vol(b.blob(T(q)), m, lo - dim, hi - dim, max(2, r * z), 3, .2); o = lambda cx, cy, rx, ry, m, l: b.put(b.disc(x + cx * z, y + cy * z, rx * z, ry * z), m, max(0, l - dim))
    eye = lambda cx, cy, r, white=("cloth", 10.4), pr=None: b.eye(x + cx * z, y + cy * z, r * z, r * z * .96, look, lid, white, 0, (pr or r * .5) * z)
    if who == "owl":
        p([(-24, 20), (-23, -6), (-25, -21), (-14, -14), (0, -15), (14, -14), (25, -21), (23, -6), (24, 20)], "wood", 2.4, 7.4, 9); p([(-8, 18), (-15, 6), (0, 4), (15, 6), (8, 18)], "skin", 4, 9, 5)
        for s in (-1, 1):
            p([(s * 1, 6), (s * 2, -8), (s * 12, -12), (s * 20, -6), (s * 19, 6), (s * 10, 11)], "skin", 5, 10, 6); eye(s * 10, -1, 6.6, ("gold", 10), 3.2)
            b.shade(b.path(T([(s * 2, -10), (s * 10, -14), (s * 20, -12)]), 2), -2.5)
        p([(-3, 3), (3, 3), (1, 11), (-1, 11)], "amber", 5, 10, 2)
        o(0, -17, 17, 2.6, "cloth", 1.6); b.vol(b.area(T([(-11, -34), (11, -34), (12, -17), (-12, -17)])), "cloth", .4, 3, 5 * z); b.put(b.area(T([(-12, -21), (12, -21), (12, -18), (-12, -18)])), "wine", max(0, 5 - dim))
    if who == "centipede":
        for s in (-1, 1): b.limb(T([(s * 6, -13), (s * 11, -21), (s * 20, -23), (s * 26, -18)]), 1.7 * z, 1.1 * z, "copper", 3 - dim, 8 - dim)
        p([(-20, 18), (-21, -3), (-12, -16), (0, -18), (12, -16), (21, -3), (20, 18)], "copper", 2, 8.4, 9)
        for s in (-1, 1): eye(s * 8.4, -3, 6.2)
        if z > .5: q = b.path(cur(T([(-8, 8), (0, 11 + 2 * grin), (8, 8)]), False, 5), 1); b.put(q, "wine", 1)
        for s in (-1, 1): p([(s * 13, 4), (s * 18, 4), (s * 17, 8), (s * 13, 8)], "pink", 5, 8, 2)
    if who == "goat":
        for s in (-1, 1): b.limb(T([(s * 8, -14), (s * 13, -25), (s * 23, -26), (s * 26, -17)]), 4.2 * z, 1.6 * z, "gold", 2 - dim, 8 - dim, fold=.5); p([(s * 13, -8), (s * 27, -10), (s * 29, -4), (s * 15, -1)], "cloth", 4, 8.6, 4)
        p([(-14, -12), (0, -17), (14, -12), (14, 2), (9, 16), (0, 20), (-9, 16), (-14, 2)], "cloth", 4.4, 10.4, 8); p([(-6, 7), (0, 5), (6, 7), (5, 14), (0, 16), (-5, 14)], "pink", 5, 8.4, 3)
        for s in (-1, 1):
            e = b.disc(x + s * 8 * z, y - 3 * z, 5 * z, 4.4 * z); vis = e & (yy > y - (3 + 4.4 - 8.8 * lid) * z); b.put(e, "cloth", 4); b.put(vis, "amber", 10); b.put(b.disc(x + (s * 8 + look[0] * 2) * z, y + (-3 + look[1]) * z, 3 * z, 1.2 * z) & vis, "cloth", 0)      # 羊眼睛是横的
            b.put(b.path(T([(s * 2, 9), (s * 4, 10)]), 1), "wine", 1)
        p([(-4, 18), (4, 18), (2, 31), (-2, 31)], "cloth", 5, 9, 3)
    if who == "lizard":
        p([(-25, 12), (-21, -5), (-10, -13), (0, -12), (10, -13), (21, -5), (25, 12), (12, 20), (-12, 20)], "liz", 3, 9, 9)
        for s in (-1, 1): p([(s * 5, -8), (s * 8, -18), (s * 17, -18), (s * 20, -6), (s * 12, -1)], "liz", 4, 9.4, 5); eye(s * 12.4, -10, 6, ("gold", 10.4), 2.6)
        q = b.path(cur(T([(-17, 8), (-8, 12 - 3 * grin), (8, 12 - 3 * grin), (17, 8)]), False, 5), 1); b.put(q, "wine", 1)
    on = (b.m > 0) & a
    for n in "mlrg": getattr(k, n)[on] = getattr(b, n)[on]


DEEP = {"goat": ("horn", 3.4), "lizard": ("wine", 2.6), "owl": ("glass", 2.2), "centipede": ("glass", 2.2)}


def mirror(k, a, x, y, s, who, **q):
    """鞋头：底下一块深的，里头是脸，上沿一道亮，下沿一道地面反上来的暖光。"""
    k.put(a, *DEEP[who]); k.shade(a & (yy < y - 6 * s), .9); mug(k, who, x, y, a, **q)
    edge = a & ~(np.roll(a, 1, 1) & np.roll(a, -1, 1) & np.roll(a, 1, 0) & np.roll(a, -1, 0)); k.shade(edge, -2 if who in ("owl", "centipede") else -.7)
    top = a & ~np.roll(a, 1, 0); top2 = a & ~np.roll(a, 2, 0); k.put(top2 & (xx < x + 6 * s), "shoe", 9.6); k.put(top & (xx < x + 2 * s), "shoe", 11)


# ---------------------------------------------------------------- 四种脚：paint(k, 亮不亮) → 能擦的形状

TOE = [(82, -2), (78, -16), (84, -27), (99, -28), (114, -20), (122, -8), (117, 0)]


def ox(k, x, y, s, lit): return S.shoe(k, x, y, 1 if lit else 0, None, s, lace=s > .6)
def ox_toe(k, x, y, s): return k.blob(at(x, y, s)(TOE), 6) & k.blob(at(x, y, s)(S.OX), 5), (x + 100 * s, y - 12.5 * s, s * .84)


HOOF = [(-3, 2), (0, -20), (10, -42), (24, -50), (50, -49), (66, -38), (84, -24), (100, -9), (106, 6), (98, 10), (40, 10), (4, 10)]


def hoof(k, x, y, s, lit):
    """羊蹄：两瓣，中间一道深缝，外头那瓣在后面、长一截。灰的时候发白起皮，擦亮了像磨过的牛角。"""
    T = at(x, y, s); far = k.blob(T([(q[0] * 1.02 + 20, q[1] * .98 - 5) for q in HOOF]), 5) & (yy < y + 5 * s); near = k.blob(T(HOOF), 5) & (yy < y + 9 * s); k.under(near | far, round(8 * s), round(3 * s), -1.2)
    m = "horn" if lit else "dull"; k.vol(far, m, *((.6, 5) if lit else (1, 6)), 13 * s, 5, .3); k.under(near, 5, -2, -2.6, only=m); k.under(near, 2, -1, -1.6, only=m); k.vol(near, m, *((.8, 6.6) if lit else (3, 9.4)), 17 * s, 7, .35)
    for q in ([(4, -17), (36, -20), (68, -17), (90, -6)], [(1, -5), (40, -7), (76, -6), (101, 1)], [(10, -31), (34, -35), (56, -31), (72, -22)]):      # 蹄子一圈一圈长出来的纹
        a = k.path(cur(T(q), False, 7), 1) & near; k.shade(a, -1.3); k.shade(np.roll(a, 1, 0) & near, .8)
    if lit:
        for q, l in (([(14, -41), (27, -46), (23, -28), (12, -12), (6, -16)], 8), ([(17, -39), (23, -42), (19, -28), (13, -23)], 11), ([(50, -44), (62, -36), (78, -23), (74, -22), (57, -34), (47, -41)], 8.6), ([(56, -39), (66, -32), (62, -32), (54, -39)], 11), ([(24, 3), (54, 2), (80, 4), (54, 6)], 6)): k.put(k.blob(T(q), 4) & near, "horn", l)
        k.put(k.blob(T([(82, -42), (98, -28), (114, -12), (108, -14), (92, -29), (78, -41)]), 4) & far & ~near, "horn", 7.4)
    else:
        for q in ([(20, -27), (32, -30), (38, -24), (26, -21)], [(56, -14), (70, -14), (74, -8), (60, -7)], [(10, -9), (18, -11), (20, -3), (10, -2)]): k.shade(k.blob(T(q), 4) & near, 1.2)
    return near


def hoof_toe(k, x, y, s): return k.blob(at(x, y, s)([(49, 5), (44, -10), (50, -26), (62, -31), (80, -20), (94, -5), (92, 6)]), 6) & k.blob(at(x, y, s)(HOOF), 5) & (yy < y + 6 * s), (x + 68 * s, y - 8 * s, s * .86)


SLICK = [(-5, -8), (-8, -30), (-4, -46), (8, -50), (40, -48), (52, -40), (66, -29), (90, -24), (116, -19), (138, -9), (150, 2), (120, 5), (60, 3), (44, -4)]


def slick(k, x, y, s, lit=True):
    """新鞋：尖头，酒红拼奶白，鞋底干干净净一点没磨。"""
    T = at(x, y, s); up = k.blob(T(SLICK), 5); sole = k.area(T([(-7, -7), (38, -7), (62, 2), (148, 1), (152, 4), (120, 9), (66, 8), (54, 5), (40, 0), (-6, 0)])); heel = k.area(T([(-6, -2), (32, -2), (28, 9), (-4, 9)])); k.under(up | sole | heel, round(8 * s), round(4 * s), -1.2)
    k.vol(up, "wine", 1.4, 8, 15 * s, 6, .25); mid = k.blob(T([(30, -60), (56, -44), (70, -27), (76, 6), (44, 8), (34, -10), (24, -24)]), 5) & up; k.vol(mid, "cloth", 4.4, 10.6, 12 * s, 4, .25)
    for q in ([(30, -50), (24, -24), (34, -10), (44, 4)], [(52, -40), (68, -28), (76, 4)]): a = k.path(cur(T(q), False, 7), 1) & up; k.shade(a, -2.4); k.shade(np.roll(a, 1, 1) & up, 1.2)
    for q, l in (([(76, -26), (100, -21), (124, -13), (118, -11), (96, -17), (76, -21)], 10), ([(92, -21), (112, -16), (108, -14), (92, -18)], 11), ([(-4, -40), (1, -46), (6, -46), (3, -24), (-2, -14)], 9.4)): k.put(k.blob(T(q), 4) & up, "wine", l)
    k.put(k.blob(T([(40, -44), (50, -38), (56, -26), (50, -28), (42, -38)]), 4) & mid, "cloth", 11)
    [k.limb(T([(34 + i * 6, -47 + i * 5), (41 + i * 6, -43 + i * 5), (48 + i * 6, -45 + i * 5)]), 1.7, 1.5, "wine", 2, 7) for i in range(3)]
    k.vol(sole | heel, "gold", 3, 9, 3, 7); k.put(k.path(T([(-6, -7), (38, -7), (62, 2), (149, 1)]), 1), "gold", 9); return up


def slick_toe(k, x, y, s): return k.blob(at(x, y, s)([(84, -1), (81, -12), (88, -22), (106, -19), (124, -11), (136, -2), (126, 3)]), 6) & k.blob(at(x, y, s)(SLICK), 5), (x + 105 * s, y - 8.6 * s, s * .62)


# ---------------------------------------------------------------- 腿

def trousers(k, x, y, s, m="stone", lo=1.6, hi=7, seed=2, sock="wine", stripe=True): S.leg(k, x, y, m, lo, hi, s, seed, stripe, sock)


def goat_leg(k, x, y, s):
    """裤腿卷到膝盖底下，小腿一圈圈白毛，盖住蹄子口。"""
    T = at(x, y, s); shin = k.blob(T([(2, -40), (-8, -60), (-13, -84), (-14, -104), (30, -104), (30, -84), (40, -64), (58, -46), (30, -36)])); k.under(shin, 7, 6, -1.2); k.vol(shin, "cloth", 3.4, 9.6, 17 * s, 4, .7)
    for i, (a, b) in enumerate(((-4, -84), (12, -88), (26, -82), (-1, -70), (16, -74), (32, -67), (3, -56), (20, -60), (38, -54), (10, -44), (28, -47), (46, -44))):      # 一绺一绺的毛，尖朝下
        q = k.blob(T([(a - 9, b - 8), (a, b - 11), (a + 9, b - 8), (a + 6, b + 7), (a + 2, b + 15), (a - 4, b + 7)]), 4); k.under(q, 1, 3, -1.3, only="cloth"); k.vol(q, "cloth", 4.6, 10.4, 6 * s, i, .3)
    S.leg(k, x - 14 * s, y - 26 * s, "wood", 2, 7, s, 5, False, "cloth"); cuff = k.blob(T([(-28, -100), (-22, -109), (4, -108), (30, -104), (38, -97), (35, -86), (6, -86), (-24, -89)])); k.under(cuff, 3, 6, -1.6); k.vol(cuff, "wood", 3.4, 8.6, 7 * s, 9); k.shade(k.path(cur(T([(-24, -96), (6, -93), (36, -91)]), False, 6), 1) & cuff, -1.6)


def lizard_leg(k, x, y, s):
    """裤子短一截，故意露出脚脖子和鞋。"""
    T = at(x, y, s); g = "liz"; shin = k.blob(T([(2, -40), (4, -62), (4, -84), (34, -86), (36, -62), (42, -42), (22, -36)])); k.under(shin, 6, 5, -1.2); k.vol(shin, g, 3, 9, 12 * s, 3)
    for a, b in ((8, -74), (18, -78), (27, -72), (10, -64), (21, -66), (31, -60), (13, -54), (25, -54)): k.shade(k.blob(T([(a, b - 4), (a + 5, b), (a, b + 4), (a - 5, b)]), 4) & shin, 1.2 if (a + b) % 2 else -1)
    S.leg(k, x - 3 * s, y - 17 * s, "gold", 2, 8.4, s, 6, False, "gold")


# ---------------------------------------------------------------- 布和手

def cloth(k, x, y, slope, lag, wave):
    """x, y 是布中间贴着鞋的地方上头那一点。slope 右手比左手低几格，lag 布让鞋拖着往哪边歪。两头各多出一小截，从手心里翘出来。"""
    x0, x1, y0, y1 = x - SPAN, x + SPAN, y - slope / 2, y + slope / 2; m = (x + lag * 7, y + 14); top = cur([(x0, y0), (x0 + 15 + lag * 3, y0 + 9), m, (x1 - 15 + lag * 3, y1 + 9), (x1, y1)], False, 8); n = len(top)
    bot = [(p[0] + 1 - lag * 2, p[1] + 5 + 17 * math.sin(math.pi * min(1, .12 + i / n * .9)) ** .6 + 1.6 * math.sin(i * .8 + wave * 1.7)) for i, p in enumerate(top)]; a = k.area([*top, *bot[::-1]])
    for sx, ex, ey in ((-1, x0, y0), (1, x1, y1)): t = k.blob([(ex, ey + 4), (ex + sx * 2, ey - 4), (ex + sx * 7, ey - 13), (ex + sx * 12, ey - 15), (ex + sx * 13, ey - 6), (ex + sx * 8, ey + 3)], 5); k.vol(t, "cloth", 4, 9.6, 4, 3)
    k.under(a, 3, 5, -1.6); k.vol(a, "cloth", 4.6, 10.4, 7, 5 + wave, .5)
    for i in range(4, n - 4, 5): f = k.path(cur([tuple(top[i]), ((top[i][0] + bot[i][0]) / 2 - 2 + lag * 2, (top[i][1] + bot[i][1]) / 2), bot[i]], False, 5), 1) & a; k.shade(f, -1.9); k.shade(np.roll(f, 1, 1) & a & ~f, .8)
    e = a & ~np.roll(a, -1, 0); k.put(e, "cloth", 3)


def arm(k, x, y, d, side=1):
    """从画面底下伸上来，手心在 (x, y)。d：手比根部往里伸出去多少格。side 1 左边那条，-1 右边那条。"""
    q = [(-d, 236), (-d - 3, 176), (-d - 11, 118), (-d * .88 - 13, 72), (-d * .5 - 10, 36), (-15, 15), (-3, 4)]; f = lambda p: [(x + a * side, y + b) for a, b in p]
    k.limb(f(q), 16, 6.4, "octo", 0, 5, cups=side); k.limb(f([(-6, 9), (4, 6), (8, -1), (3, -8), (-5, -7), (-7, -1)]), 5.8, 2.0, "octo", 0, 5)


# ---------------------------------------------------------------- 蜥蜴探下来的头

def liz_head(k, mood, look, blink, tongue=0, down=0):
    """从画面顶上探下来。mood 0 装作没事 1 坐不住 2 泄气。look 0 看别处 1 往下瞟你 2 看鞋。tongue 0 收着 1、2 吐出来。脖子一直连到画面外头。"""
    g = "liz"; x, y = 252, 50 + down; yy = np.mgrid[:k.h, :k.w][0]; T = at(x, y, 1.0); neck = [(a, b + down) for a, b in ((186, -96), (194, -50), (212, -10), (236, 18), (252, 46))]; q = cur(neck, False, 9)
    for i in range(20, len(q) - 5, 4): px, py = q[i]; dx, dy = q[i + 1] - q[i]; n = math.hypot(dx, dy); u, v = dy / n, -dx / n; a = k.blob([(px + u * 14 - 5, py + v * 14 - 4), (px + u * 33, py + v * 33), (px + u * 14 + 6, py + v * 14 + 5)], 4); k.vol(a, "gold", 2.6, 8, 4, i)      # 背上一排刺
    if tongue: tx = x + 62 + 9 * tongue; k.limb([(x + 48, y + 13), (x + 58, y + 16), (tx, y + 13)], 2, 1.4, "pink", 3, 8); [k.limb([(tx, y + 13), (tx + 5, y + 13 + d), (tx + 9, y + 12 + d * 2)], 1.3, .9, "pink", 3, 8) for d in (-3, 3)]
    k.limb(neck, 22, 18, g, 2, 8, seed=3); k.under(k.blob(T([(-60, -46), (-20, -60), (8, -34), (-22, -14), (-50, -22)])), 2, 6, -1.4); k.vol(k.blob([(a, b + down) for a, b in ((178, -10), (196, -34), (240, -30), (252, -10), (234, 10), (204, 16))]), "gold", 2.4, 8.6, 8, 4); k.vol(k.blob([(a, b + down) for a, b in ((216, 2), (238, -6), (250, 4), (238, 20), (224, 19))]), "wine", 2, 8, 6, 3)
    a = k.blob(T([(-32, -8), (-24, -23), (-4, -27), (16, -20), (36, -6), (58, 2), (64, 11), (54, 19), (20, 21), (-14, 19), (-30, 9)])); k.under(a, 3, 6, -1.6); k.vol(a, g, 2.6, 9.4, 14, 5, .4)
    b = k.blob(T([(-26, 9), (10, 11), (61, 11), (54, 20), (18, 22), (-14, 19)])) & a; k.vol(b, "skin", 5, 10, 8, 4)
    for px, py, r in ((-20, -10, 3.4), (-10, -19, 2.6), (20, -13, 3), (30, -5, 2.6), (-26, 0, 2.2), (40, 0, 2), (6, -22, 2.4), (10, -6, 2.6), (22, -2, 2)): k.shade(k.blob(T([(px, py - r), (px + r * 1.3, py), (px, py + r), (px - r * 1.3, py)]), 4) & a, -1.6 if r > 2.3 else 1.4)
    mouth = {0: [(-24, 7), (0, 12), (34, 11), (61, 7)], 1: [(-22, 10), (0, 9), (18, 13), (38, 9), (62, 10)], 2: [(-24, 14), (0, 9), (32, 10), (61, 14)]}[mood]; e = k.path(cur(T(mouth), False, 7), 2) & a; k.put(e, "wine", 1.4); [k.put(k.disc(x + c, y + 3 + (c > 50), 1.5, 1), "cloth", 1) for c in (46, 54)]
    lx, ly = {0: (.8, -.7), 1: (.05, .85), 2: (-.75, .9)}[look]
    for ex, ey, r in ((-13, -23, 11), (16, -22, 9.6)):
        k.vol(k.disc(x + ex, y + ey, r + 3, r + 3), g, 3, 9.6, 8, 3); k.eye(x + ex, y + ey + 1, r - 1.4, r - 1.4, (lx, ly), 1.0 if blink else (.34, .1, .46)[mood], ("gold", 10.4), 0, 3.8)
        e = k.disc(x + ex, y + ey + 1, r - 1.4, r - 1.4)
        if blink: k.put(e, g, 6.4); k.put(k.path(cur([(x + ex - r + 3, y + ey + 3), (x + ex, y + ey + 6), (x + ex + r - 3, y + ey + 3)], False, 5), 1), g, 1.6)
        elif mood != 1: k.put(e & (yy < y + ey + 1 - (r - 1.4) + 2 * (r - 1.4) * (.34, 0, .46)[mood]), g, 7.4)
        k.put(k.path(cur([(x + ex - r - 1, y + ey - (r + (0, 4, -1)[mood]) + (3 if mood == 2 and ex < 0 else 0)), (x + ex, y + ey - r - (3, 7, 1)[mood]), (x + ex + r + 1, y + ey - (r + (0, 4, -1)[mood]) + (3 if mood == 2 and ex > 0 else 0))], False, 5), 2), g, 1.6)
    if mood: k.vol(k.blob(T([(-31, -20), (-34, -13), (-30, -9), (-27, -13)]), 5), "glass", 7, 11, 3)


def tag(k, x, y, i):
    """价签：挂在鞋帮的线上，i -2 … 2 晃到哪边。"""
    dx = i * 5; q = cur([(x, y), (x + dx * .3, y + 9), (x + dx, y + 18)], False, 6); k.put(k.path(q, 1), "cloth", 9); T = lambda p: [(x + dx + a + b * i * .12, y + 16 + b - a * i * .1) for a, b in p]
    a = k.area(T([(-15, 5), (-9, 0), (9, 0), (15, 5), (15, 22), (-15, 22)])); k.under(a, 3, 3, -1.4); k.vol(a, "cloth", 7, 10.6, 4, 2, .2); k.put(k.disc(x + dx, y + 19, 1.6, 1.6), "wine", 3); k.put(a & ~np.roll(a, -1, 0), "cloth", 4); k.text("999", round(x + dx - 10), y + 21, "wine", 4)
