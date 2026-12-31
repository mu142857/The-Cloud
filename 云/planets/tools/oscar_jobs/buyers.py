"""拍卖行的四位买家。每位七个样子：0 稳得很 1 有点不安 2、3、4 三个越来越舍不得的动作 5 不跟了，松口气 6 买到了，抱着。
u 0/1 是手上那个动作的两下，blink 闭眼，t 是正往下一个样子变的路上走了几成（5、6 则是刚从缩着的样子出来，还差几成）。椅子单独一层。举牌的胳膊单独画：bid(k, 谁, 举多高)。"""
from .board import *
from . import auction as A

yy, xx = np.mgrid[:H, :W]


def throne(k, x=378):
    k.under(k.blob([(x - 78, 214), (x - 60, 158), (x, 144), (x + 66, 158), (x + 88, 214), (x + 88, 270), (x - 78, 270)]), 10, 3, -1.2)
    k.vol(k.blob([(x - 60, 122), (x - 40, 96), (x + 50, 96), (x + 74, 122), (x + 80, 280), (x - 64, 280)]), "wine", 1.2, 5, 9, 6); k.limb([(x - 61, 270), (x - 62, 126), (x - 40, 97), (x + 6, 91), (x + 52, 97), (x + 70, 126), (x + 74, 270)], 4, 4, "gold", 2.4, 8.6)


def lids(k, ex, ey, r, lid, m, lo=2, hi=9):
    """眼皮：盖下来的那块要有厚度，边上一道影。"""
    e = k.disc(ex, ey, r + .4, r + .4) & (yy < ey - r + 2 * r * lid); k.put(e, m, hi - 2); k.shade(e & (xx < ex), .8); k.put(k.disc(ex, ey, r + .4, r + .4) & (yy >= ey - r + 2 * r * lid) & (yy < ey - r + 2 * r * lid + 1.3), m, lo)
    if lid > .9: k.put(k.path(cur([(ex - r * .8, ey + r * .2), (ex, ey + r * .55), (ex + r * .8, ey + r * .2)], False, 6), 2) & k.disc(ex, ey, r, r), m, lo - 1)      # 闭着的那道缝


# ---------------------------------------------------------------- 长颈鹿：脖子一截截往领子里缩

