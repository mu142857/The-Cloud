"""金楼（塔.png），整栋一张。底座照定调一：八根大柱、柱后亮着的厅、檐口底下一排灯；往上照站台窗外那座：一层矮肩、一根细高的身子、盔顶里亮着老板那扇窗。
零件都是定调一的原尺寸，不放大。每一段的灯藏在脚下往上打，所以每一段都是下亮上暗，窗下的墙板是深红棕。"""
import math, numpy as np
from .kit import K, rng, M
from .parts import *
from . import goods
TW, TH, TX, TY = 440, 1100, 220, 0
BASE = 1040                                                            # 楼脚：高台的地
ROOM = (0, 385, 13, 38)                                                # 老板那扇窗：离中线、顶、宽、高（世界坐标），影子归 sky.gd 画

def wing(c, x0, x1, y, G, s):
    """底座两边矮下去的石头翼楼：窗一扇扇，屋顶一圈栏杆，露出后头的红楼"""
    stone(c, x0, y, x1, G, 3.6, 30, 20, s, (.4, -.3), sheen=(), vein=0)
    for q in range(x0 + 8, x1 - 12, 17):
        on = rng(q, s).random() < .55; frame(c, q, y + 11, q + 12, y + 44, 2, "copper", 4.6); g = c.box(q + 2, y + 13, q + 10, y + 44); c.put(g, "amber" if on else "glass", (4.8 if on else 2.4) + (yy - y - 13) / 31 * 2); c.shade(g & (yy < y + 17), -1.8); c.rect(q + 6, y + 13, q + 7, y + 44, "copper", 4); c.rect(q - 1, y + 44, q + 13, y + 46, "stone", 6)
    molding(c, x0, x1, y - 6, ((2, 6.6, 4), (2, 4.6, 2), (3, 5.2, 0)), cast=4); balustrade(c, x0, x1, y - 6, 11, l=4.6, step=6, post=40)
def tier(c, x, hw, y0, y1, n, pw, fl, seed, l=4.5, lit=.45, m=2.6, big=False):
    """一段身子：竖柱、凹进去的窗、深红棕的窗下墙。最外两根柱子粗一号；右半边背着天光，压半档"""
    shaft(c, x - hw, x + hw + 1, y0, y1, n, l, pw, fl, seed, m, lit); c.dim(x + 1, y0, x + hw + 1, y1, -.45); c.dim(x + hw - pw, y0, x + hw + 1, y1, -.7)
    c.dim(x - hw, y0, x + hw + 1, y0 + 5, -1.6); c.dim(x - hw, y0 + 5, x + hw + 1, y0 + 9, -.8)
def cornice(c, x, hw, y, n=0, lamps=True):
    """退台的台口：两道亮线脚夹一道暗的，底下一排齿；沿上站一排小灯"""
    t = molding(c, x - hw - 3, x + hw + 4, y, ((2, 8, 3), (3, 5, 1), (2, 7, 2)), "gold", cast=0); dentil(c, x - hw - 2, x + hw + 3, t, "gold", 5.4, 3, 2, 3); c.dim(x - hw, t + 3, x + hw + 1, t + 6, -1.8)
    for i in range(n): p = x - hw + 5 + i * (2 * hw - 10) / (n - 1); lamps and sconce(c, p, y - 4, .6, False)
