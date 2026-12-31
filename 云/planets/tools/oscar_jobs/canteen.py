"""员工食堂：隔着柜台打菜。前头一口大铜锅，触手举着勺；左边端盘子的兔子，右边盯着勺子数肉的鼹鼠经理。"""
from .board import *
from . import ladle as L

LX, LY = 226, 112            # 勺口正中平时在哪
POT = (226, 196, 128, 15)    # 锅口
STEP = [(-1.0, -.35), (.2, -.95), (1.0, -.1), (.55, .85), (-.6, .8)]


def room():
    k = B(); k.rect(0, 0, W, H, "cloth", 2.6)
    n = net(H, W, 46, 38, 11); k.shade(k.box(0, 0, W, H), .5 * n)
    for x, w in ((92, 74), (236, 92), (398, 70)):                                     # 三盏吊灯照下来的亮面，一折一折
        k.poly([(x - 13, 0), (x + 13, 0), (x + w, 176), (x + w * .72, 205), (x - w * .8, 205), (x - w, 168)], "cloth", 3.5); k.poly([(x - 9, 0), (x + 8, 0), (x + w * .62, 150), (x + w * .3, 205), (x - w * .42, 205), (x - w * .6, 146)], "cloth", 4.3)
    r = rng(7)
    for y in range(20, 200, 22):                                                      # 抹灰底下的砖，只露几块
        for x in range(0, W, 44):
            if r.random() < .3: x0 = x + (y // 22 % 2) * 20 + r.integers(-4, 5); w = r.integers(16, 34); k.dim(x0, y, x0 + w, y + 1, -.8); k.dim(x0 + 1, y + 1, x0 + w - 3, y + 2, .5)
    for y, h, l in ((126, 4, 4), (133, 3, 3)): a = k.box(0, y, W, y + h); k.r[a] = 0; lv = k.l[a].copy(); k.m[a] = kit.M["wine"]; k.l[a] = l + (lv - 3) * .9; k.dim(0, y + h, W, y + h + 1, -.8)
    # 挂锅的铜杆
    for x in (60, 236, 412): k.rect(x - 1, 0, x + 2, 15, "copper", 6); k.rect(x + 1, 0, x + 2, 15, "copper", 3)
    k.rect(22, 14, 458, 19, "copper", 6); k.rect(22, 14, 458, 15, "copper", 8.6); k.rect(22, 18, 458, 19, "copper", 3)
    for i, x in enumerate((46, 98, 150, 204, 262, 316, 366, 420)):
        rr = (15, 18, 14, 17, 15, 18, 14, 16)[i]; y = 32 + rr; dip = (0, 1, 0, 0, 1, 0, 0, 1)[i]
        k.under(k.disc(x, y, rr), 7, 6, -1.2); k.limb([(x, 14), (x + 3, 20), (x + dip, 24), (x + dip, 34)], 1.6, 2.2, "copper", 3, 8); k.vol(k.disc(x, y, rr), "copper", 2.4, 8.4, rr * .8, i, .3); k.vol(k.disc(x + 1, y + 1, rr * .64), "copper", 2.2, 6, 5, i + 9, .3); k.poly([(x - rr * .62, y - rr * .3), (x - rr * .3, y - rr * .66), (x - rr * .1, y - rr * .6), (x - rr * .46, y - rr * .1)], "copper", 10)
    return k


def counter(k):
    k.dim(0, 196, W, 206, -1.3); k.rect(0, 206, W, 270, "copper", 3.6)                # 钢台面、木裙板
    k.rect(0, 206, W, 216, "stone", 6.4); k.rect(0, 206, W, 208, "stone", 9.6); k.rect(0, 214, W, 216, "stone", 3.6); k.shade(k.box(0, 208, W, 214), .8 * net(H, W, 31, 6, 5))
    for x in range(-20, W, 78): k.poly([(x, 224), (x + 66, 224), (x + 66, 270), (x, 270)], "wood", 2.2); k.poly([(x, 224), (x + 66, 224), (x + 63, 227), (x + 3, 227)], "wood", 1); k.poly([(x + 14, 270), (x + 34, 227), (x + 50, 227), (x + 30, 270)], "wood", 3.6); k.rect(x + 66, 222, x + 67, 270, "copper", 6)
    k.rect(0, 216, W, 218, "copper", 1.6)


def pot(k, broth, back=True):
    x, y, rx, ry = POT
    if back:                                                                           # 锅里：后沿、锅壁、汤
        k.under(k.disc(x, y + 20, rx + 4, 26), 12, 3, -1.4)
        k.vol(k.disc(x, y, rx + 5, ry + 4), "copper", 4, 9, 4, 3); k.oval(x, y + 1, rx, ry, "copper", 1.6); k.put(k.disc(x, y, rx, ry) & (np.mgrid[:H, :W][0] > y - 5), "copper", 2.8); a = k.disc(x, y + 5, rx - 3, ry - 3); k.put(a, "soup", 5.0); soup = a
        n = net(H, W, 21, 5, 40, int(broth * 4)); k.shade(a, 1.0 * np.sign(n) * (np.abs(n) > .32)); r = rng(3)
        for i in range(17): q = r.uniform(0, 6.28); d = r.uniform(.2, .9); ox, oy = x + math.cos(q) * d * (rx - 14), y + 5 + math.sin(q) * d * (ry - 6) + .6 * math.sin(broth + i); k.put(k.disc(ox, oy, r.uniform(3, 7), r.uniform(1, 2)) & a, "soup", 8.6 if i % 3 else 10)
        for i, (ox, oy, w) in enumerate(((-82, 3, 13), (-44, 9, 15), (58, 8, 14), (88, 3, 12), (18, 12, 12))):     # 浮着半截的肉
            f = L.Meat(0, 0, w * .92, i % 4); f.a = (.3, 1.9, -.5, 2.6, 1.1)[i]; b = lump(k, f, x + ox, y + oy + round(.7 * math.sin(broth * .7 + i)), (np.mgrid[:H, :W][0] < y + oy + 2.5 + (np.abs(np.mgrid[:H, :W][1] - x - ox) < w * .6)) & k.disc(x, y - 3, rx - 3, ry + 4)); k.under(b, 0, 2, -1.6, "soup")
        return soup
    yy, xx = np.mgrid[:H, :W]; front = (((xx + .5 - x) / (rx + 5)) ** 2 + ((yy + .5 - y) / (ry + 4)) ** 2 <= 1) & (((xx + .5 - x) / rx) ** 2 + ((yy + .5 - y) / ry) ** 2 > 1) & (yy > y)
    body = k.area([(x - rx - 5, y), *[(x + (rx + 5) * math.cos(t), y + (ry + 4) * math.sin(t)) for t in np.linspace(math.pi, 0, 40)], (x + rx + 5, y), (x + rx + 1, 236), (x + rx - 12, 262), (x + rx - 22, 275), (x - rx + 22, 275), (x - rx + 12, 262), (x - rx - 1, 236)]) & ~((((xx + .5 - x) / (rx + 5)) ** 2 + ((yy + .5 - y) / (ry + 4)) ** 2 <= 1) & (yy < y + ry + 4) & ~front)
    body |= k.area([(x - rx - 5, y + 1), (x + rx + 5, y + 1), (x + rx + 2, y + 26), (x - rx - 2, y + 26)]) & (yy > y) & (((xx + .5 - x) / rx) ** 2 + ((yy + .5 - y) / ry) ** 2 > 1)
    u = (xx - x) / (rx + 5); v = np.select([u < -.93, u < -.80, u < -.62, u < -.40, u < -.05, u < .35, u < .66, u < .88], [4.2, 6.4, 8.4, 7.0, 5.8, 4.6, 3.6, 2.6], 1.8) + .55 * net(H, W, 26, 23, 77)
    k.put(body, "copper", np.clip(v, 1, 9)); k.shade(body & (yy > 244 + 9 * np.sqrt(np.clip(1 - ((xx - x) / rx) ** 2, 0, 1))), -1); k.shade(body & (yy > 256 + 9 * np.sqrt(np.clip(1 - ((xx - x) / rx) ** 2, 0, 1))), -1); r = rng(5)
    for i in range(20):                                                                # 锤出来的坑：上暗下亮两小片
        ox, oy = x + r.uniform(-.9, .9) * rx, r.uniform(y + 24, 268); w = r.uniform(3.4, 6); k.shade(k.disc(ox, oy, w, w * .62) & body, -.8); k.shade(k.disc(ox, oy + w * .45, w * .8, w * .32) & body, 1.5)
    k.put(front, "copper", np.clip(v + 2.4, 3, 10)); k.shade(front & (((xx + .5 - x) / (rx + 3)) ** 2 + ((yy + .5 - y) / (ry + 2)) ** 2 < 1), 1.2)
    for s_ in (-1, 1): hx = x + s_ * (rx + 5); k.under(k.disc(hx - s_ * 4, 224, 9, 13), 3, 3, -1.2); k.limb([(hx - s_ * 6, 212), (hx + s_ * 9, 214), (hx + s_ * 10, 230), (hx - s_ * 7, 234)], 3.4, 3.4, "copper", 2, 9); [k.vol(k.disc(hx - s_ * 6, q, 4, 4), "copper", 3, 9, 4) for q in (212, 234)]
    k.limb([(x - 96, y + 17), (x - 97, 226), (x - 94, 240)], 2.6, 3.6, "soup", 4, 8)  # 淌下来的一道汤


SHAPE = [[(-1.0, -.36), (-.18, -.98), (.86, -.62), (1.0, .40), (.22, .98), (-.84, .62)], [(-1.06, -.20), (-.40, -.86), (.74, -.84), (1.08, .22), (.36, .88), (-.82, .74)],
         [(-.90, -.56), (.06, -1.0), (1.0, -.40), (.88, .58), (-.02, 1.0), (-.98, .40)], [(-1.0, -.44), (-.26, -.88), (.94, -.70), (1.0, .30), (.30, .84), (-.92, .66)]]
MID = [(-.06, -.10), (.08, .02), (-.02, .06), (.04, -.12)]


def lump(k, m, x, y, clip=None):
    """一块红烧肉：三个面看得见，一面一层肥一层瘦，朝光那面油亮。面朝哪边亮，转起来跟着算。"""
    r = m.r * 1.16; o = math.degrees(m.a); go = lambda q: turn([(px * r, py * r) for px, py in q], o, 0, 0, x, y); p = SHAPE[m.kind]; c = MID[m.kind]
    hull = go(p); a = k.area(hull); core = k.area([(q[0] * .94 + x * .06, q[1] * .94 + y * .06) for q in hull]); a = core | (a & k.blob(hull, 5))                          # 角磨圆一点
    if clip is not None: a &= clip
    lit = lambda f: (lambda v: (v[0] * SUN[0] + v[1] * SUN[1]) / (math.hypot(*v) + .01))((sum(q[0] for q in f) / len(f) - x, sum(q[1] for q in f) / len(f) - y))
    faces = [(p[0], p[1], p[2], c), (p[2], p[3], p[4], c), (p[4], p[5], p[0], c)]; k.put(a, "meat", 3)
    for n, f in enumerate(faces):
        g = go(f); q = k.area(g) & a; v = lit(g); l = 5.2 + 3.0 * v; k.put(q, "meat", np.clip(l + .5 * net(H, W, 7, 6, m.kind + n), 1.4, 9.4))
        if n == 0:                                                                     # 切面：肥瘦一层层，顺着长边
            A, D, C, E = f[0], f[1], f[2], f[3]; at = lambda u, w: tuple((A[z] * (1 - w) + D[z] * w) * (1 - u) + (E[z] * (1 - w) + C[z] * w) * u for z in (0, 1))
            for u0, u1, mt, dl in ((0, .16, "fat", -.6), (.40, .60, "fat", .6), (.84, .94, "fat", -1)): k.put(k.area(go([at(u0, 0), at(u0 + .05, .5), at(u0, 1), at(u1, 1), at(u1 + .05, .5), at(u1, 0)])) & a, mt, np.clip(5.4 + 2.6 * v + dl, 2, 9))
        else: s_ = go([((f[0][0] + f[3][0]) / 2, (f[0][1] + f[3][1]) / 2), ((f[1][0] + f[2][0]) / 2, (f[1][1] + f[2][1]) / 2)]); k.shade(k.path(s_, 1) & q, -1.1)
        if n and v > .3: k.put(k.disc((g[1][0] + x) / 2, (g[1][1] + y) / 2, r * .22, r * .10) & a, "fat", 10)
    k.put(k.disc(x - r * .30, y - r * .50, r * .24, r * .10) & a, "fat", 10.8); return a


def scoop(k, s, grip=None):
    """勺：后半圈勺沿和里壁 → 汤 → 肉 → 前半圈勺壁 → 柄 → 触手。"""
    x, y, t = LX + s.x, LY + (0 if grip is None else grip), s.tilt; R, D = L.RX, L.DEEP; tr = lambda p: turn(p, t, 0, 0, x, y); el = lambda rx, ry, dy=0, a0=0, a1=2 * math.pi: [(rx * math.cos(q), dy + ry * math.sin(q)) for q in np.linspace(a0, a1, 44)]
    # 柄在后头接着勺沿
    neck = tr([(R - 6, 2), (R + 12, -6), (R + 26, -30), (R + 34, -62), (R + 37, -88)]); k.limb(neck, 4.6, 3.6, "stone", 2.6, 10.6)
    tip = tr([(R + 37, -88), (R + 39, -97), (R + 46, -98), (R + 48, -92)]); k.limb(tip, 3.6, 2.6, "stone", 3, 10.6)
    k.vol(k.area(tr(el(R + 4, 9))), "stone", 5, 10.6, 3, 2); hole = k.area(tr(el(R, 6.4))); k.put(hole, "stone", 2); k.put(hole & (np.mgrid[:H, :W][0] < y - 1), "stone", 3.2)
    yy, xx = np.mgrid[:H, :W]; q = math.radians(t); wide = k.area(tr(el(R - 1, 6) [:] + [])); level = y + 1.5 + (xx - x) * math.tan(math.radians(-s.soup * .55))
    brim = k.area(tr(el(R - 1.5, 6.2))) & (yy > level - 1); k.put(brim, "soup", 5.6); k.put(brim & (yy < level + .8), "soup", 9.4); k.shade(brim & (np.abs(net(H, W, 17, 4, int(s.t * 9))) > .55), 1.5)
    for m in sorted((m for m in s.meat if not m.free), key=lambda m: m.r): lump(k, m, x + m.x, y + m.y)
    # 前半圈：勺壁一整块钢
    top = el(R + 4, 8.6, 0, math.pi, 0); bot = [((R + 4) * math.cos(q), 2 + (D + 13) * math.sin(q) ** .86) for q in np.linspace(0, math.pi, 40)]; shell = k.area(tr(top + bot)); u = np.clip(((xx - x) * math.cos(q) + (yy - y) * math.sin(q)) / (R + 4), -1, 1); w = (-(xx - x) * math.sin(q) + (yy - y) * math.cos(q)) / (D + 13)
    v = np.select([u < -.86, u < -.64, u < -.36, u < .0, u < .42, u < .74], [5.4, 8.6, 7.2, 6.0, 4.8, 3.6], 2.6) - 2.0 * np.clip(w - .25, 0, 1) + .5 * net(H, W, 13, 9, 21); v = np.where((w > .70) & (u > -.5) & (u < .55), v + 1.6, v); k.put(shell, "stone", np.clip(v, 1, 10))   # 底下接着锅里的暖光
    k.g[shell & (w > .62)] = .4
    lip = k.area(tr(el(R + 4, 8.6, 0, math.pi, 0) + el(R + 1, 6, 0, 0, math.pi))); k.put(lip, "stone", np.clip(v + 3.4, 5, 11.4))
    k.poly(tr([(-R * .78, 13), (-R * .60, 19), (-R * .36, 23), (-R * .40, 20), (-R * .60, 15)]), "stone", 11)
    px, py = tr([(4, D + 15)])[0]; g = (s.t * .9) % 1; k.limb([(px, py - 2), (px, py + 1 + 3 * g)], 1.6, 1.4 + 1.1 * g, "soup", 5, 10)      # 勺底挂着的一滴，越挂越长
    hx, hy = tr([(R + 32, -58)])[0]; return hx, hy, tr


def hold(k, hx, hy, tr):
    """触手从右下角上来，绕柄两圈。绕到后头的半圈先画，柄压着它。"""
    R = L.RX; k.limb([(hx + 2, 300), (hx + 26, 236), (hx + 34, 170), (hx + 26, 118), (hx + 14, 84), (hx - 2, 72)], 17, 7.6, "octo", 0, 5, cups=-1)
    k.limb([(hx + 14, 84), (hx - 3, 71), (hx - 10, 62), (hx - 2, 56)], 8.6, 6.6, "octo", 0, 5, cups=-1); k.limb([(hx - 10, 54), (hx, 52), (hx + 10, 46), (hx + 11, 40)], 6.4, 4.8, "octo", 0, 4.4)
    k.limb([(hx + 11, 42), (hx + 2, 38), (hx - 8, 34), (hx - 13, 26), (hx - 8, 19)], 4.8, 1.8, "octo", 0, 5, cups=-1)


def hare(k, mood, look=(.8, -.3), wink=0):
    """mood 0 满心欢喜 … 4 心死。耳朵跟着往下掉。"""
    m = mood / 4.0; hx, hy = 78, 112 + 5 * m
    for back in (1, 0):                                                                # 耳朵：越没指望越往两边耷拉
        s_ = 1 if back else -1; a0 = math.radians(-90 + s_ * (12 + 18 * m)); a1 = math.radians(-90 + s_ * (6 + 190 * m ** 1.3 * (.9 if back else 1))); p = (hx + 3 + s_ * 11, hy - 20); mid = (p[0] + 30 * math.cos(a0), p[1] + 30 * math.sin(a0) * (1 - .25 * m)); a2 = (a0 + a1) / 2; q = (mid[0] + 20 * math.cos(a2), mid[1] + 20 * math.sin(a2)); e = (q[0] + 26 * math.cos(a1), q[1] + 26 * math.sin(a1))
        k.limb([p, mid, q, e], 8.4, 5.0, "skin", 2 if back else 3, 7.4 if back else 9.4); k.limb([(p[0] + 1, p[1] - 5), (mid[0] + 1, mid[1]), (q[0] + 1, q[1])], 3.8, 2, "pink", 2.6, 7)
    # 身子：黑裙子、白围裙
    k.vol(k.blob([(40, 160), (54, 146), (80, 142), (106, 148), (120, 166), (126, 215), (32, 215)]), "stone", 1.4, 5.6, 16, 4); k.vol(k.blob([(62, 150), (96, 150), (102, 178), (106, 215), (54, 215), (58, 178)]), "cloth", 5, 9.6, 12, 6, .5)
    for x0, x1 in ((72, 70), (86, 88)): k.poly([(x0, 158), (x0 + 3, 158), (x1 + 3, 214), (x1 - 1, 214)], "cloth", 6)
    for s_ in (-1, 1): k.vol(k.blob([(79 + s_ * 2, 146), (79 + s_ * 19, 139), (79 + s_ * 22, 151), (79 + s_ * 10, 157)]), "cloth", 6, 10.6, 5, 3)
    k.vol(k.disc(79, 150, 4, 3.4), "wine", 3, 7, 4)
    k.vol(k.blob([(68, 128), (92, 128), (91, 146), (68, 146)]), "skin", 2.6, 6, 8, 2) if m > 1 else None
    # 头：脸朝右边那只勺子
    k.vol(k.blob([(hx - 21, hy + 2), (hx - 17, hy - 17), (hx + 2, hy - 25), (hx + 19, hy - 17), (hx + 25, hy - 2), (hx + 31, hy + 9), (hx + 26, hy + 19), (hx + 8, hy + 25), (hx - 12, hy + 20)]), "skin", 3, 9.2, 15, 8, .5)
    k.poly([(hx - 18, hy - 2), (hx - 8, hy - 9), (hx - 2, hy + 4), (hx - 9, hy + 15), (hx - 16, hy + 10)], "skin", 8.4); k.poly([(hx + 2, hy + 19), (hx + 26, hy + 17), (hx + 10, hy + 24)], "skin", 4)
    k.vol(k.blob([(hx + 12, hy + 6), (hx + 26, hy + 4), (hx + 32, hy + 10), (hx + 27, hy + 18), (hx + 14, hy + 18)]), "cloth", 6.4, 10.4, 7, 2)                                       # 白嘴套
    k.vol(k.blob([(hx + 25, hy + 3), (hx + 33, hy + 3), (hx + 31, hy + 9), (hx + 27, hy + 8)]), "pink", 3.4, 8, 3)
    if m < .2: k.poly([(hx + 14, hy + 13), (hx + 29, hy + 12), (hx + 25, hy + 20), (hx + 18, hy + 20)], "wine", 1.8); k.poly([(hx + 20, hy + 13), (hx + 26, hy + 12.6), (hx + 25, hy + 16), (hx + 21, hy + 16)], "cloth", 11)                       # 张着嘴，露门牙
    elif m < .45: k.poly([(hx + 16, hy + 14), (hx + 28, hy + 13), (hx + 26, hy + 17), (hx + 19, hy + 17)], "wine", 2)
    elif m < .7: k.line([(hx + 17, hy + 15), (hx + 28, hy + 14)], "wine", 2, 2)
    else: k.line([(hx + 15, hy + 18), (hx + 20, hy + 14), (hx + 25, hy + 14), (hx + 29, hy + 17)], "wine", 2, 2)
    sad = 6 * (m - .3)
    for ex, ry, lk in ((hx + 3, 9 - m * 1.4, look), (hx + 21, 7.6 - m * 1.4, look)):
        rx = 6.6 if ex < hx + 10 else 4.6; k.put(k.disc(ex, hy - 4, rx + 1.6, ry + 1.6), "skin", 4.4); k.eye(ex, hy - 4, rx, ry, (lk[0], lk[1] + .3 * m), .1 + .38 * m if m > .3 else .04, low=.12 if m < .2 else 0, pr=3.1 - .5 * m)
    k.line([(hx - 4, hy - 16 + sad), (hx + 8, hy - 18 - sad * .2)], "wood", 3, 2); k.line([(hx + 17, hy - 16 - sad * .2), (hx + 26, hy - 14 + sad * .6)], "wood", 3, 2)
    if m > .85: k.vol(k.blob([(hx + 1, hy + 6), (hx + 5, hy + 12), (hx + 2, hy + 16), (hx - 2, hy + 12)]), "glass", 6, 11, 4)   # 一颗泪
    k.vol(k.blob([(hx - 15, hy - 20), (hx - 6, hy - 28), (hx + 2, hy - 26), (hx + 9, hy - 28), (hx + 17, hy - 19), (hx + 1, hy - 21)]), "cloth", 6, 11, 5, 4)                          # 头上那圈白花边


def tray(k, meat=0, soup=False):
    k.under(k.box(24, 190, 138, 206), 6, 4, -1.2); k.vol(k.area([(20, 194), (142, 194), (136, 203), (26, 203)]), "stone", 4, 9.6, 5, 3); k.rect(19, 192, 143, 195, "stone", 10)
    k.vol(k.area([(48, 176), (112, 176), (104, 192), (56, 192)]), "cloth", 5, 10.4, 9, 5); k.oval(80, 176, 33, 4.6, "cloth", 10.6); k.oval(80, 176.6, 29, 3.4, "cloth", 5); k.rect(57, 184, 104, 185, "wine", 5)
    if soup: k.oval(80, 177, 27, 2.6, "soup", 6)
    for s_ in (-1, 1): x = 80 + s_ * 54; k.limb([(80 + s_ * 40, 160), (x + s_ * 6, 176), (x, 191)], 8.6, 6.4, "stone", 1.2, 6); k.vol(k.disc(x - s_ * 4, 187, 7.4, 4), "cloth", 6, 10.6, 4); k.vol(k.disc(x - s_ * 2, 194, 7, 5.6), "skin", 3.4, 9.4, 5); k.line([(x - s_ * 4, 196), (x - s_ * 3, 199)], "skin", 3)


def mole(k, mood=0, point=0.0):
    """鼹鼠经理。0 凑近数，1 皱眉，2 满意得合上眼。眼镜片里映着勺子。"""
    x, y = 414, 150
    k.vol(k.blob([(x - 32, 186), (x - 24, 172), (x, 166), (x + 26, 172), (x + 40, 190), (x + 44, 216), (x - 36, 216)]), "wine", 1.6, 6.4, 15, 3); k.vol(k.blob([(x - 18, 172), (x + 6, 170), (x + 10, 216), (x - 20, 216)]), "cloth", 4.6, 9, 9, 7); k.poly([(x - 9, 176), (x + 1, 176), (x - 1, 200), (x - 5, 205), (x - 9, 200)], "stone", 3); k.poly([(x - 9, 176), (x - 5, 176), (x - 6, 203), (x - 9, 200)], "stone", 5.4)
    for q in ((x - 20, 172, x - 14, 200), (x + 8, 170, x + 14, 202)): k.poly([(q[0] - 3, q[1]), (q[0] + 7, q[1]), (q[2] + 2, q[3])], "wine", 7 if q[0] < x else 3)
    k.line([(x + 14, 192), (x + 20, 198), (x + 30, 196), (x + 36, 190)], "gold", 8.6, 2)
    # 头是个朝左的锥，粉鼻子伸到最前头
    k.vol(k.blob([(x - 40, y + 3), (x - 24, y - 12), (x - 4, y - 27), (x + 18, y - 26), (x + 32, y - 9), (x + 32, y + 11), (x + 18, y + 22), (x - 8, y + 19), (x - 32, y + 11)]), "wood", 1.6, 6.6, 15, 5, .5)
    k.poly([(x - 34, y + 1), (x - 20, y - 11), (x - 6, y - 21), (x - 10, y - 4), (x - 26, y + 6)], "wood", 7); k.poly([(x - 20, y + 13), (x + 10, y + 16), (x + 22, y + 10), (x + 14, y + 20), (x - 6, y + 18)], "wood", 1.6)
    nose = k.blob([(x - 50, y + 1), (x - 44, y - 7), (x - 35, y - 5), (x - 33, y + 6), (x - 42, y + 9)]); k.vol(nose, "pink", 3, 10, 7, 2); k.oval(x - 46, y + 2, 1.6, 1.4, "pink", 1)
    for a in (-5, 1, 7): k.line([(x - 31, y + 7 + a * .3), (x - 45, y + 13 + a)], "cloth", 7)
    if mood == 2: k.line([(x - 28, y + 13), (x - 19, y + 17), (x - 10, y + 14)], "pink", 7, 2)
    elif mood == 1: k.line([(x - 28, y + 16), (x - 20, y + 13), (x - 11, y + 15)], "pink", 7, 2)
    else: k.line([(x - 29, y + 14), (x - 11, y + 15)], "pink", 7, 2)
    for ex, rr in ((x - 23, 8.4), (x - 2, 10.4)):
        k.vol(k.disc(ex, y - 6, rr + 2, rr + 2), "gold", 4, 10, 3); k.oval(ex, y - 6, rr, rr, "glass", 4.4)
        if mood == 2: k.put(k.disc(ex, y - 3, rr * .62, rr * .56) & ~k.disc(ex, y - .6, rr * .66, rr * .56), "cloth", 0)
        else: k.poly([(ex - rr * .5, y - 4), (ex + rr * .5, y - 4), (ex + rr * .34, y - 1), (ex - rr * .34, y - 1)], "stone", 9); k.put(k.disc(ex - 1, y - 6.4, 2.6 if mood else 3.4, 2.2) & k.disc(ex, y - 6, rr, rr), "meat", 7); k.poly([(ex - rr * .7, y - 9), (ex - rr * .1, y - 14.6 + (10 - rr)), (ex + rr * .1, y - 14 + (10 - rr)), (ex - rr * .6, y - 7)], "glass", 10)
    k.line([(x + 9, y - 7), (x + 26, y - 9)], "gold", 5, 2)
    if mood == 1: k.line([(x - 31, y - 19), (x - 17, y - 14)], "wood", .6, 3); k.line([(x - 9, y - 18), (x + 7, y - 22)], "wood", .6, 3)
    k.vol(k.blob([(x - 16, y - 24), (x + 26, y - 22), (x + 30, y - 18), (x - 20, y - 20)]), "stone", 2.4, 7, 3); k.vol(k.blob([(x - 10, y - 24), (x - 7, y - 38), (x + 8, y - 42), (x + 20, y - 36), (x + 22, y - 23)]), "stone", 1.6, 7, 9, 6); k.poly([(x - 10, y - 24), (x - 9, y - 28), (x + 22, y - 27), (x + 22, y - 23)], "wine", 5)
    # 两只挖土的大爪：一只托账本，一只掐着指头数
    k.under(k.box(x - 4, 188, x + 34, 214), 4, 4); k.vol(k.area([(x - 8, 190), (x + 30, 186), (x + 34, 210), (x - 4, 214)]), "wine", 3, 7.4, 4, 9); k.poly([(x - 4, 193), (x + 27, 189.6), (x + 30, 206), (x - 1, 209.6)], "cloth", 9); [k.line([(x + 1, 197 + q * 4), (x + 22 - q * 4, 194.6 + q * 4)], "cloth", 4) for q in range(3)]
    k.vol(k.disc(x + 34, 200, 9, 8), "pink", 3, 8.4, 7); [k.limb([(x + 29, 196 + q * 4), (x + 21, 196 + q * 4)], 2, 1.2, "cloth", 5, 11) for q in range(3)]
    px, py = x - 34 - 14 * point, 190 - 24 * point; k.limb([(x - 26, 184), (x - 38, 200), (px, py + 8)], 8.6, 7, "wine", 1.6, 7); k.vol(k.disc(px, py, 8, 7), "pink", 3.4, 9.4, 7); [k.limb([(px - 5, py - 4 + q * 4), (px - (15 if q == 0 else 10), py - 6 - 5 * point + q * 4.6)], 2.2, 1.1, "cloth", 5, 11) for q in range(3)]


_bg = {}


def scene(s, mood, boss=0, point=0.0, broth=0, bowl=0, grip=None, dish=None, look=(.8, -.3)):
    if "bg" not in _bg: _bg["bg"] = room()
    k = _bg["bg"].copy(); key = ("h", mood, look)
    hare(k, mood, look); mole(k, boss, point); counter(k); tray(k)
    if dish: dish(k)
    soup = pot(k, broth)
    for p in s.splash:                                                                 # 掉回锅里：一圈往外走，几滴往上溅
        t = p[1] / .62; px, py = LX + p[0], POT[1] + 5; ring = k.disc(px, py, 10 + 30 * t, 2 + 6 * t) & ~k.disc(px, py, 7 + 29 * t, 1 + 5 * t) & soup; k.put(ring, "soup", 10.4 - 3 * t)
        for i in range(6):
            vx = (i - 2.5) * 15; h = (34 + 9 * (i % 3)) * p[2] / 12; yy = py - 4 * h * t * (1 - t) * 1.0
            if t < .93: k.oval(px + vx * t * 1.4, yy, 2.4 - t, 2.6 - t, "soup", 9 - 2 * (i % 2))
    for m in s.meat:
        if m.free and not m.gone: lump(k, m, LX + m.x, LY + m.y, np.mgrid[:H, :W][0] < POT[1] + 7)
    pot(k, broth, False)
    for d in s.drops: k.oval(LX + d[0], LY + d[1], 1.6, 2.4, "soup", 8.6)
    sh = k.disc(LX + s.x, POT[1] + 5, 58, 7) & soup; k.shade(sh, -1.1)
    hx, hy, tr = scoop(k, s, grip); hold(k, hx, hy, tr); return k
