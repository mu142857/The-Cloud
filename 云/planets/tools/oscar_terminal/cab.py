"""电梯定稿：照甲做的轿厢。不动的部分画一次，会动的（折门、灯、指针、按钮）分开画。"""
import math
from .stuff import *
from . import lift as A, layout as Y
from .cab_a import dup
from .floors import G0, G1, GT, FL, GW, sill
X0, X1, TOP = 26, 454, 16; LX, LY = 388, 46
LAMP = Light(LX, LY + 18, 2.7, 58, 30, "a", 1.5, .5); POOL = Light(LX, 184, 3.0, 44, 30, "a", None, .18, 10)
def grain(c, x0, y0, x1, y1, kind, seed):
    """木纹：山（一道道拱上去）、结（绕着一个木结走）、直、补（横着镶了一条新木头）、裂"""
    b = c.box(x0, y0, x1, y1); r = rng(seed, 9); X, Y_ = c.X, c.Y; w = noise(c.h, c.w, 12, 26, seed + 40)
    if kind == "山": u = x0 + (x1 - x0) * r.uniform(.35, .65); f = np.sin(((X - u) ** 2 / (x1 - x0) * .9 + (Y_ - y0) * .62) * .5 + w * 1.6); c.l[b] += (np.round(f * 1.4) * .34)[b]
    if kind == "结":
        u, v = r.uniform(x0 + 8, x1 - 8), r.uniform(y0 + 6, y1 - 6); d = np.hypot((X - u) * 1.3, (Y_ - v) * .75) + w * 2; c.l[b] += (np.round(np.sin(d * .8) * np.clip(1.4 - d / 26, 0, 1.2)) * .5)[b]; c.shade(c.disc(u, v, 2.6, 3.4) & b, -1.3); c.shade(c.disc(u - .6, v - .8, 1, 1.4) & b, .8)
    if kind == "补": h = 9; v = int(y0 + (y1 - y0) * r.uniform(.35, .6)); q = c.box(x0, v, x1, v + h); wood(c, x0, v, x1, v + h, 4.4, seed + 60, "leather", False); c.shade(c.box(x0, v, x1, v + 1), -1.1); c.shade(c.box(x0, v + h - 1, x1, v + h), -1.1); [c.rect(x, v + 4, x + 2, v + 6, "brass", 4.8) for x in (x0 + 3, x1 - 5)]
    if kind == "裂": u = x0 + (x1 - x0) * r.uniform(.3, .7); [(c.shade(c.box(u + q, y, u + q + 1, y + 1), -1.6), c.shade(c.box(u + q + 1, y, u + q + 2, y + 1), .8)) for y in range(int(y0), int(y0 + (y1 - y0) * .62)) for q in (round(math.sin(y * .21 + seed) * 1.4),)]
