"""猫娘宝宝星球 · 5 号炮口广场（pk），场景图（2026-12-25，Claude 云端会话，还没接进游戏）。

怎么跑：python3 tools/cat_planet/pk/pk_art.py   → art/cat_planet/pk/*.png 和 _preview/

画的是「咚」的那一下：炮口刚打完一发，广场上所有人捂着耳朵闭着眼，只有炮口沿上那窝鸟飞了起来。
主层 720×270，路面在 y=226（和窝街一样）。画图库 kit.py 是从窝街（PR 16）抄来的同一份。
炮管：和水平成 45°，朝右上；半宽 26 格（外径 52），炮口箍半宽 32。大炮那边定了数再回来对。
人物是纯色占位（ppl.png 单独一层），造型等人物线程。
"""
import sys, math
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'art' / 'cat_planet' / 'pk'
G = 226
MW = 800
SX = 80                                                 # 观礼台和小卖部是按 720 宽画的，整体往右挪这么多

# ---------------------------------------------------------------- 颜色（和窝街同一套）
CREAM = Mat(.80, .032, 86); CREAMD = Mat(.72, .036, 78)
YEL = Mat(.745, .092, 88); YELD = Mat(.66, .098, 76); YELF = Mat(.775, .082, 90)
PINK = Mat(.72, .058, 22); PINKD = Mat(.62, .070, 16)
ROPE = Mat(.67, .052, 78); ROPEW = Mat(.77, .040, 86)
WOOD = Mat(.52, .046, 56); WOODD = Mat(.43, .042, 48)
CARD = Mat(.645, .058, 66); CARDD = Mat(.57, .060, 58)
DARK = Mat(.30, .036, 332, lo=-3); DARK2 = Mat(.36, .040, 340, lo=-3)
IRON = Mat(.42, .022, 262); TECH = Mat(.60, .026, 212); TECHD = Mat(.48, .030, 222)
STEEL = Mat(.585, .024, 228); STEELD = Mat(.50, .028, 236)                    # 炮管
RUST = Mat(.52, .070, 46)
CONC = Mat(.715, .016, 84); CONCD = Mat(.62, .020, 70)                        # 硬地
EARTH = Mat(.43, .036, 38); STONED = Mat(.62, .026, 60)
CY = Mat(.88, .085, 196, emis=True); CYD = Mat(.70, .085, 205, emis=True); CYX = Mat(.52, .060, 214)
WARM = Mat(.92, .075, 88, emis=True); WARMD = Mat(.82, .105, 72, emis=True)
ORG = Mat(.76, .13, 58, emis=True)
GLASS = Mat(.56, .036, 215); GREEN = Mat(.55, .075, 132); GREEND = Mat(.44, .060, 150)
WHITE = Mat(.87, .018, 90); RED = Mat(.60, .105, 28); BLUE = Mat(.58, .055, 245); LILAC = Mat(.66, .045, 305)
INK = Mat(.38, .030, 300); TWIG = Mat(.47, .050, 62)
SMOKE = Mat(.90, .018, 80, lo=-3, hi=2)
PH = Mat(.47, .034, 318, lo=-3, hi=2)                                          # 占位人物
CYRGB = oklch(.88, .085, 196); WARMRGB = oklch(.92, .09, 82); ORGRGB = oklch(.80, .12, 60)

# 炮：口的中心、方向
MX, MY = 232., 62.
UX, UY = math.cos(math.radians(45)), -math.sin(math.radians(45))
NX, NY = -UY, UX                                        # 朝右下（背光那一侧）
HW = 26.


def q(x):
    return np.rint(x)


def cylk(X, x0, w):
    t = (X - x0) / max(1., w)
    return np.select([t < .12, t < .38, t < .62, t < .84], [1., 2., 0., -1.], -2.)


def scribble(c, x, y, w, rows, mat, seed, k=0., gap=2, on=None):
    r = np.random.default_rng(seed)
    for j in range(rows):
        xx = x
        while xx < x + w - 1:
            n = int(r.integers(1, 4))
            m = c.rect(xx, y + j * gap, min(x + w - 1, xx + n - 1), y + j * gap)
            if on is not None: m &= on
            c.put(m, mat, k); xx += n + 1


def fringe(c, x0, x1, y, mat, seed, ln=4, k=0.):
    r = np.random.default_rng(seed)
    for x in range(int(x0), int(x1) + 1):
        if r.uniform() < .22: continue
        n = int(r.integers(1, ln + 1))
        c.put(c.rect(x, y, x, y + n - 1), mat, k - (x % 2) - (n > ln - 1))


FONT = {'0': '111101101101111', '1': '010110010010111', '2': '111001111100111', '3': '111001111001111', '4': '101101111001001',
        '5': '111100111001111', '6': '111100111101111', '7': '111001001001001', '8': '111101111101111', '9': '111101111001111'}


