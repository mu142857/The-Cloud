"""猫娘星球 1 号 · 逗猫公园（代号 ms，第一版总图里叫猫砂滩）落地第一屏，概念场景图（2026-12-25，Claude 云端会话，还没接进游戏）。

怎么跑：python3 tools/cat_planet/ms/ms_art.py     → art/cat_planet/ms/*.png 和 _preview/
依赖：numpy、PIL、scipy；画图库和材质直接用窝街的 tools/cat_planet/street/（kit.py、street_art.py）。

主梗：通缉犯的飞船一落地，还烫着的船顶马上被人占了；满公园的人舔毛、晒肚皮、追红点，没有一个人看他。
人物全是占位剪影（造型另有线程在定），这里只定动作：
  船顶揣手趴着的大个子、盘在船头睡的小个子；仰面晒肚皮还举着逗猫棒的大个子、扑在半空的小个子；
  坐着舔手背的大个子、架梯子给她梳后背的小个子、洗脸的小个子；高台上打哈欠的红点管理员（小个子）；
  同一个撅屁股姿势盯红点的一小一大；坐在小号纸箱里的大个子。中景是毛线球茶铺和一排猫抓柱。
地面 y=226，和窝街一样。主层 950 宽，镜头在 0 和 470 各截一屏。sand()、parasol()、sign()、first_box() 是猫砂滩那版留下的，现在没用上。
"""
import sys, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'street'))
from kit import *
import street_art as S
from street_art import (G, CREAM, CREAMD, YEL, YELD, YELF, PINK, PINKD, ROPE, ROPEW, WOOD, WOODD, CARD, CARDD, TAPE, DARK,
                        IRON, TECH, TECHD, STONED, CY, CYD, CYX, WARM, WARMD, WHITE, RED, BLUE, LILAC, INK, GREEN,
                        q, cylk, scribble, sisal, shelf_board, fringe, cloth, HAZE, CYRGB, WARMRGB)

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'art' / 'cat_planet' / 'ms'
MW = 950

# ---------------------------------------------------------------- 颜色
LIT = Mat(.815, .020, 88, lo=-5, hi=3)            # 猫砂：发灰的奶白，比镇上的绒布冷
LITD = Mat(.70, .026, 70, lo=-5, hi=3)            # 结了团的、湿的
CRYS = Mat(.72, .060, 214, lo=-2, hi=2)           # 砂里的蓝色小晶粒
HULL = Mat(.70, .016, 250); HULLD = Mat(.56, .020, 258)
TEAL = Mat(.40, .050, 188, lo=-3, hi=4); STRIPE = Mat(.50, .085, 352)
FIG_F = Mat(.435, .050, 328, lo=-1, hi=1)         # 占位：大个子（女性）
FIG_M = Mat(.50, .048, 292, lo=-1, hi=1)          # 占位：小个子（男性）
TONGUE = Mat(.70, .095, 12, emis=True)
LASER = Mat(.66, .19, 28, emis=True)
LASRGB = oklch(.66, .19, 28)
TURF = Mat(.615, .058, 126, lo=-4, hi=3); TURFD = Mat(.52, .055, 140, lo=-4, hi=3)
BARE = Mat(.60, .040, 62, lo=-4, hi=2)
EARTHC = Mat(.46, .05, 50)


# ---------------------------------------------------------------- 占位人物
def limb(c, P, w0, w1=None, n=10):
    """一条粗细渐变的肢体：沿样条盖圆。P 两个点以上。"""
    w1 = w0 if w1 is None else w1
    pts = spline(P, False, n) if len(P) > 2 else np.linspace(P[0], P[1], 24)
    im = Image.new('L', (c.W, c.H), 0); d = ImageDraw.Draw(im)
    for i, (x, y) in enumerate(pts):
        r = (w0 + (w1 - w0) * i / max(1, len(pts) - 1)) / 2.
        d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    return np.array(im) > 0


def ears(c, cx, cy, rx, ry, tilt=0., big=1.):
    """头顶两只耳朵。tilt 是头歪的角度（度，顺时针为正）。"""
    m = np.zeros((c.H, c.W), bool); a = math.radians(tilt)
    rot = lambda x, y: (cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a))
    for sx in (-1, 1):
        m |= c.poly([rot(sx * rx * .95, -ry * .25), rot(sx * rx * .92, -ry * (1.05 + .55 * big)), rot(sx * rx * .18, -ry * .92)])
    return m


def fur(c, m, seed, dens=.42, keep=None):
    """只在外轮廓的空白处长毛尖：一格，少数两格，朝下朝外。"""
    ring = grow(m, 1) & ~m
    t = ring & (cellrand(c.XX, c.YY, seed) < dens)
    t2 = np.roll(t, 1, 0) & ~m & (cellrand(c.XX, c.YY, seed + 1) < .35) & (grow(m, 2))
    out = t | t2
    if keep is not None: out &= keep
    return out


def body(c, parts, mat, furry=False, seed=0, floor=None):
    """parts 按从后到前的顺序；每块自己有朝光的一圈亮边，压在别的块上有一格影子。返回整个人的掩码。"""
    allm = np.zeros((c.H, c.W), bool)
    lim = (c.YY < (G if floor is None else floor))
    for i, m in enumerate(parts):
        m = m & lim
        if furry: m = m | (fur(c, m, seed + i * 7) & lim & ~allm)
        c.put(m, mat, 0)
        c.add(edge(m, -1, 0) | edge(m, 0, -1), 1.)
        c.add((edge(m, 1, 0) | edge(m, 0, 1)) & allm, -1.)
        c.cast(m, 1, 1, 1., on=allm & ~m)
        allm |= m
    return allm


def shut_eye(c, x, y, w=3, mat=None):
    c.add(c.rect(x, y, x + w - 1, y), -1.)