def tins(c, x0, x1, y0, y1):
    """顶上那排压花铁皮，十六块。几十年里坏一块换一块：花样对不上、颜色对不上，有补的、锈的、掉了角的"""
    KIND = "花花补花锈花光花花缺花菱花花瘪花花"; s = 26; n = noise(c.h, c.w, 30, 12, 6); g = noise(c.h, c.w, 7, 5, 9); q_ = (y0 + y1) / 2
    for i, x in enumerate(range(x0, x1, s)):
        k = KIND[i % len(KIND)]; p = min(x1, x + s); l = 3.5 + (0, .15, .5, -.2, 0, .3, -.5, .1, -.1, 0, .25, .7, 0, -.3, .1, .2, 0)[i % 17]; m = "bone"; b = c.box(x, y0, p, y1); c.put(b, m, l); bevel(c, x, y0, p, y1, 2, True, .8); u = (x + p) / 2; inn = c.box(x + 5, y0 + 4, p - 5, y1 - 4)
        if p - x < 18: continue
        if k in "花锈缺瘪": R = 6.6; bevel(c, x + 4, y0 + 4, p - 4, y1 - 4, 2, False, .8); z = c.disc(u, q_, R, R * .9) & inn; c.shade(z, -.9); c.round(c.disc(u, q_, R - 1.2, R * .9 - 1.2) & inn, m, l + .3, 3, 1, False); c.shade(c.disc(u, q_, 2.8, 2.6) & inn, -.9); c.round(c.disc(u, q_, 2, 1.8) & inn, m, l + .9, 1, 1, False)
        if k == "菱":                                                      # 换上去的一块，花样不是一批的
            for w_, d in ((9, -.6), (7, .5), (4, -.8), (2.4, .7)): c.shade((np.abs(c.X - u) + np.abs(c.Y - q_) * 1.05 < w_) & inn, d)
        if k == "补": c.rect(x + 3, y0 + 4, p - 2, y1 - 3, "iron", 3.8); bevel(c, x + 3, y0 + 4, p - 2, y1 - 3, 1, False); rough(c, c.box(x + 4, y0 + 5, p - 3, y1 - 4), .7, 8, 5, 3); [c.round(c.disc(a, d, 1.5, 1.5), "iron", 5.6, 1) for a in (x + 6, p - 5) for d in (y0 + 7, y1 - 6)]
        if k == "锈": z = b & (g + (c.Y - y0) / 14 > 1.25); c.m[z] = M["leather"]; c.l[z] = 2.9 + np.round(g[z] * 2) / 2 * .6; c.shade(b & (g + (c.Y - y0) / 14 > .85) & ~z, -.7)
        if k == "光": c.shade(b & (c.disc(u, q_, 8, 7)), -.35); c.shade(b & (c.disc(u, q_ + 1, 6, 5)), .35); [c.rect(a, d, a + 1, d + 1, "iron", 1.6) for a in (x + 4, p - 5) for d in (y0 + 4, y1 - 5)]          # 花纹磨平了
        if k == "瘪": z = c.blob([(u - 7, q_ - 2), (u - 2, q_ - 7), (u + 6, q_ - 3), (u + 4, q_ + 6), (u - 5, q_ + 5)]) & b; c.put(z, m, l - .55); lo = z & ~np.roll(z, -1, 0) | z & ~np.roll(z, -1, 1); hi_ = z & ~np.roll(z, 1, 0); c.shade(hi_, -.7); c.shade(lo, 1); c.shade(c.disc(u - 1, q_ - 1, 3.4, 2.4) & z, -.5)
        if k == "缺":                                                      # 掉了一角：露出里头的旧木条，铁皮边卷起来
            z = c.area([(p, y1), (p, y0 + 9), (p - 4, y0 + 11), (p - 7, y0 + 16), (p - 13, y0 + 18), (p - 15, y1)]); wood(c, p - 15, y0 + 8, p, y1, 1.7, 5, up=False); old = c.box(p - 15, y0 + 8, p, y1) & ~z; c.put(old, m, l); c.ny[old] = 0; e = z & ~np.roll(z, 1, 0); c.put(np.roll(e, -1, 0) & b, m, l + 1.8); [c.shade(c.box(p - 15, v, p, v + 1) & z, -.9) for v in (y0 + 14, y0 + 19)]
    b = c.box(x0, y0, x1, y1); c.cx[b] = (np.floor((c.X - x0) / 9) * 9 + x0 + 4)[b]; c.l[b] += (np.round(n * 2) / 2 * .5)[b]; c.shade(c.box(x0, y0, x1, y0 + 2), -.8)