def giraffe(k, n, u=0, blink=0, t=0):
    x = 384; HY = (66, 78, 116, 156, 206, 60, 128); hy = HY[n] + (3 * u if n in (2, 3) else 0) + ((HY[n + 1] - HY[n]) * t if n < 4 else (206 - HY[n]) * t if n > 4 else 0); hx = x + (0, -2, -3, -2, 0, 0, -8)[n]
    # 立起来的大衣后领，脖子从里头出来
    k.vol(k.blob([(x - 46, 214), (x - 44, 184), (x - 20, 176), (x + 24, 176), (x + 46, 184), (x + 48, 214)]), "stone", .8, 3.6, 8, 3)
    if n < 4:
        nk = [(x + 2, 236), (x + 4, (236 + hy) / 2 + 14), (hx + 1, hy + 24)]; k.limb(nk, 22, 16, "gold", 3.4, 10); neck = k.m == kit.M["gold"]; r = rng(8)
        for i in range(11):                                                              # 斑块跟着脖子走，缩进去的那截就看不见了
            py = hy + 46 + i * 15; px = hx + (-9, 8, -2, 12, -13, 3)[i % 6]
            if py < 230: k.vol(k.blob([(px + math.cos(t) * r.uniform(5, 8), py + math.sin(t) * r.uniform(5, 7)) for t in np.linspace(0, 5.4, 6)], 3) & neck & (abs(xx - hx - 2) < 20), "copper", 3, 7.6, 5, i, .3)
        k.shade(k.box(x - 30, 186, x + 34, 214), -1.4, only=("gold", "copper"))
    if n in (5, 6): k.limb([(x + 2, 236), (x + 4, (236 + hy) / 2 + 14), (hx + 1, hy + 24)], 22, 16, "gold", 3.4, 10); neck = k.m == kit.M["gold"]; r = rng(8); [k.vol(k.blob([(hx + (-9, 8, -2, 12, -13, 3)[i % 6] + math.cos(t) * r.uniform(5, 8), hy + 46 + i * 15 + math.sin(t) * r.uniform(5, 7)) for t in np.linspace(0, 5.4, 6)], 3) & neck & (abs(xx - hx - 2) < 20), "copper", 3, 7.6, 5, i, .3) for i in range(11) if hy + 46 + i * 15 < 230]
    if n == 4: g_horns(k, hx, hy)
    else: g_head(k, hx, hy, n, blink)
    # 身子：青灰格子大衣，领子两片立着
    c = k.blob([(x - 78, 282), (x - 76, 232), (x - 58, 208), (x - 26, 198), (x + 30, 198), (x + 62, 208), (x + 80, 232), (x + 86, 282)]); k.vol(c, "stone", 2, 7.4, 20, 5, .5)
    for q in range(-66, 80, 22): k.shade(k.path([(x + q * .7, 200), (x + q, 280)], 2) & c, -.9)
    for q in (222, 244, 266): k.shade(k.path(cur([(x - 80, q + 5), (x, q - 2), (x + 86, q + 5)], False, 6), 2) & c, -.9)
    for s_ in (-1, 1): k.vol(k.blob([(x + s_ * 12, 226), (x + s_ * 20, 190), (x + s_ * 40, 178), (x + s_ * 56, 190), (x + s_ * 50, 212), (x + s_ * 30, 236), (x + s_ * 10, 262)]), "stone", 3, 9, 8, 6, .4)
    # 围巾
    up = {2: -34 * max(0, t * 2 - 1), 3: -34 + 4 * u, 4: -30, 5: -30 * t, 6: -30 * t}.get(n, 0); w = 40 if n < 3 or n > 4 else 47
    a = k.blob([(x - w, 208 + up), (x - w + 4, 194 + up), (x - 12, 200 + up), (x + 14, 200 + up), (x + w - 2, 194 + up), (x + w + 2, 208 + up), (x + w - 6, 224), (x, 232), (x - w + 6, 224)]); k.under(a, 2, 5, -1.6); k.vol(a, "wine", 2.8, 9, 9, 4, .4)
    for q in range(-34, 40, 12): k.shade(k.path(cur([(x + q * 1.05, 198 + up), (x + q + 4, 212 + up * .5), (x + q * .9, 230)], False, 5), 2) & a, -1.6)
    t = k.blob([(x + 12, 220), (x + 28, 218), (x + 34, 262), (x + 30, 282), (x + 12, 282), (x + 14, 250)]); k.under(t, 4, 3, -1.6); k.vol(t, "wine", 2.8, 9, 6, 7, .4); k.shade(k.path([(x + 21, 224), (x + 24, 280)], 1) & t, -1.6)
    hand = lambda px, py: (k.vol(k.disc(px, py, 11, 10), "gold", 3.4, 10, 7, 3), k.vol(k.blob([(px - 12, py - 6), (px - 2, py - 10), (px - 1, py + 9), (px - 12, py + 7)]), "wood", 2, 7, 4, 2), k.shade(k.path([(px - 12, py), (px - 3, py)], 1), -2))
    if n in (0, 1, 2, 5): k.limb([(x + 66, 232), (x + 82, 262), (x + 58, 276), (x + 34, 268)], 16, 11, "stone", 2.4, 8, fold=.25); k.vol(k.disc(x + 28, 267, 9, 8), "cloth", 6, 10.6, 5); hand(x + 18, 265)
    if n in (3, 4): d = up + 26; k.limb([(x + 68, 232), (x + 88, 232), (x + 70, 212 + d), (x + 48, 204 + d)], 16, 11, "stone", 2.4, 8, fold=.25); k.vol(k.disc(x + 43, 202 + d, 9, 8), "cloth", 6, 10.6, 5); hand(x + 33, 198 + d)       # 揪着围巾往上拽
    if n == 6:
        A.thing(k, "box", x - 12, 118, 1.25, False); k.limb([(x + 68, 232), (x + 88, 262), (x + 56, 266), (x + 34, 256)], 16, 11, "stone", 2.4, 8, fold=.25); k.vol(k.disc(x + 28, 255, 9, 8), "cloth", 6, 10.6, 5); hand(x + 18, 252)
        k.limb([(x - 62, 230), (x - 84, 258), (x - 62, 270), (x - 42, 262)], 16, 11, "stone", 2.4, 8, fold=.25); k.vol(k.disc(x - 38, 260, 9, 8), "cloth", 6, 10.6, 5); k.vol(k.disc(x - 28, 256, 10, 9), "gold", 3.4, 10, 7)


