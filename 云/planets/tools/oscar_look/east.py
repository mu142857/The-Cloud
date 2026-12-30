"""东头，和下面那层。
广场东口：买报的地方。一间小铜亭，别的让给天。
金街：交易所门口，全城最忙的一段。先看六根大柱子当中那块行情板。
金廊：在楼上吃饭、买画，低头看别人忙。先看餐厅那一长条亮玻璃。
金檐：餐厅的屋顶，一只玻璃天窗从底下透光。安静。
交易所顶：一头铜牛，对着金楼。
会员厅：只让会员进的门。先看绒绳后面那两扇金门，四周是暗墙。
办公廊：四扇毛玻璃门，亮着一扇。
天台：经理的躺椅，正对金楼。
没灯的楼：城到这里为止，满墙黑窗，只亮着一扇。
金库：全城的钱都在这间。先看墙上那个大圆洞，门滚在一边。
后勤：上工的人走的门。先看食堂冒着热气的长台。
天桥：定调三的玻璃连廊，从望楼一路走到交易所顶。先看玻璃外面的金楼。"""
import math, numpy as np
from .kit import K, rng, M
from .parts import *
from . import parts as PA
from .fx import note
from . import goods, mason as MA
from .ground import *
from .west import ladder, cage, room_door, bench, table
from .scenes import crowd, low_city
from oscar_mall import layout as L
def within(c, a, f):
    """只画在 a 里面"""
    t = K(c.w, c.h); f(t); t.m[~a] = 0; c.over(t)
def coin(c, x, y, r, w=1.0):
    """一枚大金币，正中一朵云；w：转到哪儿了（1 正面，0 只剩一条边）"""
    k = max(2, r * w); c.oval(x + 1.5, y, k + 1.5, r, "gold", 3); c.oval(x, y, k, r, "gold", 7.4); a = c.disc(x, y, k, r); u = (xx - x) / k + (yy - y) / r; c.shade(a & (u < -.6), 1.8); c.shade(a & (u > .7), -1.6); c.oval(x, y, k * .8, r * .8, "gold", 5); b = c.disc(x, y, k * .8, r * .8); c.shade(b & (u > -.2) & (u < .15), 1.4)
    for p, q, s in ((-.3, .08, .24), (.02, -.12, .32), (.34, .08, .22)): c.oval(x + p * k, y + q * r, k * s, r * s, "gold", 9)
    c.rect(x - k * .5, y + r * .1, x + k * .52, y + r * .3, "gold", 9)
def stacks(c, x0, x1, y, seed=0, hi=16):
    r = rng(seed, 9); x = x0
    while x < x1 - 7:
        h = int(r.integers(4, hi)); c.rect(x, y - h, x + 7, y, "gold", 6); c.rect(x, y - h, x + 2, y, "gold", 8.4); c.rect(x + 5, y - h, x + 7, y, "gold", 4); [c.rect(x, y - q, x + 7, y - q + 1, "gold", 4.6) for q in range(3, h, 3)]; c.rect(x, y - h, x + 7, y - h + 1, "gold", 10); x += 8 + int(r.choice([0, 0, 3]))
def kiosk(c, x, y):
    """报亭：八角小铜亭，尖顶，窗口摊着报纸"""
    c.shade(c.box(x - 26, y - 6, x + 34, y), -1); c.rect(x - 24, y - 26, x + 25, y - 3, "wine", 4); [c.rect(x - 24 + i * 12, y - 23, x - 14 + i * 12, y - 4, "wine", 2.8) or c.rect(x - 24 + i * 12, y - 5, x - 14 + i * 12, y - 4, "wine", 6) for i in range(4)]; c.rect(x - 24, y - 26, x - 22, y, "wine", 6.4); c.rect(x + 21, y - 26, x + 25, y, "wine", 2.4)
    a = c.box(x - 22, y - 66, x + 23, y - 28); c.put(a, "amber", 6 + np.floor((yy - y + 66) / 10) * .5); within(c, a, lambda t: crowd(t, [("鼹2", x + 4, y - 4, 0, -1, "l", .5)])); c.rect(x - 22, y - 48, x - 8, y - 46, "wood", 6); [c.poly([(x - 21 + i * 5, y - 48), (x - 21 + i * 5, y - 57), (x - 17 + i * 5, y - 57), (x - 17 + i * 5, y - 48)], ("cloth", "wine", "stone")[i], 8.4 - i) for i in range(3)]
    for q in (-24, 21): c.rect(x + q, y - 68, x + q + 3, y - 26, "copper", 5.6 - (q > 0)); c.rect(x + q, y - 68, x + q + 1, y - 26, "copper", 8.6 - (q > 0))
    c.rect(x - 27, y - 30, x + 28, y - 26, "copper", 6); c.rect(x - 27, y - 30, x + 28, y - 29, "copper", 9); [(c.poly([(x - 22 + i * 13, y - 30), (x - 20 + i * 13, y - 36), (x - 10 + i * 13, y - 36), (x - 11 + i * 13, y - 30)], "cloth", 9 - i * .6), c.rect(x - 19 + i * 13, y - 34, x - 13 + i * 13, y - 33, "cloth", 4)) for i in range(3)]
    n = 7
    for i in range(n): w = 62 / n; q = x - 31 + i * w; m, l = ("wine", 5) if i % 2 == 0 else ("cloth", 8.6); c.poly([(x - 22 + i * 45 / n, y - 78), (x - 22 + (i + 1) * 45 / n, y - 78), (q + w, y - 66), (q + w, y - 62), (q + w / 2, y - 59), (q, y - 62), (q, y - 66)], m, l - i * .15)
    c.poly([(x - 23, y - 78), (x + 24, y - 78), (x + 12, y - 90), (x + 3, y - 100), (x - 2, y - 100), (x - 11, y - 90)], "copper", 5); c.poly([(x - 23, y - 78), (x - 8, y - 78), (x - 2, y - 100), (x - 11, y - 90)], "copper", 7.4); c.poly([(x + 8, y - 78), (x + 24, y - 78), (x + 12, y - 90), (x + 3, y - 100)], "copper", 3.6); c.rect(x - 24, y - 79, x + 25, y - 77, "copper", 8.6); c.rect(x, y - 107, x + 1, y - 100, "gold", 8); c.oval(x + .5, y - 108, 2.4, 2.4, "gold", 9)
    c.rect(x - 27, y - 4, x + 28, y, "stone", 4.6); c.rect(x - 27, y - 4, x + 28, y - 3, "stone", 7.4); c.rect(x + 23, y - 3, x + 28, y, "stone", 3); c.rect(x - 24, y - 6, x + 25, y - 4, "wine", 1.6)      # 石脚：亭子坐在上头，不直接杵在地上
