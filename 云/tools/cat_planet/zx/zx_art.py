"""猫娘星球 2 号 · 纸箱巷（代号 zx），概念场景图（2026-12-25，Claude 云端会话，还没接进游戏）。

怎么跑：python3 tools/cat_planet/zx/zx_art.py   → art/cat_planet/zx/*.png 和 _preview/

画图库和布、缝线这些小工具直接用窝街的（tools/cat_planet/street/kit.py、street_art.py），这里只加纸箱巷自己的东西。

位置（总图第二版）：大炮后面地底下的一条旧排气道，洞里，没有天。游戏中后期才找到。

主梗：
  1. 房子是发货剩下的包装箱，箱子上还印着「胶囊宝宝 ×1」的商标——不戴项圈的人住在发宝宝的包装里，天黑点蜡烛。
  2. 猫见了箱子就要钻：老呼噜把自己塞进一只装不下她的箱子，箱子鼓了、胶带崩断，门洞被肚子堵死，只伸出一只脚。
     巷口那只箱门上有一个大个子形状的破洞，拿胶带补了一层又一层（她出过一次门）。
  3. 头顶是猫砂荒地，挖宝的人挖穿的是他们的屋顶：猫砂还在往下漏，砂堆里倒栽着两条腿；
     旁边的「失物招领」架上，铲子、靴子、掉下来的人，每样都系着签等人来领。胶带铺老板自己家是订书钉钉的。

尺寸：小门 30×62（男性约 56 格、主角约 65 格），大个子女性约 110 格，钻不进任何一扇门。
"""
import sys, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'street'))
from street_art import *          # kit 的全部 + 窝街的颜色、cloth、seam、patch、scribble、build_far、build_ridge

OUT = ROOT / 'art' / 'cat_planet' / 'zx'
W = 840

# ---------------------------------------------------------------- 颜色
CARD2 = Mat(.675, .050, 72); CARD3 = Mat(.60, .062, 60); CARDW = Mat(.52, .058, 52)     # 浅箱 / 深箱 / 泡过水的
TAPE2 = Mat(.70, .060, 70); TAPEP = Mat(.70, .060, 20); TAPEB = Mat(.64, .050, 235); TAPEY = Mat(.76, .095, 92)
STPL = Mat(.74, .012, 250)                                                              # 订书钉
LIT = Mat(.86, .105, 80, emis=True); LIT2 = Mat(.74, .125, 66, emis=True); LIT3 = Mat(.58, .11, 52, emis=True)
SIL = Mat(.36, .06, 30, emis=True); SIL2 = Mat(.46, .075, 40, emis=True)                # 亮窗里的东西
FLAME = Mat(.95, .06, 95, emis=True)
FUR = Mat(.56, .020, 262); FURL = Mat(.84, .024, 82); FURD = Mat(.42, .024, 285)        # 老呼噜：灰毛、白肚子
BEAN = Mat(.70, .075, 14)
TW = Mat(.88, .014, 85); TG = Mat(.68, .082, 64); TK = Mat(.50, .018, 280); TB = Mat(.36, .028, 320)   # 晾的毛
DUCT = Mat(.46, .026, 236); RUST = Mat(.46, .070, 44); SAND = Mat(.80, .026, 88); SANDC = Mat(.70, .030, 215)
DAY = Mat(.93, .03, 220, emis=True); DAY2 = Mat(.84, .045, 232, emis=True)
HOLE = (748, 792); LADX = 404
BAMB = Mat(.60, .060, 96)
GLOWRGB = oklch(.90, .11, 78)
LIGHTS = []                                                                             # (cx, cy, 半径们, 浓度们, sy)


def light(cx, cy, rs=(40, 27, 15), ts=(.07, .09, .12), sy=1.):
    LIGHTS.append((cx, cy, rs, ts, sy))