def g_horns(k, x, y):
    """只剩两只角和一小截脑门。"""
    for s_ in (-1, 1): k.limb([(x + s_ * 11, y - 18), (x + s_ * 14, y - 38), (x + s_ * 16, y - 50)], 5, 4.2, "gold", 3, 9.6); k.vol(k.disc(x + s_ * 16, y - 53, 7, 6.6), "wood", 2, 8, 5, 3)
    k.vol(k.blob([(x - 30, y), (x - 25, y - 20), (x - 10, y - 28), (x + 10, y - 28), (x + 26, y - 20), (x + 30, y)]), "gold", 3.4, 9.6, 10, 5); k.vol(k.blob([(x - 6, y - 22), (x + 6, y - 23), (x + 7, y - 12), (x - 5, y - 11)], 4), "copper", 3, 7.6, 4)
    for s_ in (-1, 1): A.drop(k, x + s_ * 34, y - 24, 1.0)


def g_head(k, x, y, n, blink):
    for s_ in (-1, 1):                                                                    # 耳朵往下耷拉
        d = (0, 3, 9, 13, 0, -3, 12)[n]; a = k.blob([(x + s_ * 22, y - 18), (x + s_ * 36, y - 24 + d), (x + s_ * 53, y - 18 + d * 1.6), (x + s_ * 44, y - 9 + d * 1.3), (x + s_ * 26, y - 6)]); k.vol(a, "gold", 3, 9.4, 5, 3); k.vol(k.blob([(x + s_ * 30, y - 16 + d * .4), (x + s_ * 46, y - 17 + d * 1.5), (x + s_ * 38, y - 11 + d * 1.1)], 4), "pink", 3, 7, 3)
        k.limb([(x + s_ * 11, y - 22), (x + s_ * 13, y - 40), (x + s_ * 15, y - 50)], 5, 4.2, "gold", 3, 9.6); k.vol(k.disc(x + s_ * 15, y - 53, 7, 6.6), "wood", 2, 8, 5, 3)
    k.vol(k.blob([(x - 29, y - 10), (x - 24, y - 26), (x, y - 32), (x + 24, y - 26), (x + 29, y - 10), (x + 25, y + 14), (x + 22, y + 34), (x, y + 41), (x - 22, y + 34), (x - 25, y + 14)]), "gold", 3.4, 10, 16, 5, .45)
    for q in ([(-6, -28), (6, -29), (9, -16), (0, -10), (-8, -17)], [(-24, -4), (-17, -7), (-15, 6), (-22, 9)], [(18, 6), (24, 3), (23, 14), (18, 16)]): k.vol(k.blob([(x + a, y + b) for a, b in q], 4), "copper", 3.4, 7.8, 5, 2, .3)
    m = k.blob([(x - 27, y + 24), (x - 20, y + 10), (x, y + 6), (x + 20, y + 10), (x + 27, y + 24), (x + 22, y + 40), (x, y + 46), (x - 22, y + 40)]); k.under(m, 0, -2, -1); k.vol(m, "skin", 4.4, 10.4, 12, 7, .3); [k.put(k.disc(x + s_ * 9, y + 17, 2.6, 2), "wood", 1.6) for s_ in (-1, 1)]
    w = {0: [(-16, 30), (0, 34), (17, 27)], 1: [(-15, 33), (-4, 30), (6, 33), (16, 31)], 2: [(-16, 36), (-6, 30), (6, 34), (16, 35)], 3: [(-16, 36), (0, 30), (16, 36)], 5: [(-18, 29), (0, 37), (19, 28)], 6: [(-17, 38), (0, 29), (17, 38)]}[n]; k.put(k.path(cur([(x + a, y + b) for a, b in w], False, 6), 2), "wood", 1.6)
    if n == 5: q = k.blob([(x - 7, y + 36), (x + 7, y + 36), (x + 4, y + 43), (x - 4, y + 43)], 4); k.vol(q, "pink", 4, 8, 3)
    lid, look, pr = {0: (.42, (-.6, .1), 4.4), 1: (.16, (-.8, -.3), 4), 2: (.06, (-.8, -.5), 3.4), 3: (0, (-.8, -.6), 2.8), 5: (.5, (.2, .3), 4.4), 6: (.5, (-.3, .8), 4.4)}[n]
    for s_ in (-1, 1):
        ex, ey, r = x + s_ * 18, y - 7, 9.4; k.vol(k.disc(ex, ey, r + 3, r + 3), "gold", 3, 9, 6, 3); l = .98 if blink else lid; k.eye(ex, ey, r, r, look, l, ("cloth", 10.6), pr=pr); lids(k, ex, ey, r, l, "gold") if l else None
        [k.limb([(ex + s_ * (3 + q * 3), ey - r + 1 + 2 * r * l * .9), (ex + s_ * (8 + q * 3), ey - r - 3 + q * 2 + 2 * r * l * .9)], 1.3, .8, "wood", 1, 4) for q in range(2)]           # 长睫毛
        if n in (2, 3, 6): k.limb([(ex - 9, ey - 15 + (s_ < 0) * 4), (ex, ey - 17), (ex + 9, ey - 15 + (s_ > 0) * 4)], 1.8, 1.6, "wood", 1, 4)
    if n == 6: [k.limb([(x + s_ * 22, y + 2), (x + s_ * 25, y + 16), (x + s_ * 23, y + 30)], 1.8, 2.6, "glass", 6, 11) for s_ in (-1, 1)]
    for i, (a, b, s_) in enumerate(((-30, -26, .9), (32, -28, 1), (-36, 6, .8), (35, 10, .9))):
        if n in (1, 2, 3) and i < (0, 1, 2, 4)[n]: A.drop(k, x + a, y + b, s_)