def digit(c, x, y, ch, mat, k=0.):
    c.put(c.pts([(x + i % 3, y + i // 3) for i, b in enumerate(FONT[ch]) if b == '1']), mat, k)


def plank(c, x0, y0, x1, y1, seed, mat=WOOD, horiz=True):
    X, Y = c.XX, c.YY
    m = c.rect(x0, y0, x1, y1)
    g = Y if horiz else X
    k = q(.9 * wave(g * 3 + (X if horiz else Y) * .15, 5, seed)) - 1. * spots(X, Y, 9 if horiz else 3, 3 if horiz else 9, seed + 1, .55)
    k = k + (1. * (Y == y0) - 1. * (Y == y1) if horiz else 1. * (X == x0) - 1. * (X == x1))
    c.put(m, mat, k); return m


# ---------------------------------------------------------------- 地面和地下
def ground(c):
    X, Y = c.XX, c.YY
    slab = c.rect(0, G, c.W, G + 8)
    edges = np.cumsum(np.random.default_rng(15).integers(38, 71, 40)); i = np.searchsorted(edges, X); gap = np.isin(X, edges)
    k = q((cellrand(i, 1, 4) - .5) * 1.5)
    k = k + 1. * (Y == G) - 1. * (Y >= G + 6) - 2. * (gap & (Y > G)) - 1. * spots(X, Y * 2, 13, 7, 8, .52)
    c.put(slab, CONC, k)
    r = np.random.default_rng(31)                              # 裂缝：从上沿斜着下去几格
    for x in (58, 158, 243, 297, 371, 428, 506, 583, 655, 699):
        xx = x
        for y in range(G + 1, G + int(r.integers(4, 9))):
            c.put(c.pts([(xx, y)]), CONCD, -2); xx += int(r.integers(-1, 2))
    for x in (117, 268, 349, 471, 612):                        # 缺角
        c.put(c.poly([(x, G), (x + 4, G), (x + 1, G + 2)]), CONCD, -2)
    # 地上刷的黄线：正面只看得见上沿那一行，隔一段一道
    c.put(slab & (Y == G) & (X > 118) & (X < 470) & ((X.astype(int) // 7) % 2 == 0) & (cellrand(X, 3, 17) > .18), YELF, 0)
    bed = c.rect(0, G + 9, c.W, G + 11)
    c.put(bed, CONCD, q(-2 + .8 * bnoise(X, Y, 7, 2, 3)) - 1. * ((X.astype(int) * 7 + Y.astype(int) * 3) % 11 == 0))
    soil = c.rect(0, G + 12, c.W, c.H)
    lay_ = np.floor((Y - G - 12 + 2.5 * wave(X, 37, 2)) / 7)
    k = q((cellrand(lay_, 2, 6) - .5) * 1.8 - (Y - G - 12) / 16. + .7 * bnoise(X, Y, 13, 4, 9))
    k = k - 1. * spots(X, Y, 6, 3, 12, .66) + 1. * (cellrand(X, Y, 14) < .012)
    c.put(soil, EARTH, k)
    for x, y, w in ((183, 250, 9), (300, 258, 7), (355, 246, 11), (455, 259, 8), (540, 248, 9), (640, 256, 10), (702, 247, 6)):
        m = c.ell(x, y, x + w, y + w * .55); c.put(m, STONED, q(-2 + 1.6 * relief(m, 3)))
    for x, y in ((222, 256), (410, 250), (598, 262)):         # 埋着的鱼骨
        c.put(c.rect(x, y, x + 8, y), WHITE, -3); c.put(c.pts([(x + 2, y - 1), (x + 2, y + 1), (x + 4, y - 1), (x + 4, y + 1), (x + 6, y - 1), (x + 6, y + 1), (x + 9, y - 1), (x + 9, y + 1)]), WHITE, -3)
    # 检修井（通到大炮的炮管中段）：铁盖盖着，缝里漏青光
    sh = c.rect(124, G + 3, 142, c.H); c.put(sh, DARK, q(.6 * bnoise(X, Y, 5, 9, 41)) - 1. * (X > 137))
    c.put(sh & ((X == 124) | (X == 142)), CONCD, -3)
    c.put(sh & ((X == 128) | (X == 133)), IRON, 0); c.put(sh & (X > 128) & (X < 133) & ((Y.astype(int) - G) % 5 == 0), IRON, 1)
    c.glow(133, c.H + 4, (40, 28, 18), CYRGB, (.10, .13, .18), clip=sh)
    lid = c.rect(121, G - 2, 145, G + 1); c.put(lid, IRON, np.where(Y == G - 2, 2., np.where(Y == G - 1, 0., -2.)) - 1. * (X > 138))
    c.put(lid & (Y == G - 1) & ((X.astype(int) + 1) % 4 == 0), IRON, -2)
    c.put(c.rect(131, G - 4, 135, G - 3), IRON, 1); c.put(c.pts([(132, G - 3), (134, G - 3)]), DARK, 0)       # 提手
    c.put(c.rect(123, G + 2, 143, G + 2), CYD, 0); c.put(c.rect(127, G + 2, 134, G + 2), CY, 0)
    c.glow(133, G + 2, (11, 6), CYRGB, (.12, .2), sy=.45)
    return slab


# ---------------------------------------------------------------- 炮口
def cannon(c):
    X, Y = c.XX, c.YY
    a_ = (X - MX) * UX + (Y - MY) * UY            # 沿炮身：0 在口上，往里是负的
    b_ = (X - MX) * NX + (Y - MY) * NY            # 横着：负 = 朝光（左上）
    t = b_ / HW
    below = Y > G + 8
    # 地下：混凝土套筒
    slv = (np.abs(b_) < HW + 7) & below
    c.put(slv, CONCD, q(-1 + .8 * bnoise(X, Y, 9, 6, 51)) - 1. * (b_ > HW * .4) - 1. * ((a_.astype(int) % 13) == 0))
    brl = (a_ < 0) & (np.abs(b_) < HW) & ~((Y >= G) & (Y <= G + 8))       # 硬地的切面挡在前面
    k = np.select([t < -.80, t < -.42, t < .12, t < .58], [1., 2., 0., -1.], -2.)
    k = k - 1. * spots(a_, b_, 34, 7, 52, .74) + 1. * ((cellrand(np.floor(a_ / 2), np.floor(b_ / 2), 53) < .03) & (t < .1))
    c.put(brl, STEEL, k)
    # 一节节的钢板：接缝一道暗线，线后面一排铆钉
    for a0 in (-44, -84, -124, -164, -204, -244):
        c.add(brl & (np.abs(a_ - a0) < .7), -1.)
        c.add(brl & (np.abs(a_ - a0 + 3) < .7) & ((np.floor(b_ + 100).astype(int) % 6) == 0), 1.)
    # 锈水：从箍和接缝往下淌（往地心方向）
    r = np.random.default_rng(54)
    for i in range(26):
        a0 = -r.uniform(20, 235); b0 = r.uniform(-HW * .5, HW * .9)
        x0, y0 = MX + UX * a0 + NX * b0, MY + UY * a0 + NY * b0
        n = int(r.integers(4, 13))
        m = c.rect(x0, y0, x0, y0 + n) & brl
        c.put(m, RUST, np.clip(k, -3, 1) - 1.)
    # 箍
    for a0, w, ex in ((-66, 5, 2.5), (-126, 6, 3), (-136, 3, 2), (-186, 5, 2.5)):
        ring = (a_ > a0) & (a_ < a0 + w) & (np.abs(b_) < HW + ex)
        tt = b_ / (HW + ex)
        c.put(ring, STEELD, np.select([tt < -.7, tt < -.2, tt < .45], [2., 3., 0.], -2.) - 1. * (a_ < a0 + 1.2))
        c.add(brl & (a_ < a0) & (a_ > a0 - 3) & ~ring, -1.)
    # 炮口箍：最厚的一圈，上面刷的黄黑条（掉了一半漆）
    HM = HW + 6
    ring = (a_ > -16) & (a_ <= 0) & (np.abs(b_) < HM); tt = b_ / HM
    kr = np.select([tt < -.74, tt < -.3, tt < .3, tt < .7], [2., 3., 1., 0.], -2.)
    c.put(ring, STEELD, kr - 1. * (a_ < -14.6))
    stripe = ring & (a_ > -12) & (a_ < -4) & ((np.floor((b_ + 200) / 7).astype(int)) % 2 == 0) & (cellrand(np.floor(a_ / 3), np.floor(b_ / 3), 55) > .12)
    c.put(stripe, YELD, kr - 1.)
    c.add(brl & (a_ < -16) & (a_ > -20), -1.)
    # 口：一道黑，里面还亮着（刚打完）
    mouth = (a_ > -3.2) & (a_ <= 0) & (np.abs(b_) < HW - 3)
    c.put(mouth, DARK, -2); c.put(mouth & (np.abs(b_) < HW - 9) & (a_ > -2.2), WARMD, 0); c.put(mouth & (np.abs(b_) < HW - 16) & (a_ > -1.6), WARM, 0)
    c.glow(MX, MY, (30, 20, 12), WARMRGB, (.08, .12, .16), clip=ring | brl)
    # 检修梯：贴在朝光那一面的上沿外头，两根杆、一格格的横档
    for off in (HW + 2., HW + 6.):
        rail = (np.abs(-b_ - off) < .6) & (a_ < -18) & (a_ > -216) & ~below
        c.put(rail & (c.mid != STEELD.id), IRON, 1 if off > HW + 3 else -1)
    rung = (-b_ > HW + 2) & (-b_ < HW + 6) & (a_ < -20) & (a_ > -214) & ((np.floor(-a_).astype(int) % 6) == 0) & ~below
    c.put(rung & (c.mid != STEELD.id), IRON, 0)
    # 一排检修灯，坏了两盏
    for i, a0 in enumerate(range(-30, -230, -19)):
        px, py = MX + UX * a0 + NX * 6, MY + UY * a0 + NY * 6
        if py > G - 10: continue
        if i in (2, 5): c.put(c.pts([(px, py), (px + 1, py)]), CYX, -2)
        else:
            c.put(c.pts([(px, py), (px + 1, py)]), CYD, 0); c.put(c.pts([(px, py)]), CY, 0); c.glow(px + .5, py, (4,), CYRGB, (.14,), clip=brl)
    # 炮身上刷的编号
    for i, ch in enumerate('50'):
        px, py = MX + UX * (-98 - i * 7) + NX * (-13), MY + UY * (-98 - i * 7) + NY * (-13)
        digit(c, int(px), int(py), ch, WHITE, -1)
    # 拴晾衣绳的那一圈麻绳
    rope = (a_ > -62) & (a_ < -58.6) & (np.abs(b_) < HW + 1)
    c.put(rope, ROPE, np.select([t < -.6, t < 0, t < .5], [1., 2., 0.], -2.) - 1. * ((np.floor(b_ + 100).astype(int) % 3) == 0))
    # 出地面的地方：一圈钢座，黄黑警示条，四颗大螺栓
    col = c.rect(22, G - 9, 116, G - 1) | c.rect(18, G - 3, 120, G - 1)
    kc = np.where(Y == G - 9, 2., np.where(Y >= G - 2, -1., 0.)) - 1. * spots(X, Y, 9, 3, 56, .55)
    c.put(col, STEELD, kc)
    c.put(c.rect(24, G - 7, 114, G - 4) & (((X + (Y - G) * 1.).astype(int) // 6) % 2 == 0) & ~spots(X, Y, 7, 4, 57, .7), YELD, -1)
    for x in (20, 46, 92, 117):
        c.put(c.rect(x, G - 4, x + 2, G - 3), IRON, 1); c.put(c.pts([(x + 2, G - 3)]), IRON, -2)
    c.cast(col, 0, -1, 0)
    # 炮身压在钢座上的影子、炮身底下那一片地的影子
    c.add(brl & (Y > G - 14) & (Y <= G - 9), -1.)
    # 栏杆：三根铁桩拉一条链子，中间一根被撞歪了
    for x, lean in ((6, 0), (150, 2)):
        c.put(c.line([(x, G - 1), (x + lean, G - 24)], 2), IRON, 1); c.put(c.rect(x - 2, G - 2, x + 3, G - 1), IRON, -1)
        c.put(c.rect(x + lean - 1, G - 27, x + lean + 2, G - 25), YELD, 0)
    for xa, xb, ya, yb in ((0, 6, G - 17, G - 22), (118, 152, G - 15, G - 22)):
        for xx in range(xa, xb + 1):
            tt_ = (xx - xa) / max(1, xb - xa); yy = ya + (yb - ya) * tt_ + 5 * 4 * tt_ * (1 - tt_) * (xb - xa > 10)
            c.put(c.pts([(xx, yy)]), IRON, 1 if xx % 2 else -1)
    return a_, b_, brl | ring


def nest_and_mast(c):
    """炮口沿上：一窝鸟的窝，和通往天线林的那根桅杆。"""
    X, Y = c.XX, c.YY
    # 桅杆：从炮口箍的后沿竖着上去，出画
    bx, by = 197, 46
    c.put(c.rect(bx, 0, bx + 1, by), IRON, np.where(X == bx, 1., -1.))
    c.put(c.rect(bx - 2, by - 2, bx + 3, by), IRON, 1)
    for y in range(4, by - 3, 5): c.put(c.rect(bx - 2, y, bx + 3, y), IRON, 0)               # 脚蹬
    for y, w in ((6, 13), (11, 9), (16, 12), (22, 7)):                                     # 鱼骨天线
        c.put(c.rect(bx - w, y, bx + w + 1, y), TECH, 1); c.put(c.pts([(bx - w, y - 1), (bx + w + 1, y - 1)]), TECH, 1)
    c.put(c.line([(bx + 1, 26), (bx + 22, by + 15)], 1) & (c.mid < 0), IRON, -1)             # 拉线
    c.put(c.pts([(bx, 1)]), ORG, 0)
    # 窝：搭在炮口最高的那个角上。草棍、一截毛线、两根羽毛
    nx, ny = 211, 37
    ne = c.ell(nx - 9, ny - 3, nx + 9, ny + 5) & (Y >= ny - 1)
    c.put(ne, TWIG, q(1.4 * relief(ne, 3)) - 1. * (((X * 2 + Y * 3).astype(int) % 5) == 0) + 1. * (((X * 3 - Y * 2).astype(int) % 7) == 0))
    r = np.random.default_rng(61)
    for i in range(11):
        x0 = nx + r.uniform(-9, 9); y0 = ny + r.uniform(-1, 4); d = r.uniform(-1, 1)
        c.put(c.line([(x0, y0), (x0 + 5 * d, y0 - r.uniform(1, 4))], 1), TWIG, int(r.integers(-2, 2)))
    c.put(c.curve([(nx - 7, ny + 3), (nx - 11, ny + 8), (nx - 9, ny + 13), (nx - 12, ny + 17)], 1), PINK, 0)     # 垂下来的毛线
    c.put(c.pts([(nx - 2, ny - 2), (nx - 1, ny - 2), (nx + 3, ny - 2)]), WHITE, 0)                               # 两颗蛋的顶
    c.put(c.pts([(nx - 2, ny - 1), (nx - 1, ny - 1), (nx + 3, ny - 1), (nx + 4, ny - 1)]), WHITE, -1)


def birds(c):
    """全家飞起来的那一下。每只都不一样：翅膀举着的、压下去的、还有一只小的落在最后。"""
    def bird(x, y, up, face=1, small=False, mat=WHITE):
        f = face
        body = [(x, y), (x + f, y), (x + 2 * f, y)] if not small else [(x, y), (x + f, y)]
        c.put(c.pts(body), mat, 0); c.put(c.pts([(x + (3 if not small else 2) * f, y - 1)]), mat, 1)         # 头
        c.put(c.pts([(x + (4 if not small else 3) * f, y - 1)]), YELD, 0)                                   # 嘴
        c.put(c.pts([(x - f, y), (x - 2 * f, y + 1)] if not small else [(x - f, y)]), mat, -2)               # 尾
        if up == 1: w = [(x, y - 1), (x + f, y - 1), (x, y - 2), (x - f, y - 2), (x - f, y - 3), (x - 2 * f, y - 4)]
        elif up == 0: w = [(x - f, y - 1), (x, y - 1), (x + f, y - 1), (x - 2 * f, y - 1), (x - 3 * f, y - 2), (x - 4 * f, y - 2)]
        else: w = [(x, y + 1), (x + f, y + 1), (x - f, y + 2), (x, y + 2), (x - f, y + 3), (x - 2 * f, y + 4)]
        if small: w = w[:4]
        c.put(c.pts(w), TECHD, 0)
    bird(226, 22, 1); bird(238, 9, -1, 1); bird(176, 20, 0, -1); bird(160, 34, 1, -1)
    bird(214, 6, 1, -1, mat=CREAM); bird(222, 30, 1, 1, small=True); bird(181, 31, -1, -1, small=True); bird(170, 9, 0, -1, small=True)
    for x, y in ((222, 40), (186, 42), (168, 26)):                                   # 飘下来的羽毛
        c.put(c.pts([(x, y), (x + 1, y + 1)]), WHITE, -1)


def smoke(c):
    """口上：一圈烟环（斜着看是个扁圈），后面跟着散开的几团；一个亮点已经快出画了。"""
    X, Y = c.XX, c.YY
    # 烟环：侧面看是一条鼓鼓的横杠，中间一道缝。离口远的那圈大，口边上还有一小圈刚出来的
    r = np.random.default_rng(66)
    for d, rb, rr_, k0 in ((30, 30, 6.5, 0), (12, 19, 4., -1)):
        cx, cy = MX + UX * d, MY + UY * d
        m = np.zeros((c.H, c.W), bool)
        for b0 in np.arange(-rb, rb + 1, rr_ * 1.1):
            rad = rr_ * (1. - .35 * (abs(b0) / rb) ** 2) * r.uniform(.85, 1.15); a0 = r.uniform(-1.5, 1.5) - 3 * (abs(b0) / rb) ** 2
            px, py = cx + UX * a0 + NX * b0, cy + UY * a0 + NY * b0
            m |= c.ell(px - rad, py - rad, px + rad, py + rad)
        a_ = (X - cx) * UX + (Y - cy) * UY; b_ = (X - cx) * NX + (Y - cy) * NY
        slit = (np.abs(a_ + 1) < 1.2) & (np.abs(b_) < rb * .55)
        c.put(m, SMOKE, k0 + q(1.3 * relief(m, rr_ * .8)) - 1. * (b_ > rb * .5))
        c.put(m & slit, SMOKE, k0 - 2)
    for (px, py, r_, k0) in ((300, 20, 6, 0), (307, 14, 4, 1), (293, 27, 4, -1)):
        m = c.ell(px - r_, py - r_ * .8, px + r_, py + r_ * .8); c.put(m, SMOKE, k0 + q(1.2 * relief(m, r_ * .7)))
    # 亮点和尾巴
    for i in range(22):
        x, y = int(318 - i * .9), int(3 + i * .9)
        if i % 3 != 2 and i > 1: c.tint(c.pts([(x, y)]), (235, 250, 250), max(.15, .9 - i * .035))
    c.put(c.rect(318, 1, 319, 2), CY, 0); c.glow(318.5, 1.5, (5, 3), CYRGB, (.25, .4))
    # 地上：钢座两边被震起来的灰
    for (px, py, r_) in ((14, G - 4, 5), (8, G - 8, 3), (124, G - 5, 4), (112, G - 12, 3), (160, G - 3, 3)):
        m = c.ell(px - r_, py - r_ * .7, px + r_, py + r_ * .7); c.put(m, SMOKE, q(1.0 * relief(m, r_ * .7)) - 2)


# ---------------------------------------------------------------- 广场上的东西
def sign(c):
    """记数牌：一只往上看的眼睛打了叉，后面四位翻牌。最后一位正翻到一半。"""
    X, Y = c.XX, c.YY
    x0, y0, x1, y1 = 188, G - 76, 248, G - 44
    for x in (x0 + 5, x1 - 6): plank(c, x, y1, x + 2, G - 1, 71 + x, WOODD, False)
    bd = c.rect(x0, y0, x1, y1)
    c.put(bd, CREAM, q(.7 * bnoise(X, Y, 11, 7, 72)) - 1. * spots(X, Y, 9, 7, 73, .55) - 1. * (Y > y1 - 3))
    fr = bd & ~c.rect(x0 + 2, y0 + 2, x1 - 2, y1 - 2); c.put(fr, WOOD, np.where((Y <= y0 + 1) | (X <= x0 + 1), 1., -1.))
    c.put(c.pts([(x0 + 1, y0 + 1), (x1 - 1, y0 + 1), (x0 + 1, y1 - 1), (x1 - 1, y1 - 1)]), IRON, 1)
    # 眼睛（往上看）+ 上面一个小箭头 + 红叉
    ex, ey = x0 + 11, y0 + 11
    eye = c.ell(ex - 5, ey - 3, ex + 5, ey + 3); c.put(eye, WHITE, 1); c.put(eye & ~shrink(eye, 1), INK, 0)
    c.put(c.rect(ex - 1, ey - 2, ex + 1, ey - 1), INK, 0)
    c.put(c.pts([(ex, ey - 7), (ex - 1, ey - 6), (ex, ey - 6), (ex + 1, ey - 6), (ex, ey - 5)]), INK, 0)
    c.put(c.line([(ex - 6, ey + 5), (ex + 6, ey - 6)], 1) | c.line([(ex - 5, ey + 6), (ex + 7, ey - 5)], 1), RED, 0)
    # 翻牌
    for i, ch in enumerate('1460'):
        fx = x0 + 19 + i * 10
        fl = c.rect(fx, y0 + 4, fx + 7, y0 + 17); c.put(fl, INK, np.where(Y <= y0 + 10, 1., 0.))
        pts = [(fx + 1 + (j % 3) * 2 + dx, y0 + 6 + (j // 3) * 2 + dy) for j, b in enumerate(FONT[ch]) if b == '1' for dx in (0, 1) for dy in (0, 1)]
        c.put(c.pts(pts), CREAM, 2)
        c.add(fl & (Y == y0 + 10), -1.)
    # 底下贴的小纸条和一排划的道道（以前是手记的）
    c.put(c.rect(x0 + 5, y0 + 21, x0 + 17, y0 + 27), WHITE, -1); scribble(c, x0 + 6, y0 + 22, 11, 2, INK, 74)
    for i in range(9):
        c.put(c.rect(x0 + 21 + i * 2 + (i // 5) * 3, y0 + 21, x0 + 21 + i * 2 + (i // 5) * 3, y0 + 26), INK, 1)
    c.put(c.line([(x0 + 20, y0 + 25), (x0 + 30, y0 + 22)], 1), INK, 1)
    c.cast(bd, 2, 2, 1., on=(c.mid == WOODD.id))
    # 牌顶上蹲着积的灰和一坨鸟屎
    c.put(c.pts([(x0 + 30, y0), (x0 + 31, y0), (x0 + 31, y0 + 1)]), WHITE, 1)


def telescope(c, x=266):
    """投币望远镜：对着天。镜筒上晾着一双袜子，投币口贴了封条。"""
    X, Y = c.XX, c.YY
    c.put(c.poly([(x - 6, G - 1), (x - 3, G - 6), (x + 4, G - 6), (x + 7, G - 1)]), IRON, cylk(X, x - 6, 14))
    post = c.rect(x - 1, G - 40, x + 2, G - 7); c.put(post, TECHD, cylk(X, x - 1, 4))
    box = c.rrect(x - 4, G - 34, x + 5, G - 24, 1); c.put(box, TECH, cylk(X, x - 4, 10) - 1. * (Y > G - 27))
    c.put(c.rect(x - 1, G - 31, x + 1, G - 30), INK, 0); c.put(c.line([(x - 3, G - 33), (x + 4, G - 27)], 1) & box, WHITE, 0)     # 投币口和封条
    # 镜筒：两个筒并排（侧面只见一个），斜着朝右上
    ax, ay, bx, by = x - 9, G - 37, x + 12, G - 55
    L_ = math.hypot(bx - ax, by - ay); ux, uy = (bx - ax) / L_, (by - ay) / L_; nx, ny = -uy, ux
    a_ = (X - ax) * ux + (Y - ay) * uy; b_ = (X - ax) * nx + (Y - ay) * ny
    tb = (a_ > 0) & (a_ < L_) & (np.abs(b_) < 4.2)
    c.put(tb, TECH, np.select([b_ < -2.4, b_ < -.6, b_ < 1.8], [1., 2., 0.], -2.) - 1. * spots(X, Y, 5, 4, 81, .55))
    c.put(tb & (a_ > L_ - 3), IRON, np.where(b_ < 0, 1., -1.)); c.put(tb & (a_ < 3), IRON, np.where(b_ < 0, 0., -2.))
    c.put(tb & (np.abs(a_ - L_ * .5) < 1), TECHD, 0)
    c.put(c.rect(x - 1, G - 44, x + 2, G - 40), IRON, 0)
    # 袜子：搭在镜筒上
    for dx, m_, n in ((-2, PINK, 9), (3, CREAM, 7)):
        sx, sy = x + dx, G - 50 - dx
        s = c.rect(sx, sy, sx + 2, sy + n) | c.rect(sx, sy + n - 1, sx + 4, sy + n)
        c.put(s, m_, np.where(X == sx, 1., -1.) - 1. * ((Y.astype(int) % 3) == 0))
    # 小个子用的踏脚凳
    plank(c, x + 9, G - 9, x + 19, G - 8, 82, WOOD); c.put(c.rect(x + 10, G - 7, x + 10, G - 1) | c.rect(x + 18, G - 7, x + 18, G - 1), WOODD, 0)


def bench(c, x0=300):
    """长椅：背对着炮。铁脚、三条木板的靠背，上面一只毛线篮。"""
    X, Y = c.XX, c.YY
    x1 = x0 + 62
    for x in (x0 + 4, x1 - 6):
        c.put(c.rect(x, G - 40, x + 2, G - 1), IRON, np.where(X == x, 1., -1.)); c.put(c.rect(x - 2, G - 2, x + 4, G - 1), IRON, 0)
        c.put(c.line([(x + 2, G - 21), (x + 9, G - 21)], 1), IRON, 0)
    for i, y in enumerate((G - 39, G - 33, G - 27)):
        plank(c, x0, y, x1, y + 3, 90 + i, WOOD)
    plank(c, x0 - 2, G - 21, x1 + 2, G - 18, 94, WOOD)
    c.add(c.rect(x0, G - 17, x1, G - 16) & (c.mid >= 0), -2.)
    # 靠背上被爪子磨的一段
    c.put(c.rect(x0 + 22, G - 39, x0 + 30, G - 37), ROPEW, 0)
    # 毛线篮
    bx = x1 - 20
    bk = c.poly([(bx, G - 28), (bx + 13, G - 28), (bx + 11, G - 22), (bx + 2, G - 22)]); c.put(bk, ROPE, cylk(X, bx, 14) - 1. * ((X.astype(int) + Y.astype(int)) % 2 == 0))
    for dx, m_ in ((2, PINK), (7, BLUE)):
        b = c.ell(bx + dx, G - 33, bx + dx + 6, G - 27) & (Y < G - 28); c.put(b, m_, q(1.4 * relief(c.ell(bx + dx, G - 33, bx + dx + 6, G - 27), 3)))
    c.put(c.curve([(bx + 12, G - 29), (bx + 17, G - 25), (bx + 15, G - 19)], 1), BLUE, 0)


def beacon_pole(c, x=398):
    """广播杆：两只喇叭，顶上一盏转灯（发射的时候亮）。晾衣绳的另一头拴在这儿。"""
    X, Y = c.XX, c.YY
    b = c.poly([(x - 5, G - 1), (x - 3, G - 14), (x + 4, G - 14), (x + 6, G - 1)]); c.put(b, IRON, cylk(X, x - 5, 12) - 1. * spots(X, Y, 4, 5, 101, .5))
    c.put(c.rect(x - 7, G - 2, x + 8, G - 1), IRON, np.where(Y == G - 2, 2., -1.))
    pole = c.rect(x - 1, G - 132, x + 1, G - 15); c.put(pole, TECHD, np.select([X == x - 1, X == x], [1., 0.], -2.) - 1. * spots(X, Y, 2, 9, 102, .5))
    for y in (G - 52, G - 96): c.put(c.rect(x - 2, y, x + 2, y + 1), IRON, 1)
    # 贴的告示（掉了一个角）
    nt = c.poly([(x - 4, G - 46), (x + 4, G - 46), (x + 4, G - 35), (x - 1, G - 35), (x - 4, G - 38)]); c.put(nt, WHITE, -1 - 1. * (Y > G - 38)); scribble(c, x - 3, G - 44, 7, 3, INK, 103, on=nt)
    # 喇叭：一只朝左一只朝右
    for f in (-1, 1):
        hx, hy = x + f * 2, G - 112 + (3 if f > 0 else 0)
        horn = c.poly([(hx, hy - 2), (hx + f * 12, hy - 7), (hx + f * 12, hy + 7), (hx, hy + 2)])
        c.put(horn, CREAMD if f < 0 else TECH, np.where(Y < hy - 1, 1., np.where(Y > hy + 2, -2., 0.)))
        c.put(c.rect(min(hx + f * 12, hx + f * 13), hy - 8, max(hx + f * 12, hx + f * 13), hy + 8), IRON, np.where(Y < hy, 1., -1.))
    # 转灯
    c.put(c.rect(x - 4, G - 135, x + 4, G - 133), IRON, np.where(Y == G - 135, 2., 0.))
    lamp = c.rrect(x - 3, G - 143, x + 3, G - 136, 2); c.put(lamp, ORG, 0); c.put(c.rect(x - 1, G - 142, x, G - 138), WARM, 0)
    c.put(c.rect(x - 2, G - 144, x + 2, G - 144), IRON, 1)
    c.glow(x, G - 140, (26, 17, 10), ORGRGB, (.07, .11, .16))
    return x, G - 126


def laundry(c, p0, p1):
    """从炮管拉到广播杆的晾衣绳。这一下的气浪把衣服全掀向右边。"""
    X, Y = c.XX, c.YY
    (x0, y0), (x1, y1) = p0, p1
    f = lambda x: y0 + (y1 - y0) * (x - x0) / (x1 - x0) + 9 * 4 * ((x - x0) / (x1 - x0)) * (1 - (x - x0) / (x1 - x0))
    c.put(c.line([(x, f(x)) for x in range(int(x0), int(x1) + 1, 3)] + [(x1, y1)], 1) & (c.mid != STEELD.id), ROPE, -2)

    def hang(x, pts, mat, seed, k0=0., stripes=None, pegs=(0,)):
        """pts 是相对夹子的多边形，已经是被吹斜的样子。"""
        y = f(x)
        m = c.poly([(x + px, y + py) for px, py in pts])
        k = q(k0 + 1.1 * wave(X * .8 - Y * .9, 5, seed) + .6 * relief(m, 4))
        c.put(m, mat, k)
        if stripes is not None: c.put(m & (((X + Y).astype(int) // 3) % 3 == 0), stripes, k)
        c.add(edge(m, 1, 1), -1.)
        for px in pegs: c.put(c.rect(x + px, f(x + px) - 1, x + px, f(x + px) + 1), WOOD, 1)
        return m

    # 一件巨大的毛衣（袖子甩起来）
    hang(256, [(0, 0), (30, -1), (34, 3), (47, 10), (44, 16), (33, 12), (38, 30), (16, 37), (8, 16), (-6, 26), (-11, 22), (-3, 5)], PINK, 111, stripes=PINKD, pegs=(2, 27))
    # 一对小号的衬衫
    hang(308, [(0, 0), (11, 0), (15, 5), (12, 7), (13, 15), (4, 17), (2, 8), (-3, 9), (-4, 5)], WHITE, 112, k0=-1, pegs=(1, 10))
    hang(324, [(0, 0), (10, 0), (15, 4), (12, 6), (14, 14), (5, 16), (2, 8), (-3, 9), (-3, 4)], BLUE, 113, pegs=(1, 9))
    # 一条长围巾，吹成横的
    hang(341, [(0, 0), (4, 0), (12, 6), (26, 9), (38, 6), (41, 10), (27, 14), (10, 11), (0, 5)], YEL, 114, stripes=YELD, pegs=(1,))
    # 一只大袜子、一只小袜子
    hang(366, [(0, 0), (5, 0), (11, 12), (17, 14), (16, 18), (8, 18), (4, 13)], LILAC, 115, pegs=(2,))
    hang(380, [(0, 0), (3, 0), (6, 6), (9, 7), (8, 10), (3, 9)], CREAM, 116, pegs=(1,))
    # 一只夹子上什么都没有了：那件正飞在半空
    c.put(c.rect(391, f(391) - 1, 391, f(391) + 1), WOOD, 1)
    m = c.poly([(438, G - 120), (448, G - 124), (451, G - 118), (458, G - 117), (454, G - 112), (444, G - 111)]); c.put(m, CREAM, q(1.0 * wave(X + Y, 4, 117)))


def barriers(c):
    """路障：黄黑条的木马，一只倒了。还有一只抓板锥桶、一只鱼罐头垃圾桶。"""
    X, Y = c.XX, c.YY
    x0 = 420
    bar = c.rect(x0, G - 24, x0 + 34, G - 19)
    c.put(bar, CREAM, np.where(Y == G - 24, 1., np.where(Y == G - 19, -1., 0.)) - 1. * spots(X, Y, 6, 3, 121, .55))
    c.put(bar & (((X - (Y - G)).astype(int) // 5) % 2 == 0), YELD, np.where(Y == G - 24, 1., 0.))
    for x in (x0 + 3, x0 + 29):
        c.put(c.line([(x, G - 18), (x - 3, G - 1)], 2) | c.line([(x + 1, G - 18), (x + 4, G - 1)], 2), WOODD, np.where(X < x, 1., -1.))
    c.put(c.pts([(x0 + 17, G - 22)]), ORG, 0); c.glow(x0 + 17, G - 22, (5,), ORGRGB, (.18,))
    # 倒了的那只
    fb = c.poly([(x0 + 40, G - 6), (x0 + 72, G - 9), (x0 + 72, G - 4), (x0 + 40, G - 1)])
    c.put(fb, CREAM, np.where(Y < G - 5, 0., -1.)); c.put(fb & (((X + Y).astype(int) // 5) % 2 == 0), YELD, -1)
    c.put(c.line([(x0 + 45, G - 6), (x0 + 50, G - 17)], 2) | c.line([(x0 + 66, G - 9), (x0 + 74, G - 18)], 2), WOODD, 0)
    # 锥桶：缠麻绳的，尖被抓秃了
    kx = 500
    cone = c.poly([(kx - 6, G - 1), (kx - 1, G - 18), (kx + 2, G - 18), (kx + 7, G - 1)])
    c.put(cone, ROPE, cylk(X, kx - 6, 14) - 1. * ((Y.astype(int) % 3) == 0)); c.put(cone & (Y < G - 13), ROPEW, cylk(X, kx - 3, 7))
    c.put(c.rect(kx - 8, G - 2, kx + 9, G - 1), IRON, np.where(Y == G - 2, 1., -1.))
    c.put(c.pts([(kx - 2, G - 20), (kx, G - 21), (kx + 3, G - 19)]), ROPEW, 1)


def trash(c, x=374):
    X, Y = c.XX, c.YY
    can = c.rect(x, G - 22, x + 13, G - 1); c.put(can, TECH, cylk(X, x, 14) - 1. * ((Y.astype(int) - G) % 5 == 0) - 1. * spots(X, Y, 4, 5, 131, .55))
    c.put(c.rect(x - 1, G - 24, x + 14, G - 22), TECHD, np.where(Y == G - 24, 2., 0.))
    lb = c.rect(x + 2, G - 17, x + 11, G - 8); c.put(lb, RED, cylk(X, x, 14)); c.put(c.pts([(x + 4, G - 13), (x + 5, G - 14), (x + 6, G - 14), (x + 7, G - 13), (x + 6, G - 12), (x + 5, G - 12), (x + 8, G - 14), (x + 8, G - 12), (x + 9, G - 15), (x + 9, G - 11)]), WHITE, 0)   # 鱼
    lid = c.poly([(x + 3, G - 25), (x + 16, G - 33), (x + 17, G - 31), (x + 5, G - 24)]); c.put(lid, TECHD, 1)                     # 掀开的盖
    c.put(c.pts([(x + 2, G - 26), (x + 4, G - 27), (x + 7, G - 26)]), WHITE, -2)                                                 # 冒出来的纸杯
    c.put(c.rect(x + 5, G - 28, x + 7, G - 25), WHITE, np.where(X == x + 5, 0., -2.))


# ---------------------------------------------------------------- 观礼台和小卖部
def stand(c):
    X, Y = c.XX, c.YY
    tiers = [(482, 540, 26), (532, 596, 52), (588, 656, 78), (648, 719, 104)]
    # 柱子和斜撑（在后面，先画）
    for x, h in ((484, 26), (536, 52), (592, 78), (652, 104), (714, 104)):
        plank(c, x, G - h + 6, x + 3, G - 1, 140 + x, WOODD, False)
    for (xa, ya, xb, yb) in ((488, G - 2, 534, G - 22), (540, G - 2, 590, G - 46), (540, G - 26, 590, G - 4)):
        c.put(c.line([(xa, ya), (xb, yb)], 2), WOODD, -1)
    # 每一层的背板：包的旧布，钉了一排编号牌
    for i, (x0, x1, h) in enumerate(tiers[1:]):
        hp = tiers[i][2]
        bk = c.rect(x0 + 4, G - h + 7, tiers[i][1] + 0, G - hp - 1)
        c.put(bk, CREAMD, q(.8 * bnoise(X, Y, 9, 6, 150 + i)) - 1. * spots(X, Y, 8, 6, 153 + i, .5) - 1. * (Y < G - h + 11))
    # 层板：包黄绒布的台阶，上沿一层毛，下沿穗子
    for i, (x0, x1, h) in enumerate(tiers):
        y = G - h
        m = c.rrect(x0, y, x1, y + 6, 2)
        k = np.select([Y == y, Y == y + 1, Y >= y + 5], [2., 1., -2.], 0.) - 1. * spots(X, Y, 11, 3, 160 + i, .5) + 1. * (cellrand(X, Y, 164 + i) < .04)
        c.put(m, YELF if i % 2 else YEL, k)
        fringe(c, x0 + 3, x1 - 3, y + 7, YELD, 168 + i, 3, -1)
        for x in range(x0 + 7, x1 - 4, 13): c.put(c.pts([(x, y + 4)]), IRON, 1)
        c.add(c.rect(x0, y + 7, x1, y + 12) & (c.mid == CREAMD.id), -2.)
    # 座位上的东西：坐垫（没人坐，落了灰）、一只忘了拿的望远镜、一条毯子、一只保温壶
    for x, h, m_, sd in ((492, 26, PINK, 1), (512, 26, LILAC, 2), (606, 78, PINK, 3), (628, 78, CREAM, 4), (664, 104, LILAC, 5), (700, 104, PINK, 6)):
        cu = c.ell(x, G - h - 5, x + 14, G - h + 2) & (Y < G - h); c.put(cu, m_, q(1.5 * relief(c.ell(x, G - h - 5, x + 14, G - h + 2), 3)) - 1. * (cellrand(X, Y, 170 + sd) < .1))
    bl = c.poly([(560, G - 52), (584, G - 52), (585, G - 38), (581, G - 33), (577, G - 39), (563, G - 41)])
    c.put(bl, BLUE, q(1.0 * wave(X + Y * .3, 5, 177)) + 1. * (Y <= G - 51) - 1. * ((X.astype(int) % 5) == 0)); fringe(c, 563, 583, G - 37, BLUE, 178, 3, -1)
    th = c.rect(684, G - 113, 688, G - 105); c.put(th, RED, cylk(X, 684, 5)); c.put(c.rect(684, G - 115, 688, G - 114), TECH, 1)
    # 顶棚：最高那层上面支了一块遮阳布，塌了一半
    for x in (652, 716): c.put(c.rect(x, G - 152, x + 1, G - 105), WOODD, np.where(X == x, 1., -1.))
    P = [(640, G - 150), (662, G - 156), (690, G - 153), (719, G - 158), (719, G - 150), (692, G - 146), (664, G - 149), (642, G - 144)]
    cv = c.poly(P); c.put(cv, YELF, q(1.0 * wave(X, 9, 181) + .8 * relief(cv, 3)) - 1. * spots(X, Y, 9, 4, 182, .55))
    c.put(cv & ((X.astype(int) // 9) % 2 == 0), CREAM, q(1.0 * wave(X, 9, 181) + .8 * relief(cv, 3)))
    for x in range(643, 719):
        if (x * 7) % 5: c.put(c.rect(x, G - 144 - int(4 * math.sin((x - 640) / 79 * math.pi * 1.5)) + 0, x, G - 143 - int(4 * math.sin((x - 640) / 79 * math.pi * 1.5)) + (x % 3)), YELD, -1)
    c.cast(cv, 3, 8, 1., on=(c.mid == WOODD.id))
    return tiers


def kiosk(c):
    """观礼台底下的小卖部：卖耳塞和热牛奶。按小个子的身高开的窗。"""
    X, Y = c.XX, c.YY
    x0, x1, yt = 598, 719, G - 70
    wall = c.rect(x0, yt, x1, G - 1)
    pl = np.floor((X - x0) / 9)
    c.put(wall, WOOD, q((cellrand(pl, 3, 190) - .5) * 1.6) - 1. * ((X - x0).astype(int) % 9 == 0) - 1. * spots(X, Y, 3, 9, 191, .5) - 1. * (Y < yt + 3))
    # 窗
    wx0, wx1, wy0, wy1 = 612, 702, G - 58, G - 31
    win = c.rect(wx0, wy0, wx1, wy1)
    c.put(win, DARK2, q(.7 * bnoise(X, Y, 9, 7, 192)) + 1.)
    c.put(grow(win, 2) & ~win & wall, WOODD, np.where((Y < wy0) | (X < wx0), 1., -1.))
    # 里面：两层架子，一排耳塞罐子（玻璃罐里一粒粒粉的黄的）、奶瓶
    for y in (G - 49, G - 40):
        c.put(c.rect(wx0, y, wx1, y), WOODD, 1)
    r = np.random.default_rng(193)
    for x in range(wx0 + 3, wx1 - 26, 8):
        yb = G - 50 if (x // 8) % 3 else G - 41
        h = int(r.integers(5, 8))
        jar = c.rect(x, yb - h, x + 4, yb); c.put(jar, GLASS, np.where(X == x, 1., np.where(X == x + 4, -1., 0.)))
        c.put(c.rect(x, yb - h - 1, x + 4, yb - h - 1), [RED, YELD, TECH][int(r.integers(0, 3))], 0)
        for _ in range(4): c.put(c.pts([(x + int(r.integers(1, 4)), yb - int(r.integers(1, h)))]), PINK if r.uniform() < .6 else YEL, 1)
    for x in (wx0 + 12, wx0 + 28, wx0 + 44):
        if True:
            yb = G - 41
            c.put(c.rect(x, yb - 6, x + 2, yb), WHITE, np.where(X == x, 0., -1.)); c.put(c.pts([(x + 1, yb - 7)]), CYD, 0)
    # 灯泡
    bx, by = 676, G - 52
    c.put(c.rect(bx, wy0, bx, by - 3), INK, 0); bulb = c.ell(bx - 2, by - 2, bx + 2, by + 2); c.put(bulb, WARM, 0)
    c.glow(bx, by, (30, 20, 12, 6), WARMRGB, (.10, .14, .20, .3), clip=win | c.rect(wx0 - 6, wy1, wx1 + 6, G - 20))
    # 雨篷：粉白条，下沿一排圆角，中间塌了一块
    aw = c.poly([(x0 - 4, yt + 1), (x1, yt + 1), (x1, yt + 9), (x0 - 8, yt + 10)])
    c.put(aw, CREAM, np.where(Y < yt + 3, 1., 0.) - 1. * spots(X, Y, 9, 3, 194, .55))
    c.put(aw & ((X.astype(int) // 8) % 2 == 0), PINK, np.where(Y < yt + 3, 1., 0.) - 1. * spots(X, Y, 9, 3, 194, .55))
    for x in range(x0 - 8, x1, 8):
        sc = c.ell(x, yt + 7, x + 7, yt + 13) & (Y > yt + 9)
        c.put(sc, PINK if (x // 8) % 2 == 0 else CREAM, -1)
    c.cast(aw | c.rect(x0 - 8, yt + 10, x1, yt + 12), 1, 4, 2., on=(c.mid == WOOD.id) | (c.mid == WOODD.id) | (c.mid == DARK2.id))
    # 柜台板
    plank(c, wx0 - 6, wy1 + 1, wx1 + 6, wy1 + 3, 195, CARD)
    c.cast(c.rect(wx0 - 6, wy1 + 1, wx1 + 6, wy1 + 3), 1, 3, 2., on=(c.mid == WOOD.id))
    # 台面上：奶锅坐在小炉子上，冒热气；三只杯子，其中一只被震得跳起来，奶洒在半空
    px = 634
    c.put(c.rect(px - 1, wy1 - 2, px + 12, wy1), IRON, np.where(Y == wy1 - 2, 1., -1.)); c.put(c.rect(px + 3, wy1 - 1, px + 8, wy1 - 1), ORG, 0)
    pot = c.rrect(px, wy1 - 11, px + 11, wy1 - 3, 1); c.put(pot, TECH, cylk(X, px, 12) + 1. * (Y == wy1 - 11))
    c.put(c.rect(px + 1, wy1 - 12, px + 10, wy1 - 12), WHITE, 1); c.put(c.rect(px + 12, wy1 - 9, px + 17, wy1 - 8), WOODD, 1)
    for (sx, sy, sr) in ((px + 4, wy1 - 16, 3), (px + 7, wy1 - 21, 2), (px + 3, wy1 - 25, 2)):
        m = c.ell(sx - sr, sy - sr, sx + sr, sy + sr); c.tint(m & win, (245, 240, 228), .55)
    for i, (x, dy) in enumerate(((656, 0), (665, -6), (688, 0))):
        cup = c.rect(x, wy1 - 5 + dy, x + 4, wy1 + dy); c.put(cup, WHITE, np.where(X == x, 1., np.where(X == x + 4, -2., 0.)))
        c.put(c.pts([(x + 5, wy1 - 3 + dy), (x + 5, wy1 - 2 + dy)]), WHITE, -1)
        c.put(c.rect(x + 1, wy1 - 5 + dy, x + 3, wy1 - 5 + dy), CREAM, 2)
        if dy:
            c.put(c.pts([(x + 1, wy1 - 8 + dy), (x + 3, wy1 - 10 + dy), (x + 6, wy1 - 8 + dy), (x - 1, wy1 - 6 + dy), (x + 4, wy1 - 7 + dy)]), WHITE, 1)
    # 一罐散装耳塞，带个小勺
    jx = 696
    jar = c.rect(jx, wy1 - 9, jx + 6, wy1); c.put(jar, GLASS, np.where(X == jx, 1., np.where(X == jx + 6, -1., 0.)))
    for (dx, dy) in ((1, -1), (3, -2), (5, -1), (2, -4), (4, -5), (1, -6), (5, -4), (3, -7)): c.put(c.pts([(jx + dx, wy1 + dy)]), PINK if (dx + dy) % 2 else YEL, 1)
    c.put(c.rect(jx - 1, wy1 - 10, jx + 7, wy1 - 10), RED, 0)
    # 柜台下面：一张耳塞的画（一只耳朵，塞着一粒粉的）、一张奶杯的画，价钱是划掉重写的
    for i, x in enumerate((618, 650)):
        ps = c.rect(x, G - 23, x + 20, G - 5); c.put(ps, WHITE if i == 0 else CREAM, q(.6 * bnoise(X, Y, 7, 6, 196 + i)) - 1.)
        c.put(c.pts([(x + 1, G - 22), (x + 19, G - 22)]), IRON, 1)
        if i == 0:
            ear = c.ell(x + 5, G - 20, x + 14, G - 9); c.put(ear & ~shrink(ear, 1), INK, 0)
            c.put(c.rect(x + 8, G - 16, x + 11, G - 13), PINK, 0); c.put(c.pts([(x + 12, G - 15), (x + 13, G - 15)]), PINKD, 0)
        else:
            cp = c.rect(x + 6, G - 16, x + 12, G - 9); c.put(cp, WHITE, 1); c.put(cp & ~shrink(cp, 1) & (Y > G - 16), INK, 0)
            c.put(c.pts([(x + 13, G - 14), (x + 14, G - 13), (x + 13, G - 12)]), INK, 0)
            c.put(c.pts([(x + 8, G - 19), (x + 8, G - 20), (x + 10, G - 18), (x + 10, G - 19)]), INK, 1)
        scribble(c, x + 3, G - 8, 15, 1, RED if i else INK, 198 + i)
    # 旁边：奶桶、一摞牛奶筐
    mx = 578
    can = c.rrect(mx, G - 26, mx + 13, G - 1, 2) | c.rect(mx + 3, G - 31, mx + 10, G - 26)
    c.put(can, TECH, cylk(X, mx, 14) - 1. * ((Y == G - 26) | (Y == G - 8)) - 1. * spots(X, Y, 4, 6, 199, .55)); c.put(c.rect(mx + 2, G - 33, mx + 11, G - 31), TECHD, np.where(Y == G - 33, 2., 0.))
    for i, (x, y) in enumerate(((548, G - 12), (550, G - 23))):
        cr = c.rect(x, y, x + 22, y + 10); c.put(cr, BLUE if i else RED, np.where(Y == y, 1., 0.) - 1. * ((X - x).astype(int) % 6 == 5) - 1. * (Y == y + 5))
        for bx_ in range(x + 2, x + 20, 6): c.put(c.rect(bx_, y - 4, bx_ + 2, y - 1), WHITE, np.where(X == bx_, 0., -1.)); c.put(c.pts([(bx_ + 1, y - 5)]), CYD, 0)


def bunting(c, p0, p1, seed, miss=()):
    """庆祝用的三角旗：第一天挂的，褪色了，缺了几面。"""
    X, Y = c.XX, c.YY
    (x0, y0), (x1, y1) = p0, p1
    f = lambda x: y0 + (y1 - y0) * (x - x0) / (x1 - x0) + 12 * 4 * ((x - x0) / (x1 - x0)) * (1 - (x - x0) / (x1 - x0))
    c.put(c.line([(x, f(x)) for x in range(int(x0), int(x1) + 1, 4)] + [(x1, y1)], 1) & (c.mid < 0), INK, 1)
    cols = (PINK, YELF, CREAM, LILAC, BLUE)
    for i, x in enumerate(range(int(x0) + 6, int(x1) - 6, 11)):
        if i in miss: continue
        y = f(x + 3)
        m = c.poly([(x, y + 1), (x + 7, y + 1), (x + 5, y + 8)]) & (c.mid < 0)
        c.put(m, cols[i % 5], np.where(X < x + 3, 0., -1.))


def weeds(c):
    r = np.random.default_rng(211)
    for x, n in ((119, 3), (186, 4), (290, 3), (371, 4), (471, 3), (546, 2), (612, 3)):
        for i in range(n):
            h = int(r.integers(2, 6)); xx = x + i * 2 + int(r.integers(0, 2)); lean = int(r.integers(-1, 2))
            c.put(c.line([(xx, G - 1), (xx + lean, G - h)], 1), GREEN if r.uniform() < .5 else GREEND, 0 if lean <= 0 else -1)


def ground_shadows(c, extra=()):
    X, Y = c.XX, c.YY
    stone = (c.mid == CONC.id) & (Y <= G + 1)
    above = (c.mid[G - 1] >= 0)
    sh = np.zeros(c.W, bool)
    for d in range(1, 7): sh |= np.roll(above, d)
    sh &= ~above
    for xa, xb in extra: sh[xa:xb] = True
    c.add(stone & sh[None, :], -1.)
    c.add(stone & above[None, :] & (Y == G), -1.)


def build_main():
    c = Lay(MW, 270)
    ground(c)
    cannon(c)
    nest_and_mast(c)
    sign(c); telescope(c); bench(c)
    end = beacon_pole(c)
    c2 = Lay(MW, 270); stand(c2); kiosk(c2)                    # 整体右挪 SX
    m2 = np.roll(c2.mid, SX, 1); z = m2 >= 0
    c.mid[z] = m2[z]; c.lev[z] = np.roll(c2.lev, SX, 1)[z]; c.post += [(np.roll(mk, SX, 1), rgb, t) for mk, rgb, t in c2.post]
    barriers(c); trash(c)
    p0 = (MX + UX * -60 + NX * (HW + 1), MY + UY * -60 + NY * (HW + 1))
    laundry(c, p0, end)
    bunting(c, (400, G - 131), (652 + SX, G - 150), 221, miss=(3, 4, 11, 17, 22))
    weeds(c)
    smoke(c); birds(c)
    ground_shadows(c, extra=((120, 190),))
    return c


# ---------------------------------------------------------------- 占位人物
def build_people():
    """纯色占位，只为了看姿势和大小：女性约 110 格、男性约 56 格。全都捂着耳朵。"""
    c = Lay(MW, 270); X, Y = c.XX, c.YY

    def shade(m):
        c.put(m, PH, q(1.2 * relief(m, 6)))

    def big(x, guard=False, sit=0, face=1):
        gy = G - sit
        m = c.rect(x - 17, gy - 34, x - 4, gy - 1) | c.rect(x + 4, gy - 34, x + 17, gy - 1)                 # 腿
        m |= c.rrect(x - 21, gy - 5, x - 2, gy - 1, 2) | c.rrect(x + 2, gy - 5, x + 21, gy - 1, 2)           # 脚
        if sit: m = c.rect(x - 22, G - 22 - 12, x + 22, G - 20) | c.rect(x - 19, G - 22, x - 6, G - 1) | c.rect(x + 6, G - 22, x + 19, G - 1) | c.rrect(x - 23, G - 5, x - 4, G - 1, 2) | c.rrect(x + 4, G - 5, x + 23, G - 1, 2)
        ty = gy - 34 if not sit else G - 32
        arms = []
        m |= c.blob([(x - 23, ty + 2), (x - 31, ty - 34), (x - 26, ty - 54), (x, ty - 60), (x + 26, ty - 54), (x + 31, ty - 34), (x + 23, ty + 2), (x, ty + 6)])
        hy = ty - 66
        m |= c.ell(x - 16, hy - 13, x + 16, hy + 13)
        for s in (-1, 1):
            m |= c.poly([(x + s * 6, hy - 10), (x + s * 13, hy - 22), (x + s * 16, hy - 6)])                # 耳朵
            arms.append(c.line([(x + s * 26, ty - 48), (x + s * 41, ty - 60)], 12) | c.line([(x + s * 41, ty - 60), (x + s * 19, hy - 1)], 10) | c.ell(x + s * 17 - 7, hy - 9, x + s * 17 + 7, hy + 6))
        m |= c.curve([(x - face * 22, ty - 4), (x - face * 36, ty + 4), (x - face * 40, ty - 10), (x - face * 34, ty - 20)], 6)   # 尾巴
        shade(m)
        for am in arms:                                         # 胳膊单独一块，压在身子前面，肘子朝外
            c.put(am, PH, q(1.2 * relief(am, 4)) + 1.); c.put(grow(am, 1) & ~am & m, PH, -2)
        if guard:
            cap = c.rect(x - 14, hy - 15, x + 14, hy - 11) | c.rect(x - 10, hy - 19, x + 10, hy - 15) | c.rect(x + face * 8, hy - 12, x + face * 20, hy - 11)
            c.put(cap, PH, -2); c.put(c.rect(x - 24, ty - 6, x + 24, ty - 3) & m, PH, -2); c.put(c.rect(x - 3, ty - 7, x + 3, ty - 2), PH, 2)
        c.put(c.rect(x - 9, hy + 1, x - 4, hy + 1) | c.rect(x + 4, hy + 1, x + 9, hy + 1), PH, -3)             # 闭着的眼
        return m

    def small(x, gy=G, clip=None, face=1):
        m = c.rect(x - 4, gy - 16, x - 1, gy - 1) | c.rect(x + 1, gy - 16, x + 4, gy - 1) | c.rect(x - 6, gy - 2, x - 1, gy - 1) | c.rect(x + 1, gy - 2, x + 6, gy - 1)
        m |= c.poly([(x - 6, gy - 16), (x - 7, gy - 38), (x + 7, gy - 38), (x + 6, gy - 16)])
        hy = gy - 46
        m |= c.ell(x - 9, hy - 8, x + 9, hy + 8)
        for s in (-1, 1):
            m |= c.poly([(x + s * 3, hy - 6), (x + s * 8, hy - 14), (x + s * 10, hy - 3)])
            m |= c.line([(x + s * 7, gy - 36), (x + s * 14, gy - 42)], 3) | c.line([(x + s * 14, gy - 42), (x + s * 10, hy)], 3)
            m |= c.ell(x + s * 9 - 3, hy - 3, x + s * 9 + 3, hy + 3)
        m |= c.curve([(x - face * 5, gy - 18), (x - face * 12, gy - 16), (x - face * 14, gy - 26)], 2)
        if clip is not None: m &= clip
        shade(m)
        c.put((c.rect(x - 6, hy + 1, x - 3, hy + 1) | c.rect(x + 3, hy + 1, x + 6, hy + 1)) & m, PH, -3)

    big(152, guard=True, face=-1); big(536, guard=True)
    small(284, face=-1); small(596 + SX, face=-1); small(508 + SX, gy=G - 26); small(466)
    small(662 + SX, gy=G - 14, clip=c.rect(612 + SX, G - 58, 702 + SX, G - 32))
    # 观礼台第二层上睡着一个：一个大包，尾巴垂下来，对「咚」没有反应
    m = c.blob([(536, G - 53), (540, G - 68), (560, G - 75), (580, G - 72), (592, G - 62), (594, G - 53)]) | c.ell(528, G - 66, 546, G - 52)
    m |= c.poly([(531, G - 64), (533, G - 72), (538, G - 66)]) | c.curve([(590, G - 55), (598, G - 48), (597, G - 38), (600, G - 32)], 5)
    c.put(np.roll(m, SX, 1), PH, q(1.2 * relief(np.roll(m, SX, 1), 6)))
    return c


# ---------------------------------------------------------------- 天、远景、中景、前景
SKY = [(.735, .042, 222), (.765, .038, 214), (.795, .032, 205), (.825, .026, 190), (.85, .022, 150), (.87, .024, 105),
       (.885, .032, 85), (.895, .042, 74), (.90, .052, 66), (.895, .062, 58), (.88, .068, 50)]
HAZE = oklch(.885, .045, 72)
R_HILL = Mat(.80, .040, 62, lo=-3, hi=2)
R_TOWN = Mat(.74, .052, 72, lo=-4, hi=3); R_TOWN2 = Mat(.67, .050, 62, lo=-4, hi=3)
R_WALL = Mat(.70, .030, 80, lo=-4, hi=3); R_STEEL = Mat(.66, .028, 220, lo=-4, hi=3)


def build_sky(W=MW):
    H = 270
    YY, XX = np.mgrid[0:H, 0:W].astype(float)
    cols = np.array([oklch(*c) for c in SKY], np.uint8)
    t = (YY / 215.) ** .8 * (len(SKY) - 1) + .35 * np.sin(XX / 480 * 2 * np.pi + YY * .02) + .25 * np.sin(XX / 480 * 6 * np.pi + 1.3)
    a = cols[np.clip(t.astype(int), 0, len(SKY) - 1)]
    cl_hi, cl_lo = oklch(.93, .022, 85), oklch(.84, .045, 45)
    for (cx, cy, w, h) in ((60, 92, 110, 6), (400, 44, 150, 8), (560, 100, 170, 6), (690, 30, 90, 6), (120, 150, 130, 5), (470, 150, 150, 4)):
        d = ((XX - cx) / w) ** 2
        top = cy - h * (1 - d) * (.6 + .4 * np.sin(XX * .11 + cy)) - 1.2 * np.sin(XX * .31 + cy)
        bot = cy + h * .45 * (1 - d) + .8 * np.sin(XX * .23)
        m = (d < 1) & (YY > top) & (YY < bot)
        a[m] = cl_hi; a[m & (YY > bot - 2 - (h > 5))] = cl_lo
    # 以前打上去的几发：越早的越高越淡
    for (x, y, t_) in ((520, 14, .55), (642, 58, .3)):
        a[y, x] = (a[y, x] * (1 - t_) + np.array(oklch(.95, .03, 190), float) * t_).round()
    return np.dstack([a, np.full((H, W), 255, np.uint8)])


def build_far():
    """远处：丘陵，西边爬架公寓的影子，东边猫薄荷田上一排发光的桩子。"""
    c = Lay(MW, 270); X, Y = c.XX, c.YY
    per = lambda k, ph: np.sin(X / 720 * 2 * np.pi * k + ph)
    h1 = 200 - 9 * per(2, .4) - 5 * per(5, 2.) - 2.5 * per(11, 1.)
    c.put(Y > h1, R_HILL, 1 - 1. * (Y > h1 + 3 + 2 * per(9, 1.)))
    out = c.render(fog=(HAZE, .35))
    c = Lay(MW, 270)
    r = np.random.default_rng(231)
    # 西边的爬架公寓：一层层板、柱子、箱子
    for x0, top in ((250, 96), (300, 128), (352, 110)):
        for dx in (0, 34):
            c.put(c.rect(x0 + dx, top, x0 + dx + 4, 226), R_TOWN, np.where(X < x0 + dx + 2, 1., -1.))
        for y in range(top, 220, 26):
            c.put(c.rect(x0 - 8, y, x0 + 46, y + 3), R_TOWN, np.where(Y == y, 2., 0.))
            if r.uniform() < .7:
                bx = x0 + int(r.integers(2, 14)); c.put(c.rrect(bx, y - 16, bx + 20, y - 1, 3), R_TOWN2, 0); c.put(c.ell(bx + 6, y - 12, bx + 14, y - 4), R_TOWN2, -3)
                if r.uniform() < .5: c.put(c.pts([(bx + 10, y - 8)]), WARMD, 0)
    # 镇子的矮房顶
    for x0 in range(0, MW, 46):
        w = int(r.integers(26, 44)); h = int(r.integers(14, 30))
        dm = c.ell(x0, 214 - h, x0 + w, 214 + h) & (Y < 226)
        if 230 < x0 < 400: continue
        c.put(dm, R_TOWN2 if r.uniform() < .5 else R_TOWN, q(1.2 * relief(dm, 6)) - 1)
        for s in (.2, .72): c.put(c.poly([(x0 + w * s, 214 - h * .8), (x0 + w * s + 3, 214 - h - 5), (x0 + w * s + 7, 214 - h * .82)]), R_TOWN2, -1)
    o2 = c.render(fog=(HAZE, .42))
    a = o2[..., 3] > 0; out[a] = o2[a]
    return out


def build_mid():
    """广场的后沿：一道矮墙，墙上褪色的庆祝画（一只胶囊飞上天，画的人全在抬头）；记今天打了几发的牌子；另一根广播杆。"""
    c = Lay(MW, 270); X, Y = c.XX, c.YY
    wall = c.rect(0, 196, MW, 226)
    bl = np.floor(X / 31)
    c.put(wall, R_WALL, q((cellrand(bl, 1, 241) - .5) * 1.4) + 1. * (Y == 196) - 1. * (Y > 220) - 1. * spots(X, Y, 13, 6, 242, .5) - 1. * (X.astype(int) % 31 == 0))
    c.put(c.rect(0, 193, MW, 195), R_WALL, np.where(Y == 193, 2., 0.))
    # 壁画：刷在墙上的，掉了一半。一道弧线 + 胶囊 + 底下一排往上看的小人头（只有这里有人抬头）
    mx0, mx1 = 248, 372
    mur = c.rect(mx0, 198, mx1, 222) & (spots(X, Y, 10, 6, 243, .62) == False)
    c.put(mur, CREAM, q(.6 * bnoise(X, Y, 9, 5, 244)))
    arc = np.abs((Y - 220) + 20 * np.sin((X - mx0 - 6) / 100. * np.pi * .5)) < 1
    c.put(arc & mur & (X < mx0 + 104) & ((X.astype(int) // 3) % 2 == 0), CYX, 0)
    cap = c.rrect(mx0 + 102, 199, mx0 + 112, 204, 2); c.put(cap & mur, CYX, 1)
    for i, x in enumerate(range(mx0 + 8, mx0 + 90, 12)):
        hd = c.ell(x, 214, x + 6, 220) & mur; c.put(hd, PINK if i % 2 else YELD, 0)
        c.put(c.pts([(x, 213), (x + 6, 212)]) & mur, PINK if i % 2 else YELD, 0); c.put(c.pts([(x + 3, 216), (x + 5, 215)]) & mur, INK, 0)
    # 今日记数牌：一座小架子，四位数
    bx = 452
    for x in (bx + 4, bx + 40): c.put(c.rect(x, 150, x + 2, 196), R_STEEL, np.where(X == x, 1., -1.))
    bd = c.rect(bx, 150, bx + 46, 172); c.put(bd, INK, q(.5 * bnoise(X, Y, 9, 6, 245)) + 1.)
    c.put(bd & ~shrink(bd, 1), R_STEEL, np.where(Y == 150, 2., 0.))
    for i, ch in enumerate('0037'):
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
            pts = [(bx + 6 + i * 9 + (j % 3) * 2 + dx, 155 + (j // 3) * 2 + dy) for j, b in enumerate(FONT[ch]) if b == '1']
            c.put(c.pts(pts), WARMD if i >= 2 else CYX, 0)
    c.put(c.rect(bx + 5, 168, bx + 40, 168), CYX, 0)
    # 另一根广播杆和一排矮灯
    c.put(c.rect(92, 120, 93, 196), R_STEEL, 0)
    for f in (-1, 1): c.put(c.poly([(93, 128), (93 + f * 9, 124), (93 + f * 9, 134), (93, 131)]), R_STEEL, 1 if f < 0 else -1)
    for x in range(30, MW, 97):
        c.put(c.rect(x, 184, x, 193), R_STEEL, 0); c.put(c.rect(x - 1, 182, x + 1, 183), WARMD, 0)
    return c.render(fog=(HAZE, .30))


F_DK = Mat(.34, .040, 318, lo=-3, hi=3, warm=(.05, 60)); F_DK2 = Mat(.30, .045, 290, lo=-3, hi=3)


def build_front():
    """前景暗影：左下一只路障的角，右下一摞牛奶筐。不挡主梗。"""
    c = Lay(MW, 270); X, Y = c.XX, c.YY
    bar = c.poly([(-4, 232), (86, 240), (86, 252), (-4, 244)])
    c.put(bar, F_DK, np.where(((X - Y).astype(int) // 9) % 2 == 0, 1., -1.))
    c.put(c.line([(60, 248), (52, 270)], 5) | c.line([(64, 248), (74, 270)], 5), F_DK2, 0)
    for i, (x, y) in enumerate(((726, 256), (732, 240))):
        cr = c.rect(x, y, x + 58, y + 16); c.put(cr, F_DK2 if i else F_DK, np.where(Y == y, 2., 0.) - 1. * ((X - x).astype(int) % 12 == 11) - 1. * (Y == y + 12))
        if i:
            for bx in range(x + 5, x + 52, 12): c.put(c.rect(bx, y - 12, bx + 6, y - 1) | c.rect(bx + 2, y - 17, bx + 4, y - 12), F_DK, np.where(X < bx + 2, 1., -1.))
    return c.render()


if __name__ == '__main__':
    (OUT / '_preview').mkdir(parents=True, exist_ok=True)
    L = {'sky': build_sky(), 'far': build_far(), 'mid': build_mid(), 'main': build_main().render(), 'ppl': build_people().render(), 'front': build_front()}
    L = {k: Image.fromarray(v) for k, v in L.items()}
    for k, im in L.items(): im.save(OUT / f'{k}.png')
    full = Image.new('RGBA', (MW, 270)); empty = Image.new('RGBA', (MW, 270))
    for k in ('sky', 'far', 'mid', 'main'): full = Image.alpha_composite(full, L[k]); empty = Image.alpha_composite(empty, L[k])
    full = Image.alpha_composite(Image.alpha_composite(full, L['ppl']), L['front']); empty = Image.alpha_composite(empty, L['front'])
    up = lambda im, n=3: im.resize((im.width * n, im.height * n), Image.NEAREST)
    full.save(OUT / '_preview' / '炮口广场.png'); up(full).save(OUT / '_preview' / '炮口广场_3倍.png')
    up(empty).save(OUT / '_preview' / '炮口广场_没有人_3倍.png')
    up(full.crop((0, 0, 480, 270))).save(OUT / '_preview' / '左半_炮口_3倍.png')
    up(full.crop((320, 0, 800, 270))).save(OUT / '_preview' / '右半_观礼台_3倍.png')
    for i, x in enumerate(range(0, 800, 200)):
        up(empty.crop((x, 0, x + 200, 135)), 6).save(f'/tmp/pk_t{i}.png'); up(empty.crop((x, 120, x + 200, 255)), 6).save(f'/tmp/pk_b{i}.png')
        up(full.crop((x, 90, x + 200, 270)), 5).save(f'/tmp/pk_p{i}.png')