def back():
    c = K(); wood(c, X0, 40, X1, FL, 3.2, 3)
    for i, (a, b, k) in enumerate(((X0, 48, ""), (48, 134, ""), (134, 150, ""), (330, 370, "直"), (370, 454, ""))):
        if b - a > 26: panel(c, a, 48, b, 156, 3.3, 11 + i, burr=i == 4)
        else: wood(c, a, 48, b, 156, 3.3, 11 + i); bevel(c, a, 48, b, 156, 1, False)
    LOW = ((X0, 88, 2.8, "山"), (88, 146, 2.9, "补"), (334, 392, 3.7, "结"), (392, 454, 3.6, "山"))
    for i, (a, b, l, k) in enumerate(LOW): panel(c, a, 168, b, 228, l, 31 + i * 7, burr=False); grain(c, a + 15, 183, b - 15, 213, k, 5 + i)
    grain(c, 27, 60, 47, 150, "裂", 3); c.shade(c.box(X0, 206, X1, 228), -.4); r = rng(8)
    for x, y, n in ((40, 192, 13), (58, 207, 21), (112, 214, 10), (344, 210, 17), (369, 194, 9), (409, 215, 22), (433, 201, 12)):
        for i in range(n): y_ = y + i // 9; c.shade(c.box(x + i, y_, x + i + 1, y_ + 1), 1.3 if i % 7 else .5); c.shade(c.box(x + i, y_ + 1, x + i + 1, y_ + 2), -.7)
    tins(c, X0, X1, TOP, 40); hbar(c, X0, X1, 40, 3, 3.8, "leather"); wood(c, X0, 43, X1, 48, 3.6, 5, up=False); bevel(c, X0, 43, X1, 48, 1, False); c.shade(c.box(X0, 48, X1, 52), -1.1); c.shade(c.box(X0, 48, X1, 50), -.6)
    for a, b in ((X0, 146), (334, X1)): wood(c, a, 156, b, 168, 3.6, a, up=False); bevel(c, a, 156, b, 168, 2, False); c.shade(c.box(a, 168, b, 171), -1.3)
    for a, b in ((34, 141), (366, 450)):
        c.shade(c.box(a, 164, b, 167), -1.2); [(c.rect(x, 157, x + 5, 166, "brass", 3.6), bevel(c, x, 157, x + 5, 166, 1, False)) for x in (a + 6, b - 11)]; hbar(c, a, b, 157, 5, 4.2)
        for x in (a - 1, b - 2): c.round(c.disc(x + 1, 159.5, 3.6, 3.6), "brass", 4.8, 2)
    c.rect(X0, 228, X1, FL, "brass", 2.6); bevel(c, X0, 228, X1, FL, 1, False); rough(c, c.box(X0, 229, X1, FL), .7, 16, 4, 4); c.shade(c.box(X0, 226, X1, 228), -.8); [c.round(c.disc(x, 233, 1.4, 1.4), "brass", 5, 1) for x in (38, 87, 139, 343, 391, 446)]      # 踢脚铜板，几颗钉
    mirror(c, 58, 66, 124, 138, (103, 78))
    # 顶线脚底下一根短铜杆：倒挂着坐车的人抓的。两只托座从线脚里出来，杆子插在托座里
    c.shade(c.box(413, 54, 453, 56), -.9); hbar(c, 412, 452, 50, 3, 4.4)
    for x in (411, 449): c.rect(x, 48, x + 4, 54, "brass", 4); bevel(c, x, 48, x + 4, 54, 1, False)
    # 门套：一直落到地板，底下一块柱脚，压住踢脚铜板的头
    for a, b in ((146, G0), (G1, 334)):
        wood(c, a, 48, b, FL, 3.8, a); bevel(c, a, 48, b, FL, 3, False, .8); wood(c, a - 2, 220, b + (2 if a > 200 else 0), FL, 3.9, a + 9); bevel(c, a - 2, 220, b, FL, 2, False, .8); c.shade(c.box(a - 3, 48, a, 220), -.8)
    c.shade(c.box(334, 52, 337, 220), -.8); wood(c, 144, 48, 336, GT, 3.9, 44, up=False); bevel(c, 144, 48, 336, GT, 3, False, .8); c.shade(c.box(146, GT, G0, GT + 2), -.9); c.shade(c.box(G1, GT, 334, GT + 2), -.9)
    for a, b in ((G0 - 2, G0), (G1, G1 + 2)): c.rect(a, GT, b, FL - 1, "brass", 4)
    c.rect(G0 - 2, GT - 2, G1 + 2, GT, "brass", 4.6); A.dial_face(c, 240, GT - 3, 16)
    x, y = 340, 92; c.shade(c.box(x + 1, y + 2, x + 27, y + 62), -1.2); c.rect(x, y, x + 25, y + 60, "brass", 3.8); bevel(c, x, y, x + 25, y + 60, 2, False); rough(c, c.box(x + 2, y + 2, x + 23, y + 58), .5, 6, 8, 3); [c.rect(a, d, a + 1, d + 1, "brass", 1.8) for a in (x + 2, x + 22) for d in (y + 2, y + 57)]
    c.m[c.box(G0, GT, G1, 230)] = 0; sill(c)
    for i, (a, b) in enumerate(((X0, 118), (118, 236), (236, 322), (322, X1))): wood(c, a, FL, b, 252, 4.4, 60 + i, "wood", False); c.shade(c.box(b - 1, FL, b, 252), -1.6); [c.rect(q, FL + 5, q + 1, FL + 6, "iron", 1.6) for q in (a + 4, b - 6)]
    f = c.box(X0, FL, X1, 252); w = np.exp(-((c.X - 240) / 70) ** 2) * 1.7 + np.exp(-((c.X - 385) / 40) ** 2) * .8; n = noise(270, 480, 13, 3, 9); c.l[f] += np.round((w + n * .5) * 2)[f] / 2; c.ny[FL, X0:X1] = -1; c.ny[FL + 1, X0:X1] = -.6; c.shade(c.box(X0, 244, X1, 245), -.9); c.shade(c.box(X0, 251, X1, 252), -1.4)
    hbar(c, 20, 460, 252, 3, 3.6); c.rect(20, 255, 460, 264, "iron", 2.4); bevel(c, 20, 255, 460, 264, 1, False); rough(c, c.box(20, 256, 460, 263), .8, 20, 5, 12); [c.round(c.disc(x, 259.5, 2, 2), "iron", 3.6, 1) for x in (34, 122, 246, 361, 446)]; drip(c, 122, 259, 5, 4, 2, "锈"); drip(c, 361, 259, 5, 5, 3, "锈")
    for a, b in ((20, X0), (X1, 460)): c.rect(a, 0, b, 264, "stone", 2.8); bevel(c, a, 0, b, 264, 1, False); rough(c, c.box(a, 0, b, 264), .7, 4, 26, a); c.shade(c.box(b if a < 99 else a - 2, 42, b + 2 if a < 99 else a, 228), -.7)
    c.rect(20, 0, 460, TOP, "stone", 2.4); rough(c, c.box(20, 0, 460, TOP), .8, 26, 7, 5); hbar(c, X0, X1, TOP - 3, 3, 3.6); c.shade(c.box(20, 0, 460, 3), -.8); [c.round(c.disc(x, 7, 2.2, 2.2), "stone", 3.8, 1) for x in (44, 131, 243, 352, 437)]
    for s in (0, 1):                                                       # 导靴：四只，把厢框和导轨接起来
        for y in (34, 226): a = 9 if not s else 460; c.rect(a, y, a + 11, y + 13, "iron", 3.2); bevel(c, a, y, a + 11, y + 13, 2, False); x = 12 if not s else 468; c.round(c.disc(x, y + 6.5, 4, 5.4), "hide", 3.4, 3); c.rect(x - 1, y + 6, x + 1, y + 8, "brass", 5)
    return c