# ---------------------------------------------------------------- 猫头鹰：眼睛越睁越大，头转过去，躲到翅膀底下

def feathers(k, a, m, rows, lo, hi, step=13, drop=11):
    """一排排羽毛，尖朝下。"""
    ys, xs = np.nonzero(a)
    for j, y in enumerate(range(rows[0], rows[1], drop)):
        for i, x in enumerate(range(xs.min() - step + (j % 2) * step // 2, xs.max() + step, step)): q = k.blob([(x - step * .52, y - 5), (x, y - 8), (x + step * .52, y - 5), (x + step * .34, y + 6), (x, y + 10), (x - step * .34, y + 6)], 4) & a; k.under(q, 1, 2, -1, only=m); k.vol(q, m, lo + .5 * ((i + j) % 2), hi + .5 * ((i * 2 + j) % 3) - .5, 5, i + j, .2)


def wing(k, pts, r0, r1, tips):
    """翅膀当胳膊：一根粗的，外沿挂三四根长羽毛。"""
    q = cur(pts, False, 8); n = len(q)
    for i in range(tips): a = q[int(n * (.45 + .5 * i / max(1, tips - 1))) - 1]; d = q[-1] - q[-6]; d = d / max(np.hypot(*d), .1); e = (a[0] + d[0] * 13 + 3, a[1] + d[1] * 10 + 13); k.limb([(a[0], a[1]), ((a[0] + e[0]) / 2 + 3, (a[1] + e[1]) / 2 + 2), e], 5.6, 3, "wood", 1.4 + i * .3, 6 + i * .3)
    k.limb(pts, r0, r1, "wood", 2, 8.4, fold=.5)


def owl(k, n, u=0, blink=0, t=0):
    x, y = 382, 130 + (0, 0, -3, 0, 14, 5, 6)[n] + (9 * t if n > 4 else 12 * t if n == 3 else 0); sh = -44 * t if n == 2 else 0      # sh 头正在转，脸往一边挪
    b = k.blob([(x - 76, 284), (x - 78, 226), (x - 66, y + 44), (x - 40, y + 22), (x + 44, y + 22), (x + 72, y + 44), (x + 84, 226), (x + 86, 284)]); k.vol(b, "wood", 2, 7.6, 24, 5, .4); feathers(k, b & (abs(xx - x - 3) > 38), "wood", (int(y + 52), 284), 2.4, 7)
    v = k.blob([(x - 36, y + 38), (x + 40, y + 38), (x + 50, y + 90), (x + 42, 284), (x - 40, 284), (x - 48, y + 90)]); k.vol(v, "stone", 2.6, 8, 20, 7, .4); k.shade(k.path([(x + 1, y + 56), (x, 282)], 2) & v, -2); [k.vol(k.disc(x + 7, q, 3, 3), "gold", 5, 11, 2) for q in range(int(y + 72), 276, 20)]; k.limb([(x - 40, y + 102), (x - 18, y + 114), (x + 4, y + 106)], 1.6, 1.6, "gold", 5, 11)
    k.vol(k.blob([(x - 30, y + 40), (x, y + 34), (x + 32, y + 40), (x + 22, y + 60), (x, y + 68), (x - 20, y + 60)]), "cloth", 5.6, 10.4, 6, 3); [k.vol(k.blob([(x + s_ * 2, y + 58), (x + s_ * 20, y + 49), (x + s_ * 22, y + 67), (x + s_ * 3, y + 64)]), "gold", 3, 9.4, 5, 4) for s_ in (-1, 1)]; k.vol(k.disc(x, y + 60, 4.6, 4.6), "gold", 4, 10, 4)
    hd = [(x - 58, y + 12), (x - 56, y - 18), (x - 62, y - 46), (x - 36, y - 37), (x, y - 40), (x + 38, y - 37), (x + 64, y - 46), (x + 58, y - 18), (x + 60, y + 12), (x + 40, y + 38), (x, y + 44), (x - 38, y + 38)]
    if n == 3: hd = [(2 * x - a, b_) for a, b_ in hd][::-1]
    h = k.blob(hd); k.under(h & (yy < y + 40), 2, 7, -1.5); k.vol(h, "wood", 2.4, 8.4, 20, 9, .5)
    if n == 3:                                                                             # 后脑勺：整片羽毛，中间一条深的，领结还朝着我们
        for j, (py, w, m_) in enumerate(((-30, 7, 1), (-19, 13, 3), (-6, 16, 4), (8, 17, 4), (22, 17, 3), (34, 15, 2))):                 # 越往下羽毛越大，绕着脑袋弯
            for i in range(-m_, m_ + 1): px = x + i * w * .98 + (j % 2) * w * .5; q_ = k.blob([(px - w * .55, y + py - 6 + i * i * .8), (px, y + py - 10 + i * i * .8), (px + w * .55, y + py - 6 + i * i * .8), (px + w * .4, y + py + 6 + i * i * .5), (px, y + py + 13 + i * i * .5), (px - w * .4, y + py + 6 + i * i * .5)], 5) & h; k.under(q_, 1, 3, -1.3, only="wood"); k.vol(q_, "wood", 3, 8 + .6 * ((i + j) % 2), 7, i + j, .2); k.shade(k.path([(px, y + py - 4), (px, y + py + 9)], 1) & q_, -1)
        for i, a in enumerate((-66, 70)): A.drop(k, x + a, y - 14 + 5 * u + i * 7, 1.1)
    else:
        X0, x = x, x + sh; keep = k.copy()
        for s_ in (-1, 1): k.vol(k.blob([(x + s_ * 1, y + 22), (x + s_ * 3, y - 18), (x + s_ * 20, y - 32), (x + s_ * 44, y - 26), (x + s_ * 52, y - 4), (x + s_ * 44, y + 20), (x + s_ * 22, y + 32)]), "skin", 4.6, 10.2, 13, 5, .4); k.limb([(x + s_ * 4, y - 18), (x + s_ * 22, y - 35 - (3 if n in (1, 2) else 0)), (x + s_ * 50, y - 40 + (6 if n == 6 else 0))], 4, 2.4, "wood", 1, 5)
        lid, r, pr, look = {0: (.44, 15, 7.4, (-.6, .1)), 1: (.12, 16, 6.4, (-.7, -.3)), 2: (0, 21 + u, 3, (-.45, -.4)), 4: (0, 18, 3.4, (-.6, -.3)), 5: (.54, 15, 7.4, (.4, .4)), 6: (.6, 15, 7.4, (-.3, .8))}[n]
        for s_ in (-1, 1):
            ex, ey = x + s_ * 24, y - 4; k.put(k.disc(ex, ey, r + 2.4, r + 2.4), "wood", 2); l = .98 if blink else lid; k.eye(ex, ey, r, r, look, l, ("gold", 10.6), pr=pr); lids(k, ex, ey, r, l, "skin", 2, 9) if l else None
        k.vol(k.blob([(x - 6, y + 4), (x, y - 1), (x + 6, y + 4), (x + 3, y + 21), (x - 1, y + 24), (x - 4, y + 19)]), "amber", 4, 10, 4, 3)
        if n == 6: [k.limb([(x + s_ * 30, y + 10), (x + s_ * 34, y + 24), (x + s_ * 31, y + 38)], 2, 3, "glass", 6, 11) for s_ in (-1, 1)]
        for i, (a, b_, s_) in enumerate(((-62, -6, .9), (64, -10, 1))):
            if n == 2 and i < 2 or n == 1 and i < 1: A.drop(k, x + a, y + b_, s_)
        x = X0
        if sh:
            for nm in "mlrg": getattr(k, nm)[~h] = getattr(keep, nm)[~h]                      # 转到边上的那半张脸看不见
    if n in (0, 1, 2, 3, 5) and not (n == 3 and t): wing(k, [(x + 66, y + 56), (x + 88, y + 98), (x + 62, y + 128), (x + 24, y + 124)], 18, 10, 4)
    if n == 5: wing(k, [(x - 60, y + 56), (x - 80, y + 98), (x - 54, y + 132), (x - 10, y + 134)], 18, 10, 4)
    if n == 4 or n == 3 and t:                                                             # 一边翅膀横过来盖住脸，底下露一只眼睛偷看
        g = -3 * u + (64 * (1 - t) if n == 3 else 0); a = k.blob([(x + 78, y + 66), (x + 86, y + 20), (x + 62, y - 26 + g), (x + 18, y - 42 + g), (x - 34, y - 34 + g), (x - 62, y - 12 + g), (x - 46, y + 2 + g), (x - 56, y + 12 + g), (x - 34, y + 17 + g), (x - 40, y + 29 + g), (x - 10, y + 28 + g), (x + 26, y + 44), (x + 52, y + 72)]); k.under(a, 1, 6, -2); k.vol(a, "wood", 2.6, 8.8, 18, 4, .4)
        for i, (p, q) in enumerate((((52, -14), (-56, -14)), ((56, 0), (-44, 1)), ((58, 14), (-52, 13)), ((58, 28), (-34, 27)))): z = k.path(cur([(x + p[0], y + p[1] + g), ((2 * x + p[0] + q[0]) / 2, y + (p[1] + q[1]) / 2 - 5 + g), (x + q[0], y + q[1] + g)], False, 7), 2) & a; k.shade(z, -1.9); k.shade(np.roll(z, -2, 0) & a, 1)
        if n == 4: e = k.copy(); l = .98 if blink else .1; e.eye(x - 20, y + 27, 13, 12, (-.8, -.1), l, ("gold", 10.6), pr=3); lids(e, x - 20, y + 27, 13, l, "skin", 2, 8) if blink else None; o_ = k.disc(x - 20, y + 27, 14.4, 13.4) & ~k.disc(x - 20, y + 27, 13, 12) & ~a; k.put(o_, "wood", 1.6); on = k.disc(x - 20, y + 27, 13, 12) & ~a; [getattr(k, nm).__setitem__(on, getattr(e, nm)[on]) for nm in "mlrg"]
        for i, a_ in enumerate((-68, 82) if n == 4 else ()): A.drop(k, x + a_, y - 24 + i * 9, 1.1)
    if n == 6: A.thing(k, "chair", x - 4, 114, 1.35, False); wing(k, [(x + 66, y + 54), (x + 90, y + 94), (x + 60, y + 118), (x + 18, y + 108)], 18, 10, 4); wing(k, [(x - 60, y + 54), (x - 84, y + 90), (x - 58, y + 120), (x - 24, y + 114)], 18, 10, 4)


# ---------------------------------------------------------------- 蜗牛：眼睛垂下来，缩进去一半，壳里只伸出一块牌子

def snail(k, n, u=0, blink=0, t=0):
    x = 380; g = lambda v: v[n] + ((v[n + 1] - v[n]) * t if n < 4 else (v[4] - v[n]) * t if n > 4 else 0); sx, sy, R = x + 10, 172, 82
    s = k.disc(sx, sy, R, R * .98) | k.blob([(sx - 70, 200), (sx + 76, 200), (sx + 82, 290), (sx - 74, 290)]); k.under(s, 9, 4, -1.4); k.vol(s, "copper", 2, 8.8, 30, 8, .5)
    for i in range(3): r = R * (.80 - .24 * i); dx, dy = 6 + 5 * i, -4 - 3 * i; a = k.disc(sx + dx, sy + dy, r, r * .97); k.shade(a & ~k.disc(sx + dx + 2.4, sy + dy + 3.4, r, r * .97) & s, -2.6); k.shade(a & ~k.disc(sx + dx - 2.6, sy + dy - 3, r, r * .97) & s, 1.1); k.shade(a & s, .35)
    for t in np.linspace(-2.8, .2, 9): k.shade(k.path([(sx + math.cos(t) * R * .84, sy + math.sin(t) * R * .84), (sx + math.cos(t + .07) * R * .98, sy + math.sin(t + .07) * R * .96)], 3) & s, -.9)
    ox, oy = x - 6, 232; o = k.blob([(ox - 56, 290), (ox - 58, oy - 6), (ox - 44, oy - 40), (ox, oy - 54), (ox + 44, oy - 40), (ox + 58, oy - 6), (ox + 56, 290)]); k.put(o, "copper", 1); k.vol(o & ~k.blob([(ox - 47, 290), (ox - 49, oy - 4), (ox - 36, oy - 34), (ox, oy - 46), (ox + 36, oy - 34), (ox + 49, oy - 4), (ox + 47, 290)]), "copper", 4, 10, 4, 3); k.put(k.blob([(ox - 47, 290), (ox - 49, oy - 4), (ox - 36, oy - 34), (ox, oy - 46), (ox + 36, oy - 34), (ox + 49, oy - 4), (ox + 47, 290)]), "wood", .6)      # 壳口，里头黑
    if n == 4:                                                                             # 只看得见两只眼睛的反光
        for s_ in (-1, 1): ex, ey = ox + s_ * 13, oy - 6 + 3 * u; l = .9 if blink else .3; k.eye(ex, ey, 8, 8, (-.5, -.2), l, ("gold", 9), pr=2.6); k.put(k.disc(ex, ey, 8.4, 8.4) & (yy < ey - 8 + 16 * l), "wood", 1.6)
        A.drop(k, ox - 34, oy - 50, 1.1); A.drop(k, ox + 40, oy - 46, 1); return
    hy = g((132, 136, 146, 196, 224, 128, 150)) + 2 * u * (n == 3)
    # 身子：酒红小外套，白领巾，都从壳口里出来
    k.vol(k.blob([(ox - 46, 290), (ox - 48, 236), (ox - 34, 212), (ox + 34, 212), (ox + 48, 236), (ox + 46, 290)]), "wine", 2, 7.6, 16, 4, .4); k.vol(k.blob([(ox - 18, 214), (ox + 20, 214), (ox + 22, 290), (ox - 18, 290)]), "cloth", 5, 10, 10, 6, .4); [k.vol(k.area([(ox + s_ * 10, 212), (ox + s_ * 24, 212), (ox + s_ * 34, 250), (ox + s_ * 14, 290), (ox + s_ * 20, 250)]), "wine", 3.4, 8.8, 5, 5) for s_ in (-1, 1)]
    hx = ox - 2; k.vol(k.blob([(hx - 24, 230), (hx - 27, hy + 22), (hx - 25, hy + 2), (hx - 12, hy - 14), (hx + 8, hy - 15), (hx + 24, hy + 0), (hx + 27, hy + 20), (hx + 24, 230)]), "skin", 3, 9.8, 18, 8, .45); k.shade(k.blob([(hx - 22, hy + 34), (hx + 22, hy + 34), (hx + 22, 232), (hx - 22, 232)]), -1, only="skin")
    if n != 3: k.vol(k.blob([(hx - 30, 210), (hx, 216), (hx + 32, 210), (hx + 28, 228), (hx + 4, 238), (hx - 26, 228)]), "cloth", 6, 10.8, 7, 3); k.vol(k.blob([(hx - 6, 224), (hx + 10, 224), (hx + 14, 250), (hx + 4, 262), (hx - 6, 250)]), "cloth", 5, 10, 5, 4)
    dr = g((0, .16, .74, .3, .1, .04, .9)); ln = g((30, 28, 25, 9, 6, 31, 24))
    for s_ in (1, -1):                                                                     # 眼柄：直着 → 弯下来
        b = (hx + s_ * 11, hy - 8); a0 = math.radians(-90 + s_ * (12 + 20 * dr)); a1 = math.radians(-90 + s_ * (6 + 168 * dr)); p1 = (b[0] + ln * math.cos(a0), b[1] + ln * math.sin(a0)); a2 = (a0 + a1) / 2; q = ln * .62; p2 = (p1[0] + q * math.cos(a2), p1[1] + q * math.sin(a2)); e = (p2[0] + q * math.cos(a1), p2[1] + q * math.sin(a1)); k.limb([b, p1, p2, e], 6.6, 4.6, "skin", 3, 9.6)
        ex, ey = e; lid, look, pr = {0: (.4, (-.6, .1), 5), 1: (.14, (-.8, -.2), 4.6), 2: (.2, (-.6, .4), 4), 3: (0, (-.7, -.4), 3.2), 5: (.48, (.3, .3), 5), 6: (.5, (-.2, .8), 5)}[n]; k.vol(k.disc(ex, ey, 13.6, 13.4), "skin", 3, 9, 9, 3); l = .98 if blink else lid; k.eye(ex - .6, ey, 10.6, 10.6, look, l, ("gold", 10.6), pr=pr); lids(k, ex - .6, ey, 10.6, l, "skin", 2, 9) if l else None
        if n == 6: A.drop(k, ex, ey + 19, 1.2)
    w = {0: [(-15, 13), (0, 17), (16, 11)], 1: [(-14, 16), (-4, 13), (5, 16), (15, 14)], 2: [(-15, 20), (0, 14), (15, 20)], 3: [(-14, 15), (-5, 12), (5, 15), (14, 12)], 5: [(-17, 11), (0, 20), (18, 10)], 6: [(-16, 21), (0, 13), (17, 21)]}[n]; k.put(k.path(cur([(hx + a, hy + b) for a, b in w], False, 6), 2), "wood", 1.6); [k.vol(k.disc(hx + s_ * 17, hy + 8, 4, 2.8), "pink", 5, 8, 3) for s_ in (-1, 1)]
    for s_ in (-1, 1): k.limb([(hx + s_ * 12, hy + 3), (hx + s_ * 24, hy + 2 + 8 * dr), (hx + s_ * 30, hy - 3 + 18 * dr)], 2.8, 1.9, "skin", 4, 9.6)
    if n == 3: c = k.blob([(ox - 48, 236), (ox - 40, 222), (ox, 228), (ox + 40, 222), (ox + 48, 236), (ox + 44, 252), (ox, 258), (ox - 44, 252)]); k.under(c, 0, 4, -1.6); k.vol(c, "cloth", 5.6, 10.8, 9, 3, .5); [k.shade(k.path(cur([(ox + q, 226), (ox + q * .9, 252)], False, 4), 2) & c, -1.5) for q in (-28, -10, 9, 27)]      # 领巾卡在下巴上
    for i, (a, b, s_) in enumerate(((-34, -4, .9), (34, -6, 1), (-40, 16, .9))):
        if n in (1, 2, 3) and i < n: A.drop(k, hx + a, hy + b, s_)
    paw = lambda px, py: (k.vol(k.disc(px, py, 10.6, 9.6), "skin", 3.4, 9.8, 7, 3), [k.limb([(px - 4, py + q * 5), (px - 13, py - 1 + q * 6)], 3.6, 3.6, "skin", 4, 9.8) for q in (-1, 1)])
    if n in (0, 1, 2, 5): k.limb([(ox + 42, 240), (ox + 58, 262), (ox + 40, 276), (ox + 22, 270)], 13, 9.6, "wine", 2.4, 8, fold=.25); k.vol(k.disc(ox + 17, 268, 8.6, 7.6), "cloth", 6, 10.6, 5); paw(ox + 8, 266)
    if n == 6: A.thing(k, "note", ox - 2, 128, 1.15, False); k.limb([(ox + 42, 240), (ox + 62, 262), (ox + 44, 272), (ox + 30, 264)], 13, 9.6, "wine", 2.4, 8, fold=.25); paw(ox + 24, 262); k.limb([(ox - 44, 240), (ox - 62, 260), (ox - 48, 270), (ox - 34, 264)], 13, 9.6, "wine", 2.4, 8, fold=.25); k.vol(k.disc(ox - 27, 262, 10, 9), "skin", 3.4, 9.8, 7)


# ---------------------------------------------------------------- 举牌的胳膊：0 搁在膝盖上，1 举到顶

def bid(k, who, r):
    sh, m, lo, hi, paw = {"toad": ((320, 194), "wine", 2.4, 8, "toad"), "giraffe": ((322, 230), "stone", 2.4, 8, "gold"), "owl": ((322, 188), "wood", 2, 8.4, None), "snail": ((336, 244), "wine", 2.4, 8, "skin")}[who]; e = r * r * (3 - 2 * r)
    px, py, pd = 300 - 8 * e, 244 - 112 * e, -38 + 32 * e; S = A.paddle(k, px, py, pd, "3", "wine"); hx, hy = S([(0, 38)])[0]
    path = [sh, (sh[0] - 10 - 6 * (1 - e), (sh[1] + hy) / 2 + 26 * e + 8), (hx + 20, hy + 24 * e + 6), (hx + 8, hy + 10)]
    if who == "owl": wing(k, path, 17, 10, 3); [k.limb([(hx + 9, hy + 6 - q * 6), (hx - 2, hy + 3 - q * 6), (hx - 8, hy - 2 - q * 6)], 4.6, 2.8, "wood", 3, 8.6) for q in range(3)]; return
    k.limb(path, 16 if who != "snail" else 12, 10, m, lo, hi, fold=.25); k.vol(k.disc(hx + 6, hy + 7, 9.4, 7), "cloth", 6, 10.6, 5); k.vol(k.disc(hx + 1, hy, 10, 9), paw, 3.4, 9.6, 7, 3)
    if who == "giraffe": k.vol(k.blob([(hx - 10, hy - 6), (hx + 2, hy - 8), (hx + 3, hy + 7), (hx - 9, hy + 6)]), "wood", 2, 7, 4); k.shade(k.path([(hx - 9, hy), (hx + 1, hy)], 1), -2)
    else: [k.limb([(hx + 6, hy - 6 + q * 5), (hx - 6, hy - 6 + q * 5)], 2.8, 3, paw, 3.6, 9.8) for q in range(3)]


def toad(k, n, u=0, blink=0, t=0): A.toad(k, n, u, blink, False, t)


WHO = {"toad": toad, "giraffe": giraffe, "owl": owl, "snail": snail}
