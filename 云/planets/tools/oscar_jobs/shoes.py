"""擦鞋：坐在小板凳上看见的那一屏。客人坐在高椅上，只看得见腿和鞋；脸要等鞋擦亮了，才在鞋头上照出来。
鞋的原点在鞋跟正底下，鞋头朝右。shine 0 蒙着灰 … 1 照得出人。"""
from .board import *

REST = 205                    # 踩脚的那块铁板的上沿


def room():
    k = B(); k.rect(0, 0, W, H, "stone", 1.9); k.shade(k.box(0, 0, W, H), .55 * net(H, W, 52, 44, 21)); r = rng(31)
    for y0, y1, off in ((0, 46, 0), (46, 98, 60), (98, 150, 20), (150, 204, 84), (204, 236, 40)):       # 磨光的大石块，和典当行外墙同一种
        k.dim(0, y1 - 1, W, y1, -1); k.dim(0, y1, W, y1 + 1, .9)
        for x in range(-off, W, 118): x += int(r.integers(-9, 10)); k.dim(x, y0, x + 1, y1, -1); k.dim(x + 1, y0, x + 2, y1, .8); k.shade(k.area([(x + 12, y0 + 5), (x + 44, y0 + 4), (x + 26, y1 - 8), (x + 8, y1 - 10)]), .5)
    lx, ly = 398, 58                                                                                  # 壁灯：典当行门口那盏
    for i, (f, n) in enumerate(((1, 13), (.66, 11), (.4, 9))):
        pts = [(lx + math.cos(t) * 112 * f * r.uniform(.9, 1.08), ly + 22 * f + math.sin(t) * 98 * f * r.uniform(.9, 1.08)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]; k.shade(k.area(pts), (.7, .8, 1.0)[i], 0, (0, .05, .12)[i])
    k.under(k.box(lx - 9, 40, lx + 9, 96), 7, 8, -1.4); k.vol(k.area([(lx - 5, 24), (lx + 5, 24), (lx + 6, 34), (lx - 6, 34)]), "copper", 3, 9, 4); k.vol(k.blob([(lx - 9, 36), (lx, 30), (lx + 9, 36), (lx + 8, 62), (lx - 8, 62)]), "amber", 8, 11, 7); k.vol(k.disc(lx, 48, 5, 10), "amber", 11, 11, 4); k.vol(k.area([(lx - 9, 62), (lx + 9, 62), (lx + 6, 88), (lx, 96), (lx - 6, 88)]), "copper", 2.4, 8.6, 5, 4); k.rect(lx - 10, 60, lx + 10, 63, "copper", 9)
    return k


def chair(k):
    """高脚皮椅，客人坐在画面左上角，只露半边。"""
    k.under(k.box(0, 0, 118, 236), 10, 6, -1.1)
    k.vol(k.area([(0, 0), (30, 0), (34, 74), (30, 110), (0, 112)]), "wine", 1.6, 6.4, 12, 3); [k.vol(k.disc(x, y, 3, 3), "wine", 1, 4, 2) for x, y in ((9, 16), (22, 40), (9, 64))]
    k.vol(k.area([(30, 0), (39, 0), (43, 108), (33, 112)]), "wood", 2, 8, 4, 6)
    k.vol(k.blob([(-8, 96), (60, 92), (112, 96), (122, 106), (116, 122), (60, 126), (-8, 126)]), "wine", 2.2, 7.4, 12, 7); k.vol(k.area([(0, 123), (117, 121), (118, 136), (0, 140)]), "wood", 2, 7.4, 5, 5)
    for x in range(8, 116, 12): k.vol(k.disc(x, 125.5, 2.2, 2.2), "gold", 4, 10, 2)
    for x0, x1 in ((98, 112),): k.vol(k.area([(x0, 136), (x1, 136), (x1 - 3, 170), (x1 + 1, 236), (x0 + 1, 236), (x0 + 3, 170)]), "wood", 1.6, 7, 5, 8); k.vol(k.disc((x0 + x1) / 2, 172, 8, 6), "wood", 2, 8, 5)
    k.vol(k.area([(0, 176), (100, 174), (100, 182), (0, 184)]), "wood", 1.4, 5.4, 3, 9)


def ground(k):
    k.rect(0, 236, W, H, "stone", 3); k.shade(k.box(0, 236, W, H), .6 * net(H, W, 40, 9, 8)); k.rect(0, 236, W, 239, "stone", 5.6); k.dim(0, 239, W, 241, -1)
    for x in (70, 214, 352): k.dim(x, 240, x + 1, H, -1.2); k.dim(x + 1, 240, x + 2, H, .8)


def rest(k, x=258, w=118):
    """擦鞋箱：木箱顶上架一块脚印形的铁踏板，抽屉里塞着布和鞋油。"""
    k.under(k.box(x - w, 214, x + w, 250), 14, 6, -1.4); k.vol(k.area([(x - w, 220), (x + w, 220), (x + w - 5, 258), (x - w + 5, 258)]), "wood", 2, 7, 6, 4)
    for q in range(5): y = 227 + q * 7; k.shade(k.path([(x - w + 6, y + (q % 2)), (x - w * .2, y - 1), (x + w * .4, y + 1), (x + w - 8, y)], 1), -.9)
    k.vol(k.area([(x - w - 4, 213), (x + w + 4, 213), (x + w + 2, 221), (x - w - 2, 221)]), "wood", 3.4, 8.6, 4, 6)
    k.vol(k.area([(x - 34, 229), (x + 40, 229), (x + 39, 251), (x - 33, 251)]), "wood", 3, 7.6, 4, 7); k.limb([(x - 8, 238), (x - 4, 243), (x + 10, 243), (x + 14, 238)], 2, 2, "gold", 3, 10); k.vol(k.blob([(x + 20, 227), (x + 40, 226), (x + 46, 236), (x + 40, 244), (x + 32, 238)]), "cloth", 5, 10, 5, 3)
    for px in (x - 60, x + 58): k.vol(k.area([(px - 6, 208), (px + 6, 208), (px + 9, 215), (px - 9, 215)]), "stone", 2, 7.4, 3)
    k.vol(k.area([(x - 114, REST), (x + 100, REST), (x + 96, REST + 6), (x - 110, REST + 6)]), "stone", 2.6, 8, 3, 2); k.rect(x - 114, REST, x + 100, REST + 1, "stone", 9)


def tin(k, x, y, m="wine", open_=False):
    k.under(k.box(x - 14, y, x + 14, y + 11), 6, 3, -1.2); k.vol(k.area([(x - 14, y), (x + 14, y), (x + 13, y + 11), (x - 13, y + 11)]), m, 2, 8, 6, 3); k.oval(x, y, 14.5, 3.4, "gold", 7.6); k.oval(x, y, 12, 2.4, "shoe" if open_ else m, 2 if open_ else 6)
    if open_: k.line([(x - 6, y - .4), (x + 3, y - 1)], "shoe", 9)


OX = [(-6, -4), (-9, -26), (-6, -50), (4, -58), (34, -60), (44, -56), (56, -43), (74, -33), (96, -29), (116, -22), (127, -9), (126, 3), (60, 4), (44, -3)]


def face(k, who, x, y, a, z=1.0):
    """照在鞋头上的脸：弯着、发蓝，边上被鞋头吃掉一圈。a 是能照的那块。"""
    p = lambda pts, m, v: k.put(k.blob([(x + q[0] * z, y + q[1] * z) for q in pts]) & a, m, v); o = lambda cx, cy, rx, ry, m, v: k.put(k.disc(x + cx * z, y + cy * z, rx * z, ry * z) & a, m, v)
    if who == "鸮":
        p([(-15, 8), (-16, -5), (-13, -13), (-6, -9), (5, -9), (12, -14), (16, -5), (15, 8), (0, 13)], "wood", 5); p([(-12, 4), (-10, -6), (0, -7), (10, -6), (13, 4), (0, 11)], "skin", 7)
        for s_ in (-1, 1): o(s_ * 6, -1, 5.4, 5, "skin", 9.6); o(s_ * 6, -1, 3.6, 3.6, "gold", 9); o(s_ * 5.4, -1, 1.7, 2, "cloth", 0); o(s_ * 5.4 - 1, -2, .8, .8, "cloth", 11)
        p([(-2, 2), (2, 2), (0, 7)], "gold", 5); o(0, -11, 9, 2, "cloth", 1.4); k.put(k.area([(x - 6 * z, y - 22 * z), (x + 6 * z, y - 22 * z), (x + 6 * z, y - 11 * z), (x - 6 * z, y - 11 * z)]) & a, "cloth", 2)
    if who == "蚣":
        p([(-12, 9), (-13, -3), (-7, -10), (7, -10), (13, -3), (12, 9), (0, 13)], "copper", 6.4); p([(-10, 4), (-9, -4), (-3, -8), (2, -8), (-4, 2)], "copper", 8.4)
        for s_ in (-1, 1): o(s_ * 5, -1, 3.6, 4, "cloth", 10); o(s_ * 5, -.4, 1.6, 2, "cloth", 0); k.put(k.path([(x + s_ * 5 * z, y - 9 * z), (x + s_ * 9 * z, y - 14 * z), (x + s_ * 14 * z, y - 13 * z)], 1) & a, "copper", 8)
        k.put(k.path([(x - 5 * z, y + 6 * z), (x, y + 8 * z), (x + 5 * z, y + 6 * z)], 1) & a, "wine", 2)


def shoe(k, x, y, shine=1.0, who=None, s=1.0, d=0.0, wiped=None, lace=True, flip=1, sock="wine"):
    """一只牛津鞋。shine 按从鞋头往后擦的次序亮起来：wiped 给一块形状的话，只有那块是亮的。"""
    T = lambda q: [(x + px * s * flip, y + py * s) for px, py in q]; up = k.blob(T(OX), 5); sole = k.area(T([(-8, -5), (38, -5), (60, 2), (126, 1), (131, 4), (127, 10), (66, 10), (52, 6), (40, 2), (-7, 3)])); heel = k.area(T([(-7, 0), (38, 0), (36, 9), (-6, 9)]))
    k.under(up | sole | heel, round(8 * s), round(4 * s), -1.2)
    yy, xx = np.mgrid[:H, :W]; u, v = (xx + .5 - x) / s * flip, (yy + .5 - y) / s
    k.vol(up, "dull", 2.6 + d, 8.4 + d, 16 * s, 5, .8); dust = net(H, W, 11, 8, 66); k.shade(up & (dust > .45), .9); k.shade(up & (dust < -.62), -.9)
    if shine > 0:
        on = up if wiped is None else up & wiped(u, v); b = B(k.w, k.h); b.vol(up, "shoe", .8, 6.4, 15 * s, 6, .25)                               # 亮皮：暗的更暗，窗和灯照成几条利落的亮块
        for q, l in (([(68, -35), (90, -31), (112, -24), (106, -21), (88, -26), (66, -29)], 8.8), ([(86, -29.6), (104, -25), (101, -23), (86, -27)], 11), ([(-5, -44), (-1, -52), (3, -52), (1, -30), (-3, -20)], 7.6), ([(12, -20), (50, -14), (84, -9), (84, -7), (48, -10), (12, -15)], 5.4), ([(38, -54), (50, -46), (47, -44), (36, -51)], 8)): b.put(b.blob(T(q), 4) & up, "shoe", l)
        if who: a = k.blob(T([(82, -2), (79, -16), (85, -26), (99, -26), (113, -19), (121, -8), (116, 0)]), 6) & up; b.put(a, "glass", 3.4); face(b, who, x + 100 * s * flip, y - 12 * s, a, s); b.shade(a & (v > -5), -1); b.put(b.blob(T([(84, -20), (90, -25.4), (101, -24), (92, -22)]), 4) & a, "shoe", 10)
        for n in "mlrg": getattr(k, n)[on] = getattr(b, n)[on]
    line = lambda q, dl: k.shade(k.path(cur(T(q), False, 6), 1) & up, dl)
    line([(76, -35), (72, -24), (76, -13), (82, -5)], -2.2); line([(78, -35), (74, -24), (78, -13), (84, -5)], 1.5); line([(30, -58), (32, -34), (50, -22), (74, -18)], -1.8); line([(8, -58), (12, -34), (8, -6)], -1.6)
    if lace: [k.limb(T([(35 + i * 6.6, -55 + i * 5.4), (40 + i * 6.4, -50 + i * 5.6), (46 + i * 6.4, -52 + i * 5.6)]), 1.7 * max(s, .7), 1.5 * max(s, .7), "cloth", .6, 5.6) for i in range(4)]
    k.vol(sole | heel, "wood", 2.4, 6.8, 3, 7); k.put(k.path(T([(-7, -5), (38, -5), (60, 2), (128, 1)]), 1), "wood", 7.6)
    return up


def leg(k, x, y, m="stone", lo=1.4, hi=6.6, s=1.0, seed=1, stripe=True, sock="wine"):
    """裤腿：从椅子上斜下来，膝盖在左上，堆在鞋口上几道褶。"""
    k.vol(k.blob([(x - 1 * s, y - 56 * s), (x + 1 * s, y - 72 * s), (x + 32 * s, y - 74 * s), (x + 36 * s, y - 56 * s), (x + 17 * s, y - 50 * s)]), sock, 2, 7.6, 7, 3)
    q = k.blob([(x - 6 * s, y - 70 * s), (x - 26 * s, y - 104 * s), (x - 112 * s, y - 118 * s), (x - 150 * s, y - 130 * s), (x - 150 * s, y - 158 * s), (x - 96 * s, y - 157 * s), (x - 20 * s, y - 154 * s), (x + 14 * s, y - 140 * s), (x + 30 * s, y - 104 * s), (x + 40 * s, y - 70 * s), (x + 18 * s, y - 64 * s)])
    k.under(q, 9, 7, -1.2); k.vol(q, m, lo, hi, 17 * s, seed, .5); P_ = lambda pts: [(x + a * s, y + b * s) for a, b in pts]
    if stripe: [k.shade(k.path(cur(P_(z), False, 8), 1) & q, 1.6) for z in ([(-140, -140), (-60, -140), (-8, -132), (12, -102), (22, -68)], [(-140, -126), (-60, -128), (-16, -118), (0, -98), (6, -68)], [(-140, -151), (-50, -151), (4, -142), (24, -110), (34, -70)])]
    for z, d in (([(-24, -106), (-6, -112), (8, -122)], -2), ([(-20, -101), (-2, -106), (12, -114)], -1.6), ([(-8, -82), (10, -78), (30, -84)], -1.8), ([(-4, -75), (14, -71), (34, -76)], -1.6), ([(-8, -80), (10, -76), (30, -82)], 1)): k.shade(k.path(cur(P_(z), False, 6), 1 if d > 0 else 2) & q, d)


def cloth(k, x0, y0, x1, y1, sag, kind="cloth"):
    """擦鞋布：两头让触手攥着，中间贴着鞋面兜过去。"""
    mid = ((x0 + x1) / 2, max(y0, y1) + sag); top = cur([(x0, y0), (mid[0] - 22, mid[1] - 5), mid, (mid[0] + 22, mid[1] - 5), (x1, y1)], False, 8); bot = [(p[0] + 2, p[1] + 13 + 3 * math.sin(i * .9)) for i, p in enumerate(top)]; a = k.area([*top, *bot[::-1]]); k.under(a, 3, 5, -1.6); k.vol(a, kind, 4.4, 10.2, 5, 5, .6)
    for i in range(3, len(top) - 3, 5): k.shade(k.path([tuple(top[i]), (bot[i][0] - 2, bot[i][1])], 1) & a, -1.8)
    e = k.path([tuple(p) for p in bot], 1); k.put(e & a, "cloth", 3); return a


def hands(k, x0, y0, x1, y1):
    """两条触手一人攥一头，从画面底下两边伸上来。"""
    k.limb([(118, 300), (126, 262), (110, 226), (112, 192), (x0 - 12, y0 + 12), (x0 - 2, y0 + 1)], 16, 6.4, "octo", 0, 5, cups=1); k.limb([(x0 - 4, y0 + 7), (x0 + 6, y0 + 3), (x0 + 7, y0 - 5), (x0 - 1, y0 - 8), (x0 - 7, y0 - 3)], 5.6, 1.8, "octo", 0, 5)
    k.limb([(400, 300), (410, 256), (418, 214), (404, 176), (x1 + 16, y1 + 8), (x1 + 3, y1 + 1)], 16, 6.4, "octo", 0, 5, cups=-1); k.limb([(x1 + 5, y1 + 7), (x1 - 5, y1 + 3), (x1 - 6, y1 - 5), (x1 + 2, y1 - 8), (x1 + 8, y1 - 3)], 5.6, 1.8, "octo", 0, 5)


def glint(k, x, y, n=5): [k.put(k.box(x - i * a, y - i * b, x + i * a + 1, y + i * b + 1), "shoe", 11) for a, b, i in ((1, 0, n), (0, 1, n), (1, 1, 1))]


_bg = {}


def base():
    if "bg" not in _bg: k = room(); chair(k); ground(k); _bg["bg"] = k
    return _bg["bg"].copy()


def dangle(k, x=386, y=132):
    """闲着的时候：布搭在一条触手上，垂着。"""
    a = k.blob([(x - 12, y - 4), (x, y - 9), (x + 12, y - 4), (x + 15, y + 26), (x + 11, y + 54), (x + 3, y + 48), (x - 4, y + 58), (x - 14, y + 50), (x - 13, y + 20)]); k.under(a, 6, 5, -1.3); k.vol(a, "cloth", 4, 10, 8, 5, .6)
    for z in ([(x - 5, y), (x - 6, y + 28), (x - 4, y + 54)], [(x + 6, y), (x + 8, y + 26), (x + 4, y + 46)]): k.shade(k.path(cur(z, False, 6), 2) & a, -1.8)
    k.limb([(410, 300), (420, 254), (432, 206), (430, 160), (410, 130), (x + 6, y - 4), (x - 10, y - 4), (x - 19, y + 2), (x - 17, y + 9)], 16, 2.6, "octo", 0, 5, cups=-1)


F = dict(x=166, y=REST - 11, s=1.24)       # 眼前这只


def owl(step):
    """第一单，两只脚。0 刚伸上来 1 擦到鞋头 2 脸照出来了，接着擦鞋帮 3 整只亮 4 换第二只"""
    k = base(); tin(k, 40, 240, "wine", True); tin(k, 72, 247, "gold"); rest(k); x, y, s = F["x"], F["y"], F["s"]
    leg(k, x - 28, y - 3, "stone", .8, 4.4, 1.1, 4, sock="wine"); shoe(k, x - 28, y - 3, 0, None, 1.12, -1.4); leg(k, x, y, "stone", 1.6, 7, 1.16, 2)
    if step == 0: shoe(k, x, y, 0, None, s); dangle(k)
    if step == 1: shoe(k, x, y, .5, None, s, wiped=lambda u, v: (u > 80 + 5 * np.sin(v / 4)) & (v < -12 + 4 * np.sin(u / 5))); a = (x + 98, y - 50, x + 192, y - 26)
    if step == 2: shoe(k, x, y, .8, "鸮", s, wiped=lambda u, v: u > 40 + 6 * np.sin(v / 5)); a = (x + 14, y - 78, x + 112, y - 50)
    if step >= 3: shoe(k, x, y, 1, "鸮", s); glint(k, x + 104, y - 36, 6); dangle(k)
    if step in (1, 2): cloth(k, *a, 15); hands(k, *a)
    return k


def pede(step):
    """第二单，蜈蚣。身子从上头横过去，一节两条腿，腿有长有短，鞋一层压一层。0 坐下，全是灰的 1 擦了一半，手快得有残影 2 一屏全亮"""
    k = base(); tin(k, 40, 240, "wine", True); tin(k, 72, 247, "gold"); rest(k); r = rng(9); feet = []
    for j, (y, s, n, x0, gap) in enumerate(((92, .56, 6, -16, 86), (136, .64, 6, -52, 92), (REST - 9 * .8, .80, 4, 6, 112))):
        for i in range(n): feet.append((x0 + i * gap + float(r.integers(-3, 4)), y + (float(r.integers(-4, 5)) if j < 2 else 0), s, j))
    body = [(-40, 20), (60, 12), (170, 22), (290, 10), (400, 21), (520, 12)]; q = cur(body, False, 24); done = (0, 9, 99)[step]; hot = None
    for i, (x, y, s, j) in enumerate(feet):
        top = (x + 20 * s + 14, 34); kx = x + 4 * s; k.limb([top, (kx + 24, (y - 60 * s + 34) / 2 + 12), (x + 17 * s, y - 52 * s)], 7.4 + 2 * j, 6.4 + 2.6 * j, "copper", 1 + .4 * j, 6 + j * .6, fold=.22, seed=i); k.vol(k.blob([(x - 1 * s, y - 52 * s), (x + 2 * s, y - 74 * s), (x + 32 * s, y - 75 * s), (x + 36 * s, y - 54 * s), (x + 17 * s, y - 48 * s)]), ("wine", "gold", "wine")[j], 2, 7.4, 6, i)
        lit = i < done if step == 1 else step == 2
        shoe(k, x, y, 1 if lit else 0, "蚣" if lit else None, s, -.6 + .3 * j, lace=j > 0)
        if step == 1 and i == 9: hot = (x + 36 * s, y - 62 * s, x + 142 * s, y - 34 * s)
    k.under(k.limb(body, 25, 25, "copper", 1, 8), 0, 9, -1.5); k.limb(body, 25, 25, "copper", 1, 8)
    for i in range(4, len(q), 7): x, y = q[i]; b = k.path(cur([(x + 6, y - 26), (x - 3, y), (x + 4, y + 26)], False, 6), 2) & (k.m == kit.M["copper"]) & (np.mgrid[:H, :W][0] < y + 26); k.shade(b, -2.2); k.shade(np.roll(b, 2, 1) & (k.m == kit.M["copper"]), 1.3)
    for i in range(7, len(q), 7): x, y = q[i]; k.vol(k.disc(x - 9, y + 11, 3, 3), "gold", 4, 10, 3)
    if hot:
        for d, l in ((-26, 5), (-13, 7)): a = cur([(hot[0] + d, hot[1] + 4), ((hot[0] + hot[2]) / 2 + d, hot[1] + 38), (hot[2] + d, hot[3] + 6)], False, 8); [k.line([(p[0] + o, p[1] + o * .6) for p in a], "cloth", l, 2) for o in (0, 6)]
        cloth(k, *hot, 14); hands(k, *hot)
    if step == 2: [glint(k, round(feet[i][0] + 88 * feet[i][2]), round(feet[i][1] - 30 * feet[i][2]), g) for i, g in ((1, 3), (3, 3), (5, 3), (7, 4), (9, 4), (12, 6), (13, 5), (15, 6))]
    return k