# ---------------------------------------------------------------- 砂地
def sand(c):
    X, Y = c.XX, c.YY
    top = G + q(1.2 * wave(X, 41, 31) + .6 * wave(X, 13, 32)) * 0            # 走路的面是平的
    m = Y >= G
    k = np.select([Y == G, Y == G + 1], [2., 1.], 0.)
    grain = cellrand(X, Y, 40)
    k = k - 1. * (grain < .20) + 1. * (grain > .93) - 1. * spots(X, Y * 2, 19, 7, 41, .55)
    # 往下：一层层压实的旧砂，越深越暗；夹着结团的和埋了的东西
    lay_ = np.floor((Y - G - 5 + 2.2 * wave(X, 47, 42)) / 9)
    k = k - np.clip(lay_, 0, 9) * .9 + q((cellrand(lay_, 3, 43) - .5) * 1.4) * (Y > G + 4)
    c.put(m, LIT, k)
    seamln = m & (np.floor((Y - G - 5 + 2.2 * wave(X, 47, 42)) % 9) == 0) & (Y > G + 4) & (cellrand(X // 3, Y, 44) < .7)
    c.add(seamln, -1.)
    r = np.random.default_rng(45)
    for i in range(46):                                                     # 结团：大小不一的圆疙瘩
        x, y = r.uniform(0, c.W), r.uniform(G + 8, c.H + 4); w = r.uniform(4, 11)
        b = c.ell(x, y, x + w, y + w * r.uniform(.55, .8)) & m
        c.put(b, LITD, q(1.5 * relief(b, 3)) - (y - G) / 22.)
    cr = m & (cellrand(X, Y, 46) < .011) & (Y > G)                           # 蓝晶粒
    c.put(cr, CRYS, np.where(cellrand(X, Y, 47) < .5, 1., -1.) - (Y - G) / 30.)
    c.put(m & (Y == G) & (cellrand(X, 0, 48) < .03), CRYS, 1)
    # 埋着的：鱼骨、一只袜子、旧铃铛、瓶盖。都是小东西，宝藏不在这儿
    def fishbone(x, y, n=5):
        c.put(c.rect(x, y, x + n * 3, y), WHITE, -2 - (y - G) / 25.)
        for i in range(n): c.put(c.rect(x + 2 + i * 3, y - 2 + (i > 2), x + 2 + i * 3, y + 2 - (i > 2)), WHITE, -2 - (y - G) / 25.)
        c.put(c.poly([(x - 4, y - 2), (x, y), (x - 4, y + 2)]), WHITE, -3)
    fishbone(96, 247); fishbone(448, 255, 4); fishbone(668, 244)
    sock = c.poly([(300, 243), (306, 243), (306, 252), (312, 253), (312, 257), (300, 257)]); c.put(sock, PINKD, np.where(((Y.astype(int)) % 3) == 0, -1., -2.))
    bell = c.ell(560, 248, 567, 255); c.put(bell, YELD, q(1.6 * relief(bell, 3)) - 2); c.put(c.rect(562, 253, 565, 253), INK, 0)
    cap = c.rect(190, 258, 196, 260); c.put(cap, TECHD, np.where(Y == 258, 0., -2.))
    return m


def prints(c, xs, w=3):
    """脚印：砂面上陷下去一格的小坑，前头一排趾印。"""
    for x in xs:
        c.put(c.rect(x, G, x + w, G), LIT, -1); c.put(c.rect(x + 1, G + 1, x + w - 1, G + 1), LIT, 0)
        c.put(c.pts([(x - 1, G - 0), (x + w + 1, G)]), LIT, 3)


def mound(c, x0, x1, h, seed, mat=BARE):
    """堆起来的砂：矮矮一包，顶上亮，背光面暗，表面有粒。"""
    X, Y = c.XX, c.YY
    cx = (x0 + x1) / 2.; t = (X - cx) / ((x1 - x0) / 2.)
    topy = G - h * np.clip(1 - t * t, 0, 1) ** .7 + wave(X, 5, seed) * .8
    m = (np.abs(t) < 1) & (Y >= topy) & (Y < G)
    k = np.where(Y <= topy + 1, 2., np.where(t > .35, -1., 0.)) - 1. * (cellrand(X, Y, seed + 1) < .2) + 1. * (cellrand(X, Y, seed + 2) > .94)
    c.put(m, mat, k)
    c.put(m & (cellrand(X, Y, seed + 3) < .05), TURF, 0)
    return m


# ---------------------------------------------------------------- 飞船
def ship(c):
    """游戏里那艘灰船（art/flight/ship.png）放大后的停泊样子：灰壳、一道紫红腰线、墨绿座舱盖。"""
    X, Y = c.XX, c.YY
    B = G - 13                                                              # 船肚子
    # 起落架先画，船身盖住上半截
    for x, lean in ((58, -3), (132, 0), (176, 3)):
        c.put(c.line([(x, B - 6), (x + lean, G - 1)], 3), IRON, np.where(X <= x + lean * .5, 1., -1.))
        c.put(c.line([(x + 8, B - 4), (x + lean + 1, G - 4)], 1), IRON, -1)
        c.put(c.rect(x + lean - 5, G - 2, x + lean + 6, G - 1), IRON, np.where(Y == G - 2, 2., 0.))
    fus = c.blob([(22, B - 34), (44, B - 44), (96, B - 46), (150, B - 43), (186, B - 33), (207, B - 20), (190, B - 9), (150, B - 2),
                  (86, B), (40, B - 5), (22, B - 14)], 14)
    fin = c.poly([(26, B - 40), (15, B - 82), (27, B - 84), (40, B - 62), (70, B - 44)])
    c.put(fin, HULL, np.where(X + Y * .3 < 30 + (B - 60) * .3, 1., 0.) - 1. * spots(X, Y, 9, 13, 61, .5))
    c.add(edge(fin, -1, 0), 1.); c.add(edge(fin, 1, 0) | edge(fin, 1, 1), -2.)
    c.put(c.line([(20, B - 70), (36, B - 66)], 1) & fin, STRIPE, 0)
    v = (Y - (B - 45)) / 45.                                                  # 0 顶 → 1 底
    k = np.select([v < .10, v < .30, v < .52, v < .74, v < .9], [1., 2., 1., 0., -1.], -3.)
    k = k - 1. * spots(X, Y, 21, 9, 62, .56) - 1. * ((X > 170) & spots(X, Y, 8, 6, 63, .35))        # 船头进大气烧花了
    c.put(fus, HULL, k)
    c.add(edge(fus, 0, -1), 1.)
    st = fus & (Y >= B - 21 + (X - 110) * .012) & (Y <= B - 19 + (X - 110) * .012) & (X > 30) & (X < 196)
    c.put(st, STRIPE, np.where(Y % 2 == 0, 0., -1.))
    for x in (74, 122, 168):                                                # 壳板的缝
        ln = fus & (X == x); c.add(ln, -1.); c.add(fus & (X == x - 1), .6)
    for x, y in ((78, B - 38), (78, B - 8), (118, B - 40), (118, B - 6), (164, B - 37), (172, B - 8), (50, B - 36), (50, B - 10)):
        c.put(c.pts([(x, y)]) & fus, HULLD, -1)
    hatch = c.rrect(88, B - 34, 106, B - 6, 3) & fus                         # 舱门
    c.add(hatch & ~shrink(hatch, 1), -1.); c.put(c.rect(102, B - 22, 103, B - 19), IRON, 0); c.put(c.pts([(92, B - 30)]), CYD, 0)
    # 喷口：还烫着
    noz = c.poly([(10, B - 37), (24, B - 39), (24, B - 9), (10, B - 12)])
    c.put(noz, IRON, np.select([Y < B - 34, Y < B - 26, Y < B - 16], [1., 2., 0.], -2.) - 1. * (X < 13))
    c.put(c.rect(9, B - 33, 10, B - 15), WARMD, 0); c.put(c.rect(9, B - 28, 9, B - 20), WARM, 0)
    c.glow(8, B - 24, (16, 10, 6), WARMRGB, (.10, .16, .22))
    # 座舱盖
    can = c.ell(128, B - 58, 178, B - 26) & (Y < B - 41 + (X - 128) * .13) & ~fus | (c.ell(128, B - 58, 178, B - 26) & (Y < B - 40) & (X > 130) & (X < 177))
    can &= ~(fus & (Y > B - 43 + (X - 128) * .14))
    c.put(can, TEAL, q(2.2 * relief(can, 6)) - 1. * (X > 162))
    c.put(c.rect(138, B - 53, 146, B - 53) | c.rect(135, B - 51, 137, B - 51), TEAL, 4)
    c.add(can & ~shrink(can, 1) & (Y > B - 46), -2.)
    c.put(can & (X == 154), HULLD, 0)                                        # 盖子的筋
    # 喷口冒的余烟：硬边的小团，往上越来越淡
    sm = Mat(.88, .014, 80, lo=-2, hi=2)
    for cx, cy, r in ((4, B - 40, 5), (9, B - 49, 4), (3, B - 58, 3), (8, B - 66, 2)):
        m = c.ell(cx - r, cy - r * .8, cx + r, cy + r * .8); c.put(m & ~fin & ~noz, sm, q(1.2 * relief(m, 3)))
    return fus, can, B


# ---------------------------------------------------------------- 道具
def mat_towel(c, x0, x1, mat, seed, stripe=None):
    """铺在砂上的猫垫：正面看只有一道边，鼓一点，有条纹和穗子。"""
    X, Y = c.XX, c.YY
    m = c.rrect(x0, G - 3, x1, G, 1)
    k = np.where(Y == G - 3, 2., np.where(Y == G, -1., 0.)) - 1. * (cellrand(X, Y, seed) < .12)
    c.put(m, mat, k)
    if stripe is not None: c.put(m & ((X.astype(int) + seed) % 9 < 3), stripe, k)
    for x in (x0 - 1, x0 - 2, x1 + 1, x1 + 2): c.put(c.pts([(x, G - 1 - (x % 2))]), mat, -1)
    return m


def wand(c, hx, hy, tx, ty):
    """手里举的逗猫棒：细杆，梢上一段线，吊三根羽毛和一只铃。"""
    X, Y = c.XX, c.YY
    P = spline([(hx, hy), ((hx + tx) / 2 - 4, (hy + ty) / 2 - 4), (tx, ty)], False, 12)
    c.put(c.line(P, 1), WOODD, 0); c.put(c.line(P[:8], 2), YELD, np.where(((X + Y).astype(int) % 4) < 2, 1., -1.))
    fx, fy = tx + 5, ty + 15
    c.put(c.line([(tx, ty), (tx + 3, ty + 6), (fx, fy - 4)], 1), ROPE, -2)
    for dx, dy, m_ in ((-7, 9, CREAM), (1, 12, PINK), (8, 8, TECH.new(L=.70))):
        nn = math.hypot(dx, dy); ux, uy = dx / nn, dy / nn
        a_ = (X - fx) * ux + (Y - fy) * uy; b_ = -(X - fx) * uy + (Y - fy) * ux; t = a_ / nn
        f = (t > 0) & (t < 1) & (np.abs(b_) < 2.6 * np.abs(np.sin(np.clip(t * 1.1, 0, 1) * np.pi)) ** .6 + .4)
        c.put(f, m_, np.where(b_ < 0, 1., -1.) + 1. * (t > .8))
    c.put(c.ell(fx - 2, fy - 5, fx + 2, fy - 1), YELD, 1); c.put(c.pts([(fx - 1, fy - 4)]), WARM, 0)
    return fx, fy


def parasol(c, x, h=74, seed=70):
    """沙滩伞：伞面是一块旧黄布拼奶白，伞尖两只耳朵，伞杆斜插在砂里。"""
    X, Y = c.XX, c.YY
    top = G - h
    pole = c.line([(x + 5, G - 1), (x, top + 4)], 2); c.put(pole, WOOD, np.where(X < x + 3 - (Y - top) * .0, 1., -1.))
    can = c.poly([(x - 36, top + 15), (x - 26, top + 5), (x - 8, top - 2), (x + 10, top - 2), (x + 28, top + 6), (x + 37, top + 16)])
    can &= ~c.ell(x - 37, top + 12, x - 20, top + 22) & ~c.ell(x - 19, top + 12, x - 1, top + 22) & ~c.ell(x, top + 12, x + 18, top + 22) & ~c.ell(x + 19, top + 12, x + 38, top + 22)
    seg = np.floor((X - (x - 37)) / 18.5 + (Y - top) * 0).astype(int)
    k = np.where(Y < top + 2, 2., np.where(Y < top + 7, 1., 0.)) - 1. * (X > x + 16) - 1. * spots(X, Y, 9, 6, seed, .55)
    c.put(can, YEL, k); c.put(can & (seg % 2 == 1), CREAM, k)
    c.add(can & (np.abs((X - (x - 37)) % 18.5) < 1) & (Y > top + 2), -1.)
    c.put(c.poly([(x - 7, top - 1), (x - 6, top - 8), (x - 1, top - 2)]) | c.poly([(x + 9, top - 1), (x + 8, top - 8), (x + 3, top - 2)]), YELD, 0)
    c.put(c.pts([(x - 5, top - 4), (x + 7, top - 4)]), PINK, 0)
    patch_ = c.rect(x - 22, top + 6, x - 16, top + 11) & can; c.put(patch_, LILAC, 0); c.add(patch_ & ~shrink(patch_, 1), -1.)
    c.cast(can, 2, 5, 1., on=pole)
    return can


def tower(c, x):
    """救生台：一根抓烂的麻绳柱顶一块绒布板，挂一只救生圈（其实是甜甜圈窝）和一把梯子。"""
    X, Y = c.XX, c.YY
    top = G - 96
    c.put(c.poly([(x - 12, G - 1), (x - 9, G - 5), (x + 20, G - 5), (x + 23, G - 1)]), WOOD, np.where(Y == G - 5, 1., -1.))
    sisal(c, x, x + 11, top + 7, G - 6, 81, worn=((G - 70, G - 44),))
    for xx in (x + 26, x + 36):                                             # 给小个子的梯子
        c.put(c.rect(xx, top + 7, xx, G - 1), WOODD, 0 if xx < x + 30 else -1)
    for y in range(top + 14, G - 2, 8): c.put(c.rect(x + 26, y, x + 36, y), WOOD, 1)
    b = shelf_board(c, x - 22, x + 44, top, 82, mat=YEL, th=6)
    c.cast(b, 2, 7, 2., on=(c.mid == ROPE.id) | (c.mid == ROPEW.id))
    ring = c.ell(x - 19, top + 22, x - 1, top + 42) & ~c.ell(x - 13, top + 28, x - 7, top + 36)       # 救生圈
    seg = (np.floor((np.degrees(np.arctan2(Y - (top + 32), X - (x - 10))) + 180) / 45.).astype(int) % 2 == 0)
    c.put(ring, CREAM, q(1.5 * relief(ring, 3))); c.put(ring & seg, RED, q(1.5 * relief(ring, 3)))
    c.put(c.rect(x - 10, top + 8, x - 10, top + 22), ROPE, -2)
    flag = c.poly([(x + 44, top - 30), (x + 60, top - 26), (x + 44, top - 21)]); c.put(c.rect(x + 43, top - 31, x + 43, top), IRON, 0)
    c.put(flag, RED, np.where(Y < top - 26, 0., -1.)); c.put(c.pts([(x + 48, top - 26), (x + 50, top - 27), (x + 50, top - 25)]), WHITE, 0)
    return top


def box_seat(c, x0, x1, top, seed):
    """一只小号纸箱：装着人，两边撑鼓了，角上裂了口，拿胶带补过。只画前脸，人在后面先画。"""
    X, Y = c.XX, c.YY
    m = c.poly([(x0 - 1, top + 1), (x1 + 1, top), (x1 + 4, top + 14), (x1 + 1, G - 1), (x0 - 1, G - 1), (x0 - 4, top + 15)])
    k = q(.8 * bnoise(X, Y, 14, 9, seed)) - 1. * ((X.astype(int) + seed) % 5 == 0) * (cellrand(X, Y // 4, seed + 1) < .45) - 1. * (X > x1 - 5) + 1. * (Y <= top + 1)
    k = k - 1. * (Y > G - 6 + 2 * wave(X, 5, seed + 2))                        # 底下受潮
    c.put(m, CARD, k)
    for sx, xx in ((-1, x0), (1, x1)):                                      # 往外翻的箱盖
        fl = c.poly([(xx, top + 1), (xx + sx * 13, top + 7), (xx + sx * 12, top + 10), (xx, top + 4)])
        c.put(fl, CARDD, np.where(Y < top + 6, 0., -1.) - (sx > 0))
    tp = c.rect((x0 + x1) // 2 - 3, top, (x0 + x1) // 2 + 3, G - 1) & m; c.put(tp, TAPE, np.where(X < (x0 + x1) // 2, 1., 0.) - 1. * (cellrand(X, Y, seed + 3) < .1))
    tear = c.poly([(x1 + 1, top), (x1 - 5, top + 11), (x1 + 2, top + 9)]); c.put(tear & m, DARK, 0)
    t2 = c.poly([(x1 - 9, top + 6), (x1 + 3, top + 9), (x1 + 3, top + 13), (x1 - 9, top + 10)]) & m; c.put(t2, TAPE, 0)
    lab = c.rect(x0 + 4, top + 12, x0 + 14, top + 19); c.put(lab, WHITE, -1); scribble(c, x0 + 5, top + 14, 9, 2, INK, seed + 4, gap=3, on=lab)
    # 「此面朝上」的箭头，箱子是倒着放的
    ax, ay = x1 - 12, G - 13
    c.put(c.rect(ax, ay - 5, ax + 1, ay) | c.poly([(ax - 3, ay), (ax + 4, ay), (ax + .5, ay + 4)]), CARDD, -2)
    return m


def sign(c, x):
    """滩口的牌子：两根桩钉一块板，写着规矩，板角挂一只铲子。"""
    X, Y = c.XX, c.YY
    for xx in (x + 3, x + 30): c.put(c.rect(xx, G - 44, xx + 2, G - 1), WOOD, np.where(X == xx, 1., -1.))
    bd = c.poly([(x - 2, G - 62), (x + 37, G - 64), (x + 38, G - 40), (x - 1, G - 39)])
    c.put(bd, CREAMD, q(.9 * bnoise(X, Y, 11, 5, 91)) - 1. * ((Y.astype(int) - (G - 62)) % 8 == 7) - 1. * (X > x + 33))
    c.add(edge(bd, 0, -1), 1.)
    paw = c.ell(x + 3, G - 55, x + 9, G - 49) | c.pts([(x + 3, G - 58), (x + 6, G - 59), (x + 9, G - 58)]) | c.pts([(x + 4, G - 58), (x + 7, G - 59), (x + 10, G - 58)])
    c.put(paw & bd, PINKD, 0)
    scribble(c, x + 13, G - 58, 20, 3, INK, 92, gap=3, on=bd); scribble(c, x + 4, G - 46, 28, 2, INK, 93, gap=3, on=bd)
    c.put(c.pts([(x, G - 60), (x + 35, G - 62), (x, G - 42), (x + 35, G - 42)]), IRON, 0)
    # 铲子：带漏缝的猫砂铲
    sx, sy = x + 40, G - 60
    c.put(c.rect(sx + 3, sy, sx + 4, sy + 14), TECH, np.where(X == sx + 3, 1., -1.))
    sc = c.rrect(sx - 1, sy + 14, sx + 8, sy + 29, 2); c.put(sc, TECH, np.where(X < sx + 2, 1., 0.) - 1. * (X > sx + 6))
    for xx in (sx + 1, sx + 4, sx + 7): c.put(c.rect(xx, sy + 17, xx, sy + 26), DARK, 0)
    c.put(c.pts([(sx + 3, sy - 1), (sx + 4, sy - 1)]), IRON, 0)


def first_box(c, x0):
    """纸箱巷的第一只箱子，箱顶晾着袜子（口子说明里写的）。只露左半边。"""
    X, Y = c.XX, c.YY
    m = c.rect(x0, G - 58, c.W, G - 1)
    k = q(.8 * bnoise(X, Y, 17, 11, 95)) - 1. * ((X.astype(int)) % 5 == 0) * (cellrand(X, Y // 4, 96) < .4) + 1. * (X <= x0 + 1) + 1. * (Y <= G - 57)
    c.put(m, CARD, k - 1. * (Y > G - 7 + 2 * wave(X, 5, 97)))
    c.put(c.rect(x0, G - 34, c.W, G - 31), TAPE, np.where(Y == G - 34, 1., 0.))
    door = c.rrect(x0 + 12, G - 26, x0 + 30, G + 4, 6) & (Y < G); c.put(door, DARK, 0)
    c.put(c.rect(x0 + 2, G - 78, x0 + 3, G - 58), WOODD, 0)
    ln = c.line([(x0 + 3, G - 76), (c.W, G - 72)], 1); c.put(ln, ROPE, -2)
    for i, (xx, mt) in enumerate(((x0 + 8, PINK), (x0 + 16, WHITE), (x0 + 25, BLUE))):
        yy = G - 75
        s_ = c.poly([(xx, yy), (xx + 4, yy), (xx + 4, yy + 9), (xx + 7, yy + 10), (xx + 7, yy + 13), (xx, yy + 13)])
        c.put(s_, mt, np.where(Y % 3 == 0, -1., 0.) - 1. * (X > xx + 3)); c.put(c.pts([(xx + 1, yy - 1)]), WOODD, 0)


# ---------------------------------------------------------------- 九个人的动作
def people_on_ship(c, fus, can, B):
    X, Y = c.XX, c.YY
    R = B - 45                                                              # 船顶
    # A 大个子揣手趴：后背一道弧，屁股比肩高一点，头搁在前爪上，尾巴从座舱盖上垂下来
    tail = limb(c, [(58, R - 8), (46, R - 2), (42, R + 12), (47, R + 24), (54, R + 27)], 6, 4)
    lump = c.blob([(50, R + 1), (48, R - 16), (60, R - 31), (82, R - 35), (102, R - 30), (114, R - 18), (118, R + 1)], 12)
    head = c.ell(104, R - 34, 132, R - 9)
    er = ears(c, 118, R - 22, 13, 11, tilt=6, big=.8)
    paws = limb(c, [(108, R - 2), (126, R - 2)], 8)
    a = body(c, [tail, lump, er, head, paws], FIG_F, furry=True, seed=100, floor=G)
    shut_eye(c, 112, R - 21, 4); shut_eye(c, 123, R - 21, 4)
    c.put(c.pts([(118, R - 17)]), TONGUE, 0)
    c.cast(a, 1, 2, 2., on=(c.mid == HULL.id) | (c.mid == TEAL.id))
    # B 小个子盘成一团睡在船头：一个圆，耳朵尖和尾巴尖露出来
    by = B - 31
    curl = c.ell(176, by - 13, 201, by + 1); hd = c.ell(189, by - 13, 201, by - 3)
    e2 = c.poly([(191, by - 11), (192, by - 17), (196, by - 12)]) | c.poly([(196, by - 12), (200, by - 17), (201, by - 10)])
    tl = limb(c, [(178, by - 2), (186, by + 1), (197, by)], 3, 2)
    b = body(c, [curl, e2, hd, tl], FIG_M, seed=110)
    shut_eye(c, 193, by - 8, 3)
    c.cast(b, 1, 2, 2., on=(c.mid == HULL.id))
    # 睡着的呼噜：三个越来越大的小 z
    for i, (zx, zy) in enumerate(((137, R - 40), (143, R - 48), (151, R - 58))):
        n = 2 + i
        z = c.rect(zx, zy, zx + n, zy) | c.rect(zx, zy + n, zx + n, zy + n) | c.line([(zx + n, zy), (zx, zy + n)], 1)
        c.put(z, WHITE, 1)


def people_beach(c):
    X, Y = c.XX, c.YY
    # ---------------- C 仰面晒肚皮：头在左，肚子最高，一条腿翘着，一只手举逗猫棒
    mat_towel(c, 226, 334, PINK, 3, stripe=CREAM)
    F = G - 3
    tail = limb(c, [(318, F - 6), (332, F - 3), (346, F - 4), (352, F - 9)], 6, 4)
    leg_far = limb(c, [(300, F - 14), (316, F - 30), (322, F - 12), (326, F - 3)], 13, 9)
    foot_far = c.ell(321, F - 7, 334, F)
    torso = c.blob([(246, F), (244, F - 16), (262, F - 28), (284, F - 34), (304, F - 28), (314, F - 14), (312, F)], 12)
    head = c.ell(226, F - 25, 252, F - 1)
    er = c.poly([(228, F - 16), (219, F - 22), (229, F - 24)]) | c.poly([(236, F - 23), (233, F - 33), (243, F - 25)])
    leg_near = limb(c, [(298, F - 12), (312, F - 34), (318, F - 46)], 14, 9)       # 翘起来的那条
    foot_near = c.ell(311, F - 55, 325, F - 43)
    arm_flop = limb(c, [(256, F - 16), (246, F - 6), (236, F - 2)], 9, 8)          # 搭在脑袋边上的那只
    arm_up = limb(c, [(268, F - 26), (272, F - 44), (280, F - 54)], 10, 8)         # 举逗猫棒的
    cpl = body(c, [tail, leg_far, foot_far, er, head, torso, leg_near, foot_near, arm_flop, arm_up], FIG_F, furry=True, seed=120, floor=G - 3)
    shut_eye(c, 233, F - 14, 4); c.add(c.pts([(240, F - 9), (241, F - 8), (242, F - 9)]), -1.)   # 闭着的眼，咧着的嘴
    c.add(c.pts([(319, F - 50), (322, F - 51), (316, F - 49)]), -1.)                 # 脚趾缝
    fx, fy = wand(c, 281, F - 55, 318, F - 96)
    # ---------------- D 小个子扑逗猫棒：整个人拉长在半空，两手往上够，尾巴在后面甩直
    by = G - 52
    tl = limb(c, [(372, by + 22), (384, by + 26), (392, by + 18), (396, by + 8)], 3, 2)
    legb = limb(c, [(362, by + 16), (372, by + 30), (383, by + 36)], 6, 4)
    legf = limb(c, [(360, by + 18), (364, by + 33), (372, by + 42)], 6, 4)
    tor = limb(c, [(347, by - 2), (355, by + 8), (364, by + 20)], 12, 11)
    skirt = c.poly([(355, by + 10), (372, by + 12), (374, by + 26), (354, by + 22)])
    hd = c.ell(335, by - 15, 350, by - 1)
    hair = c.poly([(338, by - 4), (350, by - 12), (353, by + 2), (346, by + 4)])
    er = c.poly([(336, by - 10), (333, by - 20), (341, by - 15)]) | c.poly([(343, by - 15), (346, by - 23), (350, by - 12)])
    arm1 = limb(c, [(346, by), (338, by - 12), (331, by - 26)], 4, 3)
    arm2 = limb(c, [(348, by + 2), (336, by - 4), (326, by - 16)], 4, 3)
    body(c, [tl, legb, legf, skirt, tor, arm2, hair, er, hd, arm1], FIG_M, seed=130)
    c.put(c.pts([(338, by - 7)]), WHITE, 1); c.put(c.pts([(339, by - 7)]), INK, 0)     # 瞪圆的眼
    for x0_, y0_, x1_, y1_ in ((378, by + 44, 386, by + 46), (392, by + 30, 399, by + 31), (384, by + 50, 389, by + 51)):   # 起跳带起来的砂
        c.put(c.rect(x0_, y0_, x0_ + 1, y0_), TURF, 1)
    c.put(c.pts([(371, G - 5), (376, G - 8), (381, G - 4), (368, G - 3)]), TURF, 2)
    # ---------------- E 大个子坐着舔手背：盘腿，驼背，一只手举到嘴边，舌头伸出来；另一只手撑在膝盖上
    x = 462
    tail = limb(c, [(x - 22, G - 8), (x - 42, G - 4), (x - 52, G - 10), (x - 50, G - 20)], 7, 4)
    legs = c.blob([(x - 36, G), (x - 38, G - 12), (x - 20, G - 20), (x + 10, G - 22), (x + 34, G - 16), (x + 40, G - 6), (x + 38, G)], 10)
    torso = c.blob([(x - 30, G - 10), (x - 34, G - 40), (x - 26, G - 62), (x - 6, G - 72), (x + 16, G - 66), (x + 26, G - 46), (x + 26, G - 10)], 12)
    arm_rest = limb(c, [(x - 22, G - 56), (x - 30, G - 34), (x - 22, G - 18)], 13, 11)
    head = c.ell(x - 10, G - 92, x + 20, G - 66)
    er = ears(c, x + 5, G - 79, 14, 12, tilt=14, big=.8)
    knee = c.ell(x + 12, G - 24, x + 42, G - 2)
    arm_lick = limb(c, [(x + 16, G - 58), (x + 36, G - 50), (x + 40, G - 66), (x + 31, G - 76)], 13, 11)
    fist = c.ell(x + 22, G - 84, x + 38, G - 69)
    e_ = body(c, [tail, legs, torso, er, head, knee, arm_rest, arm_lick, fist], FIG_F, furry=True, seed=140)
    shut_eye(c, x + 8, G - 82, 5)
    c.put(c.rect(x + 18, G - 76, x + 22, G - 74) | c.rect(x + 20, G - 73, x + 22, G - 73), TONGUE, 0)   # 舌头贴在手背上
    c.add(c.pts([(x + 27, G - 82), (x + 31, G - 83), (x + 34, G - 81)]), -1.)        # 指缝
    for px, py in ((x + 42, G - 86), (x + 45, G - 80), (x + 40, G - 92)):           # 舔出来的小亮点
        c.put(c.pts([(px, py)]), WHITE, 2)
    # ---------------- K 小个子架梯子给她梳后背：梯子靠在她背上，人站在第四档，举着一把大梳子
    for a_, b_ in (((x - 60, G - 1), (x - 42, G - 66)), ((x - 50, G - 1), (x - 32, G - 66))):
        c.put(c.line([a_, b_], 2), WOOD, np.where(X - (a_[0] + (G - 1 - Y) * .277) < 1, 1., -1.))
    for i in range(1, 8):
        yy = G - 1 - i * 8; xx = x - 60 + i * 8 * .277
        c.put(c.rect(xx + 1, yy, xx + 10, yy), WOODD, 0)
    lx = x - 46
    tl = limb(c, [(lx - 1, G - 48), (lx - 9, G - 44), (lx - 11, G - 34), (lx - 8, G - 30)], 3, 2)
    lg = limb(c, [(lx - 2, G - 34), (lx, G - 48)], 5, 5) | limb(c, [(lx + 3, G - 26), (lx + 3, G - 46)], 5, 5)
    sk = c.poly([(lx - 6, G - 44), (lx - 3, G - 56), (lx + 8, G - 56), (lx + 9, G - 44)])
    tr = limb(c, [(lx + 2, G - 54), (lx + 4, G - 64)], 11, 9)
    hr = c.poly([(lx - 5, G - 76), (lx + 4, G - 80), (lx + 2, G - 62), (lx - 5, G - 62)])
    hd = c.ell(lx - 3, G - 80, lx + 12, G - 65)
    er = c.poly([(lx - 3, G - 74), (lx - 3, G - 85), (lx + 3, G - 78)]) | c.poly([(lx + 6, G - 79), (lx + 11, G - 86), (lx + 12, G - 75)])
    am = limb(c, [(lx + 6, G - 62), (lx + 14, G - 62), (lx + 20, G - 68)], 4, 3)
    body(c, [tl, lg, sk, tr, hr, er, hd, am], FIG_M, seed=145)
    c.put(c.pts([(lx + 8, G - 73)]), WHITE, 1); c.put(c.pts([(lx + 9, G - 73)]), INK, 0)
    cb = c.rect(lx + 19, G - 74, lx + 27, G - 72); c.put(cb, TECH, 1)                 # 梳子
    for xx in range(lx + 19, lx + 28, 2): c.put(c.rect(xx, G - 71, xx, G - 68), TECH, -1)
    for px, py in ((lx + 24, G - 80), (lx + 30, G - 77), (lx + 16, G - 84)):          # 梳下来的毛
        c.put(c.rect(px, py, px + 1, py), FIG_F, 1)
    # ---------------- F 小个子洗脸：跪坐，一只手从耳朵后面往前抹，头歪着，眼睛闭着
    x = 522
    tl = limb(c, [(x + 8, G - 4), (x + 18, G - 2), (x + 22, G - 10), (x + 19, G - 17)], 3, 2)
    legs = c.rrect(x - 8, G - 9, x + 11, G - 1, 4)
    skirt = c.poly([(x - 9, G - 9), (x - 6, G - 22), (x + 7, G - 22), (x + 12, G - 9)])
    tor = limb(c, [(x, G - 20), (x - 1, G - 32)], 11, 9)
    hair = c.poly([(x - 9, G - 44), (x + 7, G - 46), (x + 9, G - 30), (x + 4, G - 28), (x - 8, G - 30)])
    hd = c.ell(x - 9, G - 48, x + 6, G - 33)
    er = c.poly([(x - 9, G - 42), (x - 10, G - 53), (x - 3, G - 47)]) | c.poly([(x, G - 47), (x + 4, G - 54), (x + 6, G - 43)])
    arm_dn = limb(c, [(x - 4, G - 30), (x - 8, G - 20), (x - 6, G - 12)], 4, 3)
    arm_up = limb(c, [(x + 3, G - 30), (x + 10, G - 38), (x + 6, G - 47)], 4, 4)
    pawm = c.ell(x + 2, G - 50, x + 8, G - 44)
    body(c, [tl, legs, skirt, tor, hair, er, hd, arm_dn, arm_up, pawm], FIG_M, seed=150)
    shut_eye(c, x - 6, G - 40, 3)
    for px, py in ((x + 10, G - 52), (x + 12, G - 47)): c.put(c.pts([(px, py)]), WHITE, 2)


def people_tower(c, tx):
    X, Y = c.XX, c.YY
    top = tower(c, tx)
    # ---------------- G 红点管理员：小个子坐在台沿上上班，两条腿垂着，一只手拿激光笔，另一只手捂着嘴打哈欠
    x = tx + 24; T = top - 1
    tl = limb(c, [(x - 6, T - 4), (x - 16, T - 2), (x - 20, T - 9), (x - 17, T - 15)], 3, 2)
    lg = limb(c, [(x, T - 4), (x + 15, T - 3), (x + 17, T + 9)], 5, 4) | limb(c, [(x, T - 3), (x + 11, T - 2), (x + 12, T + 11)], 5, 4)
    sk = c.poly([(x - 8, T - 1), (x - 5, T - 13), (x + 6, T - 13), (x + 11, T - 1)])
    tr = limb(c, [(x, T - 11), (x - 1, T - 23)], 11, 9)
    hr = c.poly([(x - 10, T - 35), (x + 5, T - 38), (x + 2, T - 20), (x - 9, T - 20)])
    hd = c.ell(x - 8, T - 39, x + 7, T - 24)
    er = c.poly([(x - 8, T - 33), (x - 9, T - 44), (x - 2, T - 38)]) | c.poly([(x + 1, T - 38), (x + 5, T - 45), (x + 7, T - 34)])
    arm_p = limb(c, [(x + 3, T - 21), (x + 11, T - 15), (x + 17, T - 10)], 4, 3)
    arm_y = limb(c, [(x - 1, T - 20), (x + 6, T - 22), (x + 6, T - 28)], 4, 4)
    body(c, [tl, lg, sk, tr, hr, er, hd, arm_p, arm_y], FIG_M, seed=160, floor=G)
    shut_eye(c, x + 1, T - 33, 3)
    c.put(c.rect(x + 3, T - 30, x + 4, T - 29), TONGUE, 0)                          # 张着的嘴
    c.put(c.pts([(x + 9, T - 36), (x + 11, T - 33)]), WHITE, 2)                      # 哈欠的泪花
    px, py = x + 17, T - 10
    c.put(c.rect(px, py - 1, px + 5, py), TECH, np.where(Y == py - 1, 1., -1.)); c.put(c.pts([(px + 6, py)]), LASER, 0)
    # 管理处的牌子：钉在柱子上，一张值班表
    bd = c.rect(tx - 1, G - 40, tx + 12, G - 24); c.put(bd, WHITE, q(.7 * bnoise(X, Y, 5, 5, 85)) - 1.); c.add(bd & ~shrink(bd, 1), -1.)
    c.put(c.rect(tx + 1, G - 38, tx + 3, G - 36), LASER, 0); scribble(c, tx + 5, G - 37, 7, 1, INK, 86, on=bd); scribble(c, tx + 1, G - 33, 11, 3, INK, 87, gap=3, on=bd)
    return (px + 6, py)


def people_right(c, las):
    X, Y = c.XX, c.YY
    # 红点和那道线：线只有零星几格看得见
    dx, dy = 706, G - 1
    for t in np.linspace(.04, .97, 70):
        xx, yy = las[0] + (dx - las[0]) * t, las[1] + (dy - las[1]) * t
        if cellrand(int(xx), int(yy), 170) < .30 and c.mid[int(yy), int(xx)] < 0:
            c.put(c.pts([(xx, yy)]), LASER, 0)
    c.put(c.rect(dx - 1, dy - 1, dx + 1, dy), LASER, 0); c.put(c.pts([(dx, dy - 1)]), WHITE, 3)
    c.glow(dx, dy, (7, 4), LASRGB, (.16, .30), sy=.6)
    # ---------------- J 大个子盯红点：和前面的小个子一模一样的姿势，大四倍。先画她，小个子在她前面
    x = 776
    tail = limb(c, [(x + 84, G - 44), (x + 97, G - 58), (x + 93, G - 76), (x + 100, G - 88)], 8, 4)
    hind = limb(c, [(x + 74, G - 32), (x + 88, G - 12), (x + 70, G - 5)], 20, 13)
    trunk = c.blob([(x + 12, G), (x + 10, G - 18), (x + 30, G - 34), (x + 58, G - 56), (x + 82, G - 52), (x + 92, G - 30), (x + 86, G)], 12)
    head = c.ell(x - 6, G - 31, x + 24, G - 4)
    er = ears(c, x + 9, G - 18, 14, 12, tilt=-12, big=.8)
    armf = limb(c, [(x + 24, G - 14), (x + 8, G - 5), (x - 12, G - 4)], 13, 10)
    body(c, [tail, hind, trunk, er, head, armf], FIG_F, furry=True, seed=185)
    c.put(c.rect(x + 1, G - 20, x + 2, G - 19), WHITE, 1); c.put(c.pts([(x + 1, G - 19)]), INK, 0)
    for xx in (x + 100, x + 105):
        c.put(c.rect(xx, G - 48 + (xx % 3), xx, G - 38 + (xx % 3)), WHITE, 0)
    # ---------------- H 小个子盯红点：前胸贴地，屁股撅着，尾巴竖直，准备扑
    x = 742
    tl = limb(c, [(x + 12, G - 22), (x + 17, G - 32), (x + 14, G - 42), (x + 17, G - 48)], 3, 2)
    hip = c.ell(x + 1, G - 26, x + 19, G - 9)
    skirt = c.poly([(x + 2, G - 22), (x + 20, G - 20), (x + 22, G - 8), (x + 6, G - 10)])
    legb = limb(c, [(x + 12, G - 14), (x + 16, G - 6), (x + 10, G - 2), (x + 2, G - 2)], 6, 4)
    tor = limb(c, [(x + 6, G - 18), (x - 6, G - 11), (x - 14, G - 8)], 11, 9)
    hair = c.poly([(x - 14, G - 18), (x - 6, G - 19), (x - 3, G - 8), (x - 12, G - 6)])
    hd = c.ell(x - 26, G - 17, x - 11, G - 3)
    er = c.poly([(x - 25, G - 12), (x - 27, G - 22), (x - 20, G - 16)]) | c.poly([(x - 18, G - 16), (x - 15, G - 24), (x - 12, G - 12)])
    armf = limb(c, [(x - 10, G - 8), (x - 20, G - 3), (x - 29, G - 2)], 4, 3)
    body(c, [tl, legb, skirt, hip, tor, hair, er, hd, armf], FIG_M, seed=180)
    c.put(c.pts([(x - 23, G - 10)]), WHITE, 1); c.put(c.pts([(x - 24, G - 10)]), INK, 0)
    for xx in (x + 22, x + 25):
        c.put(c.rect(xx, G - 44 + (xx % 3), xx, G - 40 + (xx % 3)), WHITE, 0)
    # ---------------- I 大个子坐小号纸箱：先画人，再画箱子前脸盖住下半身
    x0, x1, top = 898, 934, G - 30
    xm = (x0 + x1) // 2
    tail = limb(c, [(x1 + 2, top + 2), (x1 + 12, top + 8), (x1 + 14, G - 8), (x1 + 9, G - 2)], 7, 4)
    torso = c.blob([(x0 - 10, top + 6), (x0 - 14, top - 14), (x0 - 4, top - 38), (xm, top - 46), (x1 + 4, top - 38), (x1 + 14, top - 14), (x1 + 10, top + 6)], 12)
    head = c.ell(xm - 15, top - 68, xm + 15, top - 42)
    er = ears(c, xm, top - 55, 14, 12, tilt=-4, big=.8)
    kneeL = limb(c, [(x0 + 2, top + 2), (x0 - 12, top - 8), (x0 - 20, top + 6), (x0 - 18, top + 18)], 13, 10)
    kneeR = limb(c, [(x1 - 2, top + 2), (x1 + 8, top - 6)], 13, 12)
    armL = limb(c, [(x0 - 6, top - 30), (x0 - 12, top - 12), (x0 - 2, top - 2)], 12, 10)
    armR = limb(c, [(x1 + 6, top - 30), (x1 + 12, top - 12), (x1 + 2, top - 2)], 12, 10)
    body(c, [tail, torso, er, head, kneeR, kneeL, armL, armR], FIG_F, furry=True, seed=190)
    shut_eye(c, xm - 9, top - 56, 5); shut_eye(c, xm + 5, top - 56, 5)
    c.add(c.pts([(xm - 2, top - 50), (xm - 1, top - 49), (xm, top - 50), (xm + 1, top - 49), (xm + 2, top - 50)]), -1.)
    bx = box_seat(c, x0, x1, top, 195)
    c.cast(c.rect(x0 - 12, top - 4, x1 + 12, top), 0, 3, 1., on=bx)


# ---------------------------------------------------------------- 小东西
def props(c):
    X, Y = c.XX, c.YY
    # 船脚、船头翻起来的土（落地犁出来的）
    for x0, x1, h, s in ((44, 70, 5, 201), (122, 146, 4, 202), (168, 196, 6, 203), (198, 224, 8, 204), (0, 16, 4, 205)):
        mound(c, x0, x1, h, s)
    # 饭碗和一瓶奶，搁在洗脸那位旁边
    bx = 542
    bw = c.poly([(bx, G - 6), (bx + 15, G - 6), (bx + 12, G - 1), (bx + 3, G - 1)]); c.put(bw, WHITE, np.where(X < bx + 6, 0., -1.) - 1. * (Y == G - 3)); c.put(c.rect(bx + 1, G - 7, bx + 14, G - 7), EARTHC, 0)
    xx = bx + 20
    c.put(c.rect(xx, G - 9, xx + 3, G - 1), WHITE, np.where(X == xx, 1., -1.)); c.put(c.rect(xx + 1, G - 12, xx + 2, G - 10), WHITE, 0); c.put(c.rect(xx + 1, G - 13, xx + 2, G - 13), BLUE, 0)
    # 一只小毛线球，线头拖在草里
    cx, cy, r = 588, G - 7, 7
    m = c.ell(cx - r, cy - r, cx + r, cy + r)
    band = ((((X - cx) * .9 + (Y - cy) * .5) + 2 * np.sin((Y - cy) * .5)).astype(int) % 3 == 0)
    c.put(m, LILAC, q(1.8 * relief(m, 5)) - 1. * band)
    c.put(c.curve([(cx - 6, cy + 5), (cx - 12, cy + 6), (cx - 18, cy + 4), (cx - 24, cy + 6)], 1), LILAC, -1)
    # 拖鞋一只，另一只找不到了
    c.put(c.rect(352, G - 2, 360, G - 1), BLUE, np.where(Y == G - 2, 1., -1.)); c.put(c.rect(354, G - 4, 357, G - 3), BLUE, 0)
    # 地上的影子：所有立在草上的东西往右拖一小条
    above = (c.mid[G - 3] >= 0); sh = np.zeros(c.W, bool)
    for d in range(1, 6): sh |= np.roll(above, d)
    surf = ((c.mid == TURF.id) | (c.mid == BARE.id)) & (Y >= G - 2) & (Y <= G + 1)
    c.add(surf & (sh & ~above)[None, :], -1.); c.add(surf & above[None, :] & (Y >= G), -1.)


EARTHC = Mat(.46, .05, 50)




def turf(c):
    """公园的地：街上那种石板换成一层矮猫草，草尖冒出地面一两格；追红点的那一段踩秃了。地下照旧（土、送胶囊的管子）。"""
    X, Y = c.XX, c.YY
    S.ground(c)
    m = (Y >= G) & (Y <= G + 6)
    clump = np.floor((X + 3 * wave(X, 9, 31)) / 5)
    k = np.select([Y == G, Y == G + 1, Y >= G + 5], [2., 1., -2.], 0.) + q((cellrand(clump, 1, 32) - .5) * 1.6) - 1. * (cellrand(X, Y, 33) < .16) - 1. * spots(X, Y * 3, 17, 6, 34, .55)
    c.put(m, TURF, k)
    c.put(m & (Y >= G + 3) & (cellrand(X, Y, 35) < .5), TURFD, k)                # 草根那层发暗、发蓝
    bl = (Y == G - 1) & (cellrand(X, 0, 36) < .42); bl2 = (Y == G - 2) & (cellrand(X, 0, 36) < .13)
    c.put(bl | bl2, TURF, np.where(cellrand(X, 1, 37) < .5, 2., 0.))
    worn = m & (Y <= G + 2) & (((X > 668) & (X < 842) & spots(X, Y * 4, 21, 5, 38, -.25)) | ((X > 20) & (X < 215) & spots(X, Y * 4, 15, 5, 39, .05)))
    c.put(worn, BARE, np.where(Y == G, 1., -1.) - 1. * (cellrand(X, Y, 40) < .2))
    c.clear((bl | bl2) & (((X > 668) & (X < 842)) | ((X > 60) & (X < 200))) & (cellrand(X, 2, 41) < .8))
    for x in (318, 468, 602, 905):                                           # 零星的小花：其实是掉在草里的羽毛头
        c.put(c.pts([(x, G - 2)]), PINK, 1); c.put(c.pts([(x, G - 1)]), TURFD, 0)
    return m


def build_main():
    c = Lay(MW, 270)
    turf(c)
    fus, can, B = ship(c)
    people_on_ship(c, fus, can, B)
    people_beach(c)
    las = people_tower(c, 626)
    people_right(c, las)
    props(c)
    return c


# ---------------------------------------------------------------- 中景
D1 = Mat(.80, .040, 112, lo=-4, hi=2); D2 = Mat(.745, .050, 122, lo=-4, hi=2)
DFIG = Mat(.56, .038, 322, lo=-1, hi=1)
YARN = Mat(.66, .072, 8, lo=-6, hi=4); YARND = Mat(.56, .075, 2, lo=-6, hi=4)


def build_mid():
    """中景：两道草坡，坡顶远远趴着晒太阳的；两层楼高的毛线球（掏空了是茶铺）；一排猫抓柱。"""
    c = Lay(MW, 270); X, Y = c.XX, c.YY
    per = lambda k, ph: np.sin(X / MW * 2 * np.pi * k + ph)
    h1 = 190 - 12 * per(1.5, .6) - 6 * per(4, 2.) - 2 * wave(X, 23, 301)
    h2 = 212 - 5 * per(2.5, 2.4) - 3 * per(6, .3) - 1.5 * wave(X, 17, 302)
    m1 = Y > h1
    k = np.where(Y < h1 + 2, 1., 0.) - 1. * (Y > h1 + 10 + 4 * np.sin(X * .05)) - 1. * (cellrand(X, Y, 304) < .06)
    c.put(m1, D1, k)

    def loaf(x):
        y = int(h1[0, x])
        b = c.ell(x - 9, y - 9, x + 9, y + 3); hd = c.ell(x + 5, y - 12, x + 14, y - 3)
        e = c.poly([(x + 6, y - 9), (x + 6, y - 15), (x + 9, y - 11)]) | c.poly([(x + 10, y - 11), (x + 13, y - 15), (x + 14, y - 8)])
        t = limb(c, [(x - 8, y - 2), (x - 13, y - 4), (x - 15, y - 10)], 2, 2)
        mm = (b | hd | e | t) & (Y <= y + 1); c.put(mm, DFIG, 0); c.add(edge(mm, 0, -1), 1.)

    def lying(x):
        y = int(h1[0, x])
        b = c.ell(x - 14, y - 6, x + 12, y + 2); hd = c.ell(x - 20, y - 8, x - 11, y)
        leg = limb(c, [(x + 8, y - 3), (x + 12, y - 12)], 3, 3); arm = limb(c, [(x - 6, y - 4), (x - 4, y - 13)], 3, 2)
        e = c.poly([(x - 20, y - 5), (x - 23, y - 9), (x - 17, y - 8)])
        mm = (b | hd | leg | arm | e) & (Y <= y + 1); c.put(mm, DFIG, 0); c.add(edge(mm, 0, -1), 1.)
    loaf(118); loaf(150); lying(436); loaf(486); lying(866)
    # 一排猫抓柱：高高低低，抓烂的地方发白；有的顶上趴着人，有的吊着球
    for i, (x, top, w, who) in enumerate(((520, 128, 12, 'loaf'), (566, 92, 14, 'ball'), (678, 150, 11, None), (716, 108, 13, 'loaf'), (812, 76, 14, 'ball'))):
        sisal(c, x, x + w, top + 6, 222, 310 + i * 9, worn=((top + 30 + i * 5 % 20, top + 52 + i * 5 % 20),))
        b = shelf_board(c, x - 12, x + w + 12, top, 311 + i * 9, mat=(CREAM, YEL, PINK)[i % 3], th=5)
        c.cast(b, 2, 6, 2., on=(c.mid == ROPE.id) | (c.mid == ROPEW.id))
        if who == 'loaf':
            bb = c.ell(x - 6, top - 13, x + w + 2, top); hd = c.ell(x + w - 2, top - 17, x + w + 9, top - 6)
            e = c.poly([(x + w - 1, top - 13), (x + w - 1, top - 20), (x + w + 3, top - 15)]) | c.poly([(x + w + 4, top - 15), (x + w + 8, top - 20), (x + w + 9, top - 11)])
            t = limb(c, [(x - 5, top - 3), (x - 10, top + 2), (x - 10, top + 12)], 3, 2)
            mm = bb | hd | e | t; c.put(mm, DFIG, 0); c.add(edge(mm, 0, -1) | edge(mm, -1, 0), 1.)
        if who == 'ball':
            c.put(c.rect(x + w + 8, top + 6, x + w + 8, top + 22), ROPE, -2)
            bl = c.ell(x + w + 4, top + 22, x + w + 13, top + 31); c.put(bl, LILAC if i % 2 else RED, q(1.6 * relief(bl, 3)))
    # 毛线球茶铺
    cx, cy, r = 296, 158, 66
    ball = c.ell(cx - r, cy - r, cx + r, cy + r)
    # 两根毛衣针从顶上斜穿过去，像天线
    for (ax, ay, bx_, by_) in ((cx - 74, cy - 34, cx + 40, cy - 96), (cx + 70, cy - 40, cx - 34, cy - 98)):
        c.put(c.line([(ax, ay), (bx_, by_)], 3), WOOD, 1); c.put(c.ell(bx_ - 4, by_ - 4, bx_ + 4, by_ + 4), WOODD, 1)
    dxn, dyn = (X - cx) / r, (Y - cy) / r
    b1 = ((dxn * 11 + np.sin(dyn * 2.4 + 1.) * 2.6 + dyn * 5).astype(int) % 3 == 0)
    b2 = ((dyn * 10 - dxn * 4 + np.cos(dxn * 2.2 + 1.)).astype(int) % 3 == 0)
    zone = (dxn * .7 + dyn * .7 + .25 * np.sin(dxn * 5) > .05)
    kk = q(2.6 * relief(ball, r * .75)) - 1. * np.where(zone, b2, b1)
    c.put(ball, YARN, kk)
    c.put(ball & zone & ((dxn - .3) ** 2 + (dyn - .2) ** 2 < .25) & b1, YARND, kk)          # 另一股线压在上面
    # 柜台：球上掏出来的拱窗，里头暖光，架子上一排茶罐，店主只露个头；窗上一块条纹雨棚，窗下一块搁茶杯的板
    wx0, wx1, wy0, wy1 = cx - 50, cx - 10, cy - 34, cy + 2
    door = (c.ell(wx0, wy0, wx1, wy0 + 40) | c.rect(wx0, wy0 + 20, wx1, wy1)) & ball
    rim = grow(door, 2) & ~door & ball; c.put(rim, CREAM, np.where(X < (wx0 + wx1) / 2, 1., -1.))
    c.put(door, DARK, 1); c.put(door & (Y > wy0 + 6) & (X > wx0 + 4) & (X < wx1 - 4), WARMD, 0)
    c.put(door & (Y > wy0 + 12) & (Y < wy0 + 22) & (X > wx0 + 8) & (X < wx1 - 8), WARM, 0)
    c.put(c.rect(wx0 + 3, wy0 + 15, wx1 - 3, wy0 + 15) & door, WOOD, -1)
    for i, xx in enumerate(range(wx0 + 6, wx1 - 6, 5)): c.put(c.rect(xx, wy0 + 10, xx + 2, wy0 + 14) & door, (TECH, PINKD, GREEN, YELD, BLUE, CREAMD)[i % 6], -1)
    kx = wx0 + 24                                                               # 店主：小个子，下巴搁在柜台上
    keeper = c.ell(kx - 6, wy1 - 13, kx + 6, wy1) | c.poly([(kx - 6, wy1 - 8), (kx - 6, wy1 - 17), (kx - 1, wy1 - 12)]) | c.poly([(kx + 1, wy1 - 12), (kx + 6, wy1 - 17), (kx + 6, wy1 - 8)])
    c.put(keeper & door, DFIG, -1)
    sill = c.rect(wx0 - 4, wy1 + 1, wx1 + 4, wy1 + 3); c.put(sill, WOOD, np.where(Y == wy1 + 1, 2., -1.))
    c.put(c.rect(wx1 - 9, wy1 - 3, wx1 - 5, wy1) , WHITE, 0); c.put(c.pts([(wx1 - 4, wy1 - 2)]), WHITE, -1)     # 一只茶杯
    c.cast(sill, 1, 3, 2., on=ball)
    c.glow((wx0 + wx1) / 2, wy0 + 20, (34, 24), WARMRGB, (.07, .11), clip=ball & ~door)
    aw = c.poly([(wx0 - 5, wy0 - 3), (wx1 + 5, wy0 - 3), (wx1 + 9, wy0 + 6), (wx0 - 9, wy0 + 6)])
    kaw = np.where(Y < wy0, 1., 0.)
    c.put(aw, CREAM, kaw); c.put(aw & (((X - wx0 + 60).astype(int) // 6) % 2 == 0), RED, kaw)
    for xx in range(wx0 - 8, wx1 + 9, 6): c.put(c.rect(xx, wy0 + 7, xx + 2, wy0 + 7), CREAM, -1)
    c.cast(aw, 1, 4, 2., on=ball | door)
    # 茶杯招牌，挂在毛衣针上
    sg = c.rrect(cx + 2, cy - 58, cx + 28, cy - 40, 2); c.put(sg, CREAMD, 0); c.add(sg & ~shrink(sg, 1), -2.)
    c.put(c.rect(cx + 9, cy - 51, cx + 18, cy - 45) | c.rect(cx + 19, cy - 50, cx + 21, cy - 47), INK, 0); c.put(c.rect(cx + 10, cy - 51, cx + 17, cy - 50), WHITE, 0)
    c.put(c.pts([(cx + 12, cy - 55), (cx + 13, cy - 56), (cx + 15, cy - 54), (cx + 16, cy - 55)]), WHITE, 0)
    c.cast(sg, 1, 2, 1., on=ball)
    # 茶的热气，从顶上冒
    sm = Mat(.90, .016, 80, lo=-2, hi=2)
    for sx, sy, sr in ((cx + 6, cy - r - 6, 6), (cx + 13, cy - r - 15, 5), (cx + 9, cy - r - 24, 3)):
        mm = c.ell(sx - sr, sy - sr * .8, sx + sr, sy + sr * .8); c.put(mm, sm, q(1.1 * relief(mm, 3)))
    # 线头：从球上扯出去，拖在草坡上（店就是这么越来越小的）
    P = spline([(cx + 58, cy + 30), (cx + 80, cy + 52), (cx + 104, cy + 46), (cx + 122, cy + 54)], False, 14)
    c.put(c.line(P, 2), YARN, -1)
    m2 = (Y > h2) & ~door
    k = np.where(Y < h2 + 2, 2., 1.) - 1. * (Y > h2 + 8 + 3 * np.sin(X * .07)) - 1. * (cellrand(X, Y, 305) < .08)
    c.put(m2, D2, k)
    return c.render(fog=(HAZE, .22))


# ---------------------------------------------------------------- 前景
F_DK = Mat(.33, .040, 320, lo=-2, hi=2); F_DK2 = Mat(.38, .042, 300, lo=-2, hi=2); F_GR = Mat(.36, .050, 160, lo=-2, hi=2)


def build_front():
    c = Lay(MW + 120, 270); X, Y = c.XX, c.YY
    r = np.random.default_rng(401)
    for x0, x1, hm in ((236, 300, 30), (560, 600, 22), (930, 1010, 34)):          # 几丛高猫草
        for i in range((x1 - x0) // 2):
            x = x0 + i * 2 + r.uniform(-1, 1); h = r.uniform(.35, 1) * hm; lean = r.uniform(-.35, .35) * h
            P = spline([(x, 272), (x + lean * .3, 270 - h * .55), (x + lean, 270 - h)], False, 6)
            c.put(c.line(P, 2 if h > hm * .6 else 1), F_GR, int(r.integers(-2, 2)))
    cx, cy, rr = 770, 300, 52                                                  # 右下角一只大毛线团，只露个顶
    m = c.ell(cx - rr, cy - rr, cx + rr, cy + rr); dxn, dyn = (X - cx) / rr, (Y - cy) / rr
    band = ((dxn * 9 + np.sin(dyn * 2.2 + 4) * 2.5 + dyn * 4).astype(int) % 3 == 0)
    c.put(m, F_DK, q(1.7 * relief(m, rr * .8)) - 1. * band)
    return c.render()


def compose(L, cam, w=480):
    out = Image.new('RGBA', (w, 270))
    sky = L['sky']
    for x in range(0, w, 480): out.paste(sky, (x, 0))
    for name, f, off0 in (('ridge', .06, 300), ('far', .18, 330), ('mid', .62, 0), ('main', 1., 0), ('front', 1.25, 0)):
        im = L[name]; off = int(round(cam * f)) - off0 if name in ('ridge', 'far') else int(round(cam * f))
        t = Image.new('RGBA', (w, 270)); t.paste(im, (-off, 0)); out = Image.alpha_composite(out, t)
    return out


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True); (OUT / '_preview').mkdir(exist_ok=True)
    L = {'sky': S.build_sky(), 'ridge': S.build_ridge(), 'far': S.build_far(), 'mid': build_mid(),
         'main': build_main().render(), 'front': build_front()}
    L = {k: Image.fromarray(v) for k, v in L.items()}
    fa = np.array(L['far']).astype(float); z = fa[..., 3] > 0                 # 大炮在这儿更远：再往天色里褪一层
    fa[z, :3] = fa[z, :3] * .45 + np.array(HAZE, float) * .55; L['far'] = Image.fromarray(fa.round().astype(np.uint8))
    for k in ('mid', 'main', 'front'): L[k].save(OUT / f'{k}.png')
    strip = compose(L, 0, MW); strip.save(OUT / '_preview' / '整个公园.png')
    strip.resize((MW * 3, 810), Image.NEAREST).save(OUT / '_preview' / '整个公园_3倍.png')
    for cam in (0, 470):
        im = compose(L, cam); im.save(OUT / '_preview' / f'cam_{cam}.png'); im.resize((1440, 810), Image.NEAREST).save(OUT / '_preview' / f'cam_{cam}_3倍.png')
    for i, x in enumerate(range(0, MW - 10, 190)):
        strip.crop((x, 80, x + 190, 270)).resize((1140, 1140), Image.NEAREST).save(f'/tmp/v/z{i}.png')