def dome(c, x, y0, y1, hw):
    """盔顶：一瓣一瓣往上收，左边吃天光；正中开一扇高窗，老板在里头"""
    v = np.clip((yy - y0) / (y1 - y0), 0, 1); w = hw * np.sin(np.minimum(1, v * 1.02 + .02) * math.pi / 2) ** .8; u = (xx + .5 - x) / np.maximum(1, w); a = (yy >= y0) & (yy < y1) & (np.abs(u) < 1); s = np.floor((u + 1) * 3.5); t = (u + 1) * 3.5 - s
    lv = 6.6 - np.abs(s - 2) * .75 - (s > 3) * .6 + np.select([t < .16, t < .5], [1.8, .5], -.6) + np.where(t > .86, -2.2, 0) + 1.2 * np.floor(v * 5) / 5; c.put(a, "gold", lv); e = a & ~np.roll(a, 1, 0); c.shade(e & (u < .3), 2)
    X, T, W, H = x + ROOM[0], ROOM[1], ROOM[2], ROOM[3]; k = W // 2
    c.put(c.disc(X + .5, T + 4, k + 4, k + 4) | c.box(X - k - 3, T + 4, X + k + 4, T + H + 3), "gold", 3); c.put((c.disc(X + .5, T + 4, k + 3, k + 3) | c.box(X - k - 2, T + 4, X + k + 3, T + H + 2)) & (xx <= X + k), "gold", 8)
    g = c.disc(X + .5, T + 4, k + 1, k + 1) | c.box(X - k, T + 4, X + k + 1, T + H); c.put(g, "amber", 9 - np.clip((T + 14 - yy) / 14, 0, 1) * 2); c.rect(X - k - 4, T + H, X + k + 5, T + H + 3, "gold", 9); c.rect(X - k - 4, T + H + 2, X + k + 5, T + H + 3, "gold", 4)
    c.rect(X, T, X + 1, T + H, "gold", 4.6); c.rect(X - k, T + 13, X + k + 1, T + 14, "gold", 4.6)
def base(c, x, G):
    """底座：定调一那一段，一格不差的尺寸。G 是地"""
    d = G - 222; Y = lambda v: v + d
    wing(c, x - 186, x - 106, Y(158), G, 3); wing(c, x + 108, x + 188, Y(158), G, 5)
    tier(c, x, 84, Y(34), Y(66), 8, 11, 30, 4, 4.8, .5, 2.4)
    c.rect(x - 110, Y(80), x + 111, Y(90), "wood", 1); coffer(c, x - 110, x + 111, Y(88), Y(192), 2, 5.2)
    for q in (-60, 0, 60): chandelier(c, x + q, Y(112), 24, 2)
    for q in range(x - 105, x + 111, 15): c.rect(q, Y(88), q + 2, Y(192), "copper", 4.4); c.rect(q, Y(88), q + 1, Y(192), "copper", 7)
    for v in (106, 150): c.rect(x - 110, Y(v), x + 111, Y(v) + 2, "copper", 4); c.rect(x - 110, Y(v), x + 111, Y(v) + 1, "copper", 7)
    for q in range(x - 105, x + 100, 30): gleam(c, q + 7, Y(88), q + 30, Y(192), q, .9)
    c.dim(x - 110, Y(84), x + 111, Y(94), -2.4); c.dim(x - 110, Y(94), x + 111, Y(99), -1.2)
    # 正门在当中两根柱子之间：旋转门，头上一把小贝壳
    goods.revolve(c, x - 8, x + 9, Y(150), Y(192)); [c.poly([(x, Y(151)), (x + k * 3 - 2, Y(143) + abs(k)), (x + k * 3, Y(140) + abs(k) * 1.6), (x + k * 3 + 2, Y(143) + abs(k))], "gold", 8 - k * .6) for k in (-3, 3, -2, 2, -1, 1, 0)]
    for i in range(8):
        q = x - 105 + i * 30; column(c, q, Y(86), Y(192), 14, "gold", 4.6 - (i > 4) * .3, True, "gold", .1, 0, True, 2.4); c.dim(q + 7, Y(94), q + 10, Y(192), -1.1)      # 每根柱子在玻璃上压一道深影
    t = molding(c, x - 116, x + 117, Y(64), ((3, 8, 6), (2, 5.4, 4), (2, 7, 2)), "gold", cast=0); dentil(c, x - 116, x + 117, t, "gold", 6.4); c.rect(x - 116, t + 4, x + 117, Y(86), "gold", 4.6); c.rect(x - 116, Y(85), x + 117, Y(86), "gold", 8); c.rect(x - 116, t + 4, x + 117, t + 5, "gold", 3)
    for q in range(x - 104, x + 100, 26): c.rect(q, t + 7, q + 20, Y(83), "gold", 3.4); c.rect(q, Y(82), q + 20, Y(83), "gold", 7.4); c.rect(q, t + 7, q + 20, t + 8, "gold", 2)
    for q in range(x - 79, x + 88, 20): sconce(c, q, Y(62), .6, False)
    for i in range(7):                                                  # 淡蓝石的台阶，每级的棱吃到金光
        y = Y(192 + i * 4.3); w = 118 + i * 5; c.rect(x - w, y, x + w, y + 5, "stone", 3.8 - i * .1); c.rect(x - w, y, x + w, y + 1, "stone", 7.4); c.rect(x - 104 - i * 3, y, x + 104 + i * 3, y + 1, "copper", 8.6 - i * .35); c.rect(x - 100 - i * 3, y + 1, x + 100 + i * 3, y + 2, "stone", 5.6); c.rect(x - w, y + 4, x + w, y + 5, "stone", 1.6)
    for s in (-1, 1): q = x + s * 126; stone(c, q - 9, Y(188), q + 9, G, 4, 18, 16, 3, sheen=(), vein=0); molding(c, q - 9, q + 9, Y(184), ((2, 7.4, 3), (2, 5, 1)), cast=3); urn(c, q, Y(184), .8, l=4.2)