def board(c, x0, y0, x1, y1, cols=2, seed=0):
    """行情板：深酒红底，一行一行的名字和涨跌。字用真字，数字用真数字"""
    frame(c, x0 - 3, y0 - 3, x1 + 3, y1 + 3, 3, "copper", 5.4); c.put(c.box(x0, y0, x1, y1), "wine", 1.2 + np.floor((yy - y0) / 14 % 2) * .3); N = ("卡卡币", "金", "云", "木", "石", "茶", "表", "铜"); V = ("+12", "-3", "+5", "-8", "+1", "+7", "-2", "+9"); w = (x1 - x0) // cols; k = 0
    for i in range(cols):
        for y in range(y0 + 2, y1 - 11, 14): v = V[(k + seed) % 8]; text(c, N[(k + seed) % 8], x0 + i * w + w // 3, y, "gold", 7, 12, 0); text(c, v, x0 + i * w + w * 4 // 5, y, "amber" if v[0] == "+" else "leaf", 9 if v[0] == "+" else 7, 12, 0); k += 1
def trading(c, x0, x1, y0, y1):
    """交易大厅：里墙一整块行情板，底下乱哄哄举着条子的手"""
    a = c.box(x0, y0, x1, y1); c.put(a, "amber", 3.4 + np.floor((yy - y0) / (y1 - y0) * 5) * .7); W = x1 - x0; r = rng(8)
    for x in range(x0 + 6, x1, 36): c.rect(x, y0, x + 6, y1, "wood", 5); c.rect(x, y0, x + 2, y1, "wood", 7)
    frame(c, x0 + 4, y0 + 5, x1 - 4, y0 + 55, 3, "copper", 5.4); c.rect(x0 + 7, y0 + 8, x1 - 7, y0 + 52, "wine", 1.2); N = (("金", "-3"), ("云", "+5"), ("木", "-8"), ("石", "+1"), ("茶", "+7"), ("表", "-2"), ("铜", "+9"), ("纸", "+4"), ("盐", "-1"), ("布", "+6"), ("灯", "-5"), ("水", "+3"), ("米", "+2"), ("雨", "-9"), ("火", "+8"))
    for i, m in enumerate((3739, 3809, 3880, 3951, 4021)):
        for j in range(3): n, v = N[(i * 3 + j) % 15]; x = m - 3698 + x0; text(c, n, x - 13, y0 + 9 + j * 14, "gold", 7, 12, 0); text(c, v, x + 11, y0 + 9 + j * 14, "amber" if v[0] == "+" else "leaf", 9.4 if v[0] == "+" else 7, 12, 0)
    c.rect(x0, y0 + 62, x1, y0 + 65, "wood", 7); c.rect(x0, y0 + 65, x1, y0 + 68, "wood", 3)
    who = ("羊2", "鹭3", "牛3", "蜥2", "鼹2", "长颈2", "蛤蟆2", "蛾3", "犀2", "蜗牛3", "鸮2"); n = len(who)
    def f(t):
        for i, k in enumerate(who): x = x0 + 12 + i * (W - 20) / (n - 1); crowd(t, [(k, round(x), y1 + 14 + (i * 5) % 9, 0, 1 if i % 3 else -1, "r", .6)])
        for i in range(9): x = x0 + 20 + i * W / 9.4 + r.uniform(-6, 6); y = y1 - 60 - r.uniform(0, 14); t.line([(x, y + 22), (x + 3, y + 8)], "cloth", 5, 3); t.poly([(x - 1, y + 7), (x + 7, y + 9), (x + 9, y - 1), (x + 1, y - 3)], "cloth", 10)
    within(c, a, f)
def exchange(c, X, F, T):
    """交易所的门脸：六根通高的大柱，柱子后头全是玻璃；门上一条走字的行情带（字归 stir.gd）"""
    x0, x1 = X(3690), X(4070); c.rect(x0, T, x1, F, "stone", 2.4); q = (x0 + 8, x1 - 8, T + 34, F - 14); trading(c, *q); c.dim(q[0], q[2], q[1], q[2] + 7, -2)
    for x in range(q[0], q[1], 26): c.rect(x, q[2], x + 1, q[3], "copper", 5)
    c.rect(q[0], q[2] + 58, q[1], q[2] + 60, "copper", 4.4); c.rect(q[0], q[2] + 58, q[1], q[2] + 59, "copper", 7.6); gleam(c, q[0], q[2], q[1], q[3], 12, .6); stone(c, x0, F - 14, x1, F, 4.4, 40, 14, 2, sheen=()); c.rect(x0, F - 15, x1, F - 13, "stone", 8)
    m = X(3880); c.rect(m - 26, F - 66, m + 27, F, "copper", 4); coffer(c, m - 24, m + 25, F - 64, F, 3, 5.4); goods.revolve(c, m - 20, m + 21, F - 58, F)
    for i, x in enumerate((3702, 3776, 3842, 3918, 3984, 4058)): column(c, X(x), T + 26, F, 20, "stone", 5 - (i > 3) * .4, True, "gold", .15)
    c.rect(x0 - 4, T, x1 + 4, T + 26, "stone", 5); molding(c, x0 - 4, x1 + 4, T, ((2, 7.4, 1), (2, 5, 0)), cast=0); frame(c, x0 + 4, T + 6, x1 - 4, T + 22, 2, "copper", 5.4); c.rect(x0 + 6, T + 8, x1 - 6, T + 20, "wine", 1); note("ticker", x0 + 6, T + 8, x1 - x0 - 12); c.rect(x0 - 4, T + 24, x1 + 4, T + 26, "gold", 7)
def coinshop(c, X, F, T):
    """卡卡币行：橱窗里一枚立着的大币，两边码着小的"""
    a, b = X(3398), X(3518); q = shopbox(c, a, b, T + 34, F, 5.2, 18); k = c.box(q[0], q[2], q[1], q[3]); c.put(k, "wine", 2.6); [c.shade(k & (((xx - q[0]) % 14) < w), d) for w, d in ((5, 1.1), (2, .9))]; c.shade(k & (np.hypot((cells(xx, q[0], 14) - (a + b) / 2) / 42, (cells(yy, q[2], 12) - q[2] - 38) / 40) < 1), 1.4)
    c.rect(q[0], q[3] - 9, q[1], q[3], "wood", 4.6); c.rect(q[0], q[3] - 9, q[1], q[3] - 7, "gold", 8); m = (a + b) // 2; c.poly([(m - 10, q[3] - 9), (m + 11, q[3] - 9), (m + 5, q[3] - 17), (m - 4, q[3] - 17)], "copper", 6); c.rect(m - 1, q[3] - 24, m + 2, q[3] - 16, "copper", 7); note("coin", m, q[3] - 45, 23)
    stacks(c, q[0] + 4, m - 18, q[3] - 9, 1); stacks(c, m + 20, q[1] - 2, q[3] - 9, 4, 22); gleam(c, q[0], q[2], q[1], q[3], 5, .8); goods.valance(c, q[0], q[1], q[2], 8, 5); fascia(c, a - 4, b + 4, T + 8, 21, "卡卡币", "wine")
def bathwater(c, X, F, T):
    """洗澡水专柜：一整面暗墙，只开一只小金窗，绒布台子上一瓶自来水，灯打得像一颗钻石"""
    m = X(4124); frame(c, m - 21, F - 92, m + 22, F - 38, 4, "gold", 5.6); a = c.box(m - 17, F - 88, m + 18, F - 42); c.put(a, "wine", 1.4); c.put(a & c.area([(m - 4, F - 88), (m + 5, F - 88), (m + 15, F - 50), (m - 14, F - 50)]), "wine", 3.6); c.put(a & c.area([(m - 1, F - 88), (m + 2, F - 88), (m + 9, F - 50), (m - 8, F - 50)]), "wine", 5.4)
    c.poly([(m - 13, F - 42), (m - 11, F - 50), (m + 12, F - 50), (m + 14, F - 42)], "cloth", 8); c.poly([(m - 13, F - 42), (m - 11, F - 50), (m - 2, F - 50), (m - 3, F - 42)], "cloth", 10)
    b = c.area([(m - 8, F - 51), (m - 9, F - 62), (m - 3, F - 67), (m - 3, F - 72), (m + 4, F - 72), (m + 4, F - 67), (m + 10, F - 62), (m + 9, F - 51)]); c.put(b, "glass", 7.4 - (xx - m) * .16); c.shade(b & (yy < F - 63), 1.6); c.shade(b & (xx < m - 5), 2.4); c.rect(m - 8, F - 63, m + 9, F - 62, "glass", 11); c.rect(m - 3, F - 77, m + 4, F - 72, "wood", 6.4); c.rect(m - 3, F - 77, m, F - 72, "wood", 9)
    c.rect(m - 6, F - 60, m + 7, F - 53, "cloth", 10); c.rect(m - 6, F - 54, m + 7, F - 53, "gold", 7); c.poly([(m, F - 60), (m + 3, F - 57), (m, F - 54), (m - 3, F - 57)], "gold", 6); note("glint", m - 6, F - 65); fascia(c, X(4092), X(4204), T + 10, 20, "洗澡水", "wood"); door2(c, X(4160), X(4192), F - 98, F, 3.8, "wood"); wash(c, m, F - 98, 18, 34, 1, T)
def gold_street():
    """x 2980–4340，y 1060–1500。广场东 130，金廊的地 110，金街 290"""
    ox, oy = 2980, 1060; c = room(1360, 440); X = lambda v: v - ox; P, B, F = 130, 110, 290; T = B + SLAB
    MA.ashlar(c, X(3250), T, X(4226), F, 3.9, "big", 41, (.1, -.5), busy=.4); t = molding(c, X(3252), X(4226), T, ((2, 6.6, 0), (4, 4.6, 0), (2, 6, 0)), cast=6); c.rect(X(3290), F - 9, X(4226), F, "stone", 2.9); c.rect(X(3290), F - 9, X(4226), F - 8, "stone", 6.4)
    # 西头归 viaduct 画
    c.m[c.cut(X(3110), P + 40, X(3250), F)] = 0;
    from . import bays; bays.sidebay(c, X(3322), X(3370), t + 34, F, 9); coinshop(c, X, F, t); bays.loggia(c, X(3560), X(3674), t + 14, F, 63, X(2400), low=17); bench(c, X(3614), F); note("cloth", X(3606), t + 6, 18, F - 58 - t)
    for x in (3308, 3382, 3536): column(c, X(x), t, F, 18, "stone", 4.6, True, "gold", .1)
    exchange(c, X, F, t); bathwater(c, X, F, t); column(c, X(4216), t, F, 18, "stone", 4.4, True, "gold", .1)
    MA.deck(c, X(3130), X(4226), F, 14, 23, low=False, worn=((X(3230), X(3310)),)); from . import plane; plane.neck(c, X(3240), X(3264), F + 17, 3.6, 714, -1); plane.neck(c, X(4216), X(4246), F + 17, 3, 797 + 4216 % 3, 1, X(4226))
    # 广场东口
    MA.deck(c, 0, X(3240), P, 26, 25, worn=((X(3110), X(3150)),)); MA.deck(c, X(3246), X(4226), B, 12, 27, low=False)
    balustrade(c, X(2974), X(2997), P, 25, "stone", 4.4, 9, 200); balustrade(c, X(3047), X(3232), P, 25, "stone", 4.4, 9, 132); kiosk(c, X(3084), P); lamppost(c, X(3180), P, 100); return c, ox, oy
def viaduct():
    """x 2760–3300，y 1180–1600。报亭那段平台底下：左边一孔石桥，右边是交易所往外伸的一截，墙一直落到后勤那层的地。下行的石阶贴着这截墙"""
    ox, oy = 2760, 1180; c = room(540, 420); X = lambda v: v - ox; Y = lambda v: v - oy; from . import plane; yy, xx = PA.yy, PA.xx; T, F, G = Y(1235), Y(1350), Y(1590); l, r = X(2894), X(3096); m = (l + r) / 2
    # 右边那截楼：两层墙，两根墙垛
    MA.ashlar(c, r, T, X(3264), F, 4, "big", 51, (.2, -.5), busy=.45); MA.ashlar(c, r, Y(1374), X(3264), G, 3.6, "old", 52, (.1, -.5), busy=.45); plane.eave(c, r, X(3240), T); from . import plane; plane.eave(c, r, X(3240), Y(1367)); MA.runs(c, X(3130), X(3236), T, 5, 6); t = molding(c, X(3130), X(3264), Y(1384), ((3, 6, 0), (5, 4.2, 0), (2, 5.6, 0)), cast=6); MA.runs(c, X(3132), X(3236), t + 3, 6, 8); c.rect(X(3130), G - 9, X(3240), G, "stone", 2.7); c.rect(X(3130), G - 9, X(3240), G - 8, "stone", 6); MA.damp(c, X(3130), X(3240), G - 9, 14, 7)
    # 桥拱：和穿堂同一种石拱
    from . import plane; a = c.box(l, T, r, Y(1306)); plane.face(c, a); plane.arch(c, l, r, Y(1304), Y(1256), 3.7, 56, X(2400), G); plane.eave(c, l, r, T)
    # 墙垛：左边是广场那头的墙角，中间托着桥和梯头，右边是楼角
    MA.pier(c, X(2866), l, T, G, 4.6, 61, cap=False); MA.pier(c, r, X(3130), T, G, 4.8, 62, cap=False); [plane.impost(c, p, q, Y(1304), 3.4) for p, q in ((X(2866), l), (r - 1, X(3130) + 1))]
    plane.arch(c, X(3146), X(3226), Y(1478), Y(1444), 3.3, 57, X(2400), G, 8, jamb=True); balustrade(c, X(3146), X(3226), G, 22, "stone", 4, 8, 90)
    MA.pier(c, X(3240), X(3264), Y(1192), F, 4.7, 63); plane.corner(c, X(3240), X(3264), Y(1374), G, 3.6, 714, -1); plane.eave(c, X(3240), X(3264), Y(1367)); [plane.eave(c, p, q, Y(1395)) for p, q in ((X(2866), l), (r, X(3130)))]; plane.foot(c, X(3240), X(3264), G, 3.6)
    lamppost(c, X(3204), G, 88)
    c.m[F:Y(1374), X(3130):] = 0; return c, ox, oy
def stairs_east():
    """东头几段石梯，压在别的上面"""
    ox, oy = 2960, 780; c = room(1500, 830); f = lambda a, b, n, l=4.8: flight(c, L.N[a][0] - ox, L.N[a][1] - oy, L.N[b][0] - ox, L.N[b][1] - oy, n, l)
    MA.stairs(c, 3290 - ox, 1350 - oy, 3130 - ox, 1190 - oy, 16, 1350 - oy, 4.6, 3); from . import plane; plane.arch(c, 3148 - ox, 3192 - ox, 1316 - oy, 1294 - oy, 3.3, 58, 2400 - ox, 1350 - oy, 8, jamb=True); balustrade(c, 3148 - ox, 3192 - ox, 1350 - oy, 20, "stone", 4, 8, 60); MA.stairs(c, 3230 - ox, 1190 - oy, 3262 - ox, 1170 - oy, 2, 1190 - oy, 4.7, 4, foot=False); f("会员街西", "金街东", 11); f("办公廊西", "金廊东", 7); MA.iron(c, 3290 - ox, 1170 - oy, 3440 - ox, 985 - oy, 25, hold=((3368 - ox, 1170 - oy),)); f("外梯脚", "楼顶东", 26); f("卸货东", "卸货梯口", 15); return c, ox, oy
def restaurant(c, x0, x1, y0, y1):
    """餐厅：一长条亮玻璃，白桌布，三桌人；棕榈挡住一角"""
    coffer(c, x0, x1, y0, y1, 6, 5.8); W = x1 - x0; [chandelier(c, round(x0 + W * q), y0 + 12, 26, 2) for q in (.2, .52, .84)]
    def f(t):
        for i, (a, b, q) in enumerate((("河马2", "蜥", .16), ("兔2", "牛2", .47), ("蛤蟆2", "鹭2", .79))): x = round(x0 + W * q); crowd(t, [(a, x - 20, y1 + 16, 0, 1, "r", .5), (b, x + 20, y1 + 16, 0, -1, "l", .5)]); t.poly([(x - 17, y1 - 20), (x + 18, y1 - 20), (x + 15, y1 - 2), (x + 6, y1 - 6), (x - 4, y1), (x - 14, y1 - 3)], "cloth", 8); t.poly([(x - 17, y1 - 20), (x - 6, y1 - 20), (x - 8, y1 - 2), (x - 14, y1 - 3)], "cloth", 10); t.rect(x - 18, y1 - 21, x + 19, y1 - 19, "cloth", 10.4); t.rect(x, y1 - 31, x + 1, y1 - 21, "gold", 7); t.poly([(x - 5, y1 - 29), (x + 6, y1 - 29), (x + 3, y1 - 35), (x - 2, y1 - 35)], "amber", 10)
        crowd(t, [("兔3", round(x0 + W * .64), y1 + 8, 0, 1, "l", .5)])
    within(c, c.box(x0, y0, x1, y1), f)
def auction(c, a, x0, x1, y0, y1, seed):
    """拍卖行：台上一幅画，台下一排后脑勺，举着号牌"""
    def f(t):
        coffer(t, x0, x1, y0, y1, 3, 5.4); m = (x0 + x1) // 2; t.poly([(m - 40, y0), (m + 41, y0), (m + 64, y1 - 30), (m - 63, y1 - 30)], "amber", 7.4); goods.curtain(t, x0, x0 + 26, y0, y1, 0); goods.curtain(t, x1 - 26, x1, y0, y1, 1); t.rect(x0, y1 - 30, x1, y1, "wood", 4); t.rect(x0, y1 - 30, x1, y1 - 28, "gold", 7); goods.picture(t, m - 40, y1 - 92, 76, 54, 3); [t.line([(m + q, y1 - 38), (m + q * 1.3, y1)], "wood", 6, 3) for q in (-22, 22)]; crowd(t, [("鹭", m + 74, y1 - 26, 0, -1, "l", .5)]); t.rect(m + 54, y1 - 52, m + 70, y1 - 28, "wood", 5.4); t.rect(m + 52, y1 - 54, m + 72, y1 - 51, "wood", 8)
        # 号牌：柄一直伸到观众身后，牌的圆心压在柄上
        for x, y in ((m - 44, y1 - 62), (m + 34, y1 - 66)): t.rect(x, y, x + 2, y1, "wood", 4); t.rect(x, y, x + 1, y1, "wood", 6); t.oval(x + .5, y - 4, 6, 6, "cloth", 9.6)
        for i, k in enumerate(("牛3", "兔", "蛤蟆", "长颈", "鸮", "河马", "羊3")): x = x0 + 20 + i * (x1 - x0 - 40) / 6; crowd(t, [(k, round(x), y1 + (44, 42, 24, 64, 26, 36, 42)[i], 0, 1 if i < 4 else -1, "l", .2)])
    within(c, a, f)
def bronze_bull(c, x, y, s=1.0):
    """交易所顶上的铜牛：低着头，前蹄刨地，尾巴甩起来。光从左上来：背和肩亮，肚子和里侧两条腿沉下去。
    腿有大腿、膝、细小腿和分开的蹄，不是四根板子"""
    P = lambda q: [(x + a * s, y - b * s) for a, b in q]; p = lambda l, *q, m="copper": c.poly(P(q), m, l)
    # 里侧两条腿：一条撑着，一条抬起来刨地
    p(2.4, (-50, 42), (-34, 42), (-30, 30), (-36, 21), (-37, 9), (-34, 0), (-44, 0), (-44, 10), (-46, 20), (-44, 27)); p(3.4, (-46, 38), (-40, 36), (-41, 22), (-41, 8), (-44, 8), (-46, 20), (-44, 27))
    p(2.8, (24, 42), (44, 40), (50, 29), (63, 24), (62, 15), (58, 7), (51, 10), (54, 18), (42, 20), (30, 26)); p(4.4, (30, 40), (44, 38), (50, 29), (63, 24), (62, 21), (48, 25), (38, 30)); p(1.4, (58, 7), (51, 10), (52, 14), (60, 12))
    # 身子：先整块，再把背、肩、腰、肋、肚子一面面压出来
    p(4.4, (-64, 44), (-62, 58), (-54, 66), (-42, 70), (-24, 67), (-8, 66), (6, 74), (20, 79), (34, 76), (46, 66), (50, 50), (44, 38), (30, 29), (12, 27), (-12, 31), (-34, 33), (-52, 32), (-60, 36))
    p(7.4, (-62, 58), (-54, 66), (-42, 70), (-24, 67), (-8, 66), (6, 74), (20, 79), (34, 76), (26, 73), (12, 69), (0, 62), (-14, 61), (-32, 64), (-48, 62)); p(9, (-52, 66), (-42, 70), (-28, 68), (-36, 66)); p(9, (6, 74), (20, 79), (32, 76.5), (18, 75))
    p(5.8, (-58, 58), (-46, 62), (-32, 63), (-30, 52), (-40, 42), (-54, 42), (-61, 48)); p(3.4, (-32, 63), (-26, 62), (-24, 48), (-34, 36), (-46, 36), (-40, 42), (-30, 52))
    p(5.4, (-22, 60), (-6, 60), (-4, 48), (-12, 42), (-20, 48)); p(3.6, (-20, 46), (-12, 41), (-4, 47), (6, 40), (0, 36), (-18, 38))
    p(6.2, (0, 61), (12, 68), (24, 70), (28, 58), (20, 44), (8, 42), (2, 50)); p(7.8, (4, 60), (13, 66), (22, 67), (20, 60), (10, 54)); p(3.6, (24, 70), (32, 70), (38, 56), (34, 42), (22, 36), (8, 42), (20, 44), (28, 58))
    p(2.4, (-52, 32), (-34, 33), (-12, 31), (12, 27), (30, 29), (40, 35), (28, 36), (8, 34), (-14, 37), (-36, 38), (-54, 37)); p(1.8, (-30, 33), (-22, 32), (-24, 27))
    # 脖子底下垂着的皮、低下去的头
    p(3.4, (34, 62), (48, 60), (58, 40), (54, 28), (46, 30), (38, 38)); p(4.6, (38, 62), (50, 58), (56, 44), (50, 40), (42, 48)); p(2.4, (54, 28), (46, 30), (42, 35), (50, 36))
    p(5, (42, 68), (54, 65), (64, 54), (74, 38), (76, 31), (71, 26), (62, 27), (54, 36), (46, 48)); p(7.8, (44, 68), (54, 65), (64, 54), (74, 38), (70, 38), (60, 50), (50, 58)); p(3.2, (46, 48), (54, 36), (62, 27), (64, 32), (58, 42), (52, 50)); p(6, (66, 36), (74, 38), (76, 31), (71, 26), (64, 28)); p(2, (71, 33), (75, 33), (74, 29), (70, 29)); p(2.2, (62, 27), (71, 26), (68, 29), (63, 30))
    p(6.8, (40, 66), (50, 65), (44, 58), (34, 57)); p(3, (42, 63), (47, 63), (43, 59), (38, 59)); c.rect(x + 62 * s, y - 47 * s, x + 66 * s, y - 44 * s, "copper", 1.4); c.rect(x + 63 * s, y - 47 * s, x + 65 * s, y - 45 * s, "amber", 10)
    # 角：根粗尖细，往前弯
    p(5.4, (44, 69), (51, 66), (58, 72), (64, 82), (65, 92), (60, 84), (52, 76), m="gold"); p(8.8, (54, 65), (60, 60), (70, 63), (80, 72), (84, 84), (77, 76), (68, 70), (58, 69), m="gold"); p(5.6, (57, 62.5), (60, 60), (70, 63), (80, 72), (82, 78), (70, 67), m="gold"); p(10.4, (80, 78), (84, 84), (82, 76), m="gold")
    # 外侧两条腿
    p(5, (-62, 50), (-44, 48), (-42, 36), (-48, 25), (-49, 12), (-46, 5), (-58, 5), (-57, 13), (-58, 24), (-63, 34)); p(7.4, (-62, 50), (-52, 50), (-54, 36), (-54, 24), (-54.5, 6), (-58, 5), (-57, 13), (-58, 24), (-63, 34)); p(3.2, (-44, 46), (-42, 36), (-48, 25), (-49, 12), (-47, 6), (-50, 6), (-51.5, 14), (-51, 26), (-47, 36)); p(8.6, (-58, 26), (-54, 25), (-54, 21), (-57.5, 20))
    p(5, (4, 40), (24, 42), (22, 28), (18.5, 20), (17.5, 10), (20, 5), (8, 5), (9.5, 12), (9, 20), (5, 28)); p(7.4, (4, 40), (14, 42), (13, 28), (12.5, 20), (12, 6), (8, 5), (9.5, 12), (9, 20), (5, 28)); p(3.2, (24, 42), (22, 28), (18.5, 20), (17.5, 10), (19, 6), (15, 6), (15, 20), (17, 30)); p(8.6, (9, 22), (13, 23), (13, 17), (9.4, 17))
    for q in (-58.5, 7.5): p(2, (q - .5, 0), (q + 13, 0), (q + 12, 5), (q + .5, 5)); p(4.6, (q - .5, 0), (q + 5, 0), (q + 5, 5), (q + .5, 5))
    # 尾巴：一条甩上去的弧，末梢一撮毛
    T = P([(-63, 58), (-70, 60), (-76, 66), (-79, 75), (-77, 84), (-72, 90)]); c.line([(a, b + 1) for a, b in T], "copper", 3.6, 3); c.line(T, "copper", 7, 2); p(5, (-75, 86), (-69, 88), (-60, 98), (-66, 97), (-68, 102), (-73, 96)); p(7.4, (-75, 86), (-72, 87), (-68, 96), (-68, 102), (-73, 96))
def skylight(c, x, y, w, h):
    """餐厅的天窗：一只扁扁的玻璃拱顶，光从底下透上来"""
    a = c.disc(x + .5, y, w, h) & (yy < y); u = (xx - x) / w; c.put(a, "amber", 5.4 + np.floor((yy - y + h) / h * 4) * .9 - (u > .4) * 1); [c.put(a & (np.abs(u - k * np.sqrt(np.clip(1 - ((y - yy) / h) ** 2, 0, 1))) < .014), "copper", 5) for k in (-.8, -.5, -.2, .1, .4, .7)]; b = a & (np.abs((y - yy) / h - .55) < .04); c.put(b, "copper", 6); e = a & ~np.roll(a, 1, 0); c.put(e, "copper", 8.6); c.rect(x - w - 4, y - 5, x + w + 5, y, "stone", 5.4); c.rect(x - w - 4, y - 5, x + w + 5, y - 4, "stone", 9); c.rect(x - 1, y - h - 9, x + 2, y - h, "gold", 8); c.oval(x + .5, y - h - 11, 2.6, 2.6, "gold", 9)
def gallery():
    """x 3240–4240，y 640–1192。金廊 530，金檐 345，交易所顶 160"""
    ox, oy = 3240, 640; c = room(1000, 552); X = lambda v: v - ox; B, E, R = 530, 345, 160; from . import plane
    # 交易所的上半身：大弧窗两扇、当中一段静墙
    MA.ashlar(c, X(3626), R + SLAB, X(4156), B, 4.0, "big", 51, (.2, -.5), busy=.4); t = molding(c, X(3618), X(4164), R + SLAB, ((3, 7.4, 5), (4, 5, 2), (3, 6.4, 0)), cast=7); dentil(c, X(3622), X(4160), t, "stone", 5.4, 6, 4, 5); c.shade(c.box(X(4151), t, X(4156), B), -1.3); c.shade(c.box(X(4150), t, X(4151), B), 1.6); c.shade(c.box(X(3660), E + SLAB + 6, X(3668), B) & (xx - X(3660) < 5 + plane.zig(77, 2, 5, 11, c.h)[:, None]), -.8)
    # 12-30：空墙换成一排亮着的高窗，正中留给钟
    from . import plane; [plane.tall(c, X(p), X(q), t + 24, B - 194, i, d, w) for i, (p, q, d, w) in enumerate(((3724, 3772, .5, ()), (3796, 3860, .1, (("牛2", -14, 1), ("鹭2", 16, -1))), (3980, 4044, .1, (("羊2", 10, -1),)), (4064, 4128, .7, ())))]
    for x in (3784, 3872, 3968, 4054, 4140): pilaster(c, X(x) - 5, t + 8, B - 182, 10, "stone", 4.6)
    dial(c, X(3920), t + 66, 34, 10, 9); wall(c, 0, 0, 1, 1)
    bigwin(c, X(3812), X(4050), B - 140, B - 6, 46, 7, auction); fascia(c, X(3850), X(4012), B - 176, 20, "拍卖行", "wine"); from . import bays; bays.store(c, X(4076), X(4138), B - 128, B - 10, 6); molding(c, X(3770), X(4156), B - 182, ((2, 7, 2), (4, 4.8, 0)), cast=4); left = X(3780)
    # 餐厅：金檐底下整条玻璃
    MA.ashlar(c, X(3416), E + SLAB, X(3774), B, 3.9, "big", 53, (.2, -.4), busy=.4); c.rect(X(3416), E + SLAB, X(3420), B, "stone", 7); q = (X(3452), X(3748), E + 62, B - 12); frame(c, q[0] - 4, q[2] - 4, q[1] + 4, q[3] + 4, 4, "copper", 5.2); restaurant(c, *q)
    for i in range(1, 6): x = q[0] + (q[1] - q[0]) * i // 6; c.rect(x, q[2], x + 2, q[3], "copper", 4.4); c.rect(x, q[2], x + 1, q[3], "copper", 7.6)
    gleam(c, q[0], q[2], q[1], q[3], 21, .8); goods.valance(c, q[0], q[1], q[2], 9, 14); fascia(c, X(3540), X(3664), E + 34, 20, "餐厅", "wood"); t = molding(c, X(3410), X(3780), E + SLAB, ((2, 7, 2), (4, 4.8, 0)), cast=4)
    c.rect(left, B - 176, left + 2, B, "stone", 5.6); c.shade(c.box(left - 4, B - 176, left, B), -.9)      # 拍卖行那栋的楼角：餐厅的屋面和檐口顶到这儿为止
    for x in (3434, 3764): column(c, X(x), t, B, 18, "stone", 4.6, True, "gold", .1)
    # 屋顶
    MA.deck(c, X(3408), X(3780), E, 12, 31, 4.3, ends=(1, 0), low=False); c.m[c.cut(X(3408), 0, X(3626), E)] = 0; skylight(c, X(3540), E, 56, 30); balustrade(c, X(3486), X(3500), E, 18, "stone", 4.4, 8, 200); balustrade(c, X(3600), X(3626), E, 18, "stone", 4.4, 8, 200); cypress(c, X(3612), E, 52, 10, 41); balustrade(c, X(3722), X(3774), E, 20, "stone", 4.6, 8, 200); ladder(c, X(3700), R - 14, E); c.m[c.cut(X(3692), R - 16, X(3709), R - 1)] = c.m[c.cut(X(3692), R - 16, X(3709), R - 1)]
    slab(c, X(3604), X(4166), R, 33, 4.4); ladder(c, X(3700), R - 14, R + 24)
    balustrade(c, X(3722), X(3868), R, 20, "stone", 4.6, 8, 140); balustrade(c, X(4052), X(4141), R, 20, "stone", 4.6, 8, 200); x = X(3960); stone(c, x - 72, R - 26, x + 73, R, 4.6, 36, 14, 4, sheen=(), vein=.2); molding(c, x - 78, x + 79, R - 32, ((2, 8.4, 3), (3, 5.6, 2), (2, 7, 0)), cast=3); c.rect(x - 72, R - 4, x + 73, R - 2, "gold", 6.6); bronze_bull(c, x, R - 32); lamppost(c, X(3740), R, 92); lamppost(c, X(4100), R, 92)
    c.m[B:] = 0; return c, ox, oy
def club(c, X, F, T):
    """会员厅：两扇金门，绒绳拦着；墙是酒红的绒面，只有门头两盏灯"""
    x0, x1 = X(4392), X(4564); a = c.box(x0, T, x1, F); c.put(a, "wine", 2.2); r = rng(66)
    for x in range(x0, x1, 22): c.rect(x, T, x + 9, F, "wine", 2.7); c.rect(x + 20, T, x + 22, F, "wine", 1.2)
    c.rect(x0, F - 40, x1, F, "wood", 3); c.rect(x0, F - 40, x1, F - 38, "gold", 6); [c.rect(x, F - 34, x + 24, F - 6, "wood", 2.2) or c.rect(x, F - 7, x + 24, F - 6, "wood", 5) for x in range(x0 + 5, x1 - 20, 31)]
    m = X(4500); c.rect(m - 34, F - 124, m + 35, F, "gold", 3); c.rect(m - 34, F - 124, m + 35, F - 121, "gold", 9); c.rect(m - 34, F - 124, m - 31, F, "gold", 8); door2(c, m - 25, m + 26, F - 116, F, 5.4, "gold"); shell(c, m, F - 130, 1.6)
    [c.shade(c.box(m + s * 48 + q - 4, F - 96 - h, m + s * 48 + q + 4, F - 42 - abs(q) // 3) & (c.m == M["wine"]), d) for s in (-1,) for q, h, d in ((-20, 6, .5), (-11, 20, 1.2), (0, 30, 2), (9, 22, 1.4), (18, 8, .6))]; candle(c, m - 48, F - 86)      # 门右边只剩十来格就是柱子，那盏壁灯不挂了
    plate(c, X(4420), F - 104, 44, 22, ("会员",), "wood", 2.6)
    for s in (-1, 1): x = m + s * 40; c.rect(x - 1, F - 32, x + 2, F, "gold", 6); c.rect(x - 1, F - 32, x, F, "gold", 9); c.oval(x + .5, F - 34, 3, 3, "gold", 9); c.rect(x - 5, F - 3, x + 6, F, "gold", 6)
    P = [(m - 38 + 78 * u, F - 31 + 14 * 4 * u * (1 - u)) for u in np.linspace(0, 1, 16)]; c.line(P, "wine", 5, 4); c.line([(a, b - 1) for a, b in P], "wine", 8.4)
def offices():
    """x 4200–4800，y 560–1860。天台 485，办公廊 670，会员厅 890，后头的停车口 1030；4664 往东是没灯的楼"""
    ox, oy = 4200, 560; c = room(600, 1300); X = lambda v: v - ox; R, O, F, D = 485, 670, 890, 1030; r = rng(4)
    # 没灯的楼
    wall(c, X(4664), 60, 600, 1300, 2.7, 44, 30, 61, (.2, -.5)); c.rect(X(4664), 60, X(4668), 1300, "stone", 5.4)
    for j, y in enumerate(range(110, 1290, 62)):                             # 窗是凹进去的黑洞，只有窗台接着一点天光；有的拉着帘子，有的映着一角红天
        if j % 5 == 3: molding(c, X(4664), 600, y - 22, ((2, 4.6, 2), (3, 3.2, 0)), cast=4); continue
        for i, x in enumerate((4686, 4726, 4766)):
            on = (i, j) == (1, 5); z = r.random(); x0, x1 = X(x), X(x) + 20; c.rect(x0 - 3, y - 37, x1 + 3, y, "stone", 3.7); c.rect(x0 - 3, y - 37, x1 + 3, y - 36, "stone", 4.6); g = c.box(x0, y - 33, x1, y); c.put(g, "amber" if on else "glass", 7 if on else 1.3 + np.floor((yy - y + 33) / 12) * .5); c.rect(x0, y - 33, x1, y - 30, "stone", .4 if not on else 2); c.rect(x1 - 2, y - 33, x1, y, "stone", 4.4); c.rect(x0 - 3, y, x1 + 3, y + 2, "stone", 5); c.rect(x0 - 3, y + 2, x1 + 3, y + 4, "stone", 1.6)
            if on: c.shade(g & (yy < y - 20), 1.4); c.rect(x0 + 9, y - 30, x0 + 11, y, "wood", 3); c.rect(x0, y - 18, x1 - 2, y - 17, "wood", 3); continue
            if z < .3: h = y - 33 + int(r.uniform(12, 26)); c.rect(x0, y - 30, x1 - 2, h, "stone", 2.2); c.rect(x0, h - 2, x1 - 2, h, "stone", 3)
            elif z < .55: c.poly([(x0, y - 30), (x0 + 5, y - 30), (x0 + 3, y - 12), (x0 + 4, y), (x0, y)], "wine", 1.8); c.poly([(x1 - 2, y - 30), (x1 - 7, y - 30), (x1 - 5, y - 12), (x1 - 6, y), (x1 - 2, y)], "wine", 1.4)
            elif z < .75: c.shade(g & ((xx - x0) + (yy - y) * .7 > -6) & ((xx - x0) + (yy - y) * .7 < 3), 1.6)
            c.rect(x0 + 9, y - 30, x0 + 10, y, "stone", 1.8)
    molding(c, X(4658), 600, 50, ((3, 5.6, 5), (4, 3.6, 2), (3, 4.6, 0)), cast=6)
    # 办公廊
    wall(c, X(4340), R + SLAB, X(4664), O, 3.9, 46, 28, 63, (.1, -.4)); t = molding(c, X(4336), X(4664), R + SLAB, ((2, 6.8, 1), (4, 4.6, 0)), cast=5); c.rect(X(4340), t, X(4344), O, "stone", 7); c.rect(X(4344), O - 34, X(4570), O, "wood", 3.6); c.rect(X(4344), O - 34, X(4570), O - 32, "wood", 7.4); c.rect(X(4344), O - 3, X(4570), O, "wood", 2)
    for i, (x, n) in enumerate(((4376, "一"), (4430, "二"), (4484, "三"), (4538, "四"))):
        on = i == 2; q = X(x); c.rect(q - 21, O - 98, q + 22, O, "wood", 5); c.rect(q - 21, O - 98, q + 22, O - 96, "wood", 8); c.rect(q - 21, O - 98, q - 19, O, "wood", 7); g = c.box(q - 15, O - 92, q + 16, O - 34); c.put(g, "amber" if on else "glass", (6.4 if on else 2.6) + np.floor((yy - O + 92) / 58 * 4) * (.6 if on else .4)); c.rect(q - 15, O - 30, q + 16, O - 3, "wood", 3.4); c.rect(q - 15, O - 4, q + 16, O - 3, "wood", 6.6)
        if on: within(c, g, lambda s: (crowd(s, [("牛2", q + 4, O - 8, 0, -1, "l", .5)]), setattr(s, "m", np.where(s.m > 0, M["copper"], 0)), setattr(s, "l", np.full_like(s.l, 4.2))))
        text(c, n, q, O - 86, "gold", 8.6 if not on else 3, 12, 0); gleam(c, q - 15, O - 92, q + 16, O - 34, x, .9); c.oval(q + 11, O - 26, 2, 2, "gold", 9)
    [(wash(c, X(x), O - 118, 15, 26, 1.4, t), drop(c, X(x), t, 8)) for x in (4404, 4512)]
    # 会员厅
    wall(c, X(4340), O + SLAB, X(4664), F, 3.7, 50, 32, 65, (.1, -.4)); t = molding(c, X(4336), X(4664), O + SLAB, ((2, 6.8, 1), (4, 4.6, 0), (2, 6, 0)), cast=6); c.rect(X(4340), t, X(4344), F, "stone", 7); club(c, X, F, t + 4)
    for x in (4384, 4555): column(c, X(x), t, F, 18, "stone", 4.4, True, "gold", .1)
    # 电梯井
    x = X(4600); cage(c, x, O + SLAB, F, 27, False); cage(c, x, R + SLAB, O, 27, False); cage(c, x, R - 88, R, 27, False); c.rect(x - 34, R - 98, x + 35, R - 86, "stone", 4.6); molding(c, x - 36, x + 37, R - 102, ((2, 8.4, 2), (3, 5.4, 0)), cast=3); c.poly([(x - 34, R - 102), (x + 35, R - 102), (x + 20, R - 118), (x - 19, R - 118)], "copper", 4.6); c.poly([(x - 34, R - 102), (x - 8, R - 102), (x - 8, R - 118), (x - 19, R - 118)], "copper", 7)
    # 天台：一把躺椅对着金楼
    slab(c, X(4330), X(4664), R, 41, 4.3); slab(c, X(4308), X(4664), O, 43, 4.2); from . import plane; plane.console(c, X(4340), X(4311), O + 22, 28);      # 台阶的铜底座踩在多伸出来的这截楼板上，底下牛腿托着
    balustrade(c, X(4366), X(4556), R, 18, "stone", 4.4, 8, 94); lounger(c, X(4462), R); cypress(c, X(4540), R, 56, 10, 51); topiary(c, X(4388), R, 34, .7)
    # 会员厅脚下
    wall(c, X(4240), F + SLAB, X(4664), D, 3.4, 54, 32, 67, (0, -.4)); slab(c, X(4330), X(4664), F, 45, 4.2, 14); return c, ox, oy
def lounger(c, x, y):
    c.line([(x + 22, y - 6), (x - 8, y - 8), (x - 24, y - 26)], "wine", 6, 4); c.line([(x + 22, y - 8), (x - 8, y - 10), (x - 25, y - 28)], "wine", 8.6); [c.line([(x + a, y - 5), (x + b, y)], "copper", 6, 2) for a, b in ((16, 20), (-8, -12), (-8, -3))]; c.rect(x + 34, y - 14, x + 46, y - 12, "copper", 7); c.rect(x + 39, y - 12, x + 41, y, "copper", 5); c.poly([(x + 37, y - 14), (x + 38, y - 20), (x + 43, y - 20), (x + 42, y - 14)], "glass", 9)
def bars_gold(c, x, y, n, w=16, h=7):
    """一堆码成塔的金条"""
    for j in range(n):
        for i in range(n - j): q = x + (i - (n - j) / 2) * (w + 1); b = y - j * (h + 1); l = 7.4 - i * .5 - (n - j) * .1; c.poly([(q, b), (q + 2, b - h), (q + w - 2, b - h), (q + w, b)], "gold", l - 1.4); c.rect(q + 2, b - h, q + w - 2, b - h + 2, "gold", l + 2.4); c.poly([(q, b), (q + 2, b - h), (q + 4, b - h), (q + 3, b)], "gold", l + .6)
def vault_hall():
    """x 1500–2860，y 1380–1860。来路 210，金库 250。顶只到梁，灯少"""
    ox, oy = 1500, 1380; c = room(1360, 480); X = lambda v: v - ox; F, S = 250, 210
    wall(c, 0, S + 14, 310, 480, 3.0, 54, 34, 71, (0, -.5)); MA.ashlar(c, X(1810), 0, X(2850), F, 3.6, "old", 73, (.1, .3), busy=.35); MA.ashlar(c, X(1810), F + 16, 1360, 480, 2.8, "big", 75, (0, -.5), busy=.25)
    for y, k in ((22, 7), (52, 5)): molding(c, X(1866), X(2850), y, ((3, 6, k), (6, 4, 2), (2, 5.4, 0)), cast=6)
    c.rect(X(1810), F - 10, X(2850), F, "stone", 2.6); c.rect(X(1810), F - 10, X(2850), F - 9, "stone", 6)
    # 点钞台：一排铜栅后头三个埋头数的
    q = (X(1880), X(2044), F - 104, F - 32); frame(c, q[0] - 4, q[2] - 4, q[1] + 4, q[3] + 4, 4, "copper", 5); a = c.box(q[0], q[2], q[1], q[3]); c.put(a, "amber", 3 + np.floor((yy - q[2]) / 18) * .9); c.rect(q[0], q[2] + 12, q[1], q[2] + 14, "copper", 4)
    for x in (1906, 1962, 2018): c.put(a & c.area([(X(x) - 5, q[2] + 16), (X(x) + 6, q[2] + 16), (X(x) + 26, q[3]), (X(x) - 25, q[3])]), "amber", 7.4); c.poly([(X(x) - 9, q[2] + 17), (X(x) + 10, q[2] + 17), (X(x) + 4, q[2] + 8), (X(x) - 3, q[2] + 8)], "copper", 6); c.rect(X(x) - 6, q[2] + 17, X(x) + 7, q[2] + 19, "amber", 11)
    within(c, a, lambda t: crowd(t, [("鸮", X(1906), F - 12, 0, 1, "l", .5), ("羊2", X(1962), F + 2, 0, -1, "l", .5), ("鼹", X(2018), F - 14, 0, 1, "l", .5)])); c.rect(q[0], q[3] - 8, q[1], q[3], "wood", 4); [stacks(c, X(x), X(x) + 26, q[3] - 8, x, 13) for x in (1884, 1920, 1978, 2026)]; c.m[c.cut(q[1], q[2] + 2, q[1] + 4, q[3])] = M["copper"]; goods.bars(c, q[0], q[1], q[2] + 2, q[3] - 8); goods.counter(c, q[0] - 4, q[1] + 4, F, 30)
    from . import bays; bays.loft(c, q[0], q[1], 76, q[2] - 8, 7); [c.rect(a_, 72, b_, q[2] - 4, "copper", v_) for a_, b_, v_ in ((q[0] - 4, q[0], 5), (q[0] - 4, q[0] - 3, 8), (q[1], q[1] + 4, 4))]; c.rect(q[0] - 4, 72, q[1] + 4, 76, "copper", 5); c.rect(q[0] - 4, 72, q[1] + 4, 73, "copper", 8.4); c.rect(q[0] - 6, q[2] - 8, q[1] + 6, q[2], "copper", 5); c.rect(q[0] - 6, q[2] - 8, q[1] + 6, q[2] - 7, "copper", 8.6); c.rect(q[0] - 6, q[2] - 2, q[1] + 6, q[2], "copper", 2.6)
    bays.alcove(c, X(2092), X(2250), 78, F - 10, 8)
    # 大圆洞：一圈石、一圈铜、一圈齿，里头是金条
    cx, cy, R = X(2330), F - 88, 86; ang = np.arctan2(yy - cy, xx - cx); u = ((xx - cx) + (yy - cy)) / R; d = lambda r: c.disc(cx + .5, cy + .5, r, r); c.shade(np.roll(d(R + 10), (5, 4), (0, 1)) & ~d(R + 10), -1.4)
    c.put(d(R + 10), "stone", 5 - u * 1.1); c.put(d(R + 10) & ~d(R + 8), "stone", 7.6 - u); c.shade(d(R + 9) & ~d(R + 1) & (np.abs((ang * 9 / math.pi) % 1 - .5) < .035), -2); c.put(d(R), "copper", 4.4 - u * 1.2); c.put(d(R) & ~d(R - 2), "copper", 8 - u * 1.4); c.put(d(R - 9), "copper", 2.2); c.put(d(R - 11), "stone", 2.2 + u * 1.2)
    for i in range(16): t = i * math.pi / 8 + .2; c.oval(cx + .5 + math.cos(t) * (R - 5.5), cy + .5 + math.sin(t) * (R - 5.5), 2.4, 2.4, "gold", 7.4 - math.cos(t - .8) * -1.6)
    a = d(R - 17); c.put(d(R - 15), "gold", 7 + u); c.put(a, "amber", 6.8 - np.floor(np.clip(np.hypot(cells(xx, cx, 18) - cx, cells(yy, cy + 12, 9) - cy - 26) / 74, 0, 1.4) * 5) * 1.0)
    def f(t):
        for y in (cy - 34, cy + 2): t.rect(cx - 80, y, cx + 80, y + 3, "wood", 6); t.rect(cx - 80, y + 3, cx + 80, y + 5, "wood", 2)
        for x in (-52, -30, 16, 38): stacks(t, cx + x, cx + x + 17, cy - 34, x + 90, 14)
        for x in (-54, 34): bars_gold(t, cx + x + 10, cy + 2, 3, 12, 6)
        bars_gold(t, cx + 2, cy + 66, 6, 17, 8); t.rect(cx - 80, cy + 60, cx + 80, cy + 90, "wood", 3); bars_gold(t, cx + 2, cy + 60, 5, 18, 8)
    [note("glint", cx + q, cy + w) for q, w in ((2, 22), (-30, 53), (28, 44), (-46, -10), (44, -9), (-14, 38), (10, 30))]; within(c, a, f); c.shade(a & (yy < cy - 44), -1.4); c.poly([(cx - 34, F - 10), (cx + 35, F - 10), (cx + 44, F), (cx - 43, F)], "stone", 6); c.rect(cx - 36, F - 11, cx + 37, F - 9, "gold", 8)
    # 滚到一边的门：一只实心大轮，靠在轨上
    cx, r2 = X(2172), 66; cy = F - r2 - 6; u = ((xx - cx) + (yy - cy)) / r2; d = lambda r: c.disc(cx + .5, cy + .5, r, r); c.shade(np.roll(d(r2), (3, 7), (0, 1)) & ~d(r2), -1.6); c.put(d(r2), "copper", 5 - u * 1.3); c.put(d(r2) & ~d(r2 - 2), "copper", 8.4 - u * 1.5); c.put(d(r2 - 9), "copper", 3); c.put(d(r2 - 10), "stone", 5 - u * 1.2); ang = np.arctan2(yy - cy, xx - cx); s = (xx - cx) - (yy - cy) * .7; c.shade(d(r2 - 10) & (s > -34) & (s < -16), 1.4); c.shade(d(r2 - 10) & (s > -10) & (s < -5), 1); c.put(d(24), "gold", 5.6 - u * 2.4); c.put(d(22), "stone", 3.4)
    for i in range(12): t = i * math.pi / 6; c.oval(cx + .5 + math.cos(t) * (r2 - 5), cy + .5 + math.sin(t) * (r2 - 5), 2, 2, "gold", 7)
    for i in range(6): t = i * math.pi / 3 + .3; c.line([(cx, cy), (cx + math.cos(t) * 30, cy + math.sin(t) * 30)], "gold", 7 - math.cos(t), 3); c.oval(cx + .5 + math.cos(t) * 31, cy + .5 + math.sin(t) * 31, 3, 3, "gold", 9)
    c.oval(cx + .5, cy + .5, 8, 8, "gold", 7); c.oval(cx - 1.5, cy - 1.5, 4, 4, "gold", 10); c.rect(X(2098), F - 7, X(2420), F - 3, "copper", 4); c.rect(X(2098), F - 7, X(2420), F - 6, "copper", 8)
    # 保险箱墙：三开间，压暗，只有梯子那一间照着灯
    for i, x in enumerate((2496, 2590, 2684)): goods.boxes(c, X(x), F - 172, 5, 12, 16, 13, 5 + i); c.dim(X(x) - 3, F - 174, X(x) + 82, F - 14, -.9 if i == 1 else -2)
    for x in (2482, 2580, 2674): pilaster(c, X(x) - 6, 62, F, 12, "stone", 4.2)
    c.rect(X(2484), F - 178, X(2768), F - 175, "copper", 5); c.rect(X(2484), F - 178, X(2768), F - 177, "copper", 8); ladder(c, X(2646), F - 178, F, 6); globe(c, X(2627), F - 166, 5); c.rect(X(2627), 62, X(2628), F - 171, "copper", 5)
    for x in (2070, 2790): column(c, X(x), 62, F, 24, "stone", 4.2, True, "gold", .1)
    # 两头的台阶、地面
    wall(c, X(1752), S, X(1868), F + 16, 3.1, 50, 30, 79, (0, -.4))
    slab(c, 0, X(1764), S, 73, 4.2, 9); slab(c, X(1806), X(2856), F, 75, 4.3, 11)
    for s, p, q in ((1, X(1760), X(1810)), (-1, X(2850), X(2800))): MA.stairs(c, q, F, p, S, 5, F, 4.4, 9 + s)
    c.m[c.cut(0, 0, 306, S)] = 0; return c, ox, oy
def canteen(c, X, F, T):
    """员工食堂：一条长台，四口冒气的锅，一排矮灯；墙是白瓷砖的，擦得发亮"""
    x0, x1 = X(3296), X(3616); a = c.box(x0, T, x1, F); r = rng(12)
    # 墙上的光：灶台上那排灯照出来的，离得越远越暗；每一圈的边是折着走的，不分方块
    from . import plane; w = plane.zig(401, 9, 9, 20, c.h)[:, None] + plane.zig(402, 8, 11, 24, c.w)[None]; d = np.hypot((xx - X(3431)) / 1.75 + w * .5, (yy - F + 52) * 1.1 + w * .4) / 27; c.put(a, "cloth", 5.7 - np.minimum(np.floor(d), 5) * .42)
    for i in range(1, 9): c.shade(c.box(x0, T + i * 16, x1, T + i * 16 + 1) & a & (plane.noise(c, 31, 5, 403) > .05), -.45)
    for p, q in ((x0 - 5, x0), (x1, x1 + 5)): c.rect(p, T, q, F, "stone", 4.6); c.rect(p, T, p + 1, F, "stone", 6.8); c.rect(q - 2, T, q, F, "stone", 2.4)      # 墙断开的地方有两道石门边
    c.shade(c.box(x0, T, x0 + 4, F) & a, -1.1); c.rect(x0 - 5, T - 4, x1 + 5, T, "stone", 5); c.rect(x0 - 5, T - 4, x1 + 5, T - 3, "stone", 7)
    s = (xx - x0) + (yy - T) * .8; c.shade(a & (s > 214) & (s < 262), .7); c.shade(a & (s > 272) & (s < 280), .6)
    c.rect(x0, F - 62, x1, F - 60, "wine", 5); c.rect(x0, F - 66, x1, F - 64, "wine", 5)
    q0, q1 = X(3330), X(3532); c.rect(q0 + 10, F - 104, q1 - 10, F - 101, "copper", 6); [(c.rect(X(q), T, X(q) + 2, F - 104, "copper", 4.6), c.rect(X(q), T, X(q) + 1, F - 104, "copper", 6.4)) for q in (3381, 3484)]; [(c.rect(x + 5, F - 101, x + 7, F - 97, "copper", 6.4), c.oval(x + 6 + i % 2, F - 92, 7, 7, "copper", 4.4 + i % 3), c.oval(x + 4 + i % 2, F - 94, 4, 4, "copper", 7)) for i, x in enumerate(range(q0 + 18, q1 - 20, 23))]
    crowd(c, [("河马3", X(3392), F - 14, 0, 1, "r", .5), ("蛤蟆4", X(3478), F - 12, 0, -1, "l", .5)])
    c.rect(q0, F - 34, q1, F, "copper", 4.6); c.rect(q0 - 3, F - 38, q1 + 3, F - 34, "stone", 8); c.rect(q0 - 3, F - 38, q1 + 3, F - 37, "stone", 10.4); [(c.rect(x, F - 29, x + 34, F - 6, "copper", 3.4), c.rect(x, F - 7, x + 34, F - 6, "copper", 7), c.poly([(x + 6, F - 7), (x + 14, F - 7), (x + 26, F - 29), (x + 18, F - 29)], "copper", 4.8)) for x in range(q0 + 4, q1 - 30, 39)]
    for i, x in enumerate((q0 + 18, q0 + 98, q0 + 128, q1 - 22)): note("steam", x, F - 53); c.rect(x - 11, F - 50, x + 12, F - 38, "copper", 5.4 - i * .2); c.rect(x - 11, F - 50, x - 6, F - 38, "copper", 8.4); c.rect(x + 7, F - 50, x + 12, F - 38, "copper", 3.4); c.rect(x - 13, F - 52, x + 14, F - 49, "copper", 7.4); c.rect(x - 10, F - 53, x + 11, F - 51, "amber", 9)
    for x in range(q0 + 24, q1, 52): c.rect(x, T, x + 1, T + 30, "copper", 4); c.poly([(x - 13, T + 39), (x + 14, T + 39), (x + 6, T + 30), (x - 5, T + 30)], "wine", 4.6); c.poly([(x - 13, T + 39), (x - 4, T + 39), (x - 1, T + 30), (x - 5, T + 30)], "wine", 7); c.rect(x - 9, T + 39, x + 10, T + 41, "amber", 11); c.shade(a & c.area([(x - 10, T + 41), (x + 11, T + 41), (x + 32, F - 53), (x - 31, F - 53)]), .5)
    # 长桌和条凳
    x = X(3560); c.rect(x - 4, F - 27, x + 52, F - 23, "wood", 7); c.rect(x - 4, F - 27, x + 52, F - 26, "wood", 9.6); [c.rect(x + q, F - 23, x + q + 3, F, "wood", 4) for q in (2, 42)]; [(c.rect(x + q - 4, F - 31, x + q + 5, F - 27, "cloth", 9.6)) for q in (12, 34)]; frame(c, X(3566), F - 112, X(3600), F - 72, 2, "wood", 5); c.rect(X(3568), F - 110, X(3598), F - 74, "stone", 1.6); text(c, "汤", X(3583), F - 108, "cloth", 9, 12, 0); text(c, "饼", X(3583), F - 93, "cloth", 8, 12, 0)
def moneycar(c, x, y):
    """押运车，停在后门里：黑亮的方身子，铜边，一只小铁窗，车灯亮着"""
    for q in (-46, 44): c.oval(x + q + .5, y - 13, 14, 14, "cloth", 1.6); c.oval(x + q + .5, y - 13, 8, 8, "copper", 5); c.oval(x + q - 1, y - 14, 4, 4, "gold", 8)
    a = c.area([(x - 78, y - 14), (x - 78, y - 74), (x - 72, y - 82), (x + 36, y - 82), (x + 44, y - 74), (x + 50, y - 52), (x + 76, y - 46), (x + 80, y - 38), (x + 80, y - 14)]); wh = c.disc(x - 45.5, y - 13, 18, 18) | c.disc(x + 44.5, y - 13, 18, 18); t = K(c.w, c.h); v = (yy - y + 82) / 68; t.put(a & ~(wh & (yy < y - 6)) & (yy < y - 9), "stone", 2.6 - v * 1.2); s = (xx - x) + (yy - y) * .6; t.shade((t.m > 0) & (s > -88) & (s < -66), 1.6); t.shade((t.m > 0) & (s > -60) & (s < -54), 1.2); t.shade((t.m > 0) & (s > 8) & (s < 20), 1); c.over(t)
    c.line([(x - 78, y - 74), (x - 72, y - 82), (x + 36, y - 82), (x + 44, y - 74), (x + 50, y - 52), (x + 76, y - 46), (x + 80, y - 38)], "gold", 7); c.rect(x - 78, y - 36, x + 80, y - 34, "gold", 6.4); c.rect(x - 60, y - 70, x - 30, y - 52, "gold", 4); c.rect(x - 58, y - 68, x - 32, y - 54, "amber", 5); [c.rect(q, y - 68, q + 2, y - 54, "stone", 1.4) for q in range(x - 54, x - 32, 6)]; c.poly([(x + 20, y - 72), (x + 37, y - 72), (x + 43, y - 52), (x + 20, y - 52)], "glass", 5); c.poly([(x + 24, y - 72), (x + 30, y - 72), (x + 26, y - 52), (x + 20, y - 52)], "glass", 8); c.oval(x + 78.5, y - 30, 4, 5, "amber", 11); c.rect(x - 14, y - 70, x - 13, y - 16, "stone", .6); c.rect(x - 10, y - 46, x - 4, y - 44, "gold", 8); coin(c, x + 4, y - 58, 7)
def service():
    """x 2840–4460，y 1190–1860。后勤一整层 400。西头是扶梯的天井，东头是押运车的后门"""
    ox, oy = 2840, 1190; c = room(1826, 670); X = lambda v: v - ox; F, T = 400, 160 + SLAB + 12
    MA.ashlar(c, 0, 46, X(3262), F, 3.6, "old", 81, (0, -.4)); MA.ashlar(c, X(3250), T - 14, X(4250), F, 3.6, "old", 83, (0, -.4), busy=.4); MA.ashlar(c, 0, F + 14, 1826, 670, 2.8, "big", 85, (0, -.5), busy=.2)
    from . import plane; plane.eave(c, X(3240), X(4226), 1367 - oy)          # 金街的楼板在另一张画布上，影子在这里接着往下淡
    # 天井：扶梯从城缝里上去
    pilaster(c, 0, 46, F, 14, "stone", 4); pilaster(c, X(2876), 46, F, 14, "stone", 4.4); molding(c, 0, X(2894), 46, ((3, 6.4, 2), (5, 4.4, 0)), cast=5)
    opening(c, X(2894), X(3096), 46, F, None, 24, False); lamppost(c, X(2968), F, 88)
    t = molding(c, X(3240), X(4250), T, ((3, 6, 0), (5, 4.2, 0), (2, 5.6, 0)), cast=6); c.rect(X(3240), F - 9, X(4250), F, "stone", 2.7); c.rect(X(3240), F - 9, X(4250), F - 8, "stone", 6)
    canteen(c, X, F, t + 6); fascia(c, X(3380), X(3500), t + 4, 20, "食堂", "wood", )
    # 更衣柜和打卡钟：一段安静的墙
    # 一整排柜子站在同一个底座上，底座落地；右边有侧面，影子落在墙上
    x, q = X(3654), X(3654) + 104; c.shade(c.box(q + 1, F - 70, q + 5, F), -1.3); c.shade(c.box(q + 5, F - 67, q + 7, F), -.7); c.rect(x, F - 74, q + 1, F, "stone", 2); c.rect(x, F - 4, q + 1, F, "stone", 2.4); c.rect(x, F - 4, q + 1, F - 3, "stone", 5)
    for i in range(7): x = X(3654) + i * 15; c.rect(x, F - 74, x + 14, F - 4, "stone", 3.4 + (i % 3) * .3); c.rect(x, F - 74, x + 1, F - 4, "stone", 6.4); c.rect(x, F - 74, x + 14, F - 73, "stone", 6.8); c.rect(x + 13, F - 73, x + 14, F - 4, "stone", 1.8); [c.rect(x + 4, F - 67 + q * 4, x + 11, F - 66 + q * 4, "stone", 1.8) for q in range(3)]; c.rect(x + 10, F - 42, x + 12, F - 37, "gold", 8)
    c.rect(X(3654) + 45, F - 72, X(3654) + 59, F - 6, "stone", 1); c.poly([(X(3654) + 48, F - 70), (X(3654) + 57, F - 70), (X(3654) + 56, F - 34), (X(3654) + 49, F - 32)], "wine", 4); c.rect(X(3654) + 45, F - 72, X(3654) + 47, F - 6, "stone", 5)
    from . import plane; [plane.lunette(c, X(q), F - 104, n) for q, n in ((3684, .5), (3744, .2))]
    dial(c, X(3794), F - 86, 12, 5, 0, "wood"); c.rect(X(3785), F - 72, X(3804), F - 40, "wood", 5); c.rect(X(3785), F - 72, X(3787), F - 40, "wood", 8); c.rect(X(3789), F - 58, X(3801), F - 55, "cloth", 1); c.rect(X(3791), F - 64, X(3798), F - 57, "cloth", 9.6); wash(c, X(3830), F - 86, 18, 40, 1.5, t); arm(c, X(3830), F - 96)
    # 后门：卷起来的铜门，外头是夜，车停在里面
    x0, x1 = X(3868), X(4108); opening(c, x0, x1, F - 126, F, None, 0, False); balustrade(c, x0, x1, F - 6, 22, "stone", 3.6, 8, 60); c.rect(x0 - 10, F - 136, x1 + 10, F - 118, "copper", 4); [c.rect(x0 - 10, F - 136 + q, x1 + 10, F - 135 + q, "copper", 6.4 - q * .2) for q in (0, 6, 12)]; [(c.rect(q, F - 136, q + 10, F, "stone", 5), c.rect(q, F - 136, q + 2, F, "stone", 7.6), c.rect(q + 7, F - 136, q + 10, F, "stone", 3)) for q in (x0 - 10, x1)]; c.rect(x0, F - 6, x1, F, "stone", 3); moneycar(c, X(3982), F); plate(c, X(3988), F - 160, 60, 20, ("后门",), "wood", 2.6)
    from . import bays; bays.shutter(c, X(4152), X(4194), F - 122, F, 38)
    for x in (3634, 3846, 4132): column(c, X(x), t, F, 18, "stone", 4.2, True, "gold", .1)
    c.m[c.cut(X(4218), 0, 1826, F)] = 0; wall(c, X(4218), 172, X(4342), F, 3.5, 48, 32, 91, (0, -.35)); molding(c, X(4214), X(4342), 168, ((2, 6.8, 1), (4, 4.6, 0)), cast=4); wall(c, X(4320), F, X(4664), F + 20, 3, 54, 32, 67)
    MA.deck(c, X(2846), X(4664), F, 12, 85, low=False, worn=((X(2850), X(2890)),)); c.m[:160, X(3106):] = 0; c.m[:42] = 0; return c, ox, oy
