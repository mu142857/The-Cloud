"""猫娘星球 11 号 暖管道（代号 ng）· 样板段的场景图。两屏宽 960×270，没接进游戏。

出图：python3 tools/cat_planet/ng/ng_art.py
画图库 kit.py 是窝街那份（tools/cat_planet/street/kit.py，PR 16）原样拷过来的，等那边合并了就删掉这份。
画风标准见 art/cat_planet/street/说明.md：硬边、不描边、不用纯黑纯白、一种材质 6 到 8 档、饱和度低。

这一段从左到右：排号的队 → 暖窝（沉下去的弯头，睡满了人，填平了当地板）→ 管工的工具间（别拧）→ 拱门底下的偷听口。
"""
import math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *
import people as P

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'art' / 'cat_planet' / 'ng'
W, H = 960, 270
CT, FL = 92, 164                                           # 管子里的顶和地（第一行地板是 FL+1）
TX0, TX1, TB = 384, 562, 226                               # 暖窝：沉下去的那一段
RX0, RX1 = 846, 884                                        # 通到拱门的竖管

EARTH = Mat(.34, .034, 36, lo=-4, hi=3); EARTHD = Mat(.29, .032, 20, lo=-3, hi=2)
STONE = Mat(.62, .024, 70); STONED = Mat(.50, .026, 58)
IRON = Mat(.47, .026, 248, lo=-6, hi=4); IROND = Mat(.38, .028, 262, lo=-4, hi=3)
INNER = Mat(.405, .036, 36, lo=-4, hi=4, warm=(.07, 70))    # 管子里面：烤暖了的旧铁
RUST = Mat(.46, .070, 44, lo=-4, hi=3)
KNIT1 = Mat(.64, .060, 22, lo=-5, hi=3); KNIT2 = Mat(.76, .034, 84, lo=-5, hi=3); KNIT3 = Mat(.66, .078, 84, lo=-5, hi=3)
KNIT4 = Mat(.52, .045, 215, lo=-5, hi=3)
BRASS = Mat(.64, .085, 84, lo=-5, hi=4); REDV = Mat(.55, .105, 28, lo=-4, hi=3)
PAPER = Mat(.86, .028, 92, lo=-4, hi=1); PAPERY = Mat(.82, .075, 92, lo=-4, hi=1); PAPERP = Mat(.80, .050, 20, lo=-4, hi=1)
INK = Mat(.34, .030, 300, lo=-1, hi=1); REDINK = Mat(.55, .13, 28, lo=-1, hi=1)
TAPE = Mat(.74, .048, 82, lo=-2, hi=2); WOOD = Mat(.50, .046, 56, lo=-5, hi=3); WOODD = Mat(.41, .042, 48, lo=-4, hi=3)
CARD = Mat(.62, .056, 66, lo=-5, hi=3)
RUG1 = Mat(.66, .075, 86, lo=-5, hi=3); RUG2 = Mat(.62, .055, 18, lo=-5, hi=3); RUG3 = Mat(.50, .040, 220, lo=-5, hi=3)
BLANK1 = Mat(.60, .050, 250, lo=-5, hi=3); BLANK2 = Mat(.70, .060, 60, lo=-5, hi=3); BLANK3 = Mat(.58, .050, 150, lo=-5, hi=3)
CHALK = Mat(.74, .018, 90, lo=-3, hi=1)
CY = Mat(.88, .085, 196, emis=True); CYD = Mat(.70, .085, 205, emis=True); CYX = Mat(.46, .050, 214)
WARM = Mat(.93, .075, 88, emis=True); WARMD = Mat(.82, .105, 72, emis=True)
HOT = Mat(.80, .135, 58, emis=True); HOTD = Mat(.64, .150, 40, emis=True); HOTX = Mat(.46, .10, 28, emis=True)
TECH = Mat(.55, .026, 212, lo=-5, hi=3); DARK = Mat(.27, .034, 320, lo=-2, hi=2)
CYRGB = oklch(.88, .085, 196); WARMRGB = oklch(.90, .095, 78); HOTRGB = oklch(.78, .14, 55)
NIGHT = oklch(.24, .045, 300); STEAM = oklch(.90, .02, 80)

FONT = '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc'


def q(x): return np.rint(x)


def text(c, s, x, y, mat, k=0., size=12, on=None):
    """点阵字（文泉驿 12 格那一档是手修过的点阵）。返回宽度。"""
    f = ImageFont.truetype(FONT, size)
    im = Image.new('L', (size * len(s) + 4, size + 6), 0); d = ImageDraw.Draw(im); d.fontmode = '1'
    d.text((0, 0), s, 255, font=f); a = np.array(im) > 0
    ys, xs = np.nonzero(a)
    if not len(ys): return 0
    xs, ys = xs - xs.min(), ys - ys.min()
    m = c.pts(list(zip(xs + x, ys + y)))
    if on is not None: m &= on
    c.put(m, mat, k); return xs.max() + 1


def scribble(c, x, y, w, rows, mat, seed, k=0., gap=2, on=None):
    r = np.random.default_rng(seed)
    for j in range(rows):
        xx = x
        while xx < x + w - 1:
            n = int(r.integers(1, 4)); m = c.rect(xx, y + j * gap, min(x + w - 1, xx + n - 1), y + j * gap)
            if on is not None: m &= on
            c.put(m, mat, k); xx += n + 1