def draw():
    c = room(TW, TH); x = TX
    # 从上往下画，底下一段的檐口压住上头一段的脚
    c.rect(x, 300, x + 1, 336, "gold", 8); c.oval(x + .5, 334, 3, 3, "gold", 8); c.rect(x - 5, 338, x + 6, 352, "gold", 5); [c.rect(x + q, 340, x + q + 2, 351, "amber", 9) for q in (-3, 2)]; c.rect(x - 5, 338, x - 4, 352, "gold", 8); molding(c, x - 5, x + 6, 336, ((2, 8.4, 1),), "gold", cast=0)
    dome(c, x, 350, 432, 36)
    # 鼓座：一圈小柱子，中间亮着
    c.rect(x - 38, 432, x + 39, 452, "gold", 3); [c.rect(x - 34 + i * 9, 436, x - 29 + i * 9, 451, "amber", 6.6) for i in range(8)]; [c.rect(x - 38 + i * 9, 434, x - 35 + i * 9, 452, "gold", 7 - i * .3) for i in range(9)]; cornice(c, x, 38, 429); [urn(c, x + s * 42, 452, .6, "gold", 5.6) for s in (-1, 1)]
    tier(c, x, 46, 456, 536, 5, 9, 26, 31, 4.4, .5); cornice(c, x, 46, 450, 6)
    for s in (-1, 1): q = x + s * 53; c.rect(q - 7, 512, q + 8, 542, "gold", 4.8 - s * .6); c.rect(q - 7, 512, q - 5, 542, "gold", 7.6 - s * .6); c.rect(q - 2, 520, q + 3, 540, "gold", 2.4); molding(c, q - 7, q + 8, 508, ((2, 8.4, 1), (2, 5.4, 0)), "gold", cast=0)
    for k, (a, b) in enumerate(((540, 634), (642, 738), (746, 846))): tier(c, x, 60, a, b, 6, 10, 24, 41 + k, 4.4, (.35, .42, .5)[k]); cornice(c, x, 60, a - 7, 7)
    for s in (-1, 1): banner(c, x + s * 46 - 6, 654, 728, 12, "wine", 4)
    c.rect(x - 86, 846, x + 87, 853, "gold", 3); base(c, x, BASE); molding(c, x - 64, x + 65, 844, ((3, 7, 3), (2, 5, 1), (3, 6, 0)), "gold", cast=3)
    for s in (-1, 1): molding(c, x - 85 if s < 0 else x + 65, x - 65 if s < 0 else x + 86, 850, ((2, 7.6, 2), (3, 5, 0)), "gold", cast=2)
    c.rect(0, BASE, TW, TH, "stone", 2)
    return c