def lamp_(dx=0, dy=0):
    """顶灯。底座钉死在顶上不动；灯罩晃到哪，吊管就从底座一格一格接到哪，管子下端插进灯罩的铜帽"""
    c = K(); y0 = LY - 8; y1 = LY + dy; n = abs(dx) + 1; ring(c, LX + .5, y0, 11, 3, "brass", 4.6); k = K(); shade_lamp(k, LX + dx, y1, drop=0); k.m[:y1 - 1] = 0
    for i in range(n): a, b = y0 + 3 + round((y1 - y0 - 3) * i / n), y0 + 3 + round((y1 - y0 - 3) * (i + 1) / n); x = LX - 1 + (i if dx > 0 else -i); vbar(c, x, a - (i > 0), max(a + 1, b), 3, 4.2)
    c.over(k); return c
def panel_(c, now, to, top=False):
    """按钮：亮黄的是正经过的那层，圈起来的是要去的那层"""
    x, y = 340, 92
    for i in range(6):
        f = 6 - i; v = y + 4 + i * 9; on = f == now; dead = f == 6 and not top; c.rect(x + 4, v, x + 13, v + 8, "warp" if f == to else "iron", 7 if f == to else 1, 0 if f == to else .3); c.rect(x + 5, v + 1, x + 12, v + 7, "lamp" if on else "iron" if dead else "bone", 6.8 if on else 2 if dead else 5.2, 0 if on else .5); A.digit(c, f, x + 7, v + 1, "wood", .3); c.put(c.disc(x + 18.5, v + 4, 2, 2), "warp" if f == to else "iron", 7 if f == to else 1, 0)