# ---------------------------------------------------------------- 土
def earth(c):
    X, Y = c.XX, c.YY
    lay_ = np.floor((Y + 3. * wave(X, 41, 2) + 2. * wave(X, 13, 3)) / 8)
    k = q((cellrand(lay_, 2, 6) - .5) * 2.2 + .8 * bnoise(X, Y, 15, 4, 9) - (Y > 232) * (Y - 232) / 14.)
    k = k - 1. * spots(X, Y, 6, 3, 12, .66) + 1. * (cellrand(X, Y, 14) < .010)
    c.put(c.rect(0, 0, W, H), EARTH, k)
    for x, y, w in ((40, 30, 10), (211, 58, 7), (318, 22, 12), (470, 50, 8), (575, 28, 9), (742, 44, 11), (925, 30, 7),
                    (66, 212, 11), (190, 236, 8), (300, 204, 9), (596, 226, 12), (700, 204, 7), (800, 240, 10), (905, 214, 8),
                    (140, 252, 9), (640, 256, 7)):
        m = c.ell(x, y, x + w, y + w * .6); c.put(m, STONED, q(-2 + 1.8 * relief(m, 3)))
    # 埋在土里的旧东西：鱼骨、坏项圈、毛线团
    for x, y in ((120, 44), (668, 232), (254, 222)):
        c.put(c.rect(x, y, x + 9, y), CHALK, -2); c.put(c.pts([(x + 2, y - 1), (x + 2, y + 1), (x + 4, y - 2), (x + 4, y + 2), (x + 6, y - 1), (x + 6, y + 1), (x + 10, y - 1), (x + 10, y + 1)]), CHALK, -2)
        c.put(c.rect(x - 2, y - 1, x - 1, y + 1), CHALK, -2)
    for x, y in ((520, 20), (760, 226)):
        m = c.ell(x, y, x + 12, y + 7) & ~c.ell(x + 2, y + 2, x + 10, y + 5); c.put(m, DARK, 1); c.put(c.rect(x + 4, y + 6, x + 7, y + 7), CYX, 0)
    m = c.ell(850, 232, 864, 245); c.put(m, KNIT1, q(-3 + 1.6 * relief(m, 4)) - 1. * (((X + Y) // 2) % 2 == 0))
    # 街面的石板底：最上面一条
    slab = c.rect(0, 0, W, 6)
    edges = np.cumsum(np.random.default_rng(5).integers(17, 34, 80)); gap = np.isin(X, edges)
    c.put(slab, STONE, -2. - 1. * (Y >= 5) - 1. * gap - 1. * spots(X, Y * 3, 9, 6, 8, .5))
    c.put(c.rect(0, 7, W, 9), STONED, q(-2 + .8 * bnoise(X, Y, 7, 2, 3)))
    c.cast(slab | c.rect(0, 7, W, 9), 0, 3, 2.)


# ---------------------------------------------------------------- 管子外面穿的毛衣
def knit(c, m, mats, seed, stripe=9, horiz=True, k0=0.):
    X, Y = c.XX.astype(int), c.YY.astype(int)
    u = X if horiz else Y
    band = (u // stripe + seed) % len(mats)
    st = ((X + (Y % 2)) % 2 == 0)
    for i, mat in enumerate(mats):
        z = m & (band == i)
        c.put(z, mat, k0 - 1. * st - 1. * spots(c.XX, c.YY, 9, 5, seed + i, .62))


def hpipe(c, x0, x1, y, th, mats, seed, stripe=11, bare=(), k0=0., flange=44):
    """后面的细管：横的，穿着毛衣。bare=[(xa, xb)] 毛衣破了露出铁的地方。"""
    X, Y = c.XX, c.YY
    m = c.rect(x0, y, x1, y + th - 1)
    t = (Y - y) / th
    cyl = np.select([t < .18, t < .45, t < .7], [1., 2., 0.], -2.)
    knit(c, m, mats, seed, stripe, True, k0); c.add(m, cyl)
    for xa, xb in bare:
        z = m & (X >= xa + 2 * wave(Y, 2, seed)) & (X <= xb + 2 * wave(Y, 2.5, seed + 1))
        c.put(z, IRON, k0 + cyl - 1. - 1. * spots(X, Y, 5, 3, seed, .5))
    for x in range(int(x0) + flange // 2, int(x1), flange):
        if any(xa - 4 <= x <= xb + 4 for xa, xb in bare): continue
        b = c.rect(x, y - 1, x + 3, y + th); c.put(b, IROND, k0 + np.where(Y <= y + 1, 1., np.where(Y >= y + th - 2, -2., 0.)))
    c.cast(m, 1, 2, 2., on=(c.mid == EARTH.id) | (c.mid == STONED.id))
    return m


def vpipe(c, x, y0, y1, w, mats, seed, stripe=11, k0=0., bare=False):
    X, Y = c.XX, c.YY
    m = c.rect(x, y0, x + w - 1, y1)
    t = (X - x) / w
    cyl = np.select([t < .18, t < .45, t < .7], [1., 2., 0.], -2.)
    if bare: c.put(m, IRON, k0 + cyl - 1. * spots(X, Y, 3, 9, seed, .55))
    else:
        knit(c, m, mats, seed, stripe, False, k0); c.add(m, cyl)
    c.cast(m, 2, 1, 2., on=(c.mid == EARTH.id) | (c.mid == STONED.id))
    return m


def back_pipes(c):
    hpipe(c, 0, 250, 30, 11, (KNIT4, KNIT2), 3, 13, bare=((96, 112),), k0=-2)
    vpipe(c, 250, 10, 77, 11, (KNIT4, KNIT2), 3, 13, k0=-2)
    m = c.rrect(246, 26, 264, 44, 4); c.put(m, IROND, q(-1 + 1.5 * relief(m, 4)))
    hpipe(c, 430, 800, 44, 9, (KNIT3, KNIT1, KNIT2), 5, 8, bare=((640, 652),), k0=-2)
    vpipe(c, 428, 10, 52, 9, (KNIT3, KNIT1, KNIT2), 5, 8, k0=-2)
    hpipe(c, 0, 360, 236, 12, (KNIT1, KNIT2), 9, 10, bare=((270, 290),), k0=-3)
    hpipe(c, 590, W, 246, 10, (KNIT2, KNIT4, KNIT3), 4, 9, k0=-3)
    vpipe(c, 706, 179, 246, 9, (KNIT2, KNIT4, KNIT3), 4, 9, k0=-3)


# ---------------------------------------------------------------- 主管道
def interior_mask(c):
    m = c.rect(0, CT, W, FL)
    m |= c.rrect(TX0, FL - 30, TX1, TB, 34) & c.rect(TX0, FL, TX1, TB)           # 暖窝
    m |= c.rect(RX0, 10, RX1, CT)                                              # 竖管
    return m


def main_pipe(c):
    X, Y = c.XX, c.YY
    inn = interior_mask(c)
    wall = grow(inn, 6) & ~inn & (Y > 9); lag = grow(inn, 14) & ~inn & ~wall & (Y > 9)
    # 毛衣：一段一个颜色，段和段之间一圈铁箍
    seg = np.searchsorted(np.array([96, 188, 300, 384, 562, 632, 720, 846, 884]), X)
    pal = [(KNIT1, KNIT2), (KNIT3, KNIT2), (KNIT1, KNIT1), (KNIT2, KNIT4), (KNIT3, KNIT1), (KNIT2, KNIT2), (KNIT1, KNIT2), (KNIT4, KNIT2), (KNIT3, KNIT2), (KNIT1, KNIT2)]
    d = dist(~inn)
    for i, mats in enumerate(pal):
        z = lag & (seg == i)
        if not z.any(): continue
        knit(c, z, mats, i, 7 if i % 2 else 12, True)
    c.add(lag & (d < 9), 1.); c.add(lag & (d > 12), -2.); c.add(lag & (Y > FL) & (d > 9), -1.)
    c.add(lag & (Y < CT) & (d > 11), 3.)                                         # 顶上朝光
    # 毛衣磨破的洞：露出铁
    for x, y, w in ((150, 173, 14), (330, 80, 10), (602, 172, 12), (770, 80, 16)):
        z = lag & c.ell(x, y - 2, x + w, y + 9) & (spots(X, Y, 4, 3, x, -.3))
        c.put(z, IROND, -1. - 1. * (Y > FL))
    # 管壁
    k = np.where(d <= 2, -1., np.where(d <= 4, 1., 0.)) - 1. * spots(X, Y, 13, 4, 31, .55)
    c.put(wall, IRON, k - 1. * (Y > FL))
    for x in (96, 188, 300, 632, 720):                                           # 法兰
        b = c.rect(x - 3, CT - 16, x + 3, CT - 1) | c.rect(x - 3, FL + 1, x + 3, FL + 16)
        c.put(b, IROND, np.select([X == x - 3, X <= x - 1, X >= x + 2], [1., 2., -1.], 0.) - 2. * (Y > FL))
        c.put(c.pts([(x, CT - 13), (x, CT - 8), (x, FL + 8), (x, FL + 13)]), IRON, 2)
    c.cast(lag | wall, 2, 3, 2., on=(c.mid == EARTH.id) | (c.mid == STONED.id) | (c.mid == EARTHD.id))
    # 里面：后壁。上头在顶壁的影子里，往下一点点亮，贴地又暗
    t = (Y - CT) / (FL - CT)
    k = np.select([t < .10, t < .22, t < .46, t < .88], [-3., -2., -1., 1.], -1.)
    k = np.where(Y > FL, -1. - (Y - FL) / 22., k)
    k = k + q(.7 * bnoise(X, Y, 23, 9, 17)) - 1. * spots(X, Y, 7, 17, 19, .64)
    k = np.where((X >= RX0) & (X <= RX1) & (Y < CT), -2. - 1. * (X < RX0 + 5) + 1. * (X > RX1 - 8), k)
    c.put(inn, INNER, k)
    for x in range(44, W, 88):                                                   # 铁板的缝和铆钉
        if TX0 - 6 < x < TX1 + 6 or RX0 - 4 < x < RX1 + 4: continue
        s = c.rect(x, CT, x, FL) & inn; c.add(s, -1.); c.add(c.rect(x - 1, CT, x - 1, FL) & inn, 1.)
        c.put(c.pts([(x - 3, y) for y in range(CT + 6, FL - 2, 12)]), INNER, 2)
        z = inn & (X >= x - 4) & (X <= x + 3) & (Y > CT + 20 + 14 * wave(X, 3, x)) & (Y < FL - 6 + 6 * wave(X, 2, x + 1)) & spots(X, Y, 3, 12, x, .1)
        c.put(z, RUST, -2)                                                       # 顺着缝往下的锈
    # 地板：管底磨亮的一条
    c.add(c.rect(0, FL - 1, W, FL) & inn & ~c.rect(TX0, FL - 1, TX1, FL), 1.)
    return inn


# ---------------------------------------------------------------- 小东西
def note(c, x, y, w, h, mat=PAPER, seed=0, tilt=0, words=None, cross=False, tape=True, on=None, curl=True):
    Pn = [(x, y + tilt), (x + w, y), (x + w, y + h), (x, y + h + tilt)]
    m = c.poly(Pn)
    if on is not None: m &= on
    c.cast(m, 1, 1, 1.)
    c.put(m, mat, -1. * (c.YY > y + h - 2 + max(0, tilt)) - 1. * spots(c.XX, c.YY, 5, 4, seed, .7))
    if curl: c.put(c.pts([(x + w, y + h), (x + w - 1, y + h)]), mat, -3)
    if words: text(c, words, x + 2, y + 2 + max(0, tilt), INK, 0, on=m)
    elif cross:
        cx, cy = x + w // 2, y + h // 2 + tilt // 2
        c.put(c.ell(cx - 3, cy - 3, cx + 3, cy + 3) & ~c.ell(cx - 2, cy - 2, cx + 2, cy + 2) & m, INK, 0)
        c.put((c.line([(cx - 4, cy - 4), (cx + 4, cy + 4)], 1) | c.line([(cx + 4, cy - 4), (cx - 4, cy + 4)], 1)) & m, REDINK, 0)
    else:
        scribble(c, x + 2, y + 2 + max(0, tilt), w - 3, max(1, (h - 3) // 2), INK, seed, 0, on=m)
    if tape: c.put(c.rect(x + w // 2 - 2, y - 1 + tilt // 2, x + w // 2 + 1, y + tilt // 2), TAPE, 1)
    return m


def lamp(c, x, glow_r=(50, 33, 19), ts=(.07, .09, .12), inn=None):
    """吊着的小灯泡：一截线、一个灯头、一只灯泡。"""
    c.put(c.rect(x, CT, x, CT + 8), DARK, 1)
    c.put(c.rect(x - 1, CT + 9, x + 1, CT + 10), BRASS, -2)
    b = c.ell(x - 3, CT + 11, x + 3, CT + 18); c.put(b, WARMD, 0); c.put(c.ell(x - 2, CT + 12, x + 1, CT + 16), WARM, 0)
    c.glow(x, CT + 15, glow_r, WARMRGB, ts, clip=inn, sy=.9)


def rug(c, x0, x1, mat, seed, stripe=None):
    X, Y = c.XX, c.YY
    m = c.rect(x0, FL - 2, x1, FL)
    k = np.where(Y == FL - 2, 1., np.where(Y == FL, -2., 0.)) - 1. * spots(X, Y, 6, 2, seed, .5)
    c.put(m, mat, k)
    if stripe: c.put(m & ((X.astype(int) - x0) % 9 < 3), stripe, k)
    r = np.random.default_rng(seed)
    for x in list(range(x0 - 3, x0)) + list(range(x1 + 1, x1 + 4)):
        if r.uniform() < .7: c.put(c.pts([(x, FL)]), mat, -1)
    lump = c.ell(x0 + (x1 - x0) * .6, FL - 4, x0 + (x1 - x0) * .6 + 9, FL - 1) & (Y < FL - 1); c.put(lump, mat, 1)   # 鼓起来的一道褶


def shoes(c, x, mat, k=0.):
    for dx in (0, 7):
        c.put(c.rect(x + dx, FL - 2, x + dx + 4, FL), mat, np.where(c.YY == FL - 2, 1., np.where(c.YY == FL, -2., 0.)) + k)
        c.put(c.pts([(x + dx, FL - 3), (x + dx + 1, FL - 3)]), mat, k)


# ---------------------------------------------------------------- 排号的地方
def queue_area(c, inn):
    X, Y = c.XX, c.YY
    rug(c, 30, 118, RUG2, 3); rug(c, 150, 262, RUG1, 5, RUG3)
    lamp(c, 150, inn=inn); lamp(c, 322, inn=inn); lamp(c, 473, inn=inn)
    # 墙上用粉笔记的：等了几天
    for i in range(9):
        x = 56 + i * 4 + (i // 5) * 5; c.put(c.rect(x, 126, x, 133) & inn, CHALK, -2 if i % 3 else -1)
    c.put(c.line([(55, 132), (73, 127)], 1), CHALK, -2)
    # 叫号牌：木板、青色数码、取号机
    b = c.rrect(344, 114, 375, 134, 2); c.cast(b, 2, 2, 1., on=inn)
    c.put(b, WOOD, q(1.2 * relief(b, 4)) - 1. * ((Y.astype(int) % 7) == 3) - 1. * spots(X, Y, 9, 3, 7, .6))
    scr = c.rect(349, 119, 370, 129); c.put(scr, DARK, 0)
    for i, dig in enumerate('03'):                                              # 七段数码：现在叫到 03
        seg7(c, 353 + i * 8, 121, dig)
    c.glow(360, 125, (14, 8), CYRGB, (.06, .10), clip=inn)
    # 取号机：红盒子，吐着一条纸舌头
    m = c.rrect(352, 136, 368, 150, 2); c.cast(m, 2, 2, 1., on=inn); c.put(m, REDV, q(1.3 * relief(m, 3)) - 1. * spots(X, Y, 5, 4, 3, .6))
    c.put(c.rect(355, 139, 365, 141), DARK, 0)
    tongue = c.poly([(357, 142), (363, 142), (364, 156), (362, 160), (358, 158)]); c.put(tongue, PAPER, np.where(Y > 154, -2., 0.) - 1. * (X > 362))
    c.put(c.rect(359, 145, 361, 145) | c.rect(359, 148, 362, 148) | c.rect(359, 152, 361, 152), INK, 0)
    # 拦队的毛线绳，两根小桩子
    for x in (334, 378):
        c.put(c.rect(x, FL - 17, x + 1, FL), BRASS, np.where(X == x, 1., -2.)); c.put(c.rect(x - 2, FL - 1, x + 3, FL), BRASS, -2); c.put(c.rect(x - 1, FL - 19, x + 2, FL - 18), BRASS, 2)
    for i in range(44):
        x = 335 + i; y = FL - 15 + int(round(5 * math.sin(math.pi * i / 43)))
        c.put(c.pts([(x, y)]), KNIT1, 1 if i % 3 else -1)
    # 进暖窝先脱鞋：一排鞋
    for x, mat, k in ((270, P.SHOE, 0), (286, DARK, 1), (302, P.SHOE, -1), (318, REDV, -1)):
        shoes(c, x, mat, k)
    c.put(c.rect(307, FL - 5, 311, FL - 3), P.SHOE, -1)                            # 有一只叠在另一只上
    # 排队的四个：第一个抱着枕头站着睡着了，后面一个靠一个
    wallm = inn & (c.mid == INNER.id)
    P.paste(c, P.sit('silver', 'moss', 'dark', head='front', seed=8), 46, FL, shadow_on=wallm)
    P.paste(c, P.stand('ginger', 'navy', 'white', arms='down', head='open', seed=5), 104, FL, shear=.20, shadow_on=wallm)
    P.paste(c, P.stand('ink', 'yellow', 'dark', arms='down', head='front', seed=6), 130, FL, shear=.20, shadow_on=wallm)
    P.paste(c, P.stand('ash', 'teal', 'dark', arms='down', head='front', seed=7), 156, FL, shear=.20, shadow_on=wallm)
    P.paste(c, P.stand('cream', 'pink', 'white', arms='pillow', head='front', seed=9, shoes=False), 236, FL, shadow_on=wallm)


SEG = {'0': 'abcdef', '3': 'abcdg', '7': 'abc', '1': 'bc', '4': 'bcfg', '8': 'abcdefg'}


def seg7(c, x, y, d):
    s = SEG[d]
    segs = dict(a=(x + 1, y, x + 3, y), g=(x + 1, y + 3, x + 3, y + 3), d=(x + 1, y + 6, x + 3, y + 6),
                f=(x, y + 1, x, y + 2), b=(x + 4, y + 1, x + 4, y + 2), e=(x, y + 4, x, y + 5), cc=(x + 4, y + 4, x + 4, y + 5))
    for kx, r in segs.items():
        c.put(c.rect(*r), CY if (kx[0] in s) else CYX, 0 if (kx[0] in s) else -2)


# ---------------------------------------------------------------- 暖窝
def nest(c, inn):
    X, Y = c.XX, c.YY
    bowl = inn & (Y > FL) & (X >= TX0) & (X <= TX1)
    # 窝底下的暖气芯：一排烧红的管，光从底下透上来
    box = c.rrect(428, TB + 14, 518, TB + 30, 3); c.put(box, IROND, q(-1 + 1.2 * relief(box, 4)))
    for x in range(434, 512, 8):
        c.put(c.rect(x, TB + 17, x + 4, TB + 27), HOTD, 0); c.put(c.rect(x + 1, TB + 18, x + 2, TB + 26), HOT, 0); c.put(c.rect(x, TB + 26, x + 4, TB + 27), HOTX, 0)
    c.glow(473, TB + 22, (62, 42, 26), HOTRGB, (.07, .09, .12), sy=.55)
    c.glow(473, TB + 4, (96, 70, 46), HOTRGB, (.06, .07, .08), clip=inn, sy=.62)
    c.add(bowl & (dist(inn) <= 2), 2.)                                             # 窝壁被烤亮的一圈
    # 垫底的被子、枕头
    r = np.random.default_rng(11)
    for (x0, y0, x1, y1, mat, s) in ((396, 200, 470, 225, BLANK1, 1), (462, 204, 552, 225, BLANK2, 2), (388, 176, 440, 204, BLANK3, 3), (510, 176, 558, 206, BLANK1, 4)):
        m = c.blob([(x0, y1), (x0 + 3, y0 + 4), ((x0 + x1) / 2, y0), (x1 - 3, y0 + 3), (x1, y1)]) & bowl
        k = q(1.8 * relief(m, 6)) - 1. * spots(X, Y, 8, 5, s, .55)
        c.put(m, mat, k); c.put(m & (((X + 2 * Y).astype(int) % 11) < 2), mat, k + 1)
    S, C, T = P.sprawl, P.curl, P.stand
    heap = inn & (Y > FL - 26) & (X >= TX0 - 4) & (X <= TX1 + 4)

    def put(p, x, y, **k):                                   # 每贴一个，往它底下的人身上压一道影子
        on = heap & (c.mid != INNER.id) & (c.mid >= 0)
        return P.paste(c, p, x, y, shadow_on=on, sh=(0, 2, 2., 1), **k)
    by = TB - 2
    # 人：一层压一层，错开半个身位，靠窝壁的顺着壁歪着，中间鼓成一个小丘
    put(C('brown', 'rust', 'dark', seed=21), 440, by)
    put(S('ink', 'teal', 'white', head='front', seed=22, arm_up=False), 500, by)
    put(C('ginger', 'cream', 'white', seed=33), 532, by - 8, flip=True, ang=24)
    put(S('ginger', 'cream', 'dark', head='front', seed=24, arm_up=False), 414, by - 12, flip=True, ang=-22)
    put(C('cream', 'lilac', 'white', head='open', seed=23), 470, by - 14, flip=True, ang=5)
    put(P.cat_curl('grey', 1), 505, by - 13)
    put(C('silver', 'navy', 'white', seed=25), 536, by - 22, ang=14)
    put(C('ash', 'moss', 'white', seed=30), 426, by - 27, ang=-9)
    put(T('ash', 'yellow', 'white', arms='down', head='front', seed=26, ticket=False, shoes=False), 490, by - 28, rot=3, ang=-6)
    put(P.cat_flop('black', 2), 452, by - 29, flip=True)
    put(S('brown', 'pink', 'dark', head='front', seed=32, arm_up=False), 540, by - 36, ang=12)
    put(C('ink', 'pink', 'dark', head='back', seed=27), 408, by - 41, flip=True, ang=-12)
    put(P.cat_loaf('white', 3, tabby=False, patch=('orange', 'black')), 520, by - 45)
    put(S('brown', 'moss', 'white', head='open', seed=28, arm_up=True), 462, by - 44, ang=4)
    put(C('ginger', 'teal', 'white', seed=29), 506, by - 52, flip=True, ang=-7)
    put(C('cream', 'navy', 'dark', seed=34), 546, by - 50, flip=True, ang=18)
    # 猫：填在缝里，趴在人身上
    put(P.cat_loaf('orange', 4), 478, by - 62)
    put(P.cat_curl('black', 5), 430, by - 55)
    put(P.cat_flop('grey', 6, tabby=True), 404, by - 58, flip=True)
    put(P.cat_curl('orange', 7, tabby=True), 556, by - 62, flip=True)
    put(P.cat_loaf('brown', 8), 452, by - 14, flip=True)
    # 盖在最上面的一条小毯子，和一只没人认领的枕头
    
    # 冒上来的热气：几小团硬边的白
    for x, y, rr in ((398, 146, 5), (404, 134, 4), (400, 122, 3), (552, 142, 5), (546, 129, 4), (551, 117, 3)):
        c.tint(c.ell(x - rr, y - rr * .7, x + rr, y + rr * .7) & inn, STEAM, .10)


# ---------------------------------------------------------------- 管工的工具间
def valve_wheel(c, cx, cy, r, mat=REDV):
    X, Y = c.XX, c.YY
    ring = c.ell(cx - r, cy - r, cx + r, cy + r) & ~c.ell(cx - r + 3, cy - r + 3, cx + r - 3, cy + r - 3)
    sp = (c.line([(cx - r + 1, cy), (cx + r - 1, cy)], 2) | c.line([(cx, cy - r + 1), (cx, cy + r - 1)], 2))
    hub = c.ell(cx - 3, cy - 3, cx + 3, cy + 3)
    m = ring | sp | hub
    c.cast(m, 2, 2, 2.)
    c.put(ring | sp, mat, q(1.4 * relief(ring | sp, 2)) - 1. * spots(X, Y, 4, 4, cx, .6))
    c.put(hub, BRASS, q(1.5 * relief(hub, 2)))
    return m


def small_valve(c, x, y, k0=0.):
    c.put(c.rect(x - 2, y - 3, x + 2, y + 9), BRASS, np.select([c.XX == x - 2, c.XX == x + 2], [1., -2.], 0.) + k0)
    c.put(c.rect(x - 6, y - 5, x + 6, y - 4), REDV, np.where(c.YY == y - 5, 1., -1.) + k0)
    c.put(c.rect(x - 1, y - 6, x + 1, y - 6), REDV, 1)


def tool_room(c, inn):
    X, Y = c.XX, c.YY
    wallm = inn & (c.mid == INNER.id)
    rug(c, 566, 620, RUG3, 8)
    lamp(c, 690, inn=inn)
    # 从顶上下来的分管，带一只大阀门；一排小阀门的横管
    vp = c.rect(596, CT, 607, 138); c.cast(vp, 3, 1, 2., on=wallm)
    t = (X - 596) / 12; c.put(vp, IRON, np.select([t < .2, t < .5, t < .75], [1., 2., 0.], -2.) - 1. * spots(X, Y, 3, 8, 2, .6))
    c.put(c.rect(594, CT, 609, CT + 2) | c.rect(594, 136, 609, 139), IROND, np.where(X < 598, 1., np.where(X > 605, -2., 0.)))
    hp = c.rect(562, 140, 742, 146); c.cast(hp, 1, 2, 2., on=wallm)
    c.put(hp, IRON, np.select([Y == 140, Y <= 142, Y <= 144], [1., 2., 0.], -2.) - 1. * spots(X, Y, 9, 2, 4, .6))
    for x in (562, 650, 739):
        c.put(c.rect(x, 138, x + 3, 148), IROND, np.where(Y < 141, 1., np.where(Y > 145, -2., 0.)))
    for x in (562, 740):                                                         # 两头拐进墙里
        c.put(c.rect(x, 147, x + 3, 150), DARK, 1)
    valve_wheel(c, 601, 118, 14)
    for x, k in ((668, 0), (704, 0)):
        small_valve(c, x, 134)
    c.put(c.rect(698, 129, 710, 130), BRASS, 2)                                   # 第三个把手是黄铜的，拧得发亮
    # 工具板：每样工具后面画着轮廓，有一把不在
    bd = c.rrect(716, 100, 762, 132, 2); c.cast(bd, 2, 2, 1., on=wallm)
    c.put(bd, CARD, q(1.0 * relief(bd, 5)) - 1. * (cellrand(X // 4, Y // 4, 3) < .0) - 1. * spots(X, Y, 8, 6, 5, .6))
    c.put(bd & (X.astype(int) % 6 == 2) & (Y.astype(int) % 6 == 2), CARD, -2)
    wr = c.rect(723, 106, 725, 126) | c.rect(721, 103, 727, 106) & ~c.rect(723, 103, 725, 104); c.put(wr, TECH, np.where(X <= 723, 1., -1.))
    hm = c.rect(733, 108, 734, 127) | c.rect(729, 104, 739, 108); c.put(c.rect(733, 108, 734, 127), WOODD, 0); c.put(c.rect(729, 104, 739, 108), TECH, np.where(Y <= 105, 1., -1.))
    out = c.rect(746, 104, 750, 127); c.put(out & ~shrink(out, 1), CHALK, -2)       # 不在的那把：只剩粉笔轮廓
    c.put(c.rect(753, 106, 757, 120) & ~c.rect(754, 107, 756, 119), CHALK, -2)
    # 工具箱、热在管子上的水壶
    tb = c.rrect(716, FL - 13, 746, FL, 1); c.put(tb, REDV.new(L=.47), q(1.2 * relief(tb, 4)) - 1. * (Y > FL - 3) - 1. * spots(X, Y, 6, 4, 9, .6))
    c.put(c.rect(716, FL - 9, 746, FL - 9), DARK, 1); c.put(c.rect(729, FL - 10, 733, FL - 7), BRASS, 1); c.put(c.rect(724, FL - 16, 738, FL - 15) | c.rect(724, FL - 15, 725, FL - 14) | c.rect(737, FL - 15, 738, FL - 14), DARK, 2)
    kt = c.ell(672, 128, 684, 139) & (Y < 140); c.put(kt, TECH, q(1.6 * relief(kt, 3)))
    c.put(c.rect(676, 126, 680, 127), DARK, 2); c.put(c.pts([(685, 132), (686, 131), (687, 130), (687, 129)]), TECH, -1)
    for x, y, rr in ((690, 124, 3), (693, 117, 2)):
        c.tint(c.ell(x - rr, y - rr * .7, x + rr, y + rr * .7) & inn, STEAM, .12)
    # 管工：坐在工具箱边上睡着了
    P.paste(c, P.sit('brown', 'yellow', 'dark', head='front', seed=31), 766, FL, flip=True, shadow_on=wallm)


# ---------------------------------------------------------------- 拱门底下的偷听口
def listen(c, inn):
    X, Y = c.XX, c.YY
    wallm = inn & (c.mid == INNER.id)
    rug(c, 790, 940, RUG1, 12, RUG2)
    # 竖管里：一格格的抓手，顶上是那扇小猫门，门缝里漏青光
    for y in range(22, CT - 2, 11):
        c.put(c.rect(RX0 + 8, y, RX0 + 19, y), IRON, 1); c.put(c.rect(RX0 + 8, y + 1, RX0 + 19, y + 1), IROND, -2)
    door = c.rect(RX0 + 3, 4, RX1 - 3, 9); c.put(door, WOOD, np.where(Y == 9, -2., 0.) - 1. * (X.astype(int) % 8 == 0))
    c.put(c.rect(RX0 + 3, 10, RX1 - 3, 10), CYD, 0); c.put(c.rect(RX0 + 12, 10, RX1 - 14, 10), CY, 0)
    shaft = c.poly([(RX0 + 4, 11), (RX1 - 4, 11), (RX1 + 22, FL), (RX0 - 22, FL)]) & inn
    c.tint(shaft, CYRGB, .07); c.tint(c.poly([(RX0 + 12, 11), (RX1 - 12, 11), (RX1 + 2, FL), (RX0 - 2, FL)]) & inn, CYRGB, .07)
    # 偷听的喇叭：一根软管从竖管里垂下来，接一只黄铜漏斗，口朝着听的人；口里漏一点青光
    hose = c.curve([(RX1 - 6, 12), (RX1 - 4, 50), (RX1 + 20, 84), (RX1 + 58, 100), (RX1 + 60, 110)], 2, 10); c.cast(hose, 2, 1, 1., on=wallm); c.put(hose, DARK, 2)
    horn = c.poly([(948, 109), (942, 111), (926, 100), (922, 128), (942, 118), (948, 118)]); c.cast(horn, 2, 2, 1., on=wallm)
    c.put(horn, BRASS, q(1.2 * relief(horn, 4)) + 1. * (Y < 109) - 1. * (Y > 120))
    mouth = c.poly([(926, 100), (922, 102), (919, 126), (922, 128)]); c.put(mouth, DARK, 0)
    c.put(c.rect(921, 110, 923, 118), CYD, 0); c.put(c.rect(922, 112, 922, 116), CY, 0)
    c.glow(920, 114, (12, 7), CYRGB, (.07, .10), clip=inn)
    # 三个听的：一个踩着箱子把耳朵凑上去，一个坐着，一个听睡着了
    cr = c.rect(894, FL - 11, 916, FL); c.put(cr, CARD, q(1.0 * relief(cr, 4)) - 1. * (Y > FL - 2) - 1. * spots(X, Y, 6, 4, 2, .6)); c.put(c.rect(903, FL - 11, 906, FL - 6), TAPE, 0)
    P.paste(c, P.stand('ink', 'lilac', 'white', arms='up', head='back', seed=41), 904, FL - 12, shadow_on=wallm)
    P.paste(c, P.sit('cream', 'teal', 'dark', head='front', seed=42), 870, FL, shadow_on=wallm)
    P.paste(c, P.curl('ginger', 'rust', 'white', head='open', seed=43), 822, FL, shadow_on=wallm)


# ---------------------------------------------------------------- 合成
AMB = np.array([.42, .36, .47])                              # 没灯的地方：暗，偏紫
LAMPC = np.array([1.10, .86, .52]); HEATC = np.array([.80, .44, .20]); CYC = np.array([.20, .52, .58])
LAMPS = [(150, CT + 15, 112), (322, CT + 15, 112), (473, CT + 15, 124), (690, CT + 15, 112)]


def light(c, inn):
    """整张先压暗，再只让灯泡、暖气芯、猫门的青光把东西照出来。光分五档，硬边。作者：「整个地图的光线可以暗一点，灯光照出温暖感觉」。"""
    X, Y = c.XX, c.YY
    base = c.render()[..., :3].astype(np.float32)
    step = lambda v: np.floor(np.clip(v, 0, 1) * 5 + .35) / 5
    near = grow(inn, 14)
    L = np.zeros((H, W, 3), np.float32) + AMB
    for x, y, r in LAMPS:
        d = np.hypot(X - x, (Y - y) * 1.15)
        L += (step(np.clip(1 - d / r, 0, 1) ** 1.3 * 1.05) * np.where(near, 1., .25))[..., None] * LAMPC
    d = np.hypot(X - 473, (Y - (TB + 16)) * 1.1)                # 暖气芯：从窝底下往上烤
    L += step(np.clip(1 - d / 105, 0, 1) ** 1.4)[..., None] * HEATC * np.where(Y < FL - 34, .35, 1.)[..., None]
    L += ((inn & (Y > FL - 22) & (X > TX0 - 6) & (X < TX1 + 6)) * .45)[..., None] * LAMPC   # 窝里整堆人垫一层暖光，免得光圈的边切在人身上
    shaft = c.poly([(RX0 + 4, 11), (RX1 - 4, 11), (RX1 + 26, FL), (RX0 - 26, FL)]) & inn
    L += (shaft * step(1 - (Y - 10) / 230.) * .8)[..., None] * CYC
    d = np.hypot(X - 920, Y - 114); L += step((1 - d / 26) * .8)[..., None] * CYC      # 喇叭口里的青光
    d = np.hypot(X - 360, Y - 125); L += (step((1 - d / 30) * .7) * inn)[..., None] * CYC  # 叫号的数码
    out = np.clip(base * L, 0, 255)
    em = np.array([m.emis for m in MATS] + [False])[c.mid]
    out[em] = base[em]                                           # 自己发光的不吃这一遍
    return out.round().astype(np.uint8)


def build():
    c = Lay(W, H)
    earth(c); back_pipes(c)
    inn = main_pipe(c)
    queue_area(c, inn); nest(c, inn); tool_room(c, inn); listen(c, inn)
    c.post = [p for p in c.post if p[1] == STEAM]                # 旧的光晕都不要了，只留热气
    return light(c, inn)


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True); (OUT / '_preview').mkdir(exist_ok=True)
    a = build()
    save(a, OUT / '样板段.png'); save(a, OUT / '_preview' / '样板段_3倍.png', 3)
    save(a[:, :480], OUT / '_preview' / '镜头_排号_3倍.png', 3); save(a[:, 300:780], OUT / '_preview' / '镜头_暖窝和阀门_3倍.png', 3)
    save(a[:, 480:], OUT / '_preview' / '镜头_偷听口_3倍.png', 3)
    print('ok', a.shape)
