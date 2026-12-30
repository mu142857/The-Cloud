"""商业城的地面部分：地铁厅、账房廊、店街、广场。每一段一块画布，画完按世界坐标贴回去。脚底的线全部照 oscar_mall/layout.py。
一段街先写清楚三件事：谁是主角、哪儿留安静的墙、往哪边看得见金楼。"""
import math, numpy as np
from .kit import K, rng, M
from .parts import *
from .fx import note
from . import goods, mason as MA
from .scenes import crowd, footing, low_city
from oscar_mall import layout as L
SLAB = 22                                                            # 楼板厚：上面是磨光的地，前沿两道线

def slab(c, x0, x1, y, seed=0, l=4.2, D=12):
    """上一层街的地面，从侧面看：亮的地皮、一条镶金的前沿、底下压一道影"""
    from . import plane; plane.edge(c, x0, x1, y, D)      # 12-30：全城的楼板前沿同一种画法，seed、l 不再用

def arch(c, cx, y1, hw, h, t=9, deep=7):
    """站口：和站台那扇出站门同一副门套（淡蓝石、里头一圈铜线、外宽 134），深进墙里。返回洞口的范围"""
    R = hw; top = y1 - h; cy = top + R
    ring = lambda r: (c.disc(cx, cy, r, r) & (yy < cy)) | c.box(cx - r, cy, cx + r, y1)
    a = ring(R); b = ring(R - 4); d = ring(R - t); e = ring(R - t - deep); ang = (xx - cx) * .75 + (yy - cy); c.shade(ring(R + 5) & ~a & (xx > cx), -1.3)
    c.put(a & ~b, "stone", 6.4 - np.clip(ang / R, -1, 1) * 1.6); c.put(a & ~ring(R - 1), "stone", 8.4 - np.clip(ang / R, -1, 1) * 1.8); c.put(b & ~d, "copper", 5.6 - np.clip(ang / R, -1, 1) * 1.8); c.put(b & ~ring(R - 5), "copper", 8.6 - np.clip(ang / R, -1, 1) * 2)
    c.put(d & ~e, "stone", 2.4 + np.clip((xx - cx) / R, -1, 1) * 1.5); return e, ring(R - t - deep - 1)

def well(c, a, cx, y1, hw, h, seed=3):
    """门洞里面：暖光从底下涌上来，一段楼梯往右下去。扶手斜着扎进地里，墙上的光也跟着斜"""
    top = y1 - h; stone_l = 4.6; t = K(c.w, c.h); stone(t, cx - hw, top, cx + hw, y1, stone_l, 27, 19, seed, (0, 0), vein=.2)
    k = (cells(yy, top, 9.5) - top) / h; o = cx - hw + (np.floor((yy - top) / 19) % 2) * 9; u = (o + (np.floor((xx - o) / 13.5) + .5) * 13.5 - cx) / hw; lit = np.clip(1.42 - np.hypot((u - .42) * .62, (1.1 - k) * .95) * 1.0, 0, 1); n = np.floor(lit * 6) / 6; t.l += n * 4.6 - 1.2; t.g += np.minimum(1, .35 + n * .9)
    q = (xx - (cx - hw)) * .74 - (yy - (y1 - 52)); under = q > 0                      # 斜着压下去的顶：越往右越低
    roof = ((xx - (cx - hw * .2)) * .62 + top + 6) ; z = (yy < roof) & (xx > cx - hw * .2); t.l[z] = 2.6 + (n[z] * 1.2); t.g[z] = n[z] * .5; e = z & ~np.roll(z, -1, 0) & (yy > top + 2); t.m[e] = M["gold"]; t.l[e] = 7.4
    for o, l in ((0, 8.8), (1, 5.4)): t.line([(cx - hw * .62, y1 - 33 + o), (cx - hw * .3, y1 - 33 + o), (cx + hw * .5, y1 + 5 + o)], "gold", l)
    for x in (-.62, -.3, .02, .32): y = y1 - 33 + max(0, x + .3) / .8 * 38; t.rect(cx + hw * x, y, cx + hw * x + 2, y1, "gold", 5.4); t.rect(cx + hw * x, y, cx + hw * x + 1, y1, "gold", 8.4)
    t.rect(cx - hw * .62 - 1, y1 - 36, cx - hw * .62 + 3, y1, "gold", 6.4); t.rect(cx - hw * .62 - 1, y1 - 36, cx - hw * .62, y1, "gold", 9.4); t.oval(cx - hw * .62 + 1.5, y1 - 38, 2.6, 2.6, "gold", 9)
    t.m[~a] = 0; c.over(t)
    edge = a & ~np.roll(a, 1, 1); c.shade(a & (xx < cx - hw + 5), -1.2); c.shade(a & (yy < top + 6), -.8)

def steps(c, x0, y0, x1, y1, n, m="stone", l=5.0, fill=True, bottom=None, nose=None):
    """一段石阶（正侧面）：踏面一道亮、立面往暗处退；底下是实心的石墩，靠上的一面压着影子。(x0, y0) 是低的那头"""
    s = 1 if x1 > x0 else -1; dx, dy = (x1 - x0) / n, (y0 - y1) / n; bottom = bottom or y0
    if fill: a = c.area([(x0, y0), (x1, y1), (x1, bottom), (x0, bottom)]); t = K(c.w, c.h); stone(t, min(x0, x1), int(y1), max(x0, x1), int(bottom), l - .9, 52, 24, 4, (.4, -.9)); t.m[~a] = 0; c.over(t)
    for i in range(n):
        a, b = sorted((x0 + dx * i, x0 + dx * (i + 1))); y = y0 - dy * (i + 1); c.rect(a, y, b, y + dy + 4, m, l - .3 + (i % 3) * .12); c.rect(a, y, b, y + 2, m, l + 3.2); c.rect(a - (s > 0), y + 2, b + (s < 0), y + 3, m, l - 1.8)
        if nose: c.rect(a, y, b, y + 1, nose, 8.2)
        e = a if s > 0 else b - 2; c.rect(e, y + 2, e + 2, y + dy, m, l + 1 if s > 0 else l - 1.8)
def handrail(c, x0, y0, x1, y1, n):
    """黄铜扶手：一根连着的杆，细立柱真的落在台阶上，两头弯下来"""
    MA.rail(c, x0, y0, x1, y1, n, every=4 if n > 12 else 3)                  # 12-30：换成 mason 那一种，两头各接在大柱上。n：这段梯子几级