_g = {}
def gate(o):
    """折门开到几成（0 关严，1 开足）。左右两扇各四格，往两边叠"""
    L = round(237 - (237 - G0 - 15) * o)
    if L in _g: return _g[L]
    c = K(); w = L - G0; hbar(c, G0, G1, GT, 3, 3.8); hbar(c, G0, G1, 227, 3, 3.4)
    for s in (0, 1):
        X = [G0 + round(w * i / 4) for i in range(5)]; X = X if not s else [480 - 3 - x for x in X]
        for a, b in ((84, 116), (178, 210)):
            if w > 34:
                for i in range(4):
                    u, v = sorted((X[i], X[i + 1]))
                    for p, q in (((u + 1, a), (v + 1, b)), ((v + 1, a), (u + 1, b))): z = c.path([p, q], 2); c.put(z, "brass", 3.3); c.ny[z] = -.4
                    c.rect((u + v) // 2, (a + b) // 2 - 1, (u + v) // 2 + 3, (a + b) // 2 + 2, "brass", 5.6)
        for i, x in enumerate(X): vbar(c, x, GT, 230, 3, 4.0 + (.5 if i == 4 else 0)); [c.rect(x, v - 1, x + 3, v + 2, "brass", 5.8) for v in (84, 116, 178, 210)]
    c.round(c.box(L - 3, 142, L + 4, 158), "brass", 5, 2); c.rect(L - 1, 146, L + 2, 154, "iron", 1); c.round(c.box(480 - L - 5, 146, 480 - L + 1, 154), "brass", 4.6, 2); _g[L] = c; return c
BIGW = 330
def big():
    """贴着镜头过去的那扇折门：同一扇门，近了三倍。右边是领头的门边，后面拖着五格"""
    if "big" in _g: return _g["big"]
    c = K(BIGW, 270); P_ = [BIGW - 16 - i * 58 for i in range(6)]
    for a, b in ((10, 104), (170, 262)):
        for i in range(5):
            u, v = P_[i + 1] + 5, P_[i] + 5
            for p, q in (((u, a), (v, b)), ((v, a), (u, b))): z = c.path([p, q], 7); c.put(z, "brass", 2.2); e = z & ~np.roll(z, 1, 0); c.shade(e, 1.6); c.shade(z & ~np.roll(z, -1, 0), -1.1)
            x, y = (u + v) // 2, (a + b) // 2; c.round(c.disc(x, y, 7, 7), "brass", 3.4, 3); c.round(c.disc(x, y, 2.6, 2.6), "brass", 5, 1)
    for i, x in enumerate(P_): w = 16 if i == 0 else 9; vbar(c, x, 0, 270, w, 2.7 if i else 3.2); [(c.round(c.box(x - 2, y - 6, x + w + 2, y + 6), "brass", 3.4, 3), c.round(c.disc(x + w / 2, y, 2.4, 2.4), "brass", 5.4, 1)) for y in (10, 104, 170, 262)]
    x = P_[0]; c.round(c.box(x - 6, 118, x + 16, 158), "brass", 3.6, 3); c.rect(x + 1, 126, x + 9, 150, "iron", .8); n = noise(270, BIGW, 14, 22, 3); c.l += np.round(n * 2) / 2 * .4; light(c, [Light(BIGW + 40, 70, 1.6, 150, 60, "a")], .3, 1.3, .5); _g["big"] = c.image(); return _g["big"]
def slit():
    """井缝：灰泥抹过的旧墙，露着几块砖；一根导轨"""
    if "slit" in _g: return _g["slit"]
    H_ = 504; c = K(20, H_); c.put(c.box(0, 0, 20, H_), "cloth", 1.7); n = noise(H_, 20, 14, 26, 5); g = noise(H_, 20, 4, 6, 8); n *= np.clip(np.minimum(c.Y, H_ - c.Y) / 30, 0, 1); c.l += np.round(n * 2) / 2 * .7 + np.round(g * 1.5) / 2 * .4; r = rng(6)
    for y in (24, 33, 128, 137, 146, 232, 318, 327, 420, 429): x = -int(r.integers(0, 8)); w = int(r.integers(10, 15)); b = c.box(x, y, x + w, y + 8); c.round(b, "cloth", 2.3 + r.random() * .8, 2, .8, False); c.shade(c.box(x, y + 8, x + w, y + 9), -.9)
    vbar(c, 10, 0, H_, 5, 3.0, "iron"); c.shade(c.box(15, 0, 18, H_), -.8); c.shade(c.box(18, 0, 20, H_), -1.4)
    for y in (76, 330): c.rect(0, y, 16, y + 9, "iron", 3); bevel(c, 0, y, 16, y + 9, 2, False); drip(c, 5, y + 9, 30, 5, y, "锈")
    light(c, [Light(30, 150, .5, 300, 40, "a")], .3, 1, .2); _g["slit"] = c.image(), c.flip().image(); return _g["slit"]
def inside():
    """从厅里往轿厢里看：对面那堵木墙、扶手、地板。连着轿厢的顶梁和底梁"""
    if "in" in _g: return _g["in"]
    c = K(GW, 230); t = 30; b = t + 170; wood(c, 0, t, GW, b, 3.1, 71); [panel(c, a, t + 14, q, b - 78, 3.3, 80 + i, burr=i == 1) for i, (a, q) in enumerate(((0, 50), (50, 114), (114, GW)))]
    for i, (a, q) in enumerate(((0, 50), (50, 114), (114, GW))): panel(c, a, b - 66, q, b - 8, 3.0, 90 + i, burr=False); grain(c, a + 14, b - 52, q - 14, b - 22, "山结补"[i], 30 + i)
    wood(c, 0, b - 78, GW, b - 66, 3.6, 7, up=False); bevel(c, 0, b - 78, GW, b - 66, 2, False); c.shade(c.box(0, b - 70, GW, b - 67), -1.2); hbar(c, 0, GW, b - 77, 5, 4.2); [(c.rect(x, b - 77, x + 5, b - 68, "brass", 3.6), bevel(c, x, b - 77, x + 5, b - 68, 1, False)) for x in (22, 134)]
    for i, x in enumerate(range(-8, GW, 26)): c.put(c.box(x, t, x + 26, t + 14), "bone", 3.4); bevel(c, x, t, x + 26, t + 14, 2, True, .8); c.round(c.box(x + 6, t + 4, x + 20, t + 10), "bone", 3.8, 2)
    c.rect(0, b - 8, GW, b, "brass", 2.8); bevel(c, 0, b - 8, GW, b, 1, False)
    c.rect(0, b, GW, b + 14, "iron", 2.4); bevel(c, 0, b, GW, b + 14, 2, False); hbar(c, 0, GW, b, 2, 4.4); [c.round(c.disc(x, b + 8, 2, 2), "iron", 3.8, 1) for x in (18, 84, 149)]; c.rect(30, b + 14, 44, b + 22, "iron", 2); c.rect(118, b + 14, 132, b + 22, "iron", 2)
    c.rect(0, t - 14, GW, t, "stone", 2.6); bevel(c, 0, t - 14, GW, t, 2, False); [vbar(c, x, 0, t - 14, 2, 3, "iron") for x in (70, 76, 86, 92)]
    light(c, [Light(18, t + 40, 2.6, 80, 34, "a"), Light(110, b - 40, .8, 60, 26, "a")], .5, 1.3, .5); _g["in"] = c.image(); return _g["in"]
_b = {}
def base():
    """打好轿厢灯的底，没有指针、按钮、灯"""
    if not _b: _b["c"] = light(back(), [LAMP, POOL], .5, 1.35, .5)
    return _b["c"]