# ---------------------------------------------------------------- 纸箱
def box(c, x0, y0, x1, y1, seed, mat=CARD, wet=False, bulge=0, crush=0):
    """一只纸箱的正面。bulge：四边往外鼓几格。crush：左上角塌下去几格。返回掩码。"""
    X, Y = c.XX, c.YY
    if bulge:
        b = bulge
        m = c.blob([(x0, y1), (x0 - b, (y0 + y1) / 2), (x0 + 1, y0 + 2), ((x0 + x1) / 2, y0 - b * .8), (x1 - 1, y0 + 2),
                    (x1 + b, (y0 + y1) / 2), (x1, y1), ((x0 + x1) / 2, y1 + 1)], 10) & (Y <= y1)
    else:
        m = c.poly([(x0, y1), (x0 + (seed % 2), y0 + 3 + crush), (x0 + 2 + crush * 2, y0 + crush * .5), (x1 - 1, y0), (x1, y0 + 2), (x1 + (seed % 3 == 0), y1)])
    flute = (X.astype(int) % 4 == (seed % 4))
    k = 1. * (X < x0 + 2) - 1. * (X > x1 - 3) + q(.9 * bnoise(X, Y, 31, 23, seed))
    k = k - 1. * (flute & spots(X, Y, 9, 14, seed + 1, .25)) - 1. * spots(X, Y, 12, 9, seed + 2, .64)
    k = k + 1. * (Y <= y0 + 1) - 1. * (Y >= y1 - 1)
    if bulge:
        k = k + q(1.3 * relief(m, 16, 2.))
    c.put(m, mat, k)
    if wet:
        tide = y1 - 11 + 4 * wave(X, 13, seed + 4) + 2 * wave(X, 5, seed + 5)
        z = m & (Y > tide)
        c.put(z, CARDW, k + 1. - 1. * (Y > tide + 6 + 2 * wave(X, 4, seed + 6)) + 1. * (wave(X + Y * .3, 3, seed + 7) > .65))
        c.add(m & (np.abs(Y - tide) < .7), -1.)
    fold = m & (Y == y0 + 9 + (seed % 3)) & (cellrand(X // 3, 1, seed + 8) > .2)      # 盖子折下来的那道印
    c.add(fold, -1.); c.add(np.roll(fold, 1, 0) & m, 1.)
    return m


def tape_v(c, on, x, y, ln, w=6, mat=TAPE, skew=1, curl=False):
    X, Y = c.XX, c.YY
    m = c.poly([(x, y), (x + w, y), (x + w + skew, y + ln), (x + skew, y + ln)])
    m &= ~((Y >= y + ln) & ((X.astype(int)) % 2 == 0))                                 # 撕出来的锯齿头
    k = 0. + 1. * ((Y.astype(int) * 2 + X.astype(int)) % 11 < 2) - 1. * (X >= x + w - 1 + skew * (Y - y) / max(1, ln))
    c.put(m & on, mat, k)
    c.cast(m & on, 1, 0, 1., on=on & ~m)
    if curl:
        cu = c.poly([(x + skew, y + ln), (x + w + skew, y + ln), (x + w + skew + 3, y + ln + 6), (x + skew + 4, y + ln + 4)])
        c.put(cu, mat, 2); c.cast(cu, 1, 2, 1.5, on=on)
    return m


def tape_h(c, on, x0, x1, y, w=5, mat=TAPE, sag=0.):
    X, Y = c.XX, c.YY
    yy = y + sag * np.sin((X - x0) / max(1, x1 - x0) * np.pi)
    m = (X >= x0) & (X <= x1) & (Y >= yy) & (Y < yy + w)
    m &= ~(((X <= x0) | (X >= x1)) & (Y.astype(int) % 2 == 0))
    k = 0. + 1. * (Y < yy + 1) - 1. * (Y >= yy + w - 1) + 1. * ((X.astype(int) + Y.astype(int) * 3) % 17 < 2)
    c.put(m & on, mat, k)
    c.cast(m & on, 0, 1, 1., on=on & ~m)
    return m


def staples(c, pts, on=None, vert=False):
    for x, y in pts:
        m = c.rect(x, y, x, y + 3) if vert else c.rect(x, y, x + 3, y)
        if on is not None: m &= on
        c.put(m, STPL, 1)
        sh = np.roll(m, 1, 1 if vert else 0)
        c.add(sh & ~m & (on if on is not None else True), -2.)


def arrow_print(c, on, ax, ay, seed, down=False):
    a = c.poly([(ax, ay + 7), (ax + 5, ay), (ax + 10, ay + 7)]) | c.rect(ax + 3, ay + 7, ax + 7, ay + 15) | c.rect(ax, ay + 18, ax + 10, ay + 19)
    if down:
        ys, xs = np.nonzero(a); a2 = np.zeros_like(a); a2[2 * ay + 19 - ys, xs] = True; a = a2
    c.add(a & on & ~(cellrand(c.XX, c.YY, seed) < .2), -3.)


def cup_print(c, on, x, y, seed):
    cup = c.poly([(x, y), (x + 10, y), (x + 7, y + 9), (x + 3, y + 9)]) | c.rect(x + 5, y + 9, x + 5, y + 14) | c.rect(x + 2, y + 15, x + 8, y + 15)
    c.add(cup & on & ~(cellrand(c.XX, c.YY, seed) < .2), -3.)


def baby_print(c, on, x, y, seed, mat=RED):
    """商标：胶囊里一只猫耳朵宝宝。褪色了。"""
    X, Y = c.XX, c.YY
    cap = c.rrect(x, y, x + 16, y + 25, 8)
    ring = cap & ~shrink(cap, 2)
    head = c.ell(x + 4, y + 7, x + 12, y + 14) | c.poly([(x + 4, y + 9), (x + 4, y + 4), (x + 7, y + 7)]) | c.poly([(x + 12, y + 9), (x + 12, y + 4), (x + 9, y + 7)])
    body = c.ell(x + 4, y + 13, x + 12, y + 22)
    fade = spots(X, Y, 6, 6, seed, -.3)
    c.put((ring | head | body) & on & fade, mat.new(L=.58, C=.075), -1)
    c.put(c.rect(x + 20, y + 10, x + 22, y + 10) | c.rect(x + 21, y + 9, x + 21, y + 11), mat.new(L=.58, C=.075), -1)   # 「×」
    c.put((c.rect(x + 25, y + 7, x + 26, y + 14) | c.pts([(x + 24, y + 8)])) & on, mat.new(L=.58, C=.075), -1)          # 「1」


def barcode(c, on, x, y, h=7):
    ws = (1, 2, 1, 1, 3, 1, 2, 1, 1, 2)
    for i, w in enumerate(ws):
        xx = x + sum(ws[:i]) + i; c.add(c.rect(xx, y, xx + w - 1, y + h) & on, -3.)


def label(c, on, x, y, seed):
    lb = c.poly([(x, y), (x + 20, y), (x + 20, y + 13), (x + 17, y + 16), (x, y + 16)])
    c.put(lb, WHITE, np.where(c.YY == y, 0., -1.)); scribble(c, x + 2, y + 3, 13, 4, INK, seed, gap=3, on=lb)
    st = c.ell(x + 11, y + 7, x + 18, y + 14) & lb & ((c.XX.astype(int) + c.YY.astype(int)) % 2 == 0); c.put(st, RED, 0)
    c.cast(lb, 1, 1, 1., on=on)


def cut_edge(c, hole, wall):
    """割出来的口子：一圈瓦楞断口。"""
    ed = grow(hole, 1) & ~hole & wall
    c.put(ed, CARD, np.where((c.XX.astype(int) + c.YY.astype(int)) % 2 == 0, 2., -2.))


def window(c, wall, hole, lit=True, flap=None):
    """割出来的窗。lit：里面点着蜡烛。flap=(dx, h)：割下来的那片往上掀着当雨棚。"""
    X, Y = c.XX, c.YY
    if lit:
        ys, xs = np.nonzero(hole); y0, y1, x0 = ys.min(), ys.max(), xs.min()
        k = np.where((Y <= y0 + 1) | (X <= x0 + 1), 2, np.where(Y > y1 - (y1 - y0) * .35, 0, 1))
        for i, mt in enumerate((LIT, LIT2, LIT3)): c.put(hole & (k == i), mt, 0)
    else:
        c.put(hole, DARK, q(.7 * bnoise(X, Y, 9, 8, 77)))
        c.cast(~hole & grow(hole, 3), 2, 3, 1., on=hole)
    cut_edge(c, hole, wall)
    if flap:
        ys, xs = np.nonzero(hole); y0, xa, xb = ys.min(), xs.min(), xs.max(); dx, h = flap
        f = c.poly([(xa - 1, y0 - 1), (xb + 1, y0 - 1), (xb + 1 + dx, y0 - 1 - h), (xa - 1 + dx, y0 - 1 - h)])
        c.put(f, CARD2, 1. - 1. * (X.astype(int) % 4 == 1) + 1. * (Y <= y0 - h)); c.cast(f, 1, 2, 1.5, on=wall & ~hole)


def door(c, wall, x0, y1, w=30, h=62, lit=False, curtain=None, seed=0):
    X, Y = c.XX, c.YY
    d = c.poly([(x0, y1), (x0 + 1, y1 - h + 2), (x0 + w - 1, y1 - h), (x0 + w, y1)])
    if lit:
        c.put(d, LIT2, 0); c.put(d & ((Y < y1 - h + 5) | (X < x0 + 4)), LIT3, 0); c.put(d & (Y > y1 - 16) & (X > x0 + 8), LIT, 0)
    else:
        c.put(d, DARK, q(.8 * bnoise(X, Y, 12, 9, 420 + seed)))
    cut_edge(c, d, wall)
    if curtain is not None:                                                             # 掀到一边的布帘
        edge_x = x0 + w * .55 - 4 * np.sin((Y - (y1 - h)) / 8.)
        cu = d & (X < edge_x)
        c.put(cu, curtain, q(-1 + 1.2 * np.sin(X * 1.3 + Y * .08)) - 1. * (np.abs(X - edge_x) < 1.2) - 1. * spots(X, Y, 7, 9, seed + 3, .5))
        c.put(d & c.rect(x0, y1 - h + 3, x0 + w, y1 - h + 3), ROPE, 0)
    return d


def tuft(c, cx, cy, w, h, mat, seed):
    """一团毛：里面干净，只有外轮廓出毛尖。"""
    r = np.random.default_rng(seed); n = 9
    P = [(cx + (w / 2) * math.cos(a) * r.uniform(.72, 1.1), cy + (h / 2) * math.sin(a) * r.uniform(.72, 1.1)) for a in np.arange(n) / n * 2 * math.pi]
    m = c.blob(P, 6)
    c.put(m, mat, q(1.5 * relief(m, max(2., min(w, h) * .4), .8)))
    tips = grow(m, 1) & ~m & (cellrand(c.XX, c.YY, seed + 1) < .22)
    c.put(tips, mat, np.where(c.YY < cy, 1., -1.))
    return m


def can_lamp(c, x, y, hang=6):
    """空鱼罐头里点一截蜡烛，铁丝吊着。"""
    c.put(c.rect(x + 4, y - hang, x + 4, y - 1), IRON, 0)
    m = c.rect(x, y, x + 8, y + 9); c.put(m, TECH, cylk(c.XX, x, 9) - 1. * (c.YY >= y + 8))
    c.put(c.rect(x, y + 3, x + 8, y + 5), RED.new(L=.56, C=.07), cylk(c.XX, x, 9))
    hole = c.rect(x + 2, y + 1, x + 6, y + 6); c.put(hole, LIT2, 0); c.put(c.rect(x + 4, y + 2, x + 4, y + 5), LIT, 0); c.put(c.pts([(x + 4, y + 2)]), FLAME, 0)
    light(x + 4, y + 4, (26, 17, 9), (.07, .09, .13))


# ---------------------------------------------------------------- 地面、管底、顶
CEIL = 15                                                                               # 管顶的下沿


def ground(c):
    X, Y = c.XX, c.YY
    # 压扁的纸板一张压一张铺在旧排气道的铁底上，接缝贴胶带
    ed = np.cumsum(np.random.default_rng(31).integers(22, 46, 60)); i = np.searchsorted(ed, X)
    top = G + (i % 2) - (cellrand(i, 3, 32) < .25)
    pave = (Y >= top) & (Y <= G + 4)
    k = q((cellrand(i, 1, 33) - .5) * 1.8) + 1. * (Y == top) - 1. * (Y >= G + 3) - 1. * np.isin(X, ed) - 1. * spots(X, Y * 3, 9, 6, 34, .45)
    c.put(pave, CARD3, k)
    c.put(pave & (Y <= top + 1) & np.isin(i, (3, 9, 14, 20)) & (np.abs(X - ed[np.clip(i, 0, 59)]) < 4), TAPE, 0)
    for x in (88, 301, 529, 655):                                                       # 翘起来的角
        c.put(c.poly([(x, G), (x + 6, G - 2), (x + 7, G)]), CARD2, 1)
    # 铁底：一段段铆起来的厚板，锈，缝里积着猫砂
    iron = (Y > G + 4) & (Y <= G + 17) & ~pave
    seg = np.floor(X / 84)
    k = np.select([Y <= G + 6, Y <= G + 8, Y <= G + 13], [1., 2., 0.], -2.) + q((cellrand(seg, 2, 36) - .5) * 1.4) - 1. * (X.astype(int) % 84 < 2) - 1. * spots(X, Y, 14, 4, 37, .45)
    c.put(iron, DUCT, k)
    c.put(iron & spots(X, Y, 9, 5, 38, .62), RUST, k - 1)
    c.put(iron & (X.astype(int) % 84 > 5) & (X.astype(int) % 12 == 7) & (Y == G + 11), DUCT, 3)       # 铆钉
    c.put(iron & (X.astype(int) % 84 > 5) & (X.astype(int) % 12 == 7) & (Y == G + 12), DUCT, -3)
    c.put((Y == G + 5) & ~pave & spots(X, Y, 7, 2, 39, .2), SAND, -1)
    rock = (Y > G + 17)
    lay_ = np.floor((Y - G - 5 + 2.5 * wave(X, 37, 2)) / 7)
    k = q((cellrand(lay_, 2, 36) - .5) * 1.8 - (Y - G - 17) / 10. + .7 * bnoise(X, Y, 13, 4, 39)) - 1. * spots(X, Y, 6, 3, 42, .66) - 1. * (Y <= G + 19)
    c.put(rock, EARTHD, k)
    for x, y, w in ((40, 250, 8), (212, 256, 6), (377, 249, 10), (640, 258, 7), (790, 251, 8)):
        m = c.ell(x, y, x + w, y + w * .55); c.put(m, STONED, q(-3 + 1.6 * relief(m, 3)))
    return pave


def ceiling(c):
    """管顶：只露下沿一条，肋、铆钉、垂下来的旧线。右边被上面挖宝的人挖穿了。"""
    X, Y = c.XX, c.YY
    hole = (X > HOLE[0] + 3 * wave(Y, 3, 61)) & (X < HOLE[1] + 3 * wave(Y, 3, 62))
    m = (Y <= CEIL + (X.astype(int) % 96 < 5) * 4) & ~hole
    k = np.select([Y >= CEIL - 1, Y >= CEIL - 4], [-1., 1.], -1.) - 1. * spots(X, Y, 13, 4, 63, .5) + 1. * ((X.astype(int) % 96 < 5) & (X.astype(int) % 96 < 1))
    c.put(m, DUCT, k - 1)
    c.put(m & spots(X, Y, 8, 6, 64, .6), RUST, k - 2)
    c.put(m & (X.astype(int) % 12 == 3) & (Y == CEIL - 3) & (X.astype(int) % 96 > 6), DUCT, 2)
    # 洞口上面是猫砂荒地：一层砂，再上面是天光
    sky = hole & (Y <= CEIL + 4)
    c.put(sky & (Y <= 5), DAY, 0)
    sandlip = ~hole & (np.abs(X - (HOLE[0] + HOLE[1]) / 2) < (HOLE[1] - HOLE[0]) / 2 + 14) & (Y <= CEIL + 2)
    c.put(sandlip & (grow(hole, 7)), SAND, q(-1 + bnoise(X, Y, 3, 3, 65)) - 1. * (Y > CEIL - 2))
    for (x, ln) in ((140, 30), (146, 18), (352, 44), (560, 26), (566, 40), (700, 16)):      # 垂下来的旧线
        P = [(x + 1.5 * math.sin(t * .4), CEIL + t) for t in range(ln)]; c.put(c.line(P, 1), DARK2, -1)
    hatch = c.rect(LADX - 5, CEIL - 3, LADX + 17, CEIL + 1); c.put(hatch, TECHD, np.where(Y <= CEIL - 2, 1., -2.))  # 通荒地的盖子
    c.put(c.rect(LADX + 3, CEIL + 2, LADX + 9, CEIL + 3), IRON, 0)


# ---------------------------------------------------------------- A 巷口：大个子形状的补丁
def gate(c):
    X, Y = c.XX, c.YY
    m = box(c, -12, G - 86, 66, G, 501, CARD3, wet=True)
    # 大个子撞出来的洞：宽肩膀、圆头、两只耳朵。后来一条条胶带补回去
    cx = 31
    big = c.ell(cx - 30, G - 62, cx + 30, G + 40) | c.ell(cx - 15, G - 82, cx + 15, G - 52)
    big |= c.poly([(cx - 14, G - 70), (cx - 15, G - 86), (cx - 4, G - 79)]) | c.poly([(cx + 14, G - 70), (cx + 15, G - 86), (cx + 4, G - 79)])
    big &= m & (Y < G)
    r = np.random.default_rng(7)
    band = np.floor((Y + X * .18) / 6)
    pick = (cellrand(band, 5, 502) * 3).astype(int)
    for i, mt in enumerate((TAPE, TAPE2, TAPE)):
        z = big & (pick == i)
        c.put(z, mt, 0. + (i == 0) * 1. - 1. * (((Y + X * .18).astype(int)) % 6 == 5) + 1. * ((X.astype(int) + Y.astype(int) * 3) % 17 < 2))
    for (xa, ya, xb, yb) in ((cx - 30, G - 60, cx + 26, G - 14), (cx + 30, G - 58, cx - 22, G - 20), (cx - 12, G - 84, cx + 16, G - 50)):   # 斜着加固的几条
        t = c.line([(xa, ya), (xb, yb)], 5) & m
        c.put(t, TAPE, 1. - 1. * (edge(t, 0, 1)) + 1. * ((X.astype(int) * 2 + Y.astype(int)) % 13 < 2))
    rim = grow(big, 1) & ~big & m
    c.put(rim, CARD3, np.where((X.astype(int) + Y.astype(int)) % 2 == 0, 1., -3.))        # 撕烂的毛边
    d = door(c, m, cx - 15, G, 30, 62, seed=1)
    c.put(d & (Y > G - 20) & (X > cx + 2), DARK2, 1)
    arrow_print(c, m & ~big & ~d, 53, G - 80, 503)
    # 门口：一摞压扁捆好的纸板，一卷胶带
    for j in range(5):
        y = G - 3 - j * 3; s = c.rect(70 + (j % 2), y, 96 - (j % 3), y + 2); c.put(s, CARD2 if j % 2 else CARD, np.where(Y == y, 1., -1.) - 1. * (X.astype(int) % 4 == j % 4))
    c.put(c.rect(81, G - 15, 82, G - 1), ROPE, 0); c.put(c.rect(72, G - 16, 95, G - 16), ROPE, -1)
    return m


def roll(c, cx, cy, r, mat=TAPE, flat=False):
    """一卷胶带。flat：平放（只见一条边）。"""
    X, Y = c.XX, c.YY
    if flat:
        m = c.rect(cx - r, cy - 2, cx + r, cy + 2); c.put(m, mat, cylk(X, cx - r, 2 * r + 1)); c.put(m & (Y == cy - 2), mat, 2); return m
    m = c.ell(cx - r, cy - r, cx + r, cy + r); d = np.hypot(X - cx, Y - cy)
    c.put(m, mat, q(1.2 * relief(m, 3)) - 1. * (d < r * .62) + 1. * ((d.astype(int)) % 2 == 0) * (d > r * .62) * 0)
    core = d < r * .5; c.put(core & m, CARDD, -1); c.put((d < r * .5 - 1.2) & m, DARK, 0)
    return m


# ---------------------------------------------------------------- B 胶带铺（自己家是订书钉钉的）
def tape_shop(c):
    X, Y = c.XX, c.YY
    x0, x1, y0 = 104, 228, G - 84
    m = box(c, x0, y0, x1, G, 511, CARD)
    up = box(c, x0 + 14, y0 - 46, x0 + 88, y0, 512, CARD2)
    c.cast(up, 0, 3, 1., on=m)
    # 一道胶带也没有：接缝全是订书钉
    staples(c, [(x, y0 + 4 + (i % 2)) for i, x in enumerate(range(x0 + 5, x1 - 6, 9))], on=m)
    staples(c, [(x0 + 61, y) for y in range(y0 + 10, G - 4, 8)], on=m, vert=True)
    c.add(m & (X == x0 + 60) & (Y > y0 + 8), -1.)                                         # 两片纸板对接的缝
    staples(c, [(x, y0 - 42) for x in range(x0 + 19, x0 + 84, 10)], on=up)
    staples(c, [(x0 + 50, y) for y in range(y0 - 36, y0 - 3, 7)], on=up, vert=True)
    c.add(up & (X == x0 + 49) & (Y > y0 - 38), -1.)
    # 柜台窗：亮着，里面一格格全是胶带
    wx0, wx1, wy0, wy1 = x0 + 8, x0 + 54, y0 + 26, y0 + 58
    hole = c.rect(wx0, wy0, wx1, wy1)
    window(c, m, hole, lit=True)
    for j, y in enumerate((wy0 + 11, wy0 + 22)):
        c.put(c.rect(wx0, y, wx1, y) & hole, SIL, 0)
        for i, x in enumerate(range(wx0 + 5, wx1 - 3, 8)):
            if (i + j) % 5 == 3: continue
            rr = 3; rm = c.ell(x - rr, y - 2 * rr, x + rr, y - 1) & hole
            c.put(rm, SIL2 if (i + j) % 3 else SIL, 0); c.put(c.pts([(x, y - rr - 1)]) & hole, LIT2, 0)
    c.put(c.rect(wx0 + 30, wy1 - 8, wx0 + 31, wy1) & hole, TW, 0); c.put(c.pts([(wx0 + 30, wy1 - 10), (wx0 + 31, wy1 - 9)]), FLAME, 0)   # 蜡烛
    light(wx0 + 30, wy1 - 9, (44, 30, 17), (.07, .09, .12))
    # 柜台板和雨棚（都是掀开的盖子），雨棚底下一根竹竿挂着各色胶带
    sill = c.rect(wx0 - 4, wy1 + 1, wx1 + 4, wy1 + 4); c.put(sill, CARD2, np.where(Y == wy1 + 1, 2., -1.)); c.cast(sill, 1, 2, 1.5, on=m)
    aw = c.poly([(wx0 - 5, wy0 - 3), (wx1 + 5, wy0 - 3), (wx1 + 9, wy0 - 14), (wx0 - 1, wy0 - 14)])
    c.put(aw, CARD2, 1. - 1. * (X.astype(int) % 4 == 2) + 1. * (Y <= wy0 - 13) - 1. * (Y >= wy0 - 4)); c.cast(aw, 1, 3, 2., on=m & ~hole)
    staples(c, [(x, wy0 - 15) for x in range(wx0 + 3, wx1 + 6, 11)])
    c.put(c.rect(wx0 - 2, wy0 + 2, wx1 + 2, wy0 + 2), BAMB, 0)
    for i, (x, mt, r_) in enumerate(((wx0 + 4, TAPEP, 4), (wx0 + 14, TAPE, 5), (wx0 + 25, TAPEB, 4), (wx0 + 35, TAPEY, 5), (wx0 + 44, TAPE2, 3))):
        c.put(c.rect(x, wy0 + 3, x, wy0 + 5), ROPE, -1); roll(c, x, wy0 + 6 + r_, r_, mt)
    # 柜台上：一只切胶带的座子（比人头大）
    bx = wx1 - 8
    base = c.poly([(bx - 12, wy1), (bx - 10, wy1 - 6), (bx + 2, wy1 - 9), (bx + 9, wy1 - 5), (bx + 10, wy1)])
    c.put(base, RED.new(L=.50, C=.085), q(1.2 * relief(base, 3))); roll(c, bx - 3, wy1 - 9, 5, TAPE)
    c.put(c.rect(bx + 9, wy1 - 8, bx + 9, wy1 - 5), STPL, 1)
    # 招牌：屋顶上一卷立着的大胶带，头拉出去当晾衣绳
    R = roll(c, x0 + 108, y0 - 15, 15, TAPE)
    c.cast(R, 0, 2, 1., on=m)
    c.put(c.rect(x0 + 96, y0 - 1, x0 + 120, y0), WOOD, 0)
    # 小门（老板是小个子）
    d = door(c, m, x0 + 76, G, 30, 62, curtain=TAPEB.new(L=.56), seed=2)
    hook = c.rect(x0 + 112, y0 + 30, x0 + 112, y0 + 33); c.put(hook, IRON, 0)
    gun = c.poly([(x0 + 109, y0 + 34), (x0 + 119, y0 + 34), (x0 + 119, y0 + 37), (x0 + 113, y0 + 38), (x0 + 112, y0 + 43), (x0 + 109, y0 + 43)])   # 订书枪
    c.put(gun, RED.new(L=.52, C=.09), np.where(Y == y0 + 34, 1., -1.)); c.cast(gun, 1, 1, 1., on=m)
    barcode(c, m & ~d, x0 + 66, G - 14)
    cup_print(c, up, x0 + 22, y0 - 30, 513)
    # 楼上的圆窗，黑着
    h2 = c.ell(x0 + 60, y0 - 30, x0 + 76, y0 - 14); window(c, up, h2, lit=False)
    return m, (x0 + 122, y0 - 22)


# ---------------------------------------------------------------- C 两层的箱子楼
def tower(c):
    X, Y = c.XX, c.YY
    a = box(c, 262, G - 78, 352, G, 521, CARD3, wet=True)
    b = box(c, 352, G - 60, 428, G, 522, CARD, wet=True)
    u1 = box(c, 274, G - 140, 362, G - 78, 523, CARD)
    u2 = box(c, 362, G - 108, 420, G - 60, 524, CARD2, crush=3)
    t = box(c, 300, G - 172, 344, G - 140, 525, CARD3)
    allm = a | b | u1 | u2 | t
    c.cast(u1, 0, 3, 1., on=a); c.cast(u2, 0, 3, 1., on=b); c.cast(t, 0, 2, 1., on=u1); c.cast(u1, 3, 0, 1., on=u2); c.cast(a, 3, 0, 1., on=b)
    # 胶带：封口的、补洞的、把上下两只箱子粘在一起的
    tape_v(c, a, 304, G - 78, 26); tape_v(c, u1, 316, G - 140, 22, curl=True); tape_v(c, b, 388, G - 60, 16, mat=TAPE2)
    tape_v(c, a | u1, 284, G - 90, 24, w=5, mat=TAPE2, skew=-1); tape_v(c, b | u2, 404, G - 70, 20, w=5, skew=2)
    tape_h(c, u1, 274, 362, G - 132, 4); tape_h(c, t, 300, 344, G - 160, 4, mat=TAPE2)
    tape_v(c, t | u1, 334, G - 148, 16, w=5, skew=0)
    for (x, y) in ((412, G - 30), (270, G - 40)):                                         # 打叉的补丁
        for s in (-1, 1):
            tt = c.line([(x - 5, y - 5 * s), (x + 5, y + 5 * s)], 3) & allm; c.put(tt, TAPE, 1. * (s > 0))
    # 印刷
    baby_print(c, u1, 282, G - 116, 526); arrow_print(c, u2, 402, G - 100, 527, down=True)       # 这只放倒了
    cup_print(c, b, 410, G - 54, 528); barcode(c, a, 268, G - 68); label(c, a, 322, G - 44, 13)
    baby_print(c, b, 358, G - 34, 529, mat=BLUE)
    # 门窗
    d1 = door(c, a, 272, G, 30, 62, lit=True, curtain=PINKD, seed=3)
    light(292, G - 20, (36, 24), (.07, .10))
    w1 = c.ell(323, G - 123, 345, G - 101) | c.poly([(325, G - 115), (324, G - 128), (333, G - 121)]) | c.poly([(343, G - 115), (344, G - 128), (335, G - 121)])
    window(c, u1, w1, lit=True)                                                              # 猫头形的窗
    c.put(w1 & c.rect(329, G - 106, 339, G - 101), SIL, 0); c.put(c.rect(333, G - 112, 334, G - 107) & w1, TW, 0); c.put(c.pts([(333, G - 114), (334, G - 113)]) & w1, FLAME, 0)
    light(334, G - 112, (42, 28, 16), (.07, .09, .12))
    w2 = c.rect(372, G - 94, 390, G - 78); window(c, u2, w2, lit=True, flap=(3, 8))
    c.put(w2 & c.rect(372, G - 81, 390, G - 78), SIL, 0)
    pot = c.rect(376, G - 84, 380, G - 82); c.put(pot, SIL2, 0); c.put(c.pts([(377, G - 87), (378, G - 86), (379, G - 88), (378, G - 85)]) & w2, SIL, 0)   # 窗台一盆猫草
    light(381, G - 86, (30, 20, 11), (.06, .09, .12))
    w3 = c.ell(314, G - 164, 328, G - 150); window(c, t, w3, lit=False)
    c.put(c.pts([(318, G - 157), (323, G - 157)]), LIT, 0)                                   # 黑窗里一双眼睛
    w4 = c.rect(376, G - 44, 396, G - 26); window(c, b, w4, lit=False, flap=(-2, 6))
    # 梯子：两架接起来（接头缠胶带），从地面一直架到管顶通荒地的盖子
    lx = 428
    for x in (lx + 2, lx + 12): c.put(c.rect(x, G - 64, x + 1, G), WOOD, np.where(X == x, 1., -1.))
    for y in range(G - 58, G - 2, 8): c.put(c.rect(lx + 2, y, lx + 13, y), WOOD, 0); c.put(c.rect(lx + 2, y + 1, lx + 13, y + 1), WOODD, -1)
    for x in (LADX, LADX + 10): c.put(c.rect(x, CEIL + 2, x + 1, G - 108), WOOD, np.where(X == x, 1., -1.))
    for y in range(CEIL + 8, G - 110, 8): c.put(c.rect(LADX, y, LADX + 11, y), WOOD, 0); c.put(c.rect(LADX, y + 1, LADX + 11, y + 1), WOODD, -1)
    for x in (LADX - 1, LADX + 9): c.put(c.rect(x, G - 176, x + 3, G - 170), TAPE, np.where(Y % 2 == 0, 1., 0.))
    # 屋顶：一篮收好的毛，一只空罐头烟囱
    bk = c.poly([(366 + 0, G - 118), (386, G - 118), (384, G - 108), (368, G - 108)]); c.put(bk, ROPE, -1. * ((X + Y).astype(int) % 3 == 0) - 1. * (X > 380))
    tuft(c, 376, G - 121, 20, 9, TW, 61); tuft(c, 381, G - 123, 9, 6, TG, 62)
    can_lamp(c, 436, G - 80, hang=0); c.put(c.rect(440, G - 70, 440, G - 64), IRON, 0)
    return allm


# ---------------------------------------------------------------- D 老呼噜家：坐下就占满一间
def purr_house(c):
    X, Y = c.XX, c.YY
    x0, x1, y0 = 470, 612, G - 84
    # 顶上的盖子被顶开，中间拱出来一截后背
    back = c.blob([(x0 + 30, y0 + 6), (x0 + 44, y0 - 10), (x0 + 72, y0 - 17), (x0 + 100, y0 - 12), (x0 + 116, y0 + 6)], 10)
    c.put(back, FUR, q(1.7 * relief(back, 9, 1.4)))
    c.put(grow(back, 1) & ~back & (Y < y0 - 2) & (cellrand(X, Y, 541) < .3), FUR, 1)
    ear = c.poly([(x0 + 112, y0 - 2), (x0 + 119, y0 - 17), (x0 + 127, y0 - 1)]); c.put(ear, FUR, np.where(X < x0 + 119, 1., -1.)); c.put(c.poly([(x0 + 116, y0 - 2), (x0 + 119, y0 - 11), (x0 + 123, y0 - 2)]), BEAN, -1)
    m = box(c, x0, y0, x1, G, 531, CARD, bulge=5)
    for (pa, pb, pc) in (((x0 + 4, y0 + 1), (x0 + 30, y0 - 12), (x0 + 36, y0 + 1)), ((x1 - 4, y0 + 1), (x1 - 22, y0 - 14), (x1 - 34, y0 + 1))):   # 两片掀起来的盖子
        f = c.poly([pa, pb, (pb[0] + (3 if pa[0] < pb[0] else -3), pb[1] + 2), pc]); c.put(f, CARD2, 1. - 1. * (X.astype(int) % 4 == 1) - 1. * (Y > y0 - 2))
    # 绷着的胶带：一横一竖。横的那条右半截崩断了，卷起来
    tape_h(c, m, x0 - 6, x0 + 96, y0 + 22, 5, sag=2.)
    snap = c.curve([(x0 + 96, y0 + 25), (x0 + 104, y0 + 27), (x0 + 108, y0 + 34), (x0 + 103, y0 + 38), (x0 + 99, y0 + 34)], 3); c.put(snap, TAPE, 2); c.cast(snap, 1, 2, 1.5, on=m)
    snap2 = c.curve([(x1 + 5, y0 + 26), (x1 - 8, y0 + 27), (x1 - 13, y0 + 21), (x1 - 9, y0 + 17)], 3); c.put(snap2, TAPE, 1)
    tape_v(c, m, x0 + 18, y0 - 2, 87, w=6, skew=0)
    c.add(m & (np.abs(X - (x0 + 21)) < 9) & ((Y - X * .5).astype(int) % 7 == 0) & (c.mid == CARD.id), -1.)      # 胶带两边勒出来的褶
    # 箱子撑裂了：角上的缝里挤出毛
    for (xa, ya, xb, yb, sd) in ((x0 + 1, y0 + 40, x0 - 3, y0 + 66, 1), (x1 - 2, y0 + 44, x1 + 3, y0 + 72, 2)):
        sp = c.line([(xa, ya), ((xa + xb) / 2 + (1 if sd == 2 else -1), (ya + yb) / 2), (xb, yb)], 4)
        sp = sp & ~shrink(m, 2)
        c.put(sp, FUR, 1. if sd == 1 else -1.); c.put(grow(sp, 1) & ~sp & ~m & (cellrand(X, Y, 542 + sd) < .5), FUR, 0)
        c.add(grow(sp, 1) & m & ~sp, -1.)
    baby_print(c, m, x0 + 34, y0 + 36, 532); arrow_print(c, m, x1 - 22, y0 + 6, 533)
    # 门：整个门洞被白肚子堵死，肚子还往外鼓
    dx0, dx1, dt = x0 + 52, x0 + 96, G - 56
    hole = c.poly([(dx0, G), (dx0 + 1, dt + 2), (dx1 - 1, dt), (dx1, G)])
    cut_edge(c, hole, m)
    belly = c.blob([(dx0 - 2, G), (dx0 - 5, G - 24), (dx0 + 1, dt - 1), ((dx0 + dx1) / 2, dt - 3), (dx1 - 1, dt - 1), (dx1 + 5, G - 22), (dx1 + 2, G)], 8) & (Y < G)
    c.put(belly, FUR, q(1.8 * relief(belly, 10, 1.6)) - 1. * (Y > G - 8))
    bx_, by_ = (dx0 + dx1) / 2 - 1, (dt + G) / 2 + 6                                                  # 灰毛中间一块白肚皮，边是锯齿的
    rr = np.hypot((X - bx_) / 17., (Y - by_) / 27.) + .10 * np.sin(np.arctan2(Y - by_, X - bx_) * 11)
    white = belly & (rr < 1)
    c.put(white, FURL, q(1.6 - 2.6 * np.hypot((X - bx_ + 5) / 17., (Y - by_ + 9) / 27.)) - 1. * (Y > G - 7))
    c.put(grow(belly, 1) & ~belly & (Y < G) & (cellrand(X, Y, 545) < .45), FUR, 0)                # 挤出门框的毛尖
    for (vx, vy) in ((dx0 + 14, dt + 16), (dx0 + 27, dt + 11), (dx0 + 20, dt + 30), (dx0 + 33, dt + 27), (dx0 + 10, dt + 40)):
        c.add(c.pts([(vx, vy), (vx + 1, vy + 1), (vx + 2, vy)]), -1.)                                  # 肚子上几撮毛
    c.add(c.pts([(dx0 + 22, G - 20), (dx0 + 23, G - 20)]), -3.)                                       # 肚脐
    c.cast(m & ~belly & grow(belly, 3), 1, 2, 1., on=belly)
    c.add(grow(belly, 2) & ~belly & m & (X > dx1), -1.)
    # 一只脚从门底下伸出来，脚底朝外
    foot = c.blob([(dx1 - 12, G - 1), (dx1 - 15, G - 12), (dx1 - 6, G - 19), (dx1 + 6, G - 17), (dx1 + 10, G - 8), (dx1 + 7, G - 1)], 8) & (Y < G)
    c.put(foot, FUR, q(1.5 * relief(foot, 5))); c.cast(foot, 2, 1, 1.5, on=belly)
    pad = c.ell(dx1 - 8, G - 10, dx1 + 3, G - 3); c.put(pad, BEAN, np.where(Y < G - 7, 0., -1.))
    for (px, py) in ((dx1 - 11, G - 14), (dx1 - 6, G - 17), (dx1, G - 17), (dx1 + 5, G - 13)):
        c.put(c.rect(px, py, px + 2, py + 2), BEAN, 0)
    # 圆窗：脸贴在窗上睡，一只闭着的眼，胡子戳到外面
    wx, wy, wr = x0 + 119, y0 + 30, 12
    wh = c.ell(wx - wr, wy - wr, wx + wr, wy + wr)
    cut_edge(c, wh, m)
    c.put(wh, FUR, q(1.3 * relief(wh, 9, 1.2)))
    c.put(wh & (Y > wy + 3) & (X < wx + 4), FURL, q(1. * relief(wh, 9)))                           # 白嘴套
    c.put(c.curve([(wx - 6, wy - 2), (wx - 2, wy + 1), (wx + 3, wy - 2)], 1) & wh, FURD, -3)        # 眼
    c.put(c.rect(wx - 7, wy + 4, wx - 5, wy + 5) & wh, BEAN, 0)                                     # 鼻尖
    for (dx, dy) in ((-16, 3), (-17, 7), (-15, 11)):
        c.put(c.line([(wx - 8, wy + 7), (wx + dx - 4, wy + dy)], 1), TW, 0)
    c.cast(~wh & grow(wh, 2), 1, 2, 1., on=wh)
    # 右下角的小洞：尾巴拖在外面
    th = c.ell(x1 - 20, G - 14, x1 - 6, G + 8) & (Y < G) & m; c.put(th, DARK, 0); cut_edge(c, th, m)
    tail = c.curve([(x1 - 13, G - 5), (x1 + 2, G - 4), (x1 + 16, G - 5), (x1 + 27, G - 9), (x1 + 30, G - 17), (x1 + 26, G - 21)], 6, 10) & (Y < G)
    c.put(tail, FUR, q(1.4 * relief(tail, 3)) - 1. * ((X.astype(int) // 6) % 2 == 0) * (X > x1 + 4))
    c.put(grow(tail, 1) & ~tail & (Y < G - 3) & (cellrand(X, Y, 547) < .25) & ~m, FUR, 1)
    return m


# ---------------------------------------------------------------- E 晾衣绳：炮一响，热风从左边吹过来
def laundry(c, anchor):
    X, Y = c.XX, c.YY
    poles = ((286, G - 140, 40), (454, G, 150), (648, G, 150))
    for (x, y, h) in poles:
        c.put(c.rect(x, y - h, x + 1, y), BAMB, np.where(X == x, 1., -1.))
        for yy in range(int(y - h) + 9, int(y), 17): c.put(c.rect(x, yy, x + 1, yy), BAMB, -3)
    tops = [(x + 1, y - h + 3) for (x, y, h) in poles]

    def hang(x, y, kind, mat, seed):
        """挂着的东西全往右飘：下摆比上沿偏右 s 格。"""
        x, y = int(x), int(y)
        if kind == 'sock':
            m = c.poly([(x, y), (x + 4, y), (x + 6, y + 8), (x + 10, y + 9), (x + 10, y + 12), (x + 2, y + 12)]); c.put(m, mat, np.where(X < x + 3, 0., -1.)); c.put(m & (Y == y + 2), RED, 0)
        elif kind == 'shirt':
            m = c.poly([(x, y), (x + 14, y), (x + 20, y + 3), (x + 19, y + 8), (x + 16, y + 7), (x + 19, y + 19), (x + 5, y + 19), (x + 2, y + 7), (x - 2, y + 7), (x - 3, y + 3)])
            c.put(m, mat, q(.9 * np.sin((X - Y * .3) * .9)) - 1. * (Y > y + 15) - 1. * spots(X, Y, 6, 6, seed, .5)); c.put(m & (Y.astype(int) % 5 == 2) & (Y > y + 2), BLUE, -1)
        elif kind == 'big':                                                                          # 老呼噜的大裤衩，一条顶别人一排
            m = c.poly([(x, y), (x + 44, y), (x + 54, y + 30), (x + 33, y + 31), (x + 27, y + 15), (x + 22, y + 31), (x + 4, y + 30)])
            c.put(m, mat, q(1.1 * np.sin((X - Y * .25) * .45)) - 1. * (X > x + 40 + (Y - y) * .3) - 1. * spots(X, Y, 9, 8, seed, .55) + 1. * (Y <= y + 1))
            for (hx, hy) in ((8, 8), (20, 6), (33, 9), (12, 20), (40, 20), (45, 12), (27, 3)):
                c.put(c.rect(x + hx + (hy // 6), y + hy, x + hx + 1 + (hy // 6), y + hy + 1) & m, PINKD, 0)                   # 小鱼骨头印花就算了，圆点
            c.put(m & (Y >= y + 2) & (Y <= y + 3), CREAMD, -2)                                       # 松紧带
            patch(c, x + 34, y + 21, 7, 6, YELD, seed + 1, on=m)
        elif kind == 'towel':
            m = c.poly([(x, y), (x + 16, y), (x + 21, y + 22), (x + 5, y + 23)]); c.put(m, mat, q(.9 * np.sin((X - Y * .25) * .8)) - 1. * (Y > y + 18))
            c.put(m & ((Y - y).astype(int) % 6 == 3), CREAM, 0)
        c.put(c.rect(x + 1, y - 2, x + 2, y + 1), WOOD, 1)
        if kind in ('big', 'shirt', 'towel'): c.put(c.rect(x + (42 if kind == 'big' else 12), y - 2, x + (43 if kind == 'big' else 13), y + 1), WOOD, 1)

    def line(a, b, sag, items, seed):
        n = 40; f = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + sag * math.sin(t * math.pi))
        c.put(c.line([f(t) for t in np.arange(n + 1) / n], 1), ROPE, -2)
        for i, (t, kind, mt) in enumerate(items):
            x, y = f(t); hang(x, y + 1, kind, mt, seed + i)
    line(tops[0], tops[1], 5, ((.10, 'sock', WHITE), (.2, 'sock', LILAC), (.34, 'shirt', CREAM), (.56, 'towel', PINK), (.78, 'sock', WHITE), (.86, 'sock', WHITE)), 80)
    line(tops[1], tops[2], 6, ((.08, 'sock', YELD), (.22, 'big', CREAM), (.66, 'shirt', LILAC), (.86, 'sock', WHITE)), 90)
    # 胶带铺屋顶那卷大胶带拉过来的一条：粘了袜子、毛、一片叶子
    a, b = anchor, (286, G - 150)
    at = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t + 9 * math.sin(t * math.pi))
    tp = c.line([at(t) for t in np.arange(31) / 30], 3); c.put(tp, TAPE, np.where(edge(tp, 0, -1), 1., -1.))
    for t, mt in ((.3, WHITE), (.45, LILAC)):
        x, y = at(t); hang(x, y + 2, 'sock', mt, 0)
    x, y = at(.66); tuft(c, x, y + 4, 9, 6, TG, 111); x, y = at(.82); tuft(c, x, y + 3, 6, 5, TW, 112)


def bowl(c):
    X, Y = c.XX, c.YY; x0 = 470
    # 门口一只饭盆，比小个子的浴盆还大；一块牌子
    bowl = c.poly([(x0 - 34, G - 9), (x0 - 6, G - 9), (x0 - 9, G), (x0 - 31, G)]); c.put(bowl, TECH, cylk(X, x0 - 34, 28) - 1. * (Y > G - 3)); c.put(c.rect(x0 - 34, G - 10, x0 - 6, G - 9), TECH, 2)
    fish = c.poly([(x0 - 26, G - 6), (x0 - 20, G - 8), (x0 - 16, G - 6), (x0 - 20, G - 3)]) | c.poly([(x0 - 16, G - 6), (x0 - 13, G - 8), (x0 - 13, G - 3)]); c.add(fish, -2.)


# ---------------------------------------------------------------- F 失物招领：上面掉下来的铲子和人，等人来领
def tag(c, x, y, on=None):
    c.put(c.rect(x, y - 3, x, y - 1), ROPE, -1); t = c.rect(x - 2, y, x + 2, y + 5); c.put(t, WHITE, np.where(c.YY == y, 0., -1.)); c.put(c.pts([(x - 1, y + 2), (x, y + 2), (x + 1, y + 2), (x - 1, y + 4), (x, y + 4)]), INK, 0)
    c.put(c.pts([(x, y + 1)]), RED, 0)


def shovel(c, x, y, ln, ang, tagat=None):
    """一把猫砂铲：带漏孔的那种。x,y 是铲头的尖，ang 是柄朝哪（弧度，0=朝上）。"""
    X, Y = c.XX, c.YY
    ux, uy = math.sin(ang), -math.cos(ang)
    hd = c.line([(x, y), (x + ux * 13, y + uy * 13)], 9)
    c.put(hd, TECH, np.where(((X * uy - Y * ux).astype(int)) % 3 == 0, -3., 0.) + 1. * edge(hd, -1, 0))
    c.put(c.line([(x + ux * 13, y + uy * 13), (x + ux * ln, y + uy * ln)], 2), PINKD, 0)
    if tagat: tag(c, int(x + ux * tagat), int(y + uy * tagat) + 2)


def lost_found(c):
    X, Y = c.XX, c.YY
    # 砂堆：从顶上的洞漏下来的猫砂，还在漏。结团的是蓝的
    cx = (HOLE[0] + HOLE[1]) / 2 + 2
    h = 64 * np.clip(1 - np.abs(X - cx) / 78., 0, 1) ** 1.25 + 2 * wave(X, 9, 91) + 1.5 * wave(X, 4, 92)
    pile = (Y >= G - h) & (Y < G) & (h > 1.5)
    d = (Y - (G - h))
    k = np.where(X < cx - 2, 1., -1.) + 1. * (d < 1.5) - 1. * spots(X, Y, 10, 7, 93, .5) + q(.6 * bnoise(X, Y, 5, 3, 94))
    # —— 砂堆里倒栽着一位：两条腿一条尾巴，尾巴上系着招领的签（先画，砂再盖住下半截）
    lx = int(cx) - 30; ly = G - 36
    for i, (ox, lean) in enumerate(((0, -3), (13, 4))):
        leg = c.line([(lx + ox, ly + 10), (lx + ox + lean, ly - 14)], 8); c.put(leg, TW, q(1.2 * relief(leg, 3)) - (i == 1) * 1.)
        fx, fy = lx + ox + lean, ly - 16
        foot = c.ell(fx - 5, fy - 7, fx + 5, fy + 2); c.put(foot, TW, q(1.3 * relief(foot, 3)))
        c.put(c.rect(fx - 2, fy - 3, fx + 1, fy - 1), BEAN, 0); c.put(c.pts([(fx - 3, fy - 5), (fx - 1, fy - 6), (fx + 1, fy - 6), (fx + 3, fy - 5)]), BEAN, 0)
    tail = c.curve([(lx + 7, ly + 6), (lx + 6, ly - 6), (lx + 10, ly - 20), (lx + 18, ly - 29), (lx + 24, ly - 26)], 5, 10); c.put(tail, TW, q(1.2 * relief(tail, 2)))
    c.put(pile, SAND, k)
    c.put(pile & (cellrand(X, Y, 95) < .10), SAND, k - 2); c.put(pile & (cellrand(X, Y, 96) < .05), SAND, k + 2)
    c.put(pile & spots(X, Y, 5, 4, 97, .72) & (d > 5), SANDC, -1)
    tag(c, lx + 21, ly - 21)
    rim = pile & (Y >= G - 2) ; c.add(rim, -1.)
    # 还在漏的一线砂
    r = np.random.default_rng(9)
    for y in range(CEIL - 2, int(G - 64)):
        if r.uniform() < .78: c.put(c.pts([(cx + (1 if r.uniform() < .3 else 0), y)]), SAND, 1)
        if r.uniform() < .2: c.put(c.pts([(cx + int(r.integers(-2, 4)), y)]), SAND, -1)
    shovel(c, cx + 30, G - 26, 40, .5, tagat=30); shovel(c, cx + 56, G - 6, 34, -.35)
    # 招领架：一只隔成四格的箱子，每样东西都系着签
    x0, x1, y0 = 652, 716, G - 74
    m = box(c, x0, y0, x1, G, 561, CARD2)
    tape_v(c, m, x0 + 30, y0, 12, w=5, skew=0); tape_h(c, m, x0, x1, G - 38, 3, mat=TAPE2)
    cells = [(x0 + 5, y0 + 14, x0 + 29, G - 41), (x0 + 36, y0 + 14, x1 - 5, G - 41), (x0 + 5, G - 33, x0 + 29, G - 4), (x0 + 36, G - 33, x1 - 5, G - 4)]
    for (a, b, cc, dd) in cells:
        hh = c.rect(a, b, cc, dd); c.put(hh, DARK2, 0. - 1. * (Y < b + 3) - 1. * (X < a + 2)); cut_edge(c, hh, m)
    a, b, cc, dd = cells[0]; shovel(c, a + 7, dd - 1, 22, .25, tagat=None); shovel(c, a + 15, dd - 1, 20, -.2); tag(c, a + 19, b + 8)
    a, b, cc, dd = cells[1]                                                                     # 一只靴子、一顶矿灯帽
    boot = c.poly([(a + 3, dd), (a + 3, dd - 12), (a + 9, dd - 12), (a + 9, dd - 5), (a + 15, dd - 4), (a + 15, dd)]); c.put(boot, PINKD.new(L=.46), np.where(X < a + 6, 1., -1.)); tag(c, a + 12, dd - 12)
    hat = c.ell(a + 15, dd - 9, a + 26, dd + 6) & (Y <= dd); c.put(hat, YEL, q(1.3 * relief(hat, 3))); c.put(c.rect(a + 19, dd - 8, a + 21, dd - 6), LIT, 0)
    a, b, cc, dd = cells[2]                                                                     # 一筐挖出来的「宝」：全是结了团的砂
    bk = c.poly([(a + 2, dd - 9), (cc - 2, dd - 9), (cc - 4, dd), (a + 4, dd)]); c.put(bk, ROPE, -1. * ((X + Y).astype(int) % 3 == 0) - 1.)
    for (ox, oy) in ((5, 11), (10, 13), (15, 11), (8, 9)): c.put(c.ell(a + ox, dd - oy - 3, a + ox + 5, dd - oy + 1), SANDC, np.where(Y < dd - oy - 1, 0., -1.))
    tag(c, cc - 5, dd - 20)
    a, b, cc, dd = cells[3]                                                                     # 这一格坐着个人，也系着签，在等
    body = c.ell(a + 4, dd - 16, a + 20, dd + 4) & (Y <= dd); c.put(body, TK, q(1.4 * relief(body, 5)))
    head = c.ell(a + 6, dd - 27, a + 18, dd - 15) | c.poly([(a + 6, dd - 21), (a + 6, dd - 30), (a + 11, dd - 25)]) | c.poly([(a + 18, dd - 21), (a + 18, dd - 30), (a + 13, dd - 25)])
    head &= c.rect(a, b, cc, dd); c.put(head, TK, q(1.2 * relief(head, 4)) + 1.); c.put(c.pts([(a + 10, dd - 21), (a + 15, dd - 21)]), LIT, 0); tag(c, a + 12, dd - 13)
    # 牌子：一把铲子、一个问号
    sg = c.rect(x0 + 10, y0 - 20, x1 - 10, y0 - 3); c.put(sg, CARD, np.where(Y == y0 - 20, 1., 0.) - 1. * (X > x1 - 13)); c.put(c.rect(x0 + 30, y0 - 3, x0 + 33, y0), WOOD, -1)
    staples(c, [(x0 + 12, y0 - 18), (x1 - 15, y0 - 18)])
    c.add(c.rect(x0 + 15, y0 - 17, x0 + 20, y0 - 12) | c.rect(x0 + 17, y0 - 12, x0 + 18, y0 - 6), -4.)
    qm = c.pts([(x0 + 28, y0 - 16), (x0 + 29, y0 - 17), (x0 + 30, y0 - 17), (x0 + 31, y0 - 17), (x0 + 32, y0 - 16), (x0 + 32, y0 - 15), (x0 + 31, y0 - 14), (x0 + 30, y0 - 13), (x0 + 30, y0 - 12), (x0 + 30, y0 - 11), (x0 + 30, y0 - 8), (x0 + 30, y0 - 7)])
    c.put(qm | np.roll(qm, 1, 1), RED.new(L=.50), 0)
    can_lamp(c, x1 + 3, y0 - 6, hang=5); c.put(c.rect(x1 - 2, y0 - 11, x1 + 8, y0 - 11), IRON, 0)
    # 地上滚着的胶带卷
    roll(c, 242, G - 7, 7, TAPE2); roll(c, 252, G - 3, 6, TAPEP, flat=True)


def shadows(c, pave):
    X, Y = c.XX, c.YY
    above = (c.mid[G - 1] >= 0)
    sh = np.zeros(c.W, bool)
    for d in range(1, 7): sh |= np.roll(above, d)
    sh &= ~above
    c.add(pave & sh[None, :] & (Y <= G + 2), -1.)
    c.add(pave & above[None, :] & (Y <= G + 1), -1.)


def build_main():
    c = Lay(W, 270)
    pave = ground(c)
    gate(c)
    _, anchor = tape_shop(c)
    tower(c)
    purr_house(c)
    laundry(c, anchor)
    bowl(c)
    lost_found(c)
    ceiling(c)
    shadows(c, pave)
    return c


# ---------------------------------------------------------------- 地底下：压色 + 烛光
DUSK = (.66, .62, .80)
SHAFT = oklch(.86, .04, 225)                                                             # 洞口漏下来的天光


def shaft_mask(XX, YY, grow_=0.):
    cx = (HOLE[0] + HOLE[1]) / 2; t = np.clip((YY - CEIL) / (G - CEIL), 0, 1)
    hw = (HOLE[1] - HOLE[0]) / 2 - 2 + 40 * t + grow_
    return (np.abs(XX - (cx + 6 * t)) < hw) & (YY > CEIL - 6) & (YY < G + 3)


def finish(c, mult=DUSK, fog=None, shaft=True):
    """上色 → 不发光的像素压暗 → 烛光一圈圈叠上去（硬边）→ 洞口的天光。"""
    out = c.render()
    a = out[..., 3] > 0
    em = np.array([m.emis for m in MATS] + [False])[c.mid]
    z = a & ~em
    rgb = out[..., :3].astype(np.float32)
    rgb[z] = rgb[z] * np.array(mult, np.float32)
    if fog:
        rgb[z] = rgb[z] * (1 - fog[1]) + np.array(fog[0], np.float32) * fog[1]
    for (cx, cy, rs, ts, sy) in LIGHTS:
        for r, t in zip(rs, ts):
            m = z & ((c.XX - cx) ** 2 + ((c.YY - cy) / sy) ** 2 <= r * r)
            rgb[m] = rgb[m] * (1 - t) + np.array(GLOWRGB, np.float32) * t
    if shaft:
        for g_, t in ((0, .10), (-9, .12)):
            m = z & shaft_mask(c.XX, c.YY, g_)
            rgb[m] = rgb[m] * (1 - t) + np.array(SHAFT, np.float32) * t
    out[..., :3] = np.clip(np.rint(rgb), 0, 255).astype(np.uint8)
    return out


WALL = Mat(.44, .028, 240, lo=-5, hi=3); WALLR = Mat(.44, .060, 46, lo=-5, hi=3); WALLY = Mat(.56, .070, 88, lo=-5, hi=3)
B_A = Mat(.56, .050, 60, lo=-4, hi=3); B_B = Mat(.50, .050, 52, lo=-4, hi=3); B_W = Mat(.86, .10, 78, emis=True)
GLARE = Mat(.95, .035, 95, emis=True); GLARE2 = Mat(.86, .07, 80, emis=True); GLARE3 = Mat(.70, .08, 60, emis=True)
WW = 960


def build_wall():
    """排气道的内壁（跟镜头 0.62）：一圈圈的肋、铆钉、烟熏的道子、一台早就不转的大风扇；
    左头是通大炮的口子，一大片亮，亮里一根斜着的黑影。壁根下还有一排箱子楼的影子。"""
    global LIGHTS
    keep, LIGHTS = LIGHTS, []
    c = Lay(WW, 270); X, Y = c.XX, c.YY
    xi = X.astype(int); rib = xi % 96
    k = q(1.1 * bnoise(X, Y, 60, 40, 701)) - 1. * spots(X, Y, 16, 30, 702, .45) - 1. * (Y < 60) - 1. * (Y < 30) + 1. * ((Y > 150) & (Y < 200))
    k = k + np.select([rib < 2, rib < 6, rib < 9], [2., 0., -2.], 0.) + 0.
    k = k - 1. * (np.abs(Y - 118) < 1) + 1. * (Y == 120) - 1. * (np.abs(Y - 62) < 1)                     # 横的板缝
    c.put(np.ones_like(X, bool), WALL, k)
    c.put((rib > 12) & (rib < 90) & (xi % 16 == 4) & ((Y == 114) | (Y == 124) | (Y == 66)), WALL, k + 2)   # 铆钉
    soot = (wave(X, 7, 703) > .35) & (Y > 20 + 30 * wave(X, 40, 704)) & (Y < 120 + 60 * wave(X, 23, 705)) & (cellrand(X, 0, 706) < .6)
    c.add(soot, -1.)                                                                                    # 热风熏出来的竖道
    c.put(spots(X, Y, 18, 12, 707, .58) & (Y > 90), WALLR, k - 1)
    # 褪了色的警示条和一个大箭头（风往右吹）
    hz = (Y > 168) & (Y < 178) & (((X + Y).astype(int) // 7) % 2 == 0) & spots(X, Y, 20, 5, 708, -.2); c.put(hz, WALLY, k - 1)
    for ax in (880,):
        ar = c.poly([(ax, 84), (ax + 40, 84), (ax + 40, 74), (ax + 62, 92), (ax + 40, 110), (ax + 40, 100), (ax, 100)]) & spots(X, Y, 8, 8, 709, -.25); c.put(ar, WALLY, k - 1)
    # 大风扇：停了很多年，叶片上晾着东西
    fx, fy, fr = 250, 104, 56
    d = np.hypot(X - fx, Y - fy); ang = np.arctan2(Y - fy, X - fx)
    c.put(d < fr + 7, WALL, np.where(d > fr + 3, 2., -1.) - 1. * (Y > fy + 20))
    c.put(d < fr, DARK, 0. - 1. * (d < fr - 6))
    blade = (d < fr - 3) & (d > 9) & (np.cos(ang * 4 + d * .018 + .6) > .25)
    c.put(blade, WALL, np.where(np.cos(ang * 4 + d * .018 + .6) > .8, 1., -1.) - 2.)
    c.put(d < 10, WALL, np.where(Y < fy - 2, 1., -1.))
    for a_ in np.arange(8) / 8 * 2 * math.pi: c.put(c.pts([(fx + (fr + 5) * math.cos(a_), fy + (fr + 5) * math.sin(a_))]), WALL, 3)
    # 通大炮的口子
    mx, my = 40, 150
    mouth = c.ell(mx - 62, my - 84, mx + 62, my + 110)
    c.put(mouth, GLARE2, 0); c.put(shrink(mouth, 9), GLARE, 0); c.put(mouth & ~shrink(mouth, 3), GLARE3, 0)
    brl = c.poly([(mx - 70, my + 70), (mx - 40, my + 84), (mx + 52, my - 40), (mx + 34, my - 62)]) & mouth; c.put(brl, SIL, 0); c.put(brl & c.poly([(mx - 70, my + 70), (mx - 62, my + 74), (mx + 40, my - 58), (mx + 34, my - 62)]), SIL2, 0)
    ring = grow(mouth, 6) & ~mouth; c.put(ring, WALL, np.where(X < mx, -2., 2.))
    for r_, t in ((150, .06), (112, .08), (84, .10)): c.glow(mx, my, (r_,), GLOWRGB, (t,), clip=~mouth, sy=1.3)
    # 壁根下的箱子楼
    r = np.random.default_rng(12); base = 232; x = 110
    while x < WW:
        if 185 < x < 300: x += 40; continue
        n = int(r.integers(1, 4)); w = int(r.integers(34, 62)); y = base
        for i in range(n):
            h = int(r.integers(22, 40)); ww = w - i * int(r.integers(4, 12)); xx = x + int(r.integers(0, 8)) * i
            mt = B_A if (i + x) % 2 else B_B
            m = c.rect(xx, y - h, xx + ww, y)
            c.put(m, mt, 0. + 1. * (Y < y - h + 2) - 1. * (X > xx + ww - 4) - 1. * spots(X, Y, 11, 9, 800 + x + i, .5) - 1. * (Y > y - 3))
            c.put(c.rect(xx + ww // 2 - 2, y - h, xx + ww // 2 + 2, y - h + int(r.integers(6, 14))), B_A, 2)
            if r.uniform() < .55:
                wx = xx + int(r.integers(5, max(6, ww - 12))); wy = y - h + int(r.integers(8, max(9, h - 12)))
                wm = c.rect(wx, wy, wx + 5, wy + 5) if r.uniform() < .6 else c.ell(wx, wy, wx + 7, wy + 7)
                if r.uniform() < .6: c.put(wm, B_W, 0); light(wx + 3, wy + 3, (14, 8), (.08, .12))
                else: c.put(wm, DARK, 0)
            y -= h
        x += w + int(r.integers(-4, 16))
    c.put(c.rect(0, base, WW, 270), DARK, -1)
    post = c.post; c.post = []
    out = finish(c, mult=(.58, .56, .74), fog=(oklch(.30, .035, 285), .18), shaft=False)
    rgb = out[..., :3].astype(np.float32)
    em = np.array([m.emis for m in MATS] + [False])[c.mid]
    for mask, col, t in post:
        z = mask & ~em; rgb[z] = rgb[z] * (1 - t) + np.array(col, np.float32) * t
    out[..., :3] = np.clip(np.rint(rgb), 0, 255).astype(np.uint8)
    LIGHTS = keep
    return out


def build_shaft():
    """天光：两层硬边的淡蓝，夹在内壁和主层之间。"""
    YY, XX = np.mgrid[0:270, 0:W].astype(np.float32)
    out = np.zeros((270, W, 4), np.uint8)
    for g_, a in ((0, 30), (-9, 52)):
        m = shaft_mask(XX, YY, g_); out[m, :3] = SHAFT; out[m, 3] = a
    return out


F1 = Mat(.24, .035, 300, lo=-3, hi=3, warm=(.05, 60)); F2 = Mat(.21, .035, 290, lo=-3, hi=3)
FWD = 1008


def build_front():
    c = Lay(FWD, 270); X, Y = c.XX, c.YY
    b = c.poly([(-10, 270), (-10, 212), (64, 206), (70, 270)]); c.put(b, F1, 0. + 1. * (Y < 211) - 1. * (X > 60) - 1. * (X.astype(int) % 4 == 0) * (Y > 240))
    c.put(c.poly([(20, 207), (30, 206), (32, 236), (22, 236)]), F2, 1)
    f = c.poly([(64, 206), (92, 196), (94, 200), (66, 211)]); c.put(f, F1, 1)
    R = c.ell(620, 236, 692, 308); d = np.hypot(X - 656, Y - 272); c.put(R, F1, q(1.2 * relief(R, 8)) - 1. * ((d.astype(int) % 5) == 0)); c.put(d < 15, F2, -1)
    st = c.poly([(688, 264), (750, 260), (754, 270), (690, 270)]); c.put(st, F1, 1)
    return c.render()


LAYS = [('wall', .62), ('shaft', 1.), ('main', 1.), ('front', 1.4)]


def compose(L, cam, w=480, skip=()):
    out = Image.new('RGBA', (w, 270), (0, 0, 0, 255))
    for name, f in LAYS:
        if name in skip: continue
        im = L[name]; off = int(round(cam * f))
        t = Image.new('RGBA', (w, 270)); t.paste(im, (-off, 0))
        out = Image.alpha_composite(out, t)
    return out


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True); PV = OUT / '_preview'; PV.mkdir(exist_ok=True); (PV / '.gdignore').touch()
    c = build_main()
    L = {'main': finish(c), 'wall': build_wall(), 'shaft': build_shaft(), 'front': build_front()}
    L = {k: Image.fromarray(v) for k, v in L.items()}
    for k, im in L.items(): im.save(OUT / f'{k}.png')
    strip = compose(L, 0, W); strip.save(PV / '整条巷子.png'); strip.resize((W * 3, 810), Image.NEAREST).save(PV / '整条巷子_3倍.png')
    for cam in (0, 360):
        im = compose(L, cam); im.save(PV / f'cam_{cam}.png'); im.resize((1440, 810), Image.NEAREST).save(PV / f'cam_{cam}_3倍.png')
    for i, x in enumerate(range(0, W, 160)): strip.crop((x, 0, x + 200, 270)).resize((1000, 1350), Image.NEAREST).save(f'/tmp/zx{i}.png')
    # 尺寸对照：人物先用纯色占位，只为了看门的大小
    ph = Image.new('RGBA', (W, 270)); d = ImageDraw.Draw(ph); col = (*oklch(.80, .05, 320), 255)

    def person(x, h):
        w = h * .62 if h > 80 else h * .36
        d.rounded_rectangle((x - w / 2, G - h * .72, x + w / 2, G - 1), w * .3, fill=col); d.ellipse((x - h * .19, G - h * .98, x + h * .19, G - h * .62), fill=col)
        for sx in (-1, 1): d.polygon([(x + sx * h * .17, G - h * .86), (x + sx * h * .15, G - h * 1.08), (x + sx * h * .04, G - h * .94)], fill=col)
    for x, h in ((84, 110), (246, 56), (448, 65), (632, 56)): person(x, h)
    sc = Image.alpha_composite(compose(L, 0, W, skip=('front',)), ph); sc.resize((W * 3, 810), Image.NEAREST).save(PV / '尺寸对照_占位人物_3倍.png')