def wall(c, x0, y0, x1, y1, l=4.2, sw=46, sh=26, seed=0, fall=(.3, -.5), vein=.3):
    """石墙：画法在 plane.masonry。以前这里还按砖格一块块加减亮度，换了石面以后成了直角的亮方块，12-30 去掉；bx 只用来告诉 wash 哪里是墙"""
    MA.ashlar(c, x0, y0, x1, y1, l, "big", seed)
    if not hasattr(c, "bx"): c.bx = np.full((c.h, c.w), -999.); c.by = np.full((c.h, c.w), -999.); c.bn = np.zeros((c.h, c.w))
    q = c.cut(x0, y0, x1, y1); X, Y = xx[q], yy[q]; row = np.floor((Y - y0) / sh); o = x0 - np.where(row % 2 > 0, sw // 2, 0); col = np.floor((X - o) / sw)
    n = np.abs(np.sin(row * 12.9898 + col * 78.233 + seed * 3.7) * 43758.5453) % 1; big = np.sin(col * .9 + seed) + np.cos(row * 1.3 + col * .5 + seed * 2)
    c.bx[q] = o + (col + .5) * sw; c.by[q] = y0 + (row + .5) * sh; c.bn[q] = n
def glint(c, x0, y0, x1, y1, w=16, d=1.0, lean=.72):
    """只在真有光扫过的那一处：一宽一窄两道，斜着过去"""
    a = c.box(x0, y0, x1, y1) & (c.m == M["stone"]); s = (xx - x0) - (y1 - yy) * lean; c.l[a & (s > 0) & (s < w)] += d; c.l[a & (s > w + 4) & (s < w + 7)] += d * .8
def wash(c, x, y, r=34, h=56, k=2.0, top=0):
    """灯照亮身后的石头：三圈，一圈比一圈暗，边沿折着走。12-30 以前按旧砖的格子算，换了石面以后就成了一块块直角的亮方块"""
    from .plane import noise, HERE
    if not hasattr(c, "bx"): return
    d = np.hypot((xx - x) / (r * 1.7), (yy - (y - h * .1)) / (h * .95)) + noise(c, 21, 15, int(x + HERE[0]) % 97) * .13; q = np.select([d < .42, d < .72, d < 1], [1, .62, .3], 0); a = (q > 0) & (yy >= top) & (c.m == M["stone"]) & (c.bx > -900); c.l[a] += (k * .7 * q)[a]
def arm(c, x, y, s=1):
    """墙上伸出来的铜臂，托一只玻璃球灯"""
    c.rect(x - 3, y + 4, x + 4, y + 14, "copper", 4.4); c.rect(x - 3, y + 4, x - 2, y + 14, "copper", 7); c.line([(x, y + 12), (x + 3, y + 7), (x, y + 4)], "copper", 6.6); globe(c, x, y, 4)
def drop(c, x, t, n=8):
    """从檐口吊下来的一只小球灯"""
    note("drop", x, t, n)
def candle(c, x, y):
    """一块长铜牌上并着两支烛灯"""
    c.poly([(x - 3, y - 2), (x + 4, y - 2), (x + 2, y + 13), (x - 1, y + 13)], "copper", 4.6); c.rect(x - 3, y - 2, x - 2, y + 9, "copper", 7.4); c.rect(x - 7, y + 3, x + 8, y + 5, "gold", 6.4)
    for q in (-6, 5): c.rect(x + q, y - 5, x + q + 3, y + 3, "cloth", 9.6); note("flame", x + q, y - 5)
def shell(c, x, y, s=1.0):
    c.poly([(x - 6 * s, y - 4 * s), (x + 7 * s, y - 4 * s), (x + 4 * s, y + 1 * s), (x + 1, y + 6 * s), (x - 3 * s, y + 1 * s)], "gold", 5.6); c.poly([(x - 6 * s, y - 4 * s), (x, y - 4 * s), (x - 1, y + 5 * s), (x - 3 * s, y + 1 * s)], "gold", 7.8); c.rect(x - 7 * s, y - 5 * s, x + 8 * s, y - 4 * s + 1, "amber", 11)
def plate(c, x, y, w, h, words, m="stone", l=2.2, size=12, gap=2, tl=8.4):
    """招牌：深底、铜边、铜字。三种文字一行一种，中文大"""
    c.shade(c.box(x - w // 2 + 2, y + 2, x + w // 2 + 2, y + h + 3), -1.6); frame(c, x - w // 2, y, x + w // 2, y + h, 2, "copper", 5.4); c.rect(x - w // 2 + 2, y + 2, x + w // 2 - 2, y + h - 2, m, l); k = y + (h - len(words) * size + 1) // 2 + (size == 12)
    for s in words: text(c, s, x, k, "gold", tl, size, gap); k += size

# ================================================================ 一、地铁厅   主角：站口那团从地下涌上来的暖光。左头敞着廊子，台阶从两栋楼中间的缝里上去
RAILS = []                                                           # 上层廊子的栏杆归 near 层画，人站在栏杆后头：(左, 右, 脚底)
def fascia(c, x0, x1, y, h, word, m="wood", at=None):
    """店招：一整条木板，铜边铜字"""
    c.rect(x0, y, x1, y + h, m, 3.6); c.rect(x0, y, x1, y + 1, m, 7); c.rect(x0, y + h - 2, x1, y + h - 1, "gold", 7); c.rect(x0, y + h - 1, x1, y + h, "gold", 3.6); c.dim(x0, y + h, x1, y + h + 4, -1.6); word and text(c, word, at or (x0 + x1) // 2, y + (h - 14) // 2, "gold", 8.4, 12, 4)
def opening(c, x0, x1, y0, F, low=None, rail=20, jamb=True, lit=.12):
    """墙断开的地方：看得见城和天。脚下一道石栏杆，low：缝里还蹲着一截矮楼"""
    c.m[c.cut(x0, y0, x1, F)] = 0
    if low: low_city(c, x0, x1, F - low, F, x0 % 9, lit)
    if rail: balustrade(c, x0, x1, F, rail, "stone", 4.4, 8, 400)
    if jamb: c.rect(x0 - 3, y0, x0, F, "stone", 2.6); c.rect(x1, y0, x1 + 2, F, "stone", 7.4)
def storey(c, x0, x1, top, fl, cols, oy, low=None, w=12):
    """铺子上头的敞廊：几根柱子撑着上一层街，后面就是城。廊上有人"""
    c.m[c.cut(x0, top, x1, fl)] = 0
    if low: low_city(c, x0, x1, fl - low, fl, x0 % 7, .3)
    for x in cols: column(c, x, top, fl, w, "stone", 4.2, True, "gold", .1)
    molding(c, x0, x1, fl, ((2, 7.8, 3), (4, 5, 1), (2, 6.4, 2), (2, 4, 0)), cast=4); c.rect(x0, fl + 6, x1, fl + 7, "gold", 7); RAILS.append((x0, x1, fl + oy))
def ripple(c, cx, F, src, x0, x1, n=36, k=1.0, seed=0):
    """站口的倒影：照原样倒过来，压扁一点，一行行微微错开，隔一阵断一条细口。颜色还是暖石头，不沉成红的"""
    for d in range(1, n):
        t = F + 1 + d; s = int(F - 1 - d * 1.6)
        if t >= c.h or s < 0: break
        if d % 9 == 8: continue
        o = int(round(math.sin(d // 3 * 1.9 + seed) * (.6 + d * .07))); X = np.arange(max(0, x0), min(c.w, x1)); S = np.clip(X - o, 0, c.w - 1); on = src[s, S]; lv = c.l[s, S]; g = c.g[s, S]
        f = 1 - d / n; b = c.l[t, X]; up = np.floor(np.clip((lv - 3.4) / 4.4, 0, 1) * 4) / 4 * 3.4 * (.35 + .65 * f) * k; on = on & (up > .3) & (c.m[t, X] == M["stone"]); c.l[t, X] = np.where(on, b + up, b); c.g[t, X] = np.where(on, np.minimum(.6, .2 + g * .5 * f), c.g[t, X])
def hall():
    """x 0–1500，y 1590–1860。脚底 160"""
    c = room(1500, 270); F = 160
    wall(c, 0, 0, 1500, F, 4.0, 46, 27, 2, (.3, -.6))
    t = molding(c, 0, 1500, SLAB, ((2, 6.6, 0), (4, 4.6, 0), (2, 6.2, 0)), cast=4); c.rect(0, SLAB + 6, 1500, SLAB + 7, "gold", 6)
    c.rect(0, F - 13, 1500, F, "stone", 2.8); c.rect(0, F - 13, 1500, F - 12, "stone", 6)
    c.rect(1499, SLAB, 1500, SLAB + 8, "stone", 2)                              # 檐口到头，转个角收进墙里
    # 左头：敞开的廊子，外头是城
    opening(c, 0, 226, t + 2, F, None, 21)
    for x in (22, 122, 222): column(c, x, t, F, 17, "stone", 4.4, True, "gold", .1)
    for x in (72, 172): drop(c, x, t, 7)
    # 站口
    cx = 330; glint(c, 236, t, 268, F, 9, .8)
    for x in (249, 411): wash(c, x, 84, 24, 44, 2.0, t)
    a, b = arch(c, cx, F, 67, 122); well(c, a, cx, F, 52, 107); mouth = a.copy()
    for x in (249, 411): candle(c, x, 88)
    plate(c, 330, 23, 172, 17, ("站台  PLATFORM  QUAI",), size=12, gap=1)
    column(c, 446, t, F, 17, "stone", 4.4, True, "gold", .1)
    # 电梯井：铜笼子，里头亮着，看得见背后的石墙、两根导轨、中间的钢索。门头的指针和格栅在 near 层，轿厢从它后面过
    c.rect(468, t, 533, F, "stone", 2.4); frame(c, 470, t, 531, F, 4, "copper", 5.2); wall(c, 474, t + 4, 527, F, 3.6, 27, 19, 6, (1.8, -1.2), .1); c.dim(474, t + 4, 477, F, -1.4)
    for q in (480, 518): c.rect(q, t + 4, q + 3, F, "copper", 3.4); c.rect(q, t + 4, q + 1, F, "copper", 6)
    for q in (499, 502): c.rect(q, t + 4, q + 1, F, "stone", 1)
    # 兑换窗
    x0, x1, y0, y1 = 584, 700, 72, F - 17; cx = (x0 + x1) // 2; frame(c, x0, y0, x1, y1, 3, "copper", 5.2); k = np.floor(np.clip((yy - y0) / (y1 - y0), 0, 1) * 5) / 4; c.put(c.box(x0 + 3, y0 + 3, x1 - 3, y1 - 3), "amber", 5.8 - k * 2.0)
    r = rng(12); c.rect(x0 + 8, y0 + 12, x0 + 44, y0 + 44, "wood", 3); c.rect(x1 - 45, y0 + 12, x1 - 9, y0 + 44, "wood", 3)
    for a0 in (x0 + 8, x1 - 45):
        for i in range(4):
            for j in range(3): p, q = a0 + 2 + i * 9, y0 + 14 + j * 10; h = int(r.integers(3, 8)); c.rect(p, q + 8 - h, p + 7, q + 8, str(r.choice(["cloth", "wine", "stone", "gold"])), 6 + r.uniform(-.8, 1)); c.rect(p, q + 8 - h, p + 2, q + 8, "gold", 8); c.rect(p - 1, q + 8, p + 8, q + 9, "wood", 6.4)
    c.lamp(cx, y0 + 26, 24, 26, 1.6, .8, None, False); c.rect(cx, y0 + 3, cx + 1, y0 + 14, "copper", 4); c.poly([(cx - 7, y0 + 20), (cx + 8, y0 + 20), (cx + 3, y0 + 14), (cx - 2, y0 + 14)], "copper", 6); c.rect(cx - 6, y0 + 20, cx + 7, y0 + 21, "amber", 11)
    crowd(c, [("蛤蟆", cx + 2, y1 - 6, 0, -1, "l", .7)]); goods.bars(c, x0 + 3, x1 - 3, y0 + 3, y1 - 26); goods.counter(c, x0, x1, F, 40); c.rect(x0 + 3, y0 + 3, x1 - 3, y0 + 6, "wood", 1.6)
    fascia(c, x0 - 8, x1 + 8, 46, 20, "卡卡币")
    for x in (568, 729): column(c, x, t, F, 17, "stone", 4.4, True, "gold", .1)
    drop(c, 550, t, 9)
    # 楼缝：台阶从这里上去，后头是城
    opening(c, 742, 944, t + 2, F, 40, 0, True, .4); c.m[c.cut(868, 0, 944, t + 2)] = 0; c.rect(864, 0, 868, t + 2, "stone", 6.4)
    from . import plane; plane.span(c, 742, 868, t + 2, t + 30, t + 11, F, 751); flight(c, 770, F, 950, 0, 18, 4.6)
    # 缝对面那栋：铜栅窗里码着金条，再过去是金库的圆门
    pilaster(c, 946, 0, F, 13, "stone", 4.8); x0, x1, y0, y1 = 984, 1066, 66, 122; frame(c, x0 - 4, y0 - 4, x1 + 4, y1 + 4, 4, "copper", 4.6); c.rect(x0, y0, x1, y1, "amber", 3.2); c.shade(c.box(x0, y0, x1, y1) & (np.hypot((cells(xx, x0, 8) - (x0 + x1) / 2) / 40, (cells(yy, y0, 14) - y0) / 40) < 1), 1.4)
    for j in range(5):
        for i in range(8 - j): p = x0 + 9 + i * 8 + j * 4; q = y1 - 6 - j * 6; c.poly([(p, q), (p + 7, q), (p + 6, q - 5), (p + 1, q - 5)], "gold", 5.6 + j * .5 - i * .1); c.rect(p + 1, q - 5, p + 6, q - 4, "gold", 9.4)
    c.rect(x0, y1 - 6, x1, y1, "wood", 3); c.rect(x0, y1 - 6, x1, y1 - 5, "wood", 6)
    for p in range(x0 + 7, x1 - 3, 11): c.rect(p, y0, p + 3, y1, "copper", 3); c.rect(p, y0, p + 1, y1, "copper", 6)
    c.dim(x0, y0, x1, y0 + 5, -2); goods.vault(c, 1150, F - 58, 46); goods.boxes(c, 1226, 44, 8, 11, 13, 9, 3)
    from . import bays; bays.loggia(c, 1378, 1476, t + 20, F, 65, 1346)      # 东头的空墙打通，后头是城
    for x in (1090, 1212, 1346): column(c, x, t, F, 17, "stone", 4.2, True, "gold", .1)
    floor(c, F, 5, 3.9, 0, 1500, 270, (6, 11, 17, 26, 50), (40, 58, 80, 104, 140), (1, 3)); ripple(c, 330, F, mouth | c.box(262, 40, 398, F) & (c.m == M["copper"]), 250, 410, 42, 1.15); glint(c, 430, F + 2, 640, 270, 26, .5, 1.6)
    c.rect(0, F + 22, 1500, F + 23, "gold", 6.4); c.rect(0, F + 23, 1500, F + 25, "stone", 5); from . import plane; plane.belly(c, 0, 1500, F + 25); c.m[F + 31:] = 0      # 地面只留照得出倒影的一截，再往下是托着它的石拱（plane.under）
    return c, 0, 1590

# ================================================================ 二、账房廊   主角：台阶后头那扇通高的拱窗，里面账本码到天花板
def ledgers(c, a, x0, x1, y0, y1, seed=5):
    """账房里头：一架一架顶到天花板的账本、一把靠着的长梯、几张高脚桌各点一盏灯。光在桌上，越往上越暗"""
    r = rng(seed); t = K(c.w, c.h); W = x1 - x0; cx = (x0 + x1) / 2; t.rect(x0, y0, x1, y1, "amber", 3.6); sh = 21; bay = 34
    for i, x in enumerate(range(int(x0), int(x1), bay)):
        t.rect(x, y0, x + bay, y1, "wood", 2.4)
        for j, y in enumerate(range(int(y1) - 34, int(y0) - sh, -sh)):
            p = x + 5
            while p < x + bay - 5:                                         # 一段一段同样高的账本，不是一根根的
                w = min(int(r.integers(6, 15)), x + bay - 4 - p); h = int(r.integers(12, 17)); m = str(r.choice(["wine", "copper", "wood", "stone", "copper"])); l = 4.4 + r.uniform(-.5, .5); t.rect(p, y - h, p + w, y, m, l); t.rect(p, y - h, p + 1, y, m, l + 1.6); t.rect(p, y - h, p + w, y - h + 1, m, l + 1); w > 6 and t.rect(p, y - h * .62, p + w, y - h * .62 + 2, "gold", 5.6); p += w + (3 if r.random() < .3 else 0)
            t.rect(x, y, x + bay, y + 2, "wood", 5.4); t.rect(x, y + 2, x + bay, y + 4, "wood", 1.2)
        t.rect(x, y0, x + 4, y1, "wood", 4.6); t.rect(x, y0, x + 1, y1, "wood", 7)
    for s, x in ((1, x0 + 58), (1, x0 + 142)):                               # 桌上的灯把它周围的书脊照亮
        for R, d in ((62, .9), (44, 1), (27, 1.2)): t.shade(t.box(x0, y0, x1, y1) & (np.hypot((cells(xx, x0, 17) - x) / R, (cells(yy, y1 - 34, 21) - (y1 - 44)) / (R * 1.05)) < 1), d, 0, .16)
    k = np.clip((y1 - 50 - yy) / (y1 - y0), 0, 1); t.l -= np.floor(k * 5) / 5 * 2.2
    for q in (0, 8): t.line([(x0 + 96 + q, y1), (x0 + 118 + q, y0 + 8)], "gold", 5.6 + (q > 0) * -1.6, 2)
    for i in range(13): u = i / 13; t.rect(x0 + 97 + 22 * u, y1 - 8 - (y1 - y0 - 12) * u, x0 + 105 + 22 * u, y1 - 7 - (y1 - y0 - 12) * u, "gold", 5)
    t.rect(x0, y0 + 16, x1, y0 + 18, "gold", 5)
    for x, who in ((x0 + 48, None), (x0 + 152, "鹭")):
        who and crowd(t, [(who, x, y1 - 4, 0, 1 if x < cx else -1, "r" if x < cx else "l", .7)]); d = 1 if x < cx else -1; q = x + d * 20; t.poly([(q - 15, y1 - 34), (q + 15, y1 - 34), (q + 13, y1), (q - 13, y1)], "wood", 4.2); t.rect(q - 17, y1 - 37, q + 17, y1 - 34, "wood", 7.4); t.rect(q + 5, y1 - 34, q + 13, y1, "wood", 2.8)
        t.rect(q + d * 7, y1 - 50, q + d * 7 + 1, y1 - 37, "gold", 7); t.poly([(q + d * 7 - 7, y1 - 49), (q + d * 7 + 8, y1 - 49), (q + d * 7 + 4, y1 - 55), (q + d * 7 - 3, y1 - 55)], "stone", 6.4); t.rect(q + d * 7 - 6, y1 - 49, q + d * 7 + 7, y1 - 47, "amber", 11); t.rect(q - 8, y1 - 39, q + 5, y1 - 37, "cloth", 9)
    t.m[~a] = 0; c.over(t)
def bigwin(c, x0, x1, y0, y1, rise, seed=5, inside=ledgers):
    """一扇通高的弧顶大窗：石头门套、铜框、三竖两横的粗棂；玻璃上两道斜光"""
    cx, hw = (x0 + x1) / 2, (x1 - x0) / 2; R = (hw * hw + rise * rise) / (2 * rise)
    ring = lambda d: (np.hypot(xx + .5 - cx, yy - (y0 + R)) < R - d) & (xx >= x0 + d) & (xx < x1 - d) & (yy < y1)
    o = ring(-9); c.shade(np.roll(o, (2, 3), (0, 1)) & ~o & (yy < y1), -1.4); c.put(o, "stone", 5.6); c.put(o & ~ring(-8), "stone", 8.6); c.put(ring(-4) & ~ring(-3), "stone", 3.4); c.put(ring(0), "copper", 5); c.put(ring(0) & ~ring(1), "copper", 8); a = ring(4); c.put(ring(3) & ~a, "copper", 2.6)
    for q in np.linspace(-.92, .92, 13): v = (np.abs((xx + .5 - cx) - q * hw * (1 + (y0 + rise - yy) * .004)) < .6) & o & ~ring(-1) & (yy < y0 + rise); c.shade(v, -1.6)
    c.poly([(cx - 9, y0 - 14), (cx + 10, y0 - 14), (cx + 6, y0 + 3), (cx - 5, y0 + 3)], "stone", 6.6); c.poly([(cx + 3, y0 - 14), (cx + 10, y0 - 14), (cx + 6, y0 + 3), (cx + 2, y0 + 3)], "stone", 4.4); c.rect(cx - 9, y0 - 14, cx + 10, y0 - 13, "stone", 9.4)
    inside(c, a, int(x0 + 4), int(x1 - 4), int(y0), int(y1 - 4), seed)
    for q in (.25, .5, .75): x = round(x0 + (x1 - x0) * q); b = c.box(x - 1, y0, x + 2, y1) & a; c.put(b, "copper", 4.4); c.put(b & (xx < x), "copper", 7.4); c.shade(b & (yy < y0 + rise * .7), -.8)
    y = round(y0 + rise + 6); c.put(c.box(x0, y, x1, y + 3) & a, "copper", 4.6); c.put(c.box(x0, y, x1, y + 1) & a, "copper", 7.8)
    s = (xx - x0) + (yy - y0) * .62; W = x1 - x0; [c.shade(a & (s > W * p) & (s < W * p + w) & (c.m != M["copper"]), .9) for p, w in ((.34, 18), (.46, 5), (1.06, 26))]
    c.rect(x0 - 10, y1 - 4, x1 + 10, y1, "stone", 6); c.rect(x0 - 10, y1 - 4, x1 + 10, y1 - 3, "stone", 9)
def flight(c, x0, y0, x1, y1, n, l=4.8):
    """一段薄的石梯：踏步架在一根铜边斜梁上，后头的东西透得过来"""
    MA.iron(c, x0, y0, x1, y1, n, 4.2)                                     # 12-30：旧步梯全换成铁梯：低头铸铁脚，高头端板，坡度和点位没动
def door2(c, x0, x1, y0, y1, l=4.6, m="copper"):
    """一对铜门：门上扇形的亮窗，门板上下两格凹进去，竖拉手"""
    cx = (x0 + x1) // 2; c.shade(c.box(x0 - 2, y0 + 3, x1 + 9, y1), -1.3); c.rect(x0 - 6, y0 - 4, x1 + 6, y1, "stone", 5.6); c.rect(x0 - 6, y0 - 4, x1 + 6, y0 - 2, "stone", 8.8); c.rect(x0 - 6, y0 - 4, x0 - 5, y1, "stone", 8); c.rect(x1 + 3, y0, x1 + 6, y1, "stone", 3.6); c.rect(x0, y0 + 1, x1, y1, m, 2)
    c.rect(x0 + 1, y0 + 2, x1 - 1, y0 + 20, "amber", 7); c.shade(c.box(x0 + 1, y0 + 2, x1 - 1, y0 + 20) & (yy - y0 > 13), 1); k = (x1 - x0) / 2 - 2; [c.line([(cx, y0 + 21), (cx + q, y0 + 2 + z)], m, 4) for q, z in ((-k, max(0, 19 - k * .86)), (-k * .4, 0), (k * .4, 0), (k, max(0, 19 - k * .86)))]; c.rect(x0, y0 + 20, x1, y0 + 23, m, 5.6); c.rect(x0, y0 + 20, x1, y0 + 21, m, 8.4)
    for s, a, b in ((0, x0 + 1, cx), (1, cx + 1, x1 - 1)):
        h = y1 - y0 - 23; c.rect(a, y0 + 23, b, y1, m, l - s * .7); c.rect(a, y0 + 23, a + 1, y1, m, l + 2.6 - s); c.rect(b - 1, y0 + 23, b, y1, m, l - 2.2)
        for u, v in ((.07, .52), (.6, .93)): p, q = y0 + 23 + h * u, y0 + 23 + h * v; c.rect(a + 5, p, b - 5, q, m, l - 1.5 - s * .5); c.rect(a + 5, p, b - 5, p + 1, m, l - 3); c.rect(a + 5, q - 1, b - 5, q, m, l + 2 - s); c.poly([(a + 6, q - 2), (b - 9, p + 2), (b - 6, p + 2), (b - 6, p + (q - p) * .3), (a + 12, q - 2)], m, l - .6 - s * .4)
        k = cx - 4 if s == 0 else cx + 3; c.rect(k, y0 + 23 + h * .38, k + 2, y0 + 23 + h * .66, "gold", 8.6)
def shoeshine(c, x, y):
    """擦鞋摊：垫高一级的石台，一把酒红皮高椅，铜脚踏，一只刷子箱，头顶一盏灯"""
    c.rect(x - 34, y - 12, x + 30, y, "stone", 5); c.rect(x - 34, y - 12, x + 30, y - 10, "stone", 8.6); c.rect(x + 26, y - 10, x + 30, y, "stone", 3.4); c.dim(x - 34, y - 2, x + 30, y, -1)
    b = y - 12; c.rect(x - 14, b - 62, x + 14, b - 8, "wood", 4); c.rect(x - 14, b - 62, x - 12, b - 8, "wood", 7); c.rect(x - 16, b - 65, x + 16, b - 61, "wood", 6); c.rect(x - 16, b - 65, x + 16, b - 64, "wood", 8.6)
    v = 4.6 + np.select([xx < x - 6, xx < x + 2], [1.6, .6], -.8); c.put(c.box(x - 10, b - 58, x + 10, b - 30), "wine", v); [c.oval(x + p + .5, b - q, 1.4, 1.4, "wine", 2.6) for p in (-5, 4) for q in (50, 40)]; c.rect(x - 18, b - 30, x + 18, b - 22, "wine", 5.4); c.rect(x - 18, b - 30, x + 18, b - 29, "wine", 8); c.rect(x - 18, b - 22, x + 18, b - 19, "wood", 5)
    for q in (-17, 14): c.rect(x + q, b - 19, x + q + 3, b, "wood", 4.6); c.rect(x + q, b - 44, x + q + 3, b - 30, "wood", 5.4)
    c.rect(x - 20, b - 46, x - 12, b - 43, "wood", 7); c.rect(x + 12, b - 46, x + 20, b - 43, "wood", 6)
    for q in (-28, -21): c.rect(x + q, b - 12, x + q + 2, b, "gold", 5.6); c.rect(x + q - 2, b - 14, x + q + 5, b - 12, "gold", 8.4)
    c.poly([(x + 20, b), (x + 21, b - 11), (x + 30, b - 11), (x + 30, b)], "wood", 5.4) ; c.line([(x + 21, b - 12), (x + 25, b - 17), (x + 29, b - 12)], "gold", 7)
def dial(c, x, y, r, hh=10, mm=2, rim="gold", glow=8.6):
    """钟面：铜圈左上亮，盘是暖白的，四个粗刻度，两根针"""
    d = np.hypot(xx + .5 - x, yy + .5 - y); a = -((xx - x) * .7 + (yy - y)) / max(1, r); c.shade(np.hypot(xx - x - 2, yy - y - 3) < r + 1, -1.2); c.put(d < r, rim, 5.6 + np.floor(a * 2.2 + .5)); k = r - max(2, r * .14); c.put(d < k + 1, rim, 2.6); c.put(d < k, "amber", glow + .5 * np.floor(a * 1.6)); 
    for i in range(4): u = i * math.pi / 2; p, q = x + math.cos(u) * k * .84, y + math.sin(u) * k * .84; c.rect(p - 1, q - 1, p + 1, q + 1, "wood", 2)
    for v, L_, w in ((hh / 12 + mm / 144, .5, 2 if r > 9 else 1), (mm / 12, .78, 1)): u = v * 2 * math.pi - math.pi / 2; c.line([(x, y), (x + math.cos(u) * k * L_, y + math.sin(u) * k * L_)], "wood", 1, w)
    c.rect(x - 1, y - 1, x + 1, y + 1, "wood", 2); r >= 12 and note("dial", x, y, r)
def letters(c, x0, x1, y0, y1, seed=4):
    """信使行的橱窗：一整面信格，每格塞着几封，底下一条柜台"""
    r = rng(seed); a = c.box(x0, y0, x1, y1); k = np.floor(np.clip((yy - y0) / (y1 - y0), 0, 1) * 4) / 3; c.put(a, "wood", 3 + k * 1.4); w = 12; n = int((x1 - x0) // w); o = (x1 - x0 - n * w) // 2
    for i in range(n):
        for j, y in enumerate(range(int(y0) + 5, int(y1) - 22, 11)):
            x = x0 + o + i * w; c.rect(x, y, x + w - 2, y + 9, "wood", 1.6); c.rect(x, y + 9, x + w - 1, y + 10, "wood", 6.6); q = int(r.integers(0, 4))
            for z in range(q): c.poly([(x + 1 + z * 3, y + 9), (x + 2 + z * 3, y + 3 + z % 2), (x + 4 + z * 3, y + 3 + z % 2), (x + 3 + z * 3, y + 9)], str(r.choice(["cloth", "cloth", "wine", "skin"])), 7.4 + r.uniform(-1, 1.6))
    c.rect(x0, y1 - 16, x1, y1, "wood", 4.4); c.rect(x0, y1 - 16, x1, y1 - 14, "wood", 8); c.rect(x0 + 6, y1 - 24, x0 + 26, y1 - 16, "cloth", 7.6); c.rect(x0 + 6, y1 - 24, x0 + 26, y1 - 23, "cloth", 10); c.rect(x0 + 15, y1 - 24, x0 + 17, y1 - 16, "wine", 5)
def pawn(c, x0, x1, y0, y1):
    """典当行：三只花瓶、一只留声机，绒帘收在两边，正中吊着三颗金球"""
    a = c.box(x0, y0, x1, y1); c.put(a, "amber", 3.4 + (yy - y0) / (y1 - y0) * 2.4); W = x1 - x0; c.rect(x0, y0 + 30, x0 + W, y0 + 32, "wood", 5.4)
    for q, h, m in ((.2, 17, "wine"), (.36, 13, "gold"), (.66, 19, "stone"), (.82, 12, "copper")): goods.vase(c, x0 + W * q, y0 + 30, h, m, 5)
    goods.vase(c, x0 + W * .24, y1 - 2, 34, "stone", 5.4); goods.horn(c, x0 + W * .55, y1 - 2); goods.picture(c, int(x0 + W * .68), int(y1 - 24), 22, 17, 5); goods.curtain(c, x0, x0 + 11, y0, y1, 0); goods.curtain(c, x1 - 10, x1, y0, y1, 1); goods.valance(c, x0, x1, y0, 8, 5)
def arcade():
    """x 660–1860，y 1380–1612。脚底 210。信使行 → 楼缝（台阶）→ 账房的大窗 → 典当行。大窗前面什么都不挡"""
    c = room(1860, 236); F = 210; S = F - 112
    wall(c, 0, 0, 1860, F, 3.8, 54, 36, 11, (0, -.2))
    t = molding(c, 0, 1860, SLAB, ((3, 6.4, 0), (5, 4.4, 0), (2, 6, 0)), cast=6)
    c.rect(0, F - 10, 1860, F, "stone", 2.8); c.rect(0, F - 10, 1860, F - 9, "stone", 6.2)
    # 信使行：底下门和橱窗，上头敞廊
    storey(c, 700, 958, t, S, (790, 874, 952), 1380, 17); fascia(c, 700, 958, S + 10, 20, "信使行", "wood", 860)
    door2(c, 726, 766, S + 36, F, 4.4); q = (796, 926, S + 36, F - 12); frame(c, q[0] - 4, q[2] - 4, q[1] + 4, q[3] + 4, 4, "copper", 5); letters(c, *q); crowd(c, [("蛾", 884, F - 10, 0, 1, "l", .5)]); c.rect(q[0], q[3] - 15, q[1], q[3], "wood", 4); c.rect(q[0], q[3] - 15, q[1], q[3] - 13, "wood", 8); gleam(c, q[0], q[2], q[1], q[3], 4, .8); c.rect(860, q[2], 862, q[3], "copper", 5.4)
    for x in (712, 782, 944): column(c, x, S + 30, F, 13, "stone", 4.6, False, "gold", .1)
    # 楼缝：上店街的台阶就在这里，两头各一盏灯
    opening(c, 962, 1206, t + 1, F, None, 0); from . import plane; plane.span(c, 962, 1206, t + 1, t + 36, t + 11, F, 754); balustrade(c, 973, 1195, F, 24, "stone", 4.4, 8, 400); lamppost(c, 1172, F, 84)
    # 账房
    bigwin(c, 1238, 1458, 58, F - 6, 44); [column(c, x, t, F, 22, "stone", 4.6, True, "gold", .1) for x in (1218, 1478)]
    # 典当行，上头也是敞廊；门边一把擦鞋的高椅
    storey(c, 1494, 1700, t, S, (1597, 1690), 1380, 14); fascia(c, 1494, 1700, S + 10, 20, "典当行", "wine", 1560); x0, x1, y0, y1 = shopbox(c, 1506, 1614, S + 34, F, 5, 16); pawn(c, x0, x1, y0, y1); gleam(c, x0, y0, x1, y1, 6, .9)
    note("sign", 1624, S + 31, "三球"); shoeshine(c, 1656, F); arm(c, 1690, S + 44) ; wash(c, 1690, S + 50, 16, 34, 1.4, S + 34)
    # 站口头顶那一截：先把站在站口时看得见的下半截店面画上（老街整段以后再铺）
    for x0, x1, who in ((150, 214, None), (232, 296, "蛤蟆"), (560, 624, None)): bankglass(c, x0, x1, S + 34, F - 6, x0, who)
    door2(c, 322, 366, S + 36, F, 4.4); door2(c, 502, 540, S + 36, F, 4.2); q = shopbox(c, 392, 480, S + 34, F, 5, 18); tailor(c, *q)
    for x in (136, 223, 308, 380, 490, 552, 640): column(c, x, S + 30, F, 13, "stone", 4.6, False, "gold", .1)
    slab(c, 0, 1860, F, 3)
    return c, 0, 1380
def kerb():
    """外廊（1410）上店街（1380）的三级石阶：把店街楼板的西头切开一角，露出后头的墙，台阶砌在切口里"""
    ox, oy = 680, 1365; c = room(60, 126); X = lambda v: v - ox; Y = lambda v: v - oy; from . import plane
    plane.corner(c, X(701), X(712), Y(1412), Y(1478), 3.3, 745, 1); plane.foot(c, X(701), X(712), Y(1478), 3.3)      # 石阶底下是信使行的敞廊：最西一根墩子接住它
    plane.face(c, c.box(X(700), Y(1380), X(717), Y(1400))); MA.stairs(c, X(690), Y(1410), X(730), Y(1380), 3, Y(1412), 4.6, 41, foot=False); c.rect(X(730), Y(1383), X(731), Y(1412), "stone", 1.8); q = c.box(X(700), Y(1408), X(731), Y(1412)); plane.put(c, q, 4.4); plane.put(c, q & (yy < Y(1409)), 6.4); plane.put(c, q & (yy >= Y(1411)), 1.8); plane.impost(c, X(700), X(714), Y(1413), 3.3); c.m[Y(1410):, :X(700)] = 0; return c, ox, oy
def stair_up():
    """账房廊上店街的那段石梯，单独一张：它穿过楼板"""
    c = room(260, 240); flight(c, 40, 210, 230, 0, 21); return c, 960, 1380

# ================================================================ 三、店街   主角：钟表行一整面橱窗的大钟。左边铺子矮，上头是敞廊；扶梯架在楼缝里
def shopbox(c, x0, x1, y0, y1, l=5, base=22, m="copper"):
    """铜框大橱窗：下头一道木墙裙。返回玻璃里面的范围"""
    c.shade(c.box(x0 + 2, y0 + 3, x1 + 4, y1), -1.4); c.rect(x0, y0, x1, y1, "wood", 3.6); frame(c, x0, y0, x1, y1 - base + 3, 4, m, l)
    c.rect(x0, y1 - base + 3, x1, y1, "wood", 4); c.rect(x0 - 2, y1 - base, x1 + 2, y1 - base + 4, m, l); c.rect(x0 - 2, y1 - base, x1 + 2, y1 - base + 1, m, l + 3.4)
    n = max(1, round((x1 - x0) / 40)); w = (x1 - x0) / n
    for i in range(n): a, b = x0 + i * w + 4, x0 + (i + 1) * w - 4; c.rect(a, y1 - base + 8, b, y1 - 4, "wood", 2.8); c.rect(a, y1 - 5, b, y1 - 4, "wood", 6.6); c.poly([(a + 4, y1 - 5), (a + 14, y1 - base + 9), (a + 22, y1 - base + 9), (a + 12, y1 - 5)], "wood", 4)
    return x0 + 4, x1 - 4, y0 + 4, y1 - base
def clocks(c, x0, x1, y0, y1):
    """钟表行：深酒红的绒墙，大小不一的钟，最大那只占掉半个窗；都停在差不多的时候，有一只不准"""
    a = c.box(x0, y0, x1, y1); k = np.floor(np.clip((yy - y0) / (y1 - y0), 0, 1) * 5) / 4; c.put(a, "wine", 4.2 - k * 1.2 + (np.floor((xx - x0) / 7) % 2) * .35); X = x0 + (x1 - x0) * .4
    for q in (.13, .5, .86): p = x0 + (x1 - x0) * q; b = a & (np.abs(xx - p) < 7 + (yy - y0) * .32) & (yy < y0 + 70); c.shade(b, 1.1, 0, .22); c.shade(b & (np.abs(xx - p) < 4 + (yy - y0) * .15), .9, 0, .15); c.rect(p - 4, y0, p + 5, y0 + 2, "amber", 10)
    H = y1 - y0; dial(c, X, y0 + 44, 31, 10, 2); dial(c, x0 + 14, y0 + 30, 10, 10, 1); dial(c, x1 - 22, y0 + 26, 14, 9, 11); dial(c, x1 - 40, y0 + 58, 9, 10, 2, "copper"); dial(c, x1 - 13, y0 + 57, 8, 4, 7, "stone")
    goods.gclock(c, x0 + 14, y1 - 4, 50); goods.gclock(c, x1 - 14, y1 - 4, 40); c.rect(x0, y1 - 4, x1, y1, "wood", 6); c.rect(x0, y1 - 4, x1, y1 - 3, "wood", 9)
    c.rect(X - 26, y1 - 13, X + 34, y1 - 4, "wine", 5.6); c.rect(X - 26, y1 - 13, X + 34, y1 - 12, "wine", 8.4)
    for i, q in enumerate((-19, -6, 9, 24)): c.oval(X + q + .5, y1 - 16, 3.6, 3.6, "gold", 7.6); c.oval(X + q + .5, y1 - 16, 2.2, 2.2, "cloth", 9.6); c.rect(X + q, y1 - 21, X + q + 1, y1 - 19, "gold", 9)
def tailor(c, x0, x1, y0, y1):
    """裁缝：三件穿在胸架上的外套，一匹一匹的料子"""
    a = c.box(x0, y0, x1, y1); k = np.floor(np.clip((yy - y0) / (y1 - y0), 0, 1) * 4) / 3; c.put(a, "amber", 4.4 + k * 2.2); W = x1 - x0
    for i, m in enumerate(("wine", "stone", "leaf", "copper", "wine")): p = x0 + 4 + i * (W - 6) / 5; c.rect(p, y0 + 6, p + W / 5 - 3, y0 + 16, m, 4.4); c.rect(p, y0 + 6, p + W / 5 - 3, y0 + 7, m, 7); c.rect(p, y0 + 11, p + W / 5 - 3, y0 + 12, m, 2.8)
    c.rect(x0, y0 + 16, x1, y0 + 18, "wood", 6)
    for q, m, h in ((.2, "stone", 40), (.52, "wine", 46), (.83, "cloth", 38)):
        x = x0 + W * q; b = y1 - 9; c.rect(x, b, x + 1, y1 - 2, "gold", 7); c.rect(x - 6, y1 - 3, x + 7, y1 - 1, "gold", 6); w = 11
        c.poly([(x - w, b - h * .74), (x - 5, b - h * .9), (x + 5, b - h * .9), (x + w, b - h * .74), (x + w - 3, b - h * .4), (x + w + 1, b), (x - w - 1, b), (x - w + 3, b - h * .4)], m, 4); c.poly([(x - w, b - h * .74), (x - 5, b - h * .9), (x - 2, b - h * .5), (x - 4, b), (x - w - 1, b), (x - w + 3, b - h * .4)], m, 5.8); c.poly([(x - 4, b - h * .9), (x + 4, b - h * .9), (x, b - h * .5)], "cloth", 9); c.line([(x, b - h * .5), (x, b)], m, 2); c.oval(x + .5, b - h * .95, 2.6, 3, "wood", 6)
    c.rect(x0, y1 - 2, x1, y1, "wood", 6.6)
def antique(c, X0, T, F):
    """老东西：绒布遮阳棚、一橱窗旧货（照定调二那间）"""
    X = lambda v: X0 + v - 178; G = F; U = F - 108; wall(c, X0, T, X(290), G, 3.6, 38, 22, 23, (0, -.4), .2)
    for x in (182, 278): pilaster(c, X(x), T + 20, G, 9, "wood", 3.8)
    fascia(c, X(180), X(288), T, 20, "老东西")
    x0, x1 = X(196), X(273); frame(c, X(193), U + 36, X(276), G - 14, 3); a = c.box(x0, U + 39, x1, G - 14); c.put(a, "wood", 4.4 + (yy - U - 39) / 56 * 1.6); [c.rect(x, U + 39, x + 1, G - 22, "wood", 3) for x in range(X(203), x1, 11)]; c.shade(a & c.area([(X(222), U + 39), (X(250), U + 39), (X(268), G - 14), (X(206), G - 14)]), 1.9, 0, .2); c.shade(a & c.area([(X(230), U + 39), (X(242), U + 39), (X(254), G - 14), (X(218), G - 14)]), 1.3, 0, .2); c.rect(x0, G - 22, x1, G - 14, "wood", 5); c.rect(x0, G - 22, x1, G - 21, "wood", 8)
    goods.picture(c, X(226), U + 45, 24, 18, 3); goods.gclock(c, X(212), G - 21, 50); goods.vase(c, X(230), G - 21, 20, "stone", 6); goods.horn(c, X(254), G - 21); goods.vase(c, X(268), G - 21, 13, "wine", 5.4); goods.curtain(c, x0, X(207), U + 39, G - 14, 0); goods.curtain(c, X(264), x1, U + 39, G - 14, 1); gleam(c, x0, U + 39, x1, G - 14, 9, .9); stone(c, X(191), G - 12, X(278), G, 4, 29, 12, 5, sheen=(), vein=0)
    aw = (X(190), X(279), U + 29, 13)
    for i in range(9): w = (aw[1] - aw[0]) / 9; x = aw[0] + i * w; m, l = ("wine", 5.6) if i % 2 == 0 else ("skin", 9.4); c.poly([(x, aw[2]), (x + w, aw[2]), (x + w, aw[2] + 9), (x, aw[2] + 9)], m, l); c.poly([(x, aw[2] + 9), (x + w, aw[2] + 9), (x + w * .8, aw[2] + 13), (x + w * .2, aw[2] + 13)], m, l - 1.6); c.rect(x, aw[2], x + w, aw[2] + 1, m, l + 1.8)
    c.dim(X(193), U + 42, X(276), U + 46, -1.4)
def hats(c, X0, X1, T, F):
    """帽子店：三层木架，礼帽一只只"""
    wall(c, X0, T, X1, F, 3.8, 40, 24, 25, (0, -.4), .2); U = F - 108; x0, x1 = X0 + 13, X1 - 11; frame(c, x0 - 3, U + 34, x1 + 3, F - 10, 3); a = c.box(x0, U + 37, x1, F - 10); c.put(a, "amber", 3.4 + (yy - U - 37) / 60 * 2.2)
    for y in (U + 60, F - 32, F - 11): c.rect(x0, y, x1, y + 2, "wood", 5); c.rect(x0, y, x1, y + 1, "wood", 8); c.dim(x0, y + 2, x1, y + 5, -1.6)
    for x, y, q, l, h in ((13, U + 60, "cloth", 2.6, 1), (37, U + 60, "wine", 4, 0), (61, U + 60, "cloth", 4.4, 1), (84, U + 60, "wood", 4.4, 0), (21, F - 32, "stone", 4, 0), (47, F - 32, "cloth", 2.6, 1), (74, F - 32, "wine", 4, 1), (13, F - 11, "wood", 5, 0), (35, F - 11, "cloth", 3, 1), (57, F - 11, "wine", 4, 1), (84, F - 11, "cloth", 4, 1)): x0 + x < x1 - 8 and goods.tophat(c, x0 + x, y, .95, q, l, bool(h))
    gleam(c, x0, U + 37, x1, F - 10, 5, 1.1); fascia(c, X0 + 3, X1 - 3, T, 20, "帽子店")
def street():
    """x 0–2980，y 1170–1402。脚底 210。老东西、帽子店（上头敞廊）→ 钟表行（通高）→ 楼缝和扶梯 → 裁缝 → 俱乐部（通高）。1262 以东头上是广场的边"""
    c = room(2980, 234); F = 210; E = 1248; S = F - 108
    wall(c, 0, 0, 2980, F, 4.0, 62, 33, 21, (.2, -.5))
    MA.ashlar(c, 1776, 56, 2980, F, 4.0, "big", 21, (.2, -.6), busy=.42)
    slab(c, 700, E, 0, 6); MA.deck(c, E, 2980, 20, 26, 8, ends=(1, 0), worn=((1500, 1620), (2380, 2420), (2960, 2980))); c.rect(E - 3, 0, E, 56, "stone", 6.6)
    t = molding(c, 700, E, 22, ((2, 6.6, 0), (4, 4.6, 0)), cast=5); t2 = 64; from . import plane; plane.eave(c, E, 2980, 65)
    c.rect(700, F - 8, 1860, F, "stone", 3); c.rect(700, F - 8, 1860, F - 7, "stone", 6.4)
    storey(c, 700, 966, t, S, (792, 878), 1170, 15); antique(c, 736, S + 10, F); hats(c, 852, 966, S + 10, F); wall(c, 700, S + 12, 736, F, 3.8, 36, 24, 3); pilaster(c, 718, S + 12, F, 12, "stone", 4.6)
    # 钟表行：通高的一栋
    q = shopbox(c, 1000, 1132, 66, F, 5.2); clocks(c, *q); gleam(c, *(q[0], q[2], q[1], q[3]), 5, .7)
    door2(c, 1150, 1186, 88, F); fascia(c, 992, 1140, 38, 22, "钟表行", "wood"); note("sign", 1136, 60, "怀表"); arm(c, 1168, 60); wash(c, 1168, 62, 20, 30, 1.5, t)
    for x in (978, 1210): column(c, x, t, F, 20, "stone", 4.6, True, "gold", .1)
    # 楼缝：扶梯架在这里，缝里看得见城，也看得见金楼
    opening(c, 1226, E, t, F, None, 0); c.m[c.cut(E, t2, 1450, F)] = 0; low_city(c, 1226, 1450, F - 34, F, 4, .12); c.rect(1448, S + 9, 1450, F, "stone", 7); plane.span(c, E, 1470, t2, 92, 72, F, 757, w=22, right=S); lamppost(c, 1300, F, 86); 
    # 裁缝铺矮，棚顶上头还是缝
    wall(c, 1450, S + 10, 1592, F, 3.8, 40, 24, 9); opening(c, 1450, 1588, t2, S, None, 0); molding(c, 1450, 1590, S, ((2, 7.8, 3), (4, 5, 1), (2, 6.4, 2)), cast=4); c.rect(1450, S + 6, 1590, S + 7, "gold", 7)
    q = shopbox(c, 1462, 1580, S + 34, F, 5, 18); tailor(c, *q); gleam(c, q[0], q[2], q[1], q[3], 9, .8); fascia(c, 1452, 1590, S + 10, 20, "裁缝")
    # 俱乐部：通高，两扇长窗里有人影，正中铜门
    for x in (1606, 1771): column(c, x, t2 + 2, F, 14, "stone", 4.6, True, "gold", .1)
    door2(c, 1668, 1714, 98, F); fascia(c, 1652, 1730, 72, 20, "俱乐部", "wine")
    for x0, x1, who in ((1620, 1646, "牛"), (1736, 1762, "蛤蟆")): frame(c, x0, 84, x1, F - 14, 3); coffer(c, x0 + 3, x1 - 3, 87, F - 14, x0, 5); crowd(c, [(who, (x0 + x1) // 2, F - 16, 0, 1 if x0 < 1690 else -1, "l", .5)]); c.rect(x0 - 3, 84, x0, F - 13, "copper", 3) ; k = c.box(x0 - 60, 80, x0, F) ; c.rect(x0 + 3, F - 40, x1 - 3, F - 14, "wood", 3.4); c.rect(x0 + 3, F - 40, x1 - 3, F - 38, "gold", 7); gleam(c, x0 + 3, 87, x1 - 3, F - 40, x0, 1)
    molding(c, 1862, 2980, F, ((2, 7, 0), (4, 4.8, 0)), cast=5); c.rect(1862, F - 7, 2980, F, "stone", 3); c.rect(1862, F - 7, 2980, F - 6, "stone", 6)      # 柱子站在一道台座上
    for x in (1960, 2180, 2400, 2620, 2847): column(c, x, t2 + 3, F, 20, "stone", 4.2, True, "gold", .1)
    slab(c, 700, 1860, F, 13); c.m[:, :700] = 0; c.m[:20, E:] = 0
    return c, 0, 1170

# ================================================================ 四、广场   主角：喷泉和它后头的金楼。西半边让给天
G_ = L.MID
def railend(c, x, y, w=15):
    """走廊走到头：石栏杆转到我们这边来收住的那方石墩。画在主角前面那一层，人走到头，半个身子在它后头，看得出是被它拦下的；后面那段栏杆归屋顶画"""
    t = y - 28; x1 = x + w; c.rect(x, t, x1, y, "stone", 4.8); c.rect(x, t, x + 2, y, "stone", 7.4); c.rect(x1 - 4, t, x1, y, "stone", 2.8)
    molding(c, x, x1, t - 4, ((2, 8.6, 1), (2, 6, 0)), cast=2); molding(c, x, x1, y - 4, ((1, 7, 1), (3, 4.4, 1)), cast=0)
def stopper(c, x, y, seed=0):
    """路到头的地方：一方石墩顶着一盆小柏树，看得出过不去。墩子和高台上那几方一个做法"""
    w = 8; t = y - 20; c.dim(x + w, t + 3, x + w + 3, y, -1); c.rect(x - w, t, x + w, y, "stone", 4.8); c.rect(x - w, t, x - w + 2, y, "stone", 7.4); c.rect(x + w - 4, t, x + w, y, "stone", 2.8); molding(c, x - w, x + w, t - 3, ((2, 8.6, 1), (2, 6, 0)), cast=2); molding(c, x - w, x + w, y - 4, ((1, 7, 1), (3, 4.4, 1)), cast=0)
    cypress(c, x, t - 3, 34, 7, seed, 1, .68)
def cypress(c, x, y, h, w=9, seed=0, lit=1, pot=.9):
    """石盆里修得又细又高的柏树：一层层往上贴的叶片，朝光那边亮。每棵高矮胖瘦不同"""
    r = rng(seed, x); b = y - (14 if pot > .8 else 10); v = np.clip((yy - (b - h)) / h, 0, 1); pr = w * np.sin(np.pi * np.clip(v * .8 + .06, 0, 1)) ** .8; wob = np.repeat(r.uniform(-1, 1, c.h // 3 + 1), 3)[:c.h][:, None]; u = (xx + .5 - x) / np.maximum(1, pr) * lit; a = (yy >= b - h) & (yy < b) & (np.abs(xx + .5 - x) < pr + wob)
    c.put(a, "hedge", 1 + (u > -.35) + (u > .3)); row = 0; Y = b
    while Y > b - h:                                                    # 叶片：从下往上一排排叠，尖朝上
        q = float(w * math.sin(math.pi * min(1, max(0, ((Y - b + h) / h) * .8 + .06))) ** .8); n = max(1, round(q / 2.6)); o = (row % 2) * .5
        for i in range(-n, n + 1): px = x + (i + o) * q / n; f = (px - x) / max(1, q) * lit; k = c.area([(px - 2.2, Y), (px - .6, Y - 8), (px + .8, Y - 9), (px + 2, Y)]) & a; c.put(k, "hedge", np.clip(round(1.9 + f * 1.1 + r.uniform(-.6, .6)), 1, 3)); f > .55 and r.random() < .5 and c.put(k & ((xx - px) * lit > 0), "hedge", 5)
        Y -= 3.4; row += 1
    urn(c, x, y, pot)
def ticker(c, x, y):
    """行情牌：一根四方铜柱顶着一块深色的牌，牌上三行字。字会翻，归 life 画"""
    c.rect(x - 4, y - 58, x + 5, y, "copper", 4.6); c.rect(x - 4, y - 58, x - 2, y, "copper", 7.6); c.rect(x + 2, y - 58, x + 5, y, "copper", 3); molding(c, x - 9, x + 10, y - 6, ((2, 8, 1), (4, 5, 1)), "copper", cast=0)
    frame(c, x - 38, y - 112, x + 39, y - 54, 3, "copper", 5.4); c.rect(x - 35, y - 109, x + 36, y - 57, "wine", .6); molding(c, x - 40, x + 41, y - 117, ((2, 8.6, 1), (3, 5.6, 0)), "copper", cast=0)
    for i, (n, v, m, l) in enumerate((("卡卡币", "+12", "amber", 8.6), ("金", "-3", "night", 5), ("云", "+5", "amber", 7.4))): text(c, n, x - 14, y - 107 + i * 16, "gold", 7.4, 12, 0); text(c, v, x + 21, y - 107 + i * 16, m, l, 12, 0)
POOL = 62
def fountain(c, X, G):
    """喷泉的石头，和定调一同一只：方池、一根粗柱、两只盘子、顶上一只小瓮。水另外画（jets.py）"""
    Y = lambda v: v + G - 222; c.rect(X - POOL + 4, Y(202), X + POOL - 4, Y(209), "glass", 4.2)
    c.rect(X - 7, Y(166), X + 7, Y(206), "stone", 5.8); c.rect(X - 7, Y(166), X - 3, Y(206), "stone", 8); c.rect(X + 3, Y(166), X + 7, Y(206), "stone", 3.6); c.rect(X - 4, Y(140), X + 4, Y(160), "stone", 6.2); c.rect(X - 4, Y(140), X - 2, Y(160), "stone", 7.4); bowl(c, X, Y(160), 38, 13, 6.2); bowl(c, X, Y(133), 21, 9, 6.2); urn(c, X, Y(133), .5)
    stone(c, X - POOL, Y(208), X + POOL, G, 5.6, 26, 14, 8, (.4, -.6), sheen=(), vein=0); molding(c, X - POOL, X + POOL, Y(206), ((2, 7.6, 4), (2, 5.6, 2)), cast=3); c.rect(X - POOL, G - 3, X + POOL, G - 1, "gold", 6)
def bankglass(c, x0, x1, y0, y1, seed, who=None, bars=2):
    """银行的通高大玻璃：铜框、藻井灯、水晶灯，柜台后头坐着人（照定调一左边那间）"""
    frame(c, x0 - 4, y0 - 4, x1 + 4, y1, 4, "copper", 5); coffer(c, x0, x1, y0, y1, seed, 5.2); chandelier(c, (x0 + x1) // 2, y0 + 15, min(26, (x1 - x0) // 2), 2); who and crowd(c, [(who, (x0 + x1) // 2 - 6, y1 - 10, 0, 1, "l", .5)]); goods.counter(c, x0, x1, y1, 20)
    for i in range(1, bars + 1): x = round(x0 + (x1 - x0) * i / (bars + 1)); c.rect(x, y0, x + 2, y1, "copper", 4); c.rect(x, y0, x + 1, y1, "copper", 7)
    y = round(y0 + (y1 - y0) * .62); c.rect(x0, y, x1, y + 2, "copper", 5); c.rect(x0, y, x1, y + 1, "copper", 8); gleam(c, x0, y0, x1, y, seed, 1); gleam(c, x0, y + 2, x1, y1, seed + 1, .9); c.dim(x0, y0, x1, y0 + 4, -2); c.dim(x0, y0, x0 + 3, y1, -1.4)
DEEP = 45                                                             # 高台的地：够厚，金楼和喷泉才有地方倒映
def plaza():
    """x 1240–2980，y 810–1212。广场的地 380，高台的地 230。喷泉立在高台正中，金楼就在它后头；高台底下那一层是银行的门厅"""
    ox, oy = 1240, 810; c = room(1740, 402); F, B, G = 1190 - oy, 1040 - oy, G_ - ox
    X = lambda n: L.N[n][0] - ox
    a, b = X("高台西"), X("高台东"); MA.ashlar(c, a, B, b, F, 4.0, "big", 31, (.3, -.6), busy=.4); T = B + DEEP + 10
    t = molding(c, a, b, B + DEEP, ((3, 6.8, 2), (3, 4.8, 1), (2, 6.4, 0)), cast=0); dentil(c, a, b, t, "stone", 5, 5, 3, 5); from . import plane; plane.cast(c, a, b, t + 5, 5); c.rect(a, F - 9, b, F, "stone", 3); c.rect(a, F - 9, b, F - 8, "stone", 6.6)
    # 正中：银行大门，两边各一间大玻璃，再往外是静墙和两间铺子
    c.rect(G - 34, T + 24, G + 35, F, "stone", 1.4); coffer(c, G - 32, G + 33, T + 26, F, 4, 5.4); chandelier(c, G, T + 30, 26, 1); goods.revolve(c, G - 20, G + 21, F - 58, F); [(c.rect(G + q, T + 26, G + q + 2, F, "copper", 4), c.rect(G + q, T + 26, G + q + 1, F, "copper", 7)) for q in (-28, 27)]
    p_, q_ = G - 133, G + 134; c.shade(c.box(p_ - 3, T + 8, p_, T + 23) | c.box(q_, T + 8, q_ + 3, T + 23), -1.3); c.rect(p_, T + 6, q_, T + 22, "stone", 4.6); c.rect(p_, T + 6, q_, T + 7, "stone", 7); c.rect(p_, T + 7, p_ + 2, T + 22, "stone", 2); c.rect(q_ - 2, T + 7, q_, T + 22, "stone", 2); c.rect(p_ + 2, T + 21, q_ - 2, T + 22, "gold", 7);      # 招牌的横石：两头搭在外侧两根柱头上，端面背着光
    text(c, "奥斯卡银行", G, T + 6, "gold", 8.6, 12, 6)
    for s, who in ((-1, "蛤蟆"), (1, None)): x = G + s * 84; bankglass(c, x - 27, x + 28, T + 30, F - 6, 5 + s, who)
    for q in (-122, -44, 44, 122): column(c, G + q, T + 22, F, 16, "stone", 4.8, True, "gold", .1)
    from . import bays; [bays.blinds(c, G + s * 180 - 39, G + s * 180 + 39, T + 30, F - 6, 21 + s, .5 + .2 * (s > 0)) for s in (-1, 1)]
    for s, w in ((-1, "交易厅"), (1, "旅馆")):
        x0, x1 = sorted((G + s * 242, G + s * 346)); fascia(c, x0, x1, T + 6, 20, w, "wood" if s < 0 else "wine")
        if s < 0:
            frame(c, x0 + 4, T + 30, x1 - 4, F - 10, 3, "copper", 5); q = c.box(x0 + 7, T + 33, x1 - 7, F - 13); c.put(q, "wine", 1.6 + (yy - T - 33) / 50); c.rect(x0 + 7, F - 34, x1 - 7, F - 13, "wood", 3.6); c.rect(x0 + 7, F - 34, x1 - 7, F - 32, "gold", 7)
            for i, (n, v, m, l) in enumerate((("卡卡币", "+12", "amber", 8.6), ("金", "-3", "night", 5))): text(c, n, x0 + 58, T + 35 + i * 15, "gold", 7.4, 12, 0); text(c, v, x0 + 87, T + 35 + i * 15, m, l, 12, 0)
            crowd(c, [("羊", x0 + 23, F - 12, 0, 1, "l", .4)]); c.rect(x0 + 7, F - 26, x1 - 7, F - 13, "wood", 3.6); c.rect(x0 + 7, F - 26, x1 - 7, F - 24, "gold", 7); gleam(c, x0 + 7, T + 33, x1 - 7, F - 13, 5, .8)
        else:
            door2(c, x0 + 32, x1 - 32, T + 36, F, 4.4, "copper"); [(frame(c, x - 9, T + 40, x + 10, F - 16, 3), coffer(c, x - 6, x + 7, T + 43, F - 19, x, 5), goods.curtain(c, x - 6, x + 1, T + 43, F - 19, 0), gleam(c, x - 6, T + 43, x + 7, F - 19, x, 1)) for x in (x0 + 14, x1 - 14)]
    for q in (-352, -236, 236, 352): pilaster(c, G + q - 6, T, F, 12, "stone", 4.6)
    MA.deck(c, a - 4, b + 4, B, DEEP, 12, 4.4, ends=(1, 1), low=False)
    # 大台阶：两段，每级的棱吃到金光
    for s, p, q in ((1, X("高台西脚"), a), (-1, X("高台东脚"), b)):
        MA.stairs(c, p, F, q, B, 15, F, 4.7, 5 + s); u, v = sorted((q, q + s * 15)); from . import plane; h0, h1 = sorted((p + s * 116, p + s * 170)); plane.arch(c, h0, h1, F - 44, F - 70, 3.3, 45 + s, plane.SRC[0], F, 8, jamb=True); balustrade(c, h0, h1, F, 22, "stone", 4, 8, 60); MA.pier(c, u, v, T, F, 4.7, 40 + s, cap=False)
    # 西边：石栏杆后头就是天
    p, q = 8, X("高台西脚") - 6
    for x0, x1 in ((p, 150), (182, 330), (404, 535)): balustrade(c, x0, x1, F, 25, "stone", 4.4, 9, 200)
    for x, w in ((166, 16), (330, 14), (404, 14), (q, 14)): c.rect(x - w, F - 33, x + w, F, "stone", 4.8); c.rect(x - w, F - 33, x - w + 3, F, "stone", 7.4); c.rect(x + w - 6, F - 33, x + w, F, "stone", 2.8); molding(c, x - w, x + w, F - 36, ((2, 8.6, 2), (3, 6, 1)), cast=2)
    cypress(c, 166, F - 33, 58, 11, 3); cypress(c, 404, F - 33, 44, 9, 5); cypress(c, 510, F, 86, 13, 9); ticker(c, 84, F); lamppost(c, 252, F, 100); lamppost(c, 462, F, 100)
    # 高台上：喷泉、两盏路灯、几棵柏树、两头的栏杆
    for x0, x1 in ((a + 14, G - 206), (G + 206, b - 14)): balustrade(c, x0, x1, B, 18, "stone", 4.4, 8, 90)
    [lamppost(c, G + s * 104, B, 88) for s in (-1, 1)]; cypress(c, G - 196, B, 64, 10, 4); cypress(c, G + 214, B, 78, 12, 7); cypress(c, G + 176, B, 50, 9, 8); cypress(c, G - 330, B, 70, 11, 2); cypress(c, G + 326, B, 58, 10, 6)
    gild(c, G - 330, B - 90, G, B, 6.4, side=1); gild(c, G, B - 90, G + 330, B, 6.4, side=-1); gild(c, 40, F - 40, a, F - 20, 7)
    fountain(c, G, B); c.m[F:] = 0; return c, ox, oy
