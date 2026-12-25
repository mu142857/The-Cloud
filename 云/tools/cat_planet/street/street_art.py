"""猫娘宝宝星球 · 猫窝街道，分层图（2026-12-25，Claude 云端会话，还没接进游戏）。

怎么跑：python3 tools/cat_planet/street/street_art.py        → art/cat_planet/street/*.png 和 _preview/
        python3 tools/cat_planet/street/street_art.py main   → 只重出一层（看图用）

画面从远到近（跟镜头的比例照 docs/codex_新星球简报.md 第 2 节）：
  sky    0     480×270  傍晚前的奶白天，下面发桃色，上面灰青；一个刚发射的亮点
  ridge  0.06  960×270  很淡的丘陵，像摊开的毯子
  far    0.18  960×270  大炮：从镇子后面斜着伸出来，炮口有一团烟
  midfar 0.38  960×270  远处的窝、猫爬架、纸箱堆的剪影，零星亮着的窗
  mid    0.62  960×270  后街：晾着的大件衣服、甜甜圈窝、电线
  main   1.0   1120×270 猫爬架公寓、逗猫棒路灯、拱顶窝、铃铛球灯、纸箱屋、晾衣绳、公告牌
  front  1.4   1376×270 前景暗影：毛线团、猫草盆

身份色：奶白 + 旧了的明黄，设备发青光（用户还没表态，沿用设定稿的提议）。
造型特征：所有东西都是放大的猫用品，软的（垫子、绒布、麻绳、纸箱），边是鼓的、塌的、缝的，没有砖和瓦。
尺寸：门、路灯、晾衣绳、公告牌按巨型女性（108 到 124 格高、约 95 格宽）造；男性（约 56 格高）另有小猫洞、踏脚、窄梯子和人字梯。
"""
import sys, math, json
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'art' / 'cat_planet' / 'street'
G = 226                                                # 路面第一行
MW = 1120

# ---------------------------------------------------------------- 颜色
CREAM = Mat(.80, .032, 86); CREAMD = Mat(.72, .036, 78)
YEL = Mat(.745, .092, 88); YELD = Mat(.66, .098, 76); YELF = Mat(.775, .082, 90)      # 旧黄布 / 滚边 / 晒褪色的
PINK = Mat(.72, .058, 22); PINKD = Mat(.62, .070, 16)
ROPE = Mat(.67, .052, 78); ROPEW = Mat(.77, .040, 86)                                # 麻绳 / 抓毛了的
WOOD = Mat(.52, .046, 56); WOODD = Mat(.43, .042, 48)
CARD = Mat(.645, .058, 66); CARDD = Mat(.57, .060, 58); TAPE = Mat(.74, .048, 82)
DARK = Mat(.30, .036, 332, lo=-3); DARK2 = Mat(.36, .040, 340, lo=-3)
IRON = Mat(.42, .022, 262); TECH = Mat(.60, .026, 212); TECHD = Mat(.48, .030, 222)
STONE = Mat(.715, .022, 74); STONED = Mat(.62, .026, 60); EARTH = Mat(.43, .036, 38); EARTHD = Mat(.36, .034, 20)
CY = Mat(.88, .085, 196, emis=True); CYD = Mat(.70, .085, 205, emis=True); CYX = Mat(.52, .060, 214)
WARM = Mat(.92, .075, 88, emis=True); WARMD = Mat(.82, .105, 72, emis=True)
GLASS = Mat(.50, .040, 222); GREEN = Mat(.55, .075, 132); GREEND = Mat(.44, .060, 150)
WHITE = Mat(.87, .018, 90); RED = Mat(.60, .105, 28); BLUE = Mat(.58, .055, 245); LILAC = Mat(.66, .045, 305)
INK = Mat(.38, .030, 300)
CYRGB = oklch(.88, .085, 196); WARMRGB = oklch(.92, .09, 82)


def q(x):
    return np.rint(x)


# ---------------------------------------------------------------- 布
def cloth(c, m, mat, seed, depth=9., form=None, k0=0., stain=.62, pill=.018, fade=None):
    """一块鼓的旧布：自己的鼓 + 整体的明暗 + 渍 + 起球。form 是整体明暗（-1..1）。"""
    r = relief(m, depth)
    k = k0 + 1.7 * r + (1.9 * form if form is not None else 0.)
    k = q(k)
    st = spots(c.XX, c.YY, 15, 11, seed, stain)
    k = k - 1. * st
    k = k + 1. * (cellrand(c.XX, c.YY, seed + 3) < pill)
    if fade is not None: k = k + fade
    c.put(m, mat, k)


def seam(c, P, on=None, dk=-2., lip=1., on_len=2, off_len=1, phase=0):
    """一条缝：线本身陷下去，朝光那边鼓起来亮一格；针脚隔几格一个。"""
    pts = dashes(P, on_len, off_len, phase)
    ln = c.pts(pts)
    if on is not None: ln &= on
    hi = np.roll(np.roll(ln, -1, 0), -1, 1) & ~ln
    if on is not None: hi &= on
    c.add(hi, lip); c.add(ln, dk)


def patch(c, x, y, w, h, mat, seed, on=None, tilt=0):
    """补丁：另一块布，四边一圈针脚，朝光的边厚一格。"""
    P = [(x, y + tilt), (x + w, y), (x + w + 1, y + h), (x + 1, y + h + tilt)]
    m = c.poly(P)
    if on is not None: m &= on
    k = q(.8 * bnoise(c.XX, c.YY, 5, 4, seed))
    c.put(m, mat, k)
    c.add(edge(m, 0, -1) | edge(m, -1, 0), 1.); c.add(edge(m, 0, 1) | edge(m, 1, 0), -1.)
    inner = shrink(m, 1) & ~shrink(m, 2)
    c.add(inner & (((c.XX + c.YY).astype(int) % 3) == 0), -2.)
    c.cast(m, 1, 1, 1., on=on)


def fringe(c, x0, x1, y, mat, seed, ln=4, k=0.):
    """布边垂下来的穗子，长短不齐。"""
    r = np.random.default_rng(seed)
    for x in range(int(x0), int(x1) + 1):
        if r.uniform() < .22: continue
        n = int(r.integers(1, ln + 1))
        c.put(c.rect(x, y, x, y + n - 1), mat, k - (x % 2) - (n > ln - 1))


# ---------------------------------------------------------------- 路面和地下
def ground(c):
    X, Y = c.XX, c.YY
    slab = c.rect(0, G, c.W, G + 6)
    # 石板：宽窄不一，缝只深一档，朝光的上沿亮一行
    edges = np.cumsum(np.random.default_rng(5).integers(17, 34, 80)); i = np.searchsorted(edges, X); gap = np.isin(X, edges)
    k = q((cellrand(i, 1, 4) - .5) * 1.6)
    k = k + 1. * (Y == G) - 1. * (Y >= G + 4) - 1.2 * (gap & (Y > G)) - 1. * spots(X, Y * 3, 9, 6, 8, .5)
    c.put(slab, STONE, k)
    # 缺角、下沉的板
    for x in (131, 322, 547, 705, 866):
        c.put(c.poly([(x, G), (x + 5, G), (x + 2, G + 2)]), EARTH, -1)
    # 石板下面的垫层
    bed = c.rect(0, G + 7, c.W, G + 9)
    c.put(bed, STONED, q(-2 + .8 * bnoise(X, Y, 7, 2, 3)) - 1. * ((X.astype(int) * 7 + Y.astype(int) * 3) % 11 == 0))
    # 土：一层层，夹着碎布头、鱼骨、旧玩具
    soil = c.rect(0, G + 10, c.W, c.H)
    lay_ = np.floor((Y - G - 10 + 2.5 * wave(X, 37, 2)) / 7)
    k = q((cellrand(lay_, 2, 6) - .5) * 1.8 - (Y - G - 10) / 16. + .7 * bnoise(X, Y, 13, 4, 9))
    k = k - 1. * spots(X, Y, 6, 3, 12, .66) + 1. * (cellrand(X, Y, 14) < .012)
    c.put(soil, EARTH, k)
    for x, y, w in ((60, 246, 9), (233, 252, 6), (488, 244, 11), (640, 257, 7), (812, 248, 9), (905, 258, 6)):   # 石头
        m = c.ell(x, y, x + w, y + w * .55); c.put(m, STONED, q(-2 + 1.6 * relief(m, 3)))
    # 地下的管子：送胶囊的，一直通到大炮那边。玻璃窗里是青光
    y0 = G + 22
    pipe = c.rect(0, y0, c.W, y0 + 9)
    k = np.select([Y == y0, Y == y0 + 1, Y <= y0 + 4, Y <= y0 + 7], [1., 2., 0., -1.], -2.)
    c.put(pipe, TECH, k - 1. * spots(X, Y, 11, 3, 21, .6))
    for x in range(34, c.W, 96):                                             # 管箍和螺栓
        b = c.rect(x, y0 - 1, x + 5, y0 + 10); c.put(b, TECHD, np.where(Y <= y0 + 1, 1., np.where(Y >= y0 + 7, -2., -0.)))
        c.put(c.pts([(x + 1, y0 + 2), (x + 4, y0 + 2), (x + 1, y0 + 7), (x + 4, y0 + 7)]), IRON, -1)
    for x in range(66, c.W, 96):                                             # 观察窗
        w = c.rrect(x, y0 + 2, x + 22, y0 + 6, 2); c.put(w, CYD, 0); c.put(c.rect(x + 2, y0 + 3, x + 12, y0 + 3), CY, 0)
        c.add(grow(w, 1) & pipe & ~w, -2.)
        c.glow(x + 11, y0 + 4, (15, 10), CYRGB, (.10, .14), clip=soil & ~pipe, sy=.6)
    c.cast(pipe, 0, 2, 2., on=soil, grow=0)
    # 一只正路过的胶囊，只露半截影子（讲故事用，不显眼）
    cap = c.rrect(169, y0 + 2, 185, y0 + 6, 2) & c.rrect(162, y0 + 2, 188, y0 + 6, 2)
    c.put(cap, CYX, 0); c.put(c.pts([(173, y0 + 2), (176, y0 + 2)]), CYX, -2)
    return slab


# ---------------------------------------------------------------- 拱顶窝
def dome_house(c, cx=472):
    X, Y = c.XX, c.YY
    by = G - 11                                            # 垫圈顶
    # 轮廓：旧垫子，右边塌一点
    S = 1.5                                                # 12-25 女性体格定在 108 到 124 格高，整栋照这个放大
    P = [(cx - 82 * S, by + 2), (cx - 84 * S, by - 34 * S), (cx - 70 * S, by - 78 * S), (cx - 38 * S, by - 106 * S), (cx + 4 * S, by - 112 * S),
         (cx + 44 * S, by - 101 * S), (cx + 72 * S, by - 70 * S), (cx + 83 * S, by - 30 * S), (cx + 81 * S, by + 2)]
    body = c.poly(np.vstack([spline(P, False, 14), [(cx + 81 * S, by + 2), (cx - 82 * S, by + 2)]])) & (Y <= by + 2)
    # 耳朵（先画，身子压住根）：左耳竖着，打过补丁；右耳尖软了，折下来
    E = 1.35
    for sx, tip, bent in ((-1, (cx - 95, by - 198), False), (1, (cx + 92, by - 186), True)):
        bx = cx + sx * 72; ey = by - 118                    # 耳根
        cut = 13 if bent else 0
        tp = (tip[0], tip[1] + cut)
        ear = c.poly(spline([(bx - 19 * E, ey + 8), (bx - 15 * E, ey - 18 * E), (tp[0] - 5, tp[1] + 4), (tp[0], tp[1]), (tp[0] + 5, tp[1] + 4), (bx + 15 * E, ey - 20 * E), (bx + 19 * E, ey + 8)], False, 8))
        r = relief(ear, 7)
        c.put(ear, YEL, q(1.8 * r + .6) - 1. * spots(X, Y, 7, 6, 30 + sx, .5))
        inner = shrink(ear, 5) & (Y < ey - 8)
        c.put(inner, PINK, q(1.4 * relief(inner, 5) - .6) - 1. * spots(X, Y, 5, 4, 31 + sx, .55))
        c.add(edge(inner, -1, -1), -1.)
        seam(c, spline([(bx - 14 * E, ey), (bx - 11 * E, ey - 19 * E), (tp[0], tp[1] + 6), (bx + 11 * E, ey - 21 * E), (bx + 14 * E, ey - 2)], False, 10), on=ear & ~inner, dk=-1.)
        if bent:
            fold = c.poly(spline([(tp[0] - 6, tp[1] + 2), (tp[0] + 6, tp[1] + 2), (tp[0] + 11, tp[1] + 10), (tp[0] + 12, tp[1] + 19), (tp[0] + 4, tp[1] + 10)], True, 6))
            c.put(fold, YELD, q(1.6 * relief(fold, 3) - 1)); c.cast(fold, 1, 2, 1.5, on=ear)
        else:
            patch(c, bx - 14, ey - 30, 11, 10, CREAMD, 77, on=ear, tilt=2)

    # 身子：五瓣，每瓣自己鼓
    gform = relief(body, 62, 3.)
    mer = []
    for t in (-.72, -.36, 0.02, .40, .74):
        pts = spline([(cx + (4 + t * 10) * S, by - 112 * S), (cx + t * 62 * S, by - 92 * S), (cx + t * 104 * S, by - 48 * S), (cx + t * 112 * S, by + 2)], False, 14)
        mer.append(pts)
    hband = spline([(cx - 126, by - 40), (cx - 60, by - 33), (cx, by - 32), (cx + 60, by - 34), (cx + 126, by - 41)], False, 14)
    hband2 = spline([(cx - 110, by - 112), (cx - 50, by - 104), (cx, by - 102), (cx + 55, by - 105), (cx + 112, by - 114)], False, 14)
    lines = np.zeros_like(body)
    for pts in mer + [hband, hband2]: lines |= c.line(pts, 1)
    panels = body & ~lines
    lab, n = ndi.label(panels)
    r = np.zeros(body.shape)
    for i in range(1, n + 1): r += relief(lab == i, 9)
    k = q(1.9 * r + 2.3 * gform + .2)
    fade = 1. * (spots(X, Y, 23, 14, 51, .30) & (Y < by - 100))            # 顶上晒褪了色
    damp = -1. * ((Y > by - 20 + 5 * wave(X, 9, 52)) & body) - 1. * ((Y > by - 8 + 3 * wave(X, 5, 53)) & body)   # 墙脚返潮
    stn = -1. * spots(X, Y, 13, 17, 54, .60)
    drip = -1. * ((wave(X, 2.3, 55) > .80) & (Y > by - 120 + 30 * wave(X, 6, 56)) & (Y < by - 50 + 30 * wave(X, 4, 57)))   # 雨水淌下来的道
    pil = 1. * (cellrand(X, Y, 58) < .016)
    c.put(body, YEL, k + fade + damp + stn + drip + pil)
    for i, pts in enumerate(mer + [hband, hband2]):
        seam(c, pts, on=body, dk=-2., phase=i)
    # 下半截换过一瓣布（颜色新一点），和旧的对不上
    v = lab[int(by - 16), int(cx - 96)]
    newp = (lab == v) if v else np.zeros_like(body)
    c.put(newp, YELF, k + pil + damp)
    c.add(newp & ~shrink(newp, 1) & ((X.astype(int) + Y.astype(int)) % 3 != 0), -1.)

    # 垫圈：整栋坐在一只甜甜圈垫子上
    ring = c.rrect(cx - 134, by, cx + 133, G, 6)
    sag = c.rect(cx - 47, by, cx + 39, by + 3)                              # 门口被踩塌的一段
    ring &= ~sag
    segx = [cx - 134, cx - 112, cx - 90, cx - 69, cx - 48, cx + 40, cx + 63, cx + 86, cx + 110, cx + 134]   # 一节一节的绗缝，每节自己鼓
    rr = np.zeros(body.shape)
    cuts = np.zeros_like(body)
    for x in segx[1:-1]: cuts |= c.rect(x, by, x, G)
    lab2, n2 = ndi.label(ring & ~cuts)
    for i in range(1, n2 + 1): rr += relief(lab2 == i, 5)
    stripe = ((X.astype(int) + (Y.astype(int) // 6)) % 5 == 0)               # 床垫布的细条
    c.put(ring, CREAM, q(2.2 * rr + .3) - 1. * spots(X, Y, 9, 5, 61, .45) - 1. * (Y >= G - 2))
    c.put(ring & stripe & ~cuts, LILAC, q(2.2 * rr + .6) - 1. * (Y >= G - 2))
    c.add(ring & cuts, -2.); c.add(ring & np.roll(cuts, -1, 1), 1.)
    for x in segx[1:-1]:                                                    # 每道缝上一颗扣子
        c.put(c.pts([(x, by + 5), (x, by + 6)]), YELD, -1)
    c.cast(body, 0, 2, 1.5, on=ring)
    c.add(c.rect(cx - 47, by + 3, cx + 39, by + 5) & ring, -2.)             # 塌下去的那段更脏
    c.add(c.rect(cx - 40, by + 6, cx + 32, G) & ring & spots(X, Y, 6, 3, 63, .3), -1.)
    c.add(ring & (Y > G - 6 + 2 * wave(X, 6, 64)) & spots(X, Y, 8, 3, 67, .1), -1.)   # 贴地的一圈吸了潮

    # 大门：给巨型女性的拱门
    dx0, dx1, dtop = cx - 46, cx + 38, by - 132                             # 84 宽 132 高
    door = c.rect(dx0, dtop + 42, dx1, by + 2) | c.ell(dx0, dtop, dx1, dtop + 84)
    rim = grow(door, 6) & ~door & (Y <= by + 2) & (body | sag)
    # 门框是一圈滚边，被毛蹭得发亮发黑
    rd = dist(grow(door, 6)) * rim
    k = np.select([rd <= 1, rd <= 2, rd <= 5], [-1., 0., 1.], -1.)
    k = np.where(X > cx - 3, k - 1, k)
    c.put(rim, YELD, k)
    c.add(rim & (Y > by - 104) & (Y < by - 30) & spots(X, Y, 4, 9, 65, .1), -2.)     # 肩膀那么高的地方蹭黑了
    seam(c, spline([(dx0 - 3, by), (dx0 - 3, dtop + 40), (cx - 30, dtop + 4), (cx - 4, dtop - 3), (cx + 22, dtop + 4), (dx1 + 3, dtop + 40), (dx1 + 3, by)], False, 12), on=rim, dk=-1., lip=0, on_len=1, off_len=2)
    c.cast(rim, 2, 2, 1.5, on=body & ~rim & ~door)
    c.add((grow(door, 11) & ~grow(door, 6)) & body & (Y > by - 100) & spots(X, Y, 5, 7, 66, .25), -1.)   # 门边的布也蹭脏了

    # 屋里
    c.put(door, DARK, 0)
    wall = door & (Y < by - 4)
    c.put(wall, DARK, q(.9 * bnoise(X, Y, 14, 9, 70)))
    c.put(door & (Y >= by - 4), DARK2, 1 - 1. * (Y >= by))                    # 地上的垫子
    for sy in (by - 96, by - 74, by - 52):                                    # 三层搁板：罐头、奶瓶、相框
        c.put(door & c.rect(cx - 38, sy, cx + 31, sy + 1), WOODD, np.where(Y == sy, 0, -2))
        r_ = np.random.default_rng(sy)
        x = cx - 36
        while x < cx + 26:
            w = int(r_.integers(3, 7)); h = int(r_.integers(4, 11)); m_ = [RED, CREAMD, BLUE, YELD, LILAC, GLASS][int(r_.integers(0, 6))]
            it = door & c.rect(x, sy - h, x + w - 1, sy - 1)
            c.put(it, m_, np.where(X == x, -2, -3) + 0.); c.put(it & (Y == sy - h), m_, -2)
            x += w + int(r_.integers(1, 5))
    for x in (cx - 39, cx + 31): c.put(door & c.rect(x, by - 100, x + 1, by - 6), WOODD, -2)
    # 靠里的一只大枕头、搭着的毯子、一把给大个子坐的矮凳
    pil_ = door & c.ell(cx - 50, by - 34, cx - 4, by + 6); c.put(pil_, PINKD, q(-3 + 1.6 * relief(pil_, 8)))
    bl = door & c.poly([(cx - 14, by - 14), (cx + 38, by - 20), (cx + 38, by + 2), (cx - 22, by + 2)]); c.put(bl, BLUE, q(-3 + .9 * bnoise(X, Y, 4, 6, 72)) - 1. * ((X.astype(int) + Y.astype(int)) % 5 == 0))
    c.put(door & c.rect(cx - 30, by - 118, cx - 22, by - 108), CREAMD, -3); c.put(door & c.rect(cx - 28, by - 116, cx - 24, by - 110), PINK, -2)       # 墙上一张小相片
    # 吊灯：一只小鱼灯
    c.put(door & c.rect(cx - 4, dtop + 5, cx - 4, dtop + 17), IRON, -1)
    lamp = c.ell(cx - 9, dtop + 17, cx + 1, dtop + 26) & door
    c.put(lamp, WARM, 0); c.put(c.poly([(cx + 1, dtop + 21), (cx + 6, dtop + 17), (cx + 6, dtop + 26)]) & door, WARMD, 0)
    c.glow(cx - 4, dtop + 22, (40, 27, 14), WARMRGB, (.10, .14, .20), clip=door)
    # 门里上沿一道影子：墙有厚度
    c.cast(~door & grow(door, 3), 3, 4, 2., on=door)

    # 扫项圈的感应器：缝进门框顶上的皮垫里，线顺着缝走
    pad = c.rrect(cx - 15, dtop - 12, cx + 9, dtop - 1, 3)
    c.put(pad, WOODD, q(1.2 * relief(pad, 3))); seam(c, [(cx - 13, dtop - 10), (cx + 7, dtop - 10), (cx + 7, dtop - 3), (cx - 13, dtop - 3), (cx - 13, dtop - 10)], on=pad, dk=-1.5, lip=0, on_len=1, off_len=1)
    box = c.rrect(cx - 11, dtop - 9, cx + 5, dtop - 3, 1)
    c.put(box, TECH, np.where(Y == dtop - 9, 2., np.where(Y >= dtop - 4, -1., 0.)))
    c.put(c.rect(cx - 8, dtop - 7, cx - 1, dtop - 5), CYD, 0); c.put(c.rect(cx - 7, dtop - 6, cx - 3, dtop - 6), CY, 0)
    c.put(c.pts([(cx + 3, dtop - 7)]), WARMD, 0); c.put(c.pts([(cx + 3, dtop - 5)]), IRON, -2)
    c.cast(pad, 1, 2, 1.5, on=body | rim)
    c.glow(cx - 4, dtop - 5, (9, 5), CYRGB, (.10, .18), clip=body | rim | pad)
    # 门框里沿嵌的灯带：一小段一小段，有两段不亮了
    inner = door & ~shrink(door, 1) & (Y < by - 6) & (Y > dtop + 3)
    seg = ((Y.astype(int) // 5) % 9 != 3) & ((Y.astype(int) % 5) != 0)
    c.put(inner & seg, CYD, 0); c.put(inner & ~seg, CYX, -2)
    c.tint(door & (dist(~inner) <= 3) & ~inner, CYRGB, .16)
    # 线：从感应器沿中缝上去到天线，再从右边的缝下来进地
    cab = c.line(mer[2][:22], 1) & body & (Y < dtop - 12)
    c.put(np.roll(cab, 2, 1) & body, CYX, -2)
    for (x, y) in [(int(p[0]) + 2, int(p[1])) for p in mer[2][3:22:5]]:
        c.put(c.pts([(x - 1, y), (x + 1, y)]), IRON, 0)                        # 线卡子
    cab2 = c.line(mer[4], 1) & body
    c.put(np.roll(cab2, -2, 1) & body, CYX, -2)
    jx = cx + 112
    jb = c.rrect(jx, by - 18, jx + 11, by - 6, 1)
    c.put(jb, TECH, np.where(X <= jx + 1, 2., np.where(Y >= by - 8, -2., 0.))); c.put(c.pts([(jx + 3, by - 15), (jx + 3, by - 13)]), CY, 0); c.put(c.rect(jx + 6, by - 15, jx + 8, by - 10), TECHD, -1)
    c.cast(jb, 1, 2, 1.5, on=body | ring)
    # 鱼骨天线，歪的
    ax, ay = cx + 8, by - 168
    c.put(c.line([(ax, ay + 2), (ax + 3, ay - 26)], 1), IRON, 0)
    for i, w in enumerate((7, 6, 5, 3)):
        yy = ay - 6 - i * 5; xx = ax + 1 + i * .6
        c.put(c.line([(xx - w, yy - 2), (xx, yy), (xx + w, yy - 3)], 1), IRON, 0 if i % 2 else 1)
    c.put(c.pts([(ax + 3, ay - 27)]), CY, 0)
    c.put(c.blob([(ax - 5, ay + 3), (ax, ay - 2), (ax + 6, ay + 3)], 6) & ~door, WOODD, 0)      # 天线根上的补丁

    # 圆窗（左）：窗框也是滚边，里面挂着半截帘子，窗台一盆猫草
    wx, wy = cx - 86, by - 84
    wr = c.ell(wx - 11, wy - 11, wx + 11, wy + 11); wi = c.ell(wx - 8, wy - 8, wx + 8, wy + 8)
    d_ = dist(wr)
    c.put(wr & ~wi, CREAM, np.where(d_ <= 1, -1., 1.) - 1. * (X > wx + 2) - 1. * (Y > wy + 3))
    c.put(wi, DARK, q(.6 * bnoise(X, Y, 6, 6, 80)))
    c.put(wi & (X == wx), CREAMD, -2); c.put(wi & (Y == wy + 1), CREAMD, -2)
    cur = wi & (Y < wy - 1 + 2 * np.sin(X * 1.3)) ; c.put(cur, PINK, -2 - 1. * (X.astype(int) % 3 == 0))
    c.put(wi & c.rect(wx + 2, wy + 2, wx + 6, wy + 5), WARMD, 0)                # 里面亮着一点
    c.cast(~wi & wr, 2, 2, 2., on=wi)
    c.cast(wr, 2, 2, 1.5, on=body & ~wr)
    sill = c.rect(wx - 12, wy + 11, wx + 12, wy + 13); c.put(sill, WOOD, np.where(Y == wy + 11, 1., -1.)); c.cast(sill, 1, 2, 1.5, on=body)
    pot = c.poly([(wx + 1, wy + 5), (wx + 9, wy + 5), (wx + 8, wy + 11), (wx + 2, wy + 11)]); c.put(pot, RED, np.where(X < wx + 4, 0., -2.))
    for i in range(7):
        c.put(c.line([(wx + 2 + i, wy + 5), (wx + i * 1.6 - 2, wy - 1 - (i * 3) % 5)], 1), GREEN if i % 2 else GREEND, 1 - i % 3)

    # 小猫洞（右）：给小个子的。带一块搭扣的门帘，门口三级踏脚
    fx0, fx1, ftop = cx + 72, cx + 87, by - 24
    fl = c.rect(fx0, ftop + 6, fx1, by + 1) | c.ell(fx0, ftop, fx1, ftop + 14)
    frm = grow(fl, 2) & ~fl & (Y <= by + 1)
    c.put(frm, CREAM, np.where(X < fx0 + 6, 1., -1.) + 1. * (Y < ftop + 3))
    c.put(fl, DARK, 0)
    flap = fl & (Y < ftop + 13 + (X - fx0) * .45)                               # 帘子掀起一角
    c.put(flap, PINKD, q(-1 + .8 * bnoise(X, Y, 3, 5, 85)) - 1. * (X.astype(int) % 4 == 0))
    c.put(flap & (Y == ftop + 3), IRON, 1)
    c.cast(frm, 1, 2, 1.5, on=body & ~frm & ~fl)
    c.put(fl & ~flap & c.rect(fx0 + 3, by - 6, fx0 + 6, by - 3), CYD, 0)        # 洞里一只项圈的小灯
    for i, (w, h) in enumerate(((24, 4), (17, 4), (10, 4))):                    # 踏脚：摞起来的罐头箱
        sx0 = cx + 68 + i * 4; sy = G - (i + 1) * 4
        st = c.rect(sx0, sy, sx0 + w, sy + h - 1)
        c.put(st, WOOD, np.where(Y == sy, 1., 0.) - 1. * (X > sx0 + w - 3) - 1. * ((X.astype(int) + i * 3) % 7 == 0) * (Y > sy))
        c.cast(st, 2, 1, 1.5, on=ring)
    c.put(c.rect(cx + 69, G - 3, cx + 76, G - 2), CREAMD, -1)                   # 箱子上的旧标签
    # 门牌：一块鱼形的小木牌，写着号
    fx_, fy_ = cx + 58, by - 96
    sg = c.blob([(fx_, fy_), (fx_ + 7, fy_ - 4), (fx_ + 16, fy_), (fx_ + 7, fy_ + 4)], 6) | c.poly([(fx_ + 15, fy_), (fx_ + 20, fy_ - 4), (fx_ + 20, fy_ + 4)])
    c.put(sg, WOOD, q(1.2 * relief(sg, 3))); c.put(c.pts([(fx_ + 4, fy_ - 1), (fx_ + 6, fy_), (fx_ + 8, fy_ - 1), (fx_ + 10, fy_ + 1), (fx_ + 7, fy_ + 1)]), INK, 0); c.cast(sg, 1, 2, 1.5, on=body)
    c.put(c.pts([(fx_ + 7, fy_ - 5)]), IRON, 0)
    # 大人够得着的高度：门边一只拉铃，绳头是个毛球；小个子够不着，所以猫洞边另钉了一只小的
    c.put(c.rect(dx1 + 12, by - 92, dx1 + 12, by - 62), ROPE, -1); pm = c.ell(dx1 + 9, by - 62, dx1 + 15, by - 56); c.put(pm, PINK, q(1.6 * relief(pm, 3)))
    c.put(c.rect(dx1 + 10, by - 95, dx1 + 14, by - 93), IRON, 1); c.cast(pm, 1, 2, 1., on=body)
    c.put(c.rect(fx1 + 5, by - 20, fx1 + 5, by - 12), ROPE, -1); c.put(c.rect(fx1 + 4, by - 12, fx1 + 6, by - 10), PINK, 0)
    return dict(body=body, ring=ring, door=door)


# ---------------------------------------------------------------- 小零件
def cylk(X, x0, w):
    """竖着的圆柱从左到右的明暗档。"""
    t = (X - x0) / max(1., w)
    return np.select([t < .12, t < .38, t < .62, t < .84], [1., 2., 0., -1.], -2.)


def scribble(c, x, y, w, rows, mat, seed, k=0., gap=2, on=None):
    """纸上的字：一行行长短不一的小横道。"""
    r = np.random.default_rng(seed)
    for j in range(rows):
        xx = x
        while xx < x + w - 1:
            n = int(r.integers(1, 4))
            m = c.rect(xx, y + j * gap, min(x + w - 1, xx + n - 1), y + j * gap)
            if on is not None: m &= on
            c.put(m, mat, k); xx += n + 1
        if r.uniform() < .35: w = max(3, w - int(r.integers(1, 4)))


def sisal(c, x0, x1, y0, y1, seed, worn=()):
    """缠麻绳的柱子。worn=[(ya, yb)] 被抓烂的几段：发白、起毛、挂着线头。"""
    X, Y = c.XX, c.YY
    m = c.rect(x0, y0, x1, y1); w = x1 - x0 + 1
    wrap = ((Y + (X - x0) * .5).astype(int) % 3 == 0)
    row = np.floor((Y + (X - x0) * .5) / 3)
    k = cylk(X, x0, w) - 1. * wrap + q((cellrand(row, 1, seed) - .5) * 1.3) - 1. * spots(X, Y, 5, 23, seed + 1, .62)
    c.put(m, ROPE, k)
    r = np.random.default_rng(seed)
    for y in range(max(0, y0), y1, 3):                      # 边上一圈圈鼓出来，偶尔翘一根毛
        if r.uniform() < .5: c.put(c.pts([(x0 - 1, y + 1)]), ROPE, 1)
        if r.uniform() < .5: c.put(c.pts([(x1 + 1, y + 2)]), ROPE, -2)
    for ya, yb in worn:
        z = m & (Y >= ya + 2 * wave(X, 3, seed + 5)) & (Y <= yb + 3 * wave(X, 2.5, seed + 6))
        shred = (cellrand(X, np.floor(Y / 5), seed + 7) < .55)
        c.put(z, ROPEW, cylk(X, x0, w) - 1. * shred + 1. * (cellrand(X, Y, seed + 8) < .1))
        for i in range(9):                                 # 挂下来的线头
            x = int(r.integers(x0 - 2, x1 + 3)); y = int(r.integers(ya, yb)); n = int(r.integers(2, 7))
            c.put(c.line([(x, y), (x + r.integers(-1, 2), y + n)], 1), ROPEW, -1 if x > x0 + w // 2 else 1)
        for i in range(5):                                 # 爪子抓出的竖道
            x = int(r.integers(x0 + 1, x1)); y = int(r.integers(ya, yb - 6))
            c.add(c.rect(x, y, x, y + int(r.integers(4, 9))) & m, -2.)
    return m


def shelf_board(c, x0, x1, y, seed, mat=CREAM, th=6, drip=True):
    """猫爬架的一层：板上包绒布，上面一层毛，下沿一圈穗子。"""
    X, Y = c.XX, c.YY
    m = c.rrect(x0, y, x1, y + th, 2)
    k = np.select([Y == y, Y == y + 1, Y >= y + th - 1], [2., 1., -2.], 0.)
    k = k - 1. * spots(X, Y, 11, 3, seed, .5) + 1. * (cellrand(X, Y, seed + 1) < .04) - 1. * (X > x1 - 3)
    c.put(m, mat, k)
    fuzz = (cellrand(X, 0, seed + 2) < .45) & (Y == y - 1) & (X > x0 + 1) & (X < x1 - 1)
    c.put(fuzz, mat, 2)
    if drip: fringe(c, x0 + 3, x1 - 3, y + th + 1, mat, seed + 3, 3, -1)
    for x in range(int(x0) + 7, int(x1) - 4, 13):            # 钉绒布的钉子
        c.put(c.pts([(x + int(3 * math.sin(x)), y + th - 2)]), IRON, 1)
    return m


def led_strip(c, x0, x1, y, dead=(), on=None):
    """板沿底下嵌的灯带：一小段一小段，有几段坏了。"""
    for i, x in enumerate(range(int(x0), int(x1) - 3, 6)):
        m = c.rect(x, y, x + 3, y)
        if on is not None: m &= on
        if i in dead: c.put(m, CYX, -2)
        else:
            c.put(m, CYD, 0); c.put(c.pts([(x + 1, y)]), CY, 0)
            c.glow(x + 1.5, y + 2, (5,), CYRGB, (.12,), sy=1.)


def cube(c, x0, y0, x1, y1, mat, seed, hole=None, arch=False):
    """包绒布的猫箱。hole=(cx, cy, r)。返回洞的掩码。"""
    X, Y = c.XX, c.YY
    m = c.rrect(x0, y0, x1, y1, 3)
    r = relief(m, 4)
    k = q(1.6 * r + .2) - 1. * spots(X, Y, 14, 10, seed, .58) + 1. * (cellrand(X, Y, seed + 1) < .03)
    k = k - 1. * (cellrand(X, Y, seed + 9) < .07)                                  # 绒布的短毛
    k = k - 1. * (Y > y1 - 8 + 3 * wave(X, 6, seed + 2))
    c.put(m, mat, k)
    seam(c, [(x0 + 3, y0 + 3), (x1 - 3, y0 + 3), (x1 - 3, y1 - 3), (x0 + 3, y1 - 3), (x0 + 3, y0 + 3)], on=m, dk=-1., lip=0, on_len=1, off_len=2)
    if hole is None: return m, None
    hx, hy, hr = hole
    hm = c.ell(hx - hr, hy - hr, hx + hr, hy + hr)
    if arch: hm = (hm & (Y <= hy)) | c.rect(hx - hr, hy, hx + hr, hy + hr)
    rim = grow(hm, 3) & ~hm & m
    d = dist(grow(hm, 3))
    c.put(rim, CREAM if mat is not CREAM else YELD, np.where(d <= 1, -1., np.where(d <= 2, 1., 0.)) - 1. * (X > hx + hr * .3) - 1. * (Y > hy + hr * .5))
    c.add(rim & (Y > hy) & spots(X, Y, 4, 4, seed + 4, .2), -1.)            # 下沿被肚子磨脏
    c.put(hm, DARK, q(.7 * bnoise(X, Y, 9, 8, seed + 5)))
    c.cast(~hm & grow(hm, 4), 3, 4, 2., on=hm)
    c.cast(rim, 1, 2, 1., on=m & ~rim & ~hm)
    return m, hm


# ---------------------------------------------------------------- 猫爬架公寓
def cat_tree(c):
    X, Y = c.XX, c.YY
    LP, RP = (70, 83), (176, 189)
    # 后面一层：背板和斜撑（暗一点）
    for (xa, ya, xb, yb) in ((83, 176, 110, 118), (176, 118, 150, 58), (83, 58, 104, 8)):
        br = c.line([(xa, ya), (xb, yb)], 3); c.put(br, WOODD, -1 - 1. * (cellrand(X, Y, 3) < .1))
    sisal(c, LP[0], LP[1], 0, G - 5, 101, worn=[(140, 166)])
    sisal(c, RP[0], RP[1], 0, G - 5, 102, worn=[(182, 212), (70, 84)])
    for x0, x1 in (LP, RP):                                    # 柱脚：一圈包了绒布的底座，螺栓
        b = c.rrect(x0 - 6, G - 6, x1 + 6, G, 2); c.put(b, CREAMD, q(1.6 * relief(b, 3)) - 1. * spots(X, Y, 5, 3, x0, .4))
        c.put(c.pts([(x0 - 3, G - 3), (x1 + 3, G - 3)]), IRON, 0)
    # 线管：贴着右柱背光那侧走到地里
    cond = c.rect(RP[1] + 1, 20, RP[1] + 2, G - 7); c.put(cond, TECHD, np.where(X == RP[1] + 1, 0., -2.))
    for y in range(34, G - 10, 31): c.put(c.rect(RP[1], y, RP[1] + 3, y + 1), IRON, 1)

    # ---- 第一层 y=176
    p1 = shelf_board(c, 40, 218, 176, 110, CREAM)
    c.cast(p1, 2, 5, 2., on=(c.mid == ROPE.id) | (c.mid == ROPEW.id) | (c.mid == WOODD.id))
    led_strip(c, 92, 172, 183, dead=(4, 9))
    # 中间的大箱子：里面住着人，洞口刚好够一张脸
    A, hA = cube(c, 92, 120, 171, 175, YEL, 120, hole=(131, 150, 19))
    c.cast(A, 3, 3, 2., on=p1 | (c.mid == ROPE.id) | (c.mid == ROPEW.id))
    # 洞里：一盏小灯、挂着的照片、一截露出来的被子
    c.put(hA & c.rect(119, 138, 124, 145), CREAMD, -3); c.put(hA & c.rect(120, 139, 123, 143), LILAC, -2)
    c.put(hA & c.rect(141, 134, 141, 141), IRON, -1); bulb = hA & c.ell(138, 141, 144, 146); c.put(bulb, WARM, 0)
    c.glow(141, 144, (17, 11, 6), WARMRGB, (.10, .14, .22), clip=hA)
    qlt = hA & (Y > 158 + 2 * np.sin(X * .5)); c.put(qlt, PINKD, -1 - 1. * (((X.astype(int) // 4) + (Y.astype(int) // 4)) % 2 == 0))
    c.put(qlt & (Y < 160 + 2 * np.sin(X * .5)), CREAM, -2)
    # 箱子外面：晾着一条大毛巾，搭在洞口右边的钩子上
    tw = c.poly([(156, 128), (168, 128), (168, 158), (166, 160), (163, 158), (160, 161), (156, 158)])
    c.put(tw, BLUE, q(.8 * bnoise(X, Y, 3, 9, 121)) - 1. * (Y.astype(int) % 6 == 0) + 1. * (X < 158))
    c.put(c.rect(155, 127, 169, 127), WOOD, 0); c.cast(tw, 2, 2, 1.5, on=A)
    # 箱顶：几只空罐头和一盆草
    for i, (x, h, m_) in enumerate(((98, 6, RED), (104, 5, CREAMD), (109, 7, BLUE))):
        cn = c.rect(x, 120 - h, x + 4, 119); c.put(cn, m_, np.where(X == x, 1., np.where(X == x + 4, -2., 0.))); c.put(cn & (Y == 120 - h), TECH, 2); c.put(cn & (Y == 120 - h + 2), WHITE, 0)
    # 左柱外侧：给小个子的两格小屋，摞着，带一把自己钉的小梯子
    for i, (y0, m_) in enumerate(((154, CREAM), (132, PINK))):
        B, hB = cube(c, 42, y0, 68, y0 + 21, m_, 130 + i, hole=(55, y0 + 12, 7), arch=True)
        if i == 0: c.put(hB & c.rect(52, y0 + 14, 57, y0 + 16), CYD, 0); c.glow(54, y0 + 15, (7,), CYRGB, (.16,), clip=hB)
        else: c.put(hB & (Y < y0 + 9), LILAC, -1 - 1. * (X.astype(int) % 3 == 0))
        c.cast(B, 2, 2, 1.5, on=(c.mid == ROPE.id) | (c.mid == ROPEW.id) | p1)
    lad = c.rect(36, 150, 36, 175) | c.rect(41, 150, 41, 175)
    for y in range(152, 176, 5): lad |= c.rect(36, y, 41, y)
    c.put(lad, WOOD, np.where(X == 36, 1., 0.) - 1. * (cellrand(X, Y, 9) < .15)); c.cast(lad, 1, 1, 1., on=c.mid == CREAM.id)
    # 小个子从地面上第一层的窄梯（在柱子左边），旁边是给大个子的斜坡
    lad2 = c.line([(46, G - 1), (56, 184)], 1) | c.line([(55, G - 1), (65, 184)], 1)
    for i in range(1, 9): lad2 |= c.line([(46 + i * 1.1, G - 1 - i * 4.6), (55 + i * 1.1, G - 1 - i * 4.6)], 1)
    c.put(lad2, WOOD, np.where((X + Y * .2).astype(int) % 9 < 5, 0., 1.)); c.cast(lad2, 2, 1, 1., on=(c.mid == ROPE.id))

    # 斜坡：一块包了地毯的长板，从第一层搭到路面；踩出来的毛都倒了
    rp = c.poly([(204, 177), (218, 177), (262, G - 1), (262, G), (244, G)])
    t = (X - 204) / 58.
    k = np.where(Y - (177 + (X - 211) * (G - 177) / 44.) < -1, 2., 0.)
    c.put(rp, YELD, 0 - 1. * spots(X, Y, 5, 5, 140, .3))
    top = c.line([(206, 177), (250, G - 1)], 2) & rp
    c.put(top, YEL, 1 - 1. * ((X.astype(int)) % 8 < 2))
    und = c.line([(216, 179), (261, G)], 1) & rp; c.add(und, -2.)
    for i in range(5):                                         # 防滑条
        x = 212 + i * 8; y = 180 + i * 8.6; c.put(c.rect(x, y, x + 3, y), WOODD, -1)
    c.cast(rp, 0, 3, 1.5, on=c.mid == STONE.id)

    # ---- 第二层 y=112
    p2 = shelf_board(c, 96, 236, 112, 150, YEL)
    c.cast(p2, 2, 5, 2., on=(c.mid == ROPE.id) | (c.mid == ROPEW.id) | (c.mid == WOODD.id) | A)
    led_strip(c, 196, 232, 119, dead=(2,))
    # 第二层右边悬出去的那截底下：吊着一只毛球，绳子是弹簧
    sx, sy = 226, 121
    for i in range(14): c.put(c.pts([(sx + (1 if (i // 2) % 2 else -1) * (i % 2), sy + i)]), IRON, 1 if i % 2 else -1)
    pom = c.ell(sx - 6, sy + 14, sx + 6, sy + 26)
    rr = relief(pom, 5)
    c.put(pom, PINK, q(2 * rr) - 1. * (cellrand(X, Y, 160) < .25) + 1. * (cellrand(X, Y, 161) < .12))
    for a in range(0, 360, 30):                                # 毛
        c.put(c.pts([(sx + 7 * math.cos(math.radians(a)), sy + 20 + 7 * math.sin(math.radians(a)))]), PINK, 1 if 150 < a < 300 else -2)
    # 第二层上的箱子：拱形窗，窗帘，窗台上晾着小衣服
    B2, hB2 = cube(c, 100, 58, 170, 111, CREAM, 170, hole=(128, 88, 15), arch=True)
    c.cast(B2, 3, 3, 2., on=p2 | (c.mid == ROPE.id) | (c.mid == ROPEW.id))
    cur = hB2 & ((X < 120 + (Y - 72) * .25) | (X > 137 - (Y - 72) * .2)) & (Y < 98)
    c.put(cur, PINK, -1 - 1. * (X.astype(int) % 3 == 0) - 1. * (Y > 94))
    c.put(hB2 & c.rect(113, 73, 143, 73), WOODD, 0)
    c.put(hB2 & ~cur & c.rect(126, 90, 131, 96), WARMD, 0); c.glow(128, 92, (12, 6), WARMRGB, (.12, .2), clip=hB2)
    # 箱子右半：一块告示布和一只信箱
    mb = c.rrect(150, 80, 164, 92, 2); c.put(mb, TECH, np.where(Y <= 81, 2., np.where(Y >= 90, -2., 0.)) - 1. * (X > 161)); c.put(c.rect(153, 84, 161, 84), DARK, 0); c.put(c.pts([(162, 88)]), CY, 0)
    c.put(c.rect(155, 85, 158, 88), WHITE, 0); c.cast(mb, 1, 2, 1.5, on=B2)
    patch(c, 150, 62, 14, 10, YELF, 171, on=B2)

    # ---- 第三层 y=52，吊床
    p3 = shelf_board(c, 30, 204, 52, 180, CREAMD)
    c.cast(p3, 2, 5, 2., on=(c.mid == ROPE.id) | (c.mid == ROPEW.id) | (c.mid == WOODD.id) | B2)
    led_strip(c, 34, 66, 59, dead=())
    # 吊床：挂在两根柱子之间（第三层上面），兜着一个睡着的大个子，尾巴垂下来
    hm = c.poly(np.vstack([spline([(84, 14), (100, 30), (130, 40), (160, 31), (176, 14)], False, 10), spline([(176, 19), (160, 38), (130, 48), (100, 38), (84, 19)], False, 10)]))
    belly = c.blob([(98, 30), (112, 18), (134, 14), (156, 20), (164, 31), (132, 41)], 8)
    c.put(belly, CREAMD, q(1.8 * relief(belly, 9) - .5) - 1. * ((X.astype(int) * 2 + Y.astype(int) * 3) % 7 == 0))
    c.put(hm, LILAC, q(1.2 * relief(hm, 4)) - 1. * ((X.astype(int) + Y.astype(int)) % 4 == 0) - 1. * (X > 140))
    for x in (84, 176): c.put(c.rect(x - 1, 11, x + 1, 14), IRON, 1)
    tail = c.curve([(150, 42), (154, 50), (152, 60), (156, 68)], 3) & ~p3
    c.put(tail, CREAMD, q(1.5 * relief(tail, 2)) - 1. * (Y.astype(int) % 5 == 0))
    c.cast(tail, 2, 2, 1.5, on=B2)
    # 顶上还有一层，出了画面
    p4 = shelf_board(c, 60, 250, -3, 190, YEL, drip=True)
    c.cast(p4, 2, 5, 2., on=(c.mid == ROPE.id) | (c.mid == ROPEW.id))
    # 第三层左头：一只装了感应器的小圆盘
    ds = c.ell(34, 38, 48, 52) & (Y < 50); c.put(ds, TECH, q(1.4 * relief(ds, 4)) + 0.); c.put(c.rect(40, 44, 41, 51), IRON, 0); c.put(c.pts([(41, 43)]), CY, 0)
    # 右柱上的感应器：一只眼睛
    ey = c.rrect(RP[0] + 2, 146, RP[1] - 2, 154, 2); c.put(ey, TECH, np.where(Y <= 147, 2., np.where(Y >= 153, -2., 0.))); c.put(c.rect(RP[0] + 5, 149, RP[0] + 8, 151), CYD, 0); c.put(c.pts([(RP[0] + 6, 150)]), CY, 0)
    for y in (144, 156): c.put(c.rect(RP[0], y, RP[1], y), IRON, 0)       # 两道扎带
    c.glow(RP[0] + 6, 150, (6,), CYRGB, (.14,))
    # 贴在左柱上的寻物启事
    pp = c.rect(LP[0] + 2, 190, LP[1] - 2, 203); c.put(pp, WHITE, np.where(X == LP[1] - 2, -2., -1.)); scribble(c, LP[0] + 3, 192, 8, 3, INK, 5); c.put(c.rect(LP[0] + 4, 198, LP[0] + 8, 201), PINKD, -1); c.put(c.pts([(LP[0] + 6, 190)]), RED, 0)


# ---------------------------------------------------------------- 逗猫棒路灯
def wand_lamp(c, x=283):
    X, Y = c.XX, c.YY
    # 底座：铸铁，检修门，脚上四颗螺栓
    b = c.poly([(x - 7, G - 1), (x - 5, G - 20), (x + 6, G - 20), (x + 8, G - 1)])
    c.put(b, IRON, cylk(X, x - 7, 15) - 1. * spots(X, Y, 4, 6, 201, .5))
    c.put(c.rect(x - 9, G - 3, x + 10, G - 1), IRON, np.where(Y == G - 3, 2., -1.))
    c.put(c.pts([(x - 8, G - 2), (x + 9, G - 2)]), TECH, 2)
    c.put(c.rect(x - 2, G - 15, x + 3, G - 7), IRON, -2); c.put(c.pts([(x + 2, G - 11)]), CY, 0)
    c.put(c.rect(x - 6, G - 22, x + 7, G - 20), IRON, np.where(Y == G - 22, 2., 0.))
    # 手柄：缠着黄白条的把手，磨花了
    hd = c.rect(x - 2, G - 62, x + 3, G - 23)
    st = ((Y + X * 1.0).astype(int) % 8 < 4)
    c.put(hd, CREAM, cylk(X, x - 2, 6) - 1. * spots(X, Y, 3, 7, 202, .35)); c.put(hd & st, YELD, cylk(X, x - 2, 6) - 1. * spots(X, Y, 3, 7, 202, .35))
    c.put(c.rect(x - 3, G - 64, x + 4, G - 62), IRON, 1); c.put(c.rect(x - 3, G - 24, x + 4, G - 23), IRON, 0)
    # 杆：越往上越细，过了肩膀开始弯，梢上吊着灯
    P = spline([(x, G - 64), (x + 1, G - 120), (x + 6, G - 160), (x + 22, G - 186), (x + 44, G - 190), (x + 58, G - 178)], False, 16)
    n = len(P)
    for i in range(n - 1):
        w = 3 if i < n * .40 else (2 if i < n * .72 else 1)
        seg = c.line([P[i], P[i + 1]], w)
        c.put(seg, IRON, np.where(X <= P[i][0], 1., -1.) if w > 1 else 0.)
    for i in (int(n * .22), int(n * .40), int(n * .58), int(n * .72)):       # 一节节的箍
        px, py = P[i]; c.put(c.rect(px - 2, py - 1, px + 2, py), TECH, 1)
    tx, ty = P[-1]
    # 杆上绑着的一面小旗：街名牌
    fl = c.poly([(x + 2, G - 112), (x + 22, G - 110), (x + 18, G - 105), (x + 22, G - 100), (x + 2, G - 100)])
    c.put(fl, CREAM, q(.9 * bnoise(X, Y, 5, 7, 204)) - 1. * (X > x + 15)); scribble(c, x + 5, G - 109, 10, 3, INK, 7, gap=3, on=fl)
    c.put(c.rect(x - 1, G - 113, x + 2, G - 112), IRON, 1); c.put(c.rect(x - 1, G - 100, x + 2, G - 99), IRON, 1)
    # 绳和灯：灯是只灯笼，上头扎着三根羽毛，底下坠一只铃铛
    lx, ly = int(tx), int(ty) + 16
    c.put(c.line([(tx, ty), (lx, ly - 8)], 1), ROPE, -2)
    for i, (dx, dy, m_) in enumerate(((-15, -19, CREAM), (1, -26, PINK), (16, -17, TECH.new(L=.68)))):   # 羽毛：一片实的，中间一根梗，边上豁两个口
        nn = math.hypot(dx, dy); ux, uy = dx / nn, dy / nn; nx, ny = -uy, ux
        a_ = (X - lx) * ux + (Y - (ly - 6)) * uy; b_ = (X - lx) * nx + (Y - (ly - 6)) * ny; t = a_ / nn
        hw = 4.4 * np.abs(np.sin(np.clip(t * 1.08, 0, 1) * np.pi)) ** .6 + .3
        f = (t > .08) & (t < 1) & (np.abs(b_) < hw)
        f &= ~((np.abs(t - .55 - .1 * i) < .035) & (b_ > 1)) & ~((np.abs(t - .34) < .03) & (b_ < -1.5))
        c.put(f, m_, np.where(b_ < 0, 1., -1.) - 1. * (((a_ * 1.2 + np.abs(b_)).astype(int) % 4) == 0) + 1. * (t > .8))
        c.put(c.line([(lx, ly - 6), (lx + dx * .95, ly - 6 + dy * .95)], 1), WHITE, 0)
    cap = c.poly([(lx - 5, ly - 4), (lx - 2, ly - 8), (lx + 2, ly - 8), (lx + 5, ly - 4)]); c.put(cap, IRON, np.where(X < lx, 1., -1.))
    c.put(c.rect(lx - 7, ly - 4, lx + 7, ly - 3), TECH, np.where(Y == ly - 4, 2., 0.))
    gl = c.rrect(lx - 6, ly - 2, lx + 6, ly + 10, 2); c.put(gl, WARM, 0); c.put(gl & ((X == lx - 6) | (X == lx + 6) | (Y == ly + 10)), WARMD, 0)
    c.put(gl & ((X == lx - 2) | (X == lx + 2)), WARMD, 0)                    # 灯罩的筋
    c.put(c.rect(lx - 7, ly + 11, lx + 7, ly + 12), IRON, np.where(Y == ly + 11, 1., -1.))
    c.put(c.rect(lx, ly + 13, lx, ly + 15), ROPE, -2)
    ly += 1; bell = c.ell(lx - 3, ly + 14, lx + 3, ly + 20); c.put(bell, YELD, q(2 * relief(bell, 3))); c.put(c.rect(lx - 2, ly + 18, lx + 2, ly + 18), INK, 0); c.put(c.pts([(lx - 1, ly + 16)]), WARM, 0)
    c.glow(lx, ly + 4, (34, 24, 15, 9), WARMRGB, (.07, .09, .12, .16))
    return lx, ly


# ---------------------------------------------------------------- 铃铛球灯
def ball_lamp(c, x=622):
    X, Y = c.XX, c.YY
    sisal(c, x - 4, x + 4, G - 118, G - 4, 301, worn=[(G - 84, G - 58)])
    b = c.rrect(x - 9, G - 5, x + 9, G, 2); c.put(b, IRON, np.where(Y == G - 5, 2., 0.) - 1. * (X > x + 4))
    c.put(c.rect(x - 6, G - 121, x + 6, G - 118), IRON, np.where(Y == G - 121, 2., -1.))
    cx_, cy_ = x, G - 134
    ball = c.ell(cx_ - 13, cy_ - 13, cx_ + 13, cy_ + 13)
    core = c.ell(cx_ - 8, cy_ - 8, cx_ + 8, cy_ + 8)
    c.put(ball, WARMD, 0); c.put(core, WARM, 0)
    # 塑料条：几道经线纬线，中间是镂空
    dx, dy = (X - cx_) / 13., (Y - cy_) / 13.
    z = np.sqrt(np.clip(1 - dx * dx - dy * dy, 0, 1))
    lon = np.degrees(np.arctan2(dx, z)); lat = np.degrees(np.arcsin(np.clip(dy, -1, 1)))
    bands = ball & ((np.abs((lon + 100) % 45 - 22) < 5.5) | (np.abs(lat) < 7) | (np.abs(np.abs(lat) - 48) < 6) | ~shrink(ball, 1))
    c.put(bands, PINK, q(2.2 * relief(ball, 12) + .3) - 1. * spots(X, Y, 4, 4, 302, .5))
    c.put(c.rect(cx_ - 2, cy_ + 3, cx_ + 2, cy_ + 6) & ~bands, YELD, -2)        # 里面的铃铛
    c.put(c.rect(cx_ - 1, cy_ - 17, cx_ + 1, cy_ - 13), IRON, 0); c.put(c.pts([(cx_, cy_ - 18)]), CY, 0)
    c.glow(cx_, cy_, (30, 21, 15), WARMRGB, (.07, .10, .14))
    # 柱子上钉的牌子：小心脚下（小个子高度）
    sg = c.rect(x - 3, G - 34, x + 3, G - 27); c.put(sg, YELF, np.where(Y == G - 34, 1., 0.)); c.put(c.pts([(x, G - 32), (x, G - 31), (x, G - 29)]), INK, 0)


# ---------------------------------------------------------------- 纸箱屋（不戴项圈的人住）
def box_house(c, x0=648):
    X, Y = c.XX, c.YY
    x1, y0 = x0 + 166, G - 150                              # 门 76 宽 128 高
    m = c.poly([(x0, G), (x0 + 1, y0 + 4), (x0 + 3, y0), (x1, y0), (x1 + 1, G)])
    flute = (X.astype(int) % 4 == 0)                                                   # 瓦楞透出来的竖纹
    k = 0. + 1. * (X < x0 + 3) - 1. * (X > x1 - 3)
    k = k - .0 + q(.9 * bnoise(X, Y, 31, 23, 401)) - 1. * (flute & spots(X, Y, 9, 14, 402, .2)) - 1. * spots(X, Y, 12, 9, 403, .64)
    tide = G - 15 + 4 * wave(X, 13, 404) + 2 * wave(X, 5, 405)                       # 泡过水：一道水线，下面深、发皱
    k = k - 1. * (Y > tide) - 1. * (Y > tide + 8 + 2 * wave(X, 4, 406)) + 0.
    c.put(m, CARD, k)
    c.add(m & (np.abs(Y - tide) < .7), -1.)
    c.add(m & (Y > tide) & (wave(X * 1.0 + Y * .3, 3, 407) > .6), 1.)                 # 皱起来的反光
    # 胶带：中缝一道，贴歪了；下面一截翘起来
    tp = c.poly([(x0 + 110, y0), (x0 + 117, y0), (x0 + 119, y0 + 64), (x0 + 112, y0 + 64)])
    c.put(tp & m, TAPE, 0 + 1. * ((Y.astype(int) + X.astype(int)) % 9 < 2) - 1. * (X > x0 + 116))
    curl = c.poly([(x0 + 112, y0 + 64), (x0 + 119, y0 + 64), (x0 + 122, y0 + 70), (x0 + 116, y0 + 68)]); c.put(curl, TAPE, 2); c.cast(curl, 1, 2, 1.5, on=m)
    c.put(c.rect(x0 + 2, y0 + 3, x1 - 1, y0 + 6) & m & (spots(X, Y, 30, 3, 409, -.5)), TAPE, 0 - 1. * (Y == y0 + 6))   # 顶沿的封箱带，断断续续
    # 印刷：朝上箭头、易碎杯子、一枚大爪印商标（褪色）、条码
    def arrow(ax, ay):
        a = c.poly([(ax, ay + 7), (ax + 5, ay), (ax + 10, ay + 7)]) | c.rect(ax + 3, ay + 7, ax + 7, ay + 15) | c.rect(ax, ay + 18, ax + 10, ay + 19)
        c.put(a & m & ~(cellrand(X, Y, 410) < .18), CARDD, -2)
    arrow(x0 + 8, y0 + 40); arrow(x0 + 8, y0 + 66)
    cup = c.poly([(x0 + 8, y0 + 16), (x0 + 18, y0 + 16), (x0 + 15, y0 + 25), (x0 + 11, y0 + 25)]) | c.rect(x0 + 13, y0 + 25, x0 + 13, y0 + 30) | c.rect(x0 + 10, y0 + 31, x0 + 16, y0 + 31)
    c.put(cup & m & ~(cellrand(X, Y, 411) < .2), CARDD, -2)
    pxx, pyy = x0 + 128, y0 + 56
    paw = c.ell(pxx, pyy, pxx + 20, pyy + 17)
    for dx, dy in ((-4, -11), (4, -16), (14, -16), (23, -10)): paw |= c.ell(pxx + dx, pyy + dy, pxx + 7 + dx, pyy + 8 + dy)
    c.put(paw & m & (spots(X, Y, 6, 6, 412, -.35)), RED.new(L=.60, C=.07), -1)
    for i, w in enumerate((1, 2, 1, 1, 3, 1, 2, 1, 1, 2)):                             # 条码
        xx = x0 + 136 + sum((1, 2, 1, 1, 3, 1, 2, 1, 1, 2)[:i]) + i; c.put(c.rect(xx, y0 + 112, xx + w - 1, y0 + 119) & m, CARDD, -3)
    # 发货单：白纸，红戳，一角翘着
    lx_, ly_ = x0 + 112, y0 + 84
    lb = c.poly([(lx_, ly_), (lx_ + 22, ly_), (lx_ + 22, ly_ + 16), (lx_ + 19, ly_ + 19), (lx_, ly_ + 19)])
    c.put(lb, WHITE, np.where(Y == ly_, 0., -1.)); c.put(c.poly([(lx_ + 19, ly_ + 19), (lx_ + 22, ly_ + 16), (lx_ + 19, ly_ + 16)]), WHITE, -3)
    scribble(c, lx_ + 2, ly_ + 3, 14, 4, INK, 11, gap=3, on=lb); st = c.ell(lx_ + 12, ly_ + 9, lx_ + 20, ly_ + 17) & lb & ((X.astype(int) + Y.astype(int)) % 2 == 0); c.put(st, RED, 0)
    c.cast(lb, 1, 1, 1., on=m)

    # 大门：割出来的口子，瓦楞边露着；里面挂一床百衲被当门帘
    dx0, dx1, dt = x0 + 28, x0 + 104, G - 128
    door = c.poly([(dx0, G), (dx0 + 1, dt + 2), (dx1 - 1, dt), (dx1, G)])                # 手割的，不正
    c.put(door, DARK, q(.8 * bnoise(X, Y, 12, 9, 420)))
    ed = grow(door, 1) & ~door & m & (Y < G)
    c.put(ed, CARD, np.where((X.astype(int) + Y.astype(int)) % 2 == 0, 2., -2.))        # 瓦楞断口
    qx = door & (X < dx0 + 36 - 7 * np.sin((Y - dt) / 13.))                              # 掀到一边的被子
    row = np.floor((Y + 2 * np.sin(X * .4)) / 8); col = np.floor((X + (row % 2) * 4 + cellrand(row, 3, 418) * 3) / 8)
    pick = (cellrand(col, row, 419) * 5).astype(int)
    for i, m_ in enumerate((PINKD, CREAMD, CREAMD, TECH, CARDD)):
        c.put(qx & (pick == i), m_, -2 - 1. * (X > dx0 + 22) + q(.7 * bnoise(X, Y, 4, 9, 421 + i)))
    c.add(qx & ((((Y + 2 * np.sin(X * .4)).astype(int)) % 8 == 0) | (((X + (row % 2) * 4 + cellrand(row, 3, 418) * 3).astype(int)) % 8 == 0)), -1.)
    c.add(qx & (np.abs(X - (dx0 + 36 - 7 * np.sin((Y - dt) / 13.))) < 1.5), -1.)             # 被子边
    c.put(door & c.rect(dx0, dt + 3, dx1, dt + 4), ROPE, 0)                               # 挂被子的绳
    # 屋里：一盏蜡烛（不用青光的人家），一摞书，一把小凳
    cd = door & c.rect(dx1 - 12, G - 30, dx1 - 10, G - 24); c.put(cd, WHITE, -1); c.put(door & c.pts([(dx1 - 11, G - 32), (dx1 - 11, G - 31)]), WARM, 0)
    c.put(door & c.rect(dx1 - 18, G - 23, dx1 - 4, G - 22), WOOD, -1); c.put(door & (c.rect(dx1 - 17, G - 21, dx1 - 16, G - 1) | c.rect(dx1 - 6, G - 21, dx1 - 5, G - 1)), WOODD, -2)
    c.glow(dx1 - 11, G - 31, (30, 18, 8), WARMRGB, (.10, .16, .24), clip=door)
    # 屋里墙上：一根绳上夹着几张照片，一只挂着的旧项圈（摘下来的）
    c.put(door & ~qx & c.line([(dx0 + 34, dt + 30), (dx1 - 2, dt + 36)], 1), ROPE, -2)
    for i, x in enumerate((dx0 + 44, dx0 + 54, dx0 + 65)): c.put(door & ~qx & c.rect(x, dt + 33 + i, x + 6, dt + 40 + i), (CREAMD, WHITE, PINK)[i], -3)
    c.put(door & ~qx & (c.ell(dx1 - 16, dt + 52, dx1 - 6, dt + 62) & ~c.ell(dx1 - 14, dt + 54, dx1 - 8, dt + 60)), IRON, 0); c.put(door & c.pts([(dx1 - 11, dt + 62)]), CYX, -2)
    for i, (m_, w) in enumerate(((BLUE, 9), (RED, 8), (CREAMD, 10))):
        c.put(door & c.rect(dx1 - 19 + i, G - 3 - i * 3, dx1 - 19 + i + w, G - 1 - i * 3), m_, -2 - 1. * (Y == G - 1 - i * 3))
    c.cast(~door & grow(door, 3), 3, 4, 2., on=door & ~qx)
    # 门口的雨棚：箱盖掀起来，用一根棍子支着
    aw = c.poly([(dx0 - 9, dt - 5), (dx1 + 7, dt - 7), (dx1 + 13, dt + 8), (dx0 - 13, dt + 9)])
    c.put(aw, CARD, 2 + q(.7 * bnoise(X, Y, 14, 6, 425)) - 1. * (flute & spots(X, Y, 7, 9, 426, .2)) + 1. * (Y < dt - 3))
    lipm = aw & ~np.roll(aw, -2, 0)                                                         # 下沿：两格厚的瓦楞断口
    c.put(lipm, CARDD, np.where(X.astype(int) % 2 == 0, 0., -3.))
    c.put(c.rect(dx0 + 18, dt - 6, dx0 + 23, dt + 8) & aw & ~lipm, TAPE, 1)                 # 接缝上的胶带
    c.cast(aw, 2, 7, 2.5, on=(m | door) & ~aw, grow=0)
    c.put(c.line([(dx1 + 10, dt + 9), (dx1 + 8, G - 1)], 1), WOODD, 0)
    c.put(c.line([(dx0 - 11, dt + 9), (dx0 - 9, G - 1)], 1), WOODD, 1)

    # 窗：割三边往上掀的小窗，窗台一只罐头种着花
    wx0, wy0 = x0 + 126, y0 + 18
    win = c.rect(wx0, wy0, wx0 + 22, wy0 + 20); c.put(win, DARK, q(.6 * bnoise(X, Y, 7, 7, 430)))
    c.put(grow(win, 1) & ~win & m, CARD, np.where((X.astype(int) + Y.astype(int)) % 2 == 0, 2., -2.))
    c.put(win & (X == wx0 + 11), CARDD, -2)
    c.put(win & c.rect(wx0 + 2, wy0 + 2, wx0 + 9, wy0 + 12) , LILAC, -2 - 1. * (X.astype(int) % 3 == 0))       # 帘子
    fp = c.poly([(wx0 - 1, wy0 - 1), (wx0 + 23, wy0 - 1), (wx0 + 26, wy0 - 9), (wx0 + 2, wy0 - 10)]); c.put(fp, CARD, 2 - 1. * (flute)); c.cast(fp, 2, 4, 1.5, on=m | win)
    can = c.rect(wx0 + 14, wy0 + 14, wx0 + 19, wy0 + 20); c.put(can, TECH, np.where(X == wx0 + 14, 2., np.where(X == wx0 + 19, -2., 0.))); c.put(can & (Y == wy0 + 17), RED, 0)
    for i, (dx, dy) in enumerate(((0, -5), (2, -8), (4, -4))):
        c.put(c.line([(wx0 + 15 + dx, wy0 + 14), (wx0 + 15 + dx, wy0 + 14 + dy)], 1), GREEND, 0); c.put(c.pts([(wx0 + 15 + dx, wy0 + 13 + dy)]), (PINK, WARMD, WHITE)[i], 1)
    c.cast(~win & grow(win, 2), 2, 3, 2., on=win)

    # 小猫洞：箱子右下角咬出来的口，门是麦片盒的盖子
    hx = x1 - 24
    hole = (c.ell(hx, G - 24, hx + 15, G - 8) | c.rect(hx, G - 16, hx + 15, G)) & m
    c.put(hole, DARK, 0); c.put(grow(hole, 1) & ~hole & m & (Y < G), CARD, np.where((X.astype(int) + Y.astype(int)) % 2 == 0, 2., -2.))
    lid = c.poly([(hx + 15, G - 22), (hx + 22, G - 20), (hx + 22, G - 1), (hx + 16, G - 1)]); c.put(lid, RED.new(L=.66, C=.07), np.where(X < hx + 18, 1., -1.)); c.put(lid & c.rect(hx + 17, G - 16, hx + 20, G - 12), WHITE, 0)
    c.put(hole & c.pts([(hx + 5, G - 9), (hx + 9, G - 9)]), WARM, 0)                         # 洞里一双眼睛

    # 顶上：一块塑料布，用砖压着；再摞一只小箱子
    tarp = c.poly([(x0 + 4, y0 - 2), (x0 + 88, y0 - 3), (x0 + 91, y0 + 6), (x0 + 82, y0 + 4), (x0 + 70, y0 + 10), (x0 + 48, y0 + 5), (x0 + 26, y0 + 9), (x0 + 2, y0 + 5)])
    c.put(tarp, TECH.new(L=.66, C=.04, h=200), q(1.1 * bnoise(X, Y, 6, 3, 440)) + 1. * (Y <= y0 - 1) - 1. * (Y > y0 + 4))
    c.cast(tarp, 1, 2, 1.5, on=m)
    for bx in (x0 + 10, x0 + 66):
        br = c.rect(bx, y0 - 7, bx + 11, y0 - 3); c.put(br, RED.new(L=.55, C=.08, h=35), np.where(Y == y0 - 7, 1., 0.) - 1. * (X > bx + 8) - 1. * spots(X, Y, 3, 2, bx, .3))
    S, hS = cube(c, x0 + 96, y0 - 37, x0 + 144, y0 - 1, CARD, 450, hole=(x0 + 116, y0 - 19, 9))
    c.add(S & flute & spots(X, Y, 9, 9, 451, .1), -1.)
    c.put(c.rect(x0 + 96, y0 - 30, x0 + 144, y0 - 27) & S, TAPE, 0 - 1. * (X > x0 + 140))
    c.cast(S, 2, 3, 1.5, on=m)
    c.put(hS & c.rect(x0 + 112, y0 - 17, x0 + 120, y0 - 12), CREAMD, -1)                       # 洞里一团睡着的毛
    # 屋顶上的风向鸡是一只纸折的鱼；一根竹竿挑着晾衣绳
    pole = c.rect(x1 - 3, y0 - 16, x1 - 2, y0); c.put(pole, WOOD, np.where(X == x1 - 3, 1., -1.))
    # 手写的门牌：一块撕下来的纸板，歪着钉
    bd = c.poly([(x0 + 3, G - 46), (x0 + 23, G - 49), (x0 + 24, G - 38), (x0 + 4, G - 35)]); c.put(bd, CREAM, q(.7 * bnoise(X, Y, 5, 4, 460))); scribble(c, x0 + 6, G - 45, 14, 3, INK, 13, gap=3, on=bd); c.cast(bd, 1, 2, 1.5, on=m); c.put(c.pts([(x0 + 14, G - 47)]), IRON, -1)
    c.cast(m, 3, 0, 0., on=None)
    return x1 - 3, y0 - 14


# ---------------------------------------------------------------- 右半条街
def right_end(c, line_from):
    X, Y = c.XX, c.YY
    # 激光笔路灯：一根细杆，头上一只会转的笔，在地上打一个红点
    px = 1096
    HY = 74                                                 # 灯头的高度：比大个子的头顶高
    c.put(c.rect(px, HY, px + 1, G - 1), IRON, np.where(X == px, 1., -1.))
    b = c.poly([(px - 4, G - 1), (px - 2, G - 9), (px + 3, G - 9), (px + 5, G - 1)]); c.put(b, IRON, cylk(X, px - 4, 10))
    for y in (104, 140, 176, 204): c.put(c.rect(px - 1, y, px + 2, y), TECH, 1)
    hd = c.poly([(px - 9, HY + 3), (px - 6, HY + 8), (px + 6, HY), (px + 3, HY - 5)]); c.put(hd, TECH, np.where(Y - HY + (X - px) * .6 < 0, 2., -1.))
    c.put(c.pts([(px - 8, HY + 6), (px - 9, HY + 5)]), RED, 1); c.put(c.pts([(px + 4, HY - 3)]), CY, 0)
    dotx = 1012
    c.put(c.rect(dotx - 1, G, dotx + 1, G), RED.new(L=.70, C=.16, emis=True), 0)
    c.glow(dotx, G, (6, 3), oklch(.68, .17, 25), (.16, .3), sy=.5)
    # 晾衣绳：从纸箱屋顶上的竹竿拉到灯杆。大人的衣服和小个子的衣服晾在一起
    x0, y0 = line_from; x1, y1 = px, HY + 4
    L_ = lambda x: y0 + (y1 - y0) * (x - x0) / (x1 - x0) + 9 * 4 * ((x - x0) / (x1 - x0)) * (1 - (x - x0) / (x1 - x0))
    ln = c.line([(x, L_(x)) for x in range(x0, x1 + 1, 3)], 1); c.put(ln, ROPE, -2)

    def hang(x, w, h, mat, seed, kind='shirt', stripe=None):
        y = int(L_(x + w / 2)) + 1
        if kind == 'dress':                                   # 巨大的背带裙：两根肩带、方胸片、腰上一道带子、打褶的大下摆
            wy_ = y + int(h * .34)
            g = c.rect(x + 9, y, x + 13, y + 10) | c.rect(x + w - 13, y, x + w - 9, y + 10) | c.rect(x + 7, y + 9, x + w - 7, wy_)
            g |= c.poly([(x + 5, wy_), (x + w - 5, wy_), (x + w + 4, y + h - 3), (x + w * .75, y + h), (x + w * .5, y + h - 2), (x + w * .25, y + h), (x - 4, y + h - 2)])
            pleat = ((X - x + (Y - wy_) * (X - x - w / 2) / (h * 1.6)).astype(int) % 7 == 0) & (Y > wy_ + 3)
            c.put(g, mat, 0. + 1. * (X < x + 9) - 1. * (X > x + w - 8) - 1. * pleat - 1. * spots(X, Y, 9, 12, seed + 1, .62))
            c.put(g & (Y >= wy_ - 1) & (Y <= wy_ + 2), PINKD, np.where(Y == wy_ - 1, 0., -1.))
            c.put(g & c.rect(x + w / 2 - 5, y + 13, x + w / 2 + 5, y + 21), mat, -1); c.add(g & c.rect(x + w / 2 - 5, y + 13, x + w / 2 + 5, y + 13), -1.)     # 胸前的口袋
            c.put(c.pts([(x + 11, y + 10), (x + w - 11, y + 10)]), YELD, 1)                     # 两颗扣子
            c.add(g & ~shrink(g, 1) & (Y > y + h - 5), -1.)
            for cx_ in (x + 11, x + w - 11): c.put(c.rect(cx_, y - 2, cx_, y + 1), WOOD, 1)
            return g
        elif kind == 'shirt':
            g = c.poly([(x, y + 1), (x + w, y + 1), (x + w + 3, y + 5), (x + w, y + 7), (x + w, y + h), (x, y + h - 1), (x, y + 7), (x - 3, y + 5)])
        elif kind == 'sock':
            g = c.poly([(x, y), (x + w, y), (x + w, y + h - 3), (x + w + 3, y + h - 2), (x + w + 3, y + h), (x, y + h)])
        else:                                                 # 毯子
            g = c.poly([(x, y), (x + w, y), (x + w + 1, y + h - 2), (x + w * .7, y + h), (x + w * .4, y + h - 2), (x + 1, y + h)])
        fold = q(1.1 * wave(X + .25 * Y, max(3., w / 4.5), seed)) - 1. * spots(X, Y, 6, 9, seed + 1, .6)
        c.put(g, mat, fold + 1. * (X < x + 2))
        if stripe is not None: c.put(g & (((Y - y).astype(int) % 7) < 2), stripe, fold)
        c.add(g & ~shrink(g, 1) & (Y > y + h - 4), -1.)
        for cx_ in ((x + 2, x + w - 2) if w > 8 else (x + w // 2,)):     # 夹子
            c.put(c.rect(cx_, y - 2, cx_, y + 1), WOOD, 1)
        return g
    hang(x0 + 14, 62, 96, PINK, 501, 'dress')
    hang(x0 + 88, 9, 11, WHITE, 502, 'shirt')
    hang(x0 + 102, 3, 8, LILAC, 503, 'sock'); hang(x0 + 109, 3, 8, LILAC, 504, 'sock')
    hang(x0 + 124, 60, 46, CREAM, 505, 'blanket', stripe=BLUE)
    hang(x0 + 196, 10, 12, YELD, 506, 'shirt')
    hang(x0 + 214, 13, 40, LILAC, 507, 'sock'); hang(x0 + 234, 13, 40, LILAC, 508, 'sock')        # 大人的袜子，和上面那双小的是一个颜色
    # 人字梯：小个子晾衣服用的，顶上搁着一只衣篮
    lx = x0 + 100; LT = 118
    for sx in (-1, 1):
        rail = c.line([(lx + sx * 3, LT), (lx + sx * 14, G - 1)], 2); c.put(rail, WOOD, 1. if sx < 0 else -1.)
    for i in range(1, 12):
        y = LT + i * 8.6; hw = 3 + i * .92; c.put(c.rect(lx - hw + 1, y, lx + hw - 1, y), WOOD, 0 if i % 3 else -1)
    c.put(c.rect(lx - 5, LT - 2, lx + 5, LT), WOODD, np.where(Y == LT - 2, 1., -1.))
    bk = c.poly([(lx - 7, LT - 12), (lx + 7, LT - 12), (lx + 5, LT - 3), (lx - 5, LT - 3)]); c.put(bk, ROPE, q(1.3 * relief(bk, 4)) - 1. * ((X.astype(int) + Y.astype(int) * 2) % 3 == 0))
    cl = c.blob([(lx - 6, LT - 12), (lx - 2, LT - 17), (lx + 3, LT - 15), (lx + 6, LT - 12)], 6); c.put(cl, WHITE, q(1.5 * relief(cl, 3)))
    # 公告牌：木头的，带一条窄檐。贴着本月发货的指标表、一张小孩画的画、几张告示
    bx0, bx1, by0, by1 = 1022, 1072, 128, 170             # 板心在大个子的眼睛高度，小个子要仰头看
    for x in (bx0 + 5, bx1 - 6): c.put(c.rect(x, by0 + 4, x + 2, G - 1), WOODD, np.where(X == x, 1., -1.) - 1. * (cellrand(X, Y, 510) < .1))
    bd = c.rect(bx0, by0, bx1, by1)
    plank = np.floor((Y - by0) / 7)
    c.put(bd, WOOD, q((cellrand(plank, 1, 511) - .5) * 1.5) - 1. * ((Y - by0).astype(int) % 7 == 0) - 1. * spots(X, Y, 9, 3, 512, .55) + 1. * (X < bx0 + 2))
    roof = c.poly([(bx0 - 4, by0 - 1), (bx0 + 2, by0 - 6), (bx1 - 2, by0 - 6), (bx1 + 4, by0 - 1)]); c.put(roof, YELD, np.where(Y <= by0 - 5, 1., -1.) - 1. * spots(X, Y, 5, 2, 513, .4))
    c.cast(roof, 1, 3, 2., on=bd)
    # 指标表：一排柱子越来越高，一条红线在更高的地方
    ch = c.rect(bx0 + 4, by0 + 5, bx0 + 24, by0 + 27); c.put(ch, WHITE, np.where(X > bx0 + 22, -2., -1.))
    for i, h in enumerate((4, 6, 7, 9, 12)): c.put(c.rect(bx0 + 6 + i * 3, by0 + 23 - h, bx0 + 7 + i * 3, by0 + 23), CYX, 0)
    c.put(c.rect(bx0 + 5, by0 + 9, bx0 + 23, by0 + 9), RED, 0); scribble(c, bx0 + 6, by0 + 25, 14, 1, INK, 514, on=ch)
    c.put(c.pts([(bx0 + 14, by0 + 5)]), RED, -1)
    # 小孩的画：一个长耳朵的小人和一颗星星，胶带贴的，歪着
    dr = c.poly([(bx0 + 29, by0 + 8), (bx0 + 43, by0 + 6), (bx0 + 44, by0 + 22), (bx0 + 30, by0 + 24)]); c.put(dr, WHITE, 0 - 1. * spots(X, Y, 5, 5, 515, .5))
    c.put(c.pts([(bx0 + 33, by0 + 13), (bx0 + 35, by0 + 11), (bx0 + 34, by0 + 14), (bx0 + 35, by0 + 14), (bx0 + 36, by0 + 14), (bx0 + 37, by0 + 13), (bx0 + 37, by0 + 11), (bx0 + 34, by0 + 16), (bx0 + 36, by0 + 16), (bx0 + 35, by0 + 18), (bx0 + 34, by0 + 19), (bx0 + 36, by0 + 19)]), PINKD, -1)
    c.put(c.pts([(bx0 + 40, by0 + 10), (bx0 + 41, by0 + 9), (bx0 + 41, by0 + 10), (bx0 + 41, by0 + 11), (bx0 + 42, by0 + 10)]), YELD, 0)
    c.put(c.rect(bx0 + 34, by0 + 6, bx0 + 38, by0 + 7), TAPE, 1)
    for i, (x, y, w, h, sd_) in enumerate(((bx0 + 27, by0 + 27, 11, 12, 516), (bx0 + 40, by0 + 26, 8, 13, 517), (bx0 + 5, by0 + 30, 17, 9, 518))):
        pp = c.rect(x, y, x + w, y + h); c.put(pp, CREAM if i else YELF, -1 + 1. * (Y == y)); scribble(c, x + 1, y + 2, w - 2, (h - 2) // 3, INK, sd_, gap=3, on=pp); c.put(c.pts([(x + w // 2, y)]), RED if i % 2 else CYX, 0)
        c.cast(pp, 1, 1, 1., on=bd)
    # 鱼罐头垃圾桶：拉环掀着，露出一根鱼骨
    tx = 828
    tb = c.rrect(tx, G - 22, tx + 17, G - 1, 2)
    rib = ((Y - G).astype(int) % 5 == 0)
    c.put(tb, TECH, cylk(X, tx, 18) - 1. * rib - 1. * spots(X, Y, 5, 7, 520, .45))
    lab_ = tb & c.rect(tx, G - 17, tx + 17, G - 8); c.put(lab_, RED, cylk(X, tx, 18) - 1. * spots(X, Y, 4, 3, 521, .3)); c.put(lab_ & c.ell(tx + 5, G - 15, tx + 12, G - 10), CREAM, 0)
    lidm = c.poly([(tx - 1, G - 23), (tx + 12, G - 24), (tx + 17, G - 31), (tx + 4, G - 30)]); c.put(lidm, TECH, 2 - 1. * (Y > G - 26))
    c.put(c.line([(tx + 8, G - 23), (tx + 5, G - 34)], 1), WHITE, 0)
    for i in range(3): c.put(c.rect(tx + 4 + i // 2, G - 33 + i * 3, tx + 8 - i // 2, G - 33 + i * 3), WHITE, -1)
    c.cast(tb, 3, 0, 0.)


def street_props(c):
    X, Y = c.XX, c.YY
    # 门口的饭碗：一只大得能洗脸的，旁边一只小的。大碗上写着名字
    for x, w, h, m_, sd_ in ((304, 30, 13, WHITE, 601), (294, 8, 5, BLUE, 602)):
        bw = c.poly([(x, G - h), (x + w, G - h), (x + w - 3, G - 1), (x + 3, G - 1)])
        c.put(bw, m_, cylk(X, x, w + 1) + 1. * (Y == G - h) - 1. * (Y >= G - 2) - 1. * spots(X, Y, 5, 4, sd_, .55))
        if w > 20:
            c.put(bw & c.rect(x + 2, G - h + 3, x + w - 2, G - h + 4), CYX, 0); scribble(c, x + 9, G - 4, 9, 1, INK, 603, on=bw)
            fd = c.blob([(x + 4, G - h), (x + 9, G - h - 3), (x + 16, G - h - 2), (x + 23, G - h)], 6) & (Y < G - h); c.put(fd, ROPE.new(L=.52, C=.06, h=50), q(1.5 * relief(fd, 2)) - 1. * (cellrand(X, Y, 604) < .3))
    # 奶瓶：两只满的一只空的，放在小猫洞的踏脚边
    for i, (x, full) in enumerate(((566, 1), (571, 1), (577, 0))):
        bt = c.rect(x, G - 9, x + 3, G - 1) | c.rect(x + 1, G - 12, x + 2, G - 10)
        c.put(bt, WHITE if full else GLASS.new(L=.70, C=.03), np.where(X == x, 1., np.where(X == x + 3, -2., 0.)))
        c.put(c.rect(x + 1, G - 13, x + 2, G - 13), CYD if full else IRON, 0)
    # 门垫：一块抓板，毛边
    mt = c.rect(422, G - 2, 514, G - 1); c.put(mt, ROPE, np.where(Y == G - 2, 1., -1.) - 1. * (cellrand(X, Y, 610) < .3)); fringe(c, 418, 421, G - 2, ROPE, 611, 2); fringe(c, 515, 518, G - 2, ROPE, 612, 2)
    # 左头：一摞发货的木箱，上面搭着一条毯子。可以躲人
    for i, (x, y, w, h) in enumerate(((2, G - 26, 31, 25), (6, G - 46, 24, 20))):
        cr = c.rect(x, y, x + w, y + h)
        pl = np.floor((Y - y) / 6)
        c.put(cr, WOOD, q((cellrand(pl, i, 620) - .5) * 1.6) - 1. * ((Y - y).astype(int) % 6 == 0) - 1. * spots(X, Y, 8, 3, 621 + i, .5) + 1. * (Y == y))
        fr = cr & ((X < x + 3) | (X > x + w - 3)); c.put(fr, WOODD, np.where(X < x + 3, 1., -1.) + 0.); c.put(fr & ((Y - y).astype(int) % 6 == 3) & ((X == x + 1) | (X == x + w - 1)), IRON, 1)
        lb = c.rect(x + 8, y + 6, x + 17, y + 13); c.put(lb, WHITE, -1); scribble(c, x + 9, y + 8, 8, 2, INK, 623 + i, on=lb)
        pw = c.ell(x + 19, y + 7, x + 24, y + 12) & ((X.astype(int) + Y.astype(int)) % 2 == 0); c.put(pw, RED, 0)
        c.cast(cr, 3, 0, 0.)
    bl = c.poly([(4, G - 49), (32, G - 49), (33, G - 40), (30, G - 36), (27, G - 41), (9, G - 44), (5, G - 46)])
    c.put(bl, LILAC, q(1.0 * wave(X + Y * .3, 5, 630)) + 1. * (Y <= G - 48) - 1. * (X.astype(int) % 6 == 0)); c.cast(bl, 1, 2, 1.5, on=c.mid == WOOD.id)
    # 路面：石板缝里的草、一个排水口（里面透青光）、掉在地上的羽毛和毛团
    for x, n, sd_ in ((88, 4, 1), (268, 3, 2), (610, 3, 4), (636, 4, 5), (850, 5, 6), (960, 3, 7), (1010, 4, 8), (1106, 4, 9)):
        r = np.random.default_rng(640 + sd_)
        for i in range(n):
            h = int(r.integers(2, 6)); xx = x + i * 2 + int(r.integers(0, 2)); lean = int(r.integers(-1, 2))
            c.put(c.line([(xx, G - 1), (xx + lean, G - h)], 1), GREEN if r.uniform() < .5 else GREEND, 0 if lean <= 0 else -1)
    gr = c.rect(888, G, 904, G + 2); c.put(gr, IRON, np.where(Y == G, 1., -2.)); c.put(gr & (X.astype(int) % 3 == 0) & (Y > G), CYD, 0); c.glow(896, G + 1, (9,), CYRGB, (.10,), sy=.4)
    for x, m_ in ((270, PINK), (630, CREAM), (940, WHITE)):
        c.put(c.pts([(x, G - 1), (x + 1, G - 1), (x + 2, G - 2), (x + 3, G - 2)]), m_, 0)


def ground_shadows(c):
    """所有站在路面上的东西，往右拖一条贴地的影子（正面看地面只有一条边）。"""
    X, Y = c.XX, c.YY
    stone = (c.mid == STONE.id) & (Y <= G + 1)
    above = (c.mid[G - 1] >= 0)
    sh = np.zeros(c.W, bool)
    for d in range(1, 7): sh |= np.roll(above, d)
    sh &= ~above
    c.add(stone & sh[None, :], -1.)
    c.add(stone & above[None, :] & (Y == G), -1.)


def build_main(only=None):
    c = Lay(MW, 270)
    ground(c)
    cat_tree(c)
    wand_lamp(c)
    dome_house(c)
    ball_lamp(c)
    lf = box_house(c)
    right_end(c, lf)
    street_props(c)
    ground_shadows(c)
    return c


# ---------------------------------------------------------------- 天空
SKY = [(.735, .042, 222), (.765, .038, 214), (.795, .032, 205), (.825, .026, 190), (.85, .022, 150), (.87, .024, 105),
       (.885, .032, 85), (.895, .042, 74), (.90, .052, 66), (.895, .062, 58), (.88, .068, 50)]
HAZE = oklch(.885, .045, 72)                             # 远处的东西往这个颜色里褪


def build_sky():
    W, H = 480, 270
    YY, XX = np.mgrid[0:H, 0:W].astype(float)
    cols = np.array([oklch(*c) for c in SKY], np.uint8)
    # 一条条硬边的色带，边是慢慢起伏的，越靠地平线越窄
    t = (YY / 215.) ** .8 * (len(SKY) - 1) + .35 * np.sin(XX / 480 * 2 * np.pi + YY * .02) + .25 * np.sin(XX / 480 * 6 * np.pi + 1.3)
    a = cols[np.clip(t.astype(int), 0, len(SKY) - 1)]
    # 长条的云：上沿亮（奶白），下沿带一点桃色的影
    r = np.random.default_rng(7)
    cl_hi, cl_lo = oklch(.93, .022, 85), oklch(.84, .045, 45)
    for (cx, cy, w, h) in ((90, 58, 120, 7), (330, 38, 150, 8), (220, 96, 180, 6), (420, 122, 110, 5), (60, 138, 130, 5), (300, 160, 150, 4)):
        d = ((XX - cx) / w) ** 2
        top = cy - h * (1 - d) * (.6 + .4 * np.sin(XX * .11 + cy)) - 1.2 * np.sin(XX * .31 + cy)
        bot = cy + h * .45 * (1 - d) + .8 * np.sin(XX * .23)
        m = (d < 1) & (YY > top) & (YY < bot)
        for dx in (-480, 480): m |= (((XX - cx - dx) / w) ** 2 < 1) & (YY > top) & (YY < bot)
        a[m] = cl_hi; a[m & (YY > bot - 2 - (h > 5))] = cl_lo
    # 刚发射的那一个：很小的一个亮点，拖一条淡淡的尾
    for i in range(16):
        x, y = 388 - i, 22 + int(i * 1.7)
        a[y, x] = (a[y, x].astype(float) * (i / 18.) + np.array(oklch(.95, .03, 190), float) * (1 - i / 18.)).round()
    a[21:23, 388:390] = oklch(.955, .035, 190)
    return np.dstack([a, np.full((H, W), 255, np.uint8)])


# ---------------------------------------------------------------- 远景
R_HILL = Mat(.80, .040, 62, lo=-3, hi=2)
R_CAN = Mat(.66, .034, 218, lo=-4, hi=3, warm=(.05, 80), cool=(.04, 250))
R_TOWN = Mat(.74, .052, 72, lo=-4, hi=3)
R_TOWN2 = Mat(.67, .050, 62, lo=-4, hi=3)


def build_ridge():
    c = Lay(960, 270); X, Y = c.XX, c.YY
    per = lambda k, ph: np.sin(X / 960 * 2 * np.pi * k + ph)
    h1 = 196 - 9 * per(2, .4) - 5 * per(5, 2.) - 2.5 * per(11, 1.) - 1.2 * per(23, .3)
    h2 = 207 - 6 * per(3, 2.2) - 4 * per(7, .5) - 1.5 * per(17, 2.)
    m1 = Y > h1; c.put(m1, R_HILL, 1 - 1. * (Y > h1 + 3 + 2 * per(9, 1.)))
    m2 = Y > h2; c.put(m2, R_HILL, -1 - 1. * (Y > h2 + 4 + 2 * per(13, 0.)))
    for x, h in ((122, 20), (131, 13), (508, 24), (700, 15), (712, 22), (886, 17)):      # 很远的猫爬架，只是几根细线
        y0 = int(h1[0, x]); c.put(c.rect(x, y0 - h, x, y0), R_HILL, -1); c.put(c.rect(x - 3, y0 - h, x + 4, y0 - h), R_HILL, -1); c.put(c.rect(x - 2, y0 - h // 2, x + 3, y0 - h // 2), R_HILL, -1)
    return c.render(fog=(HAZE, .35))


def build_far():
    """大炮。从镇子后面的坑里斜着伸出来，粗得像一座楼；炮口朝右上，刚打完一发。"""
    c = Lay(960, 270); X, Y = c.XX, c.YY
    ax, ay, bx, by = 250., 240., 462., 40.                       # 炮身的轴：尾 → 口
    L_ = math.hypot(bx - ax, by - ay); ux, uy = (bx - ax) / L_, (by - ay) / L_; nx, ny = -uy, ux
    a_ = (X - ax) * ux + (Y - ay) * uy; b_ = (X - ax) * nx + (Y - ay) * ny
    hw = 27 - 6.5 * np.clip(a_ / L_, 0, 1)                         # 越往口越细
    brl = (a_ > -30) & (a_ < L_) & (np.abs(b_) < hw)
    t = b_ / hw                                                 # -1 朝左上（亮），+1 背光
    k = np.select([t < -.72, t < -.25, t < .3, t < .7], [1., 2., 0., -1.], -2.)
    c.put(brl, R_CAN, k - 1. * spots(a_, b_, 23, 9, 701, .55))
    for a0, w, ex in ((24, 5, 2.5), (70, 4, 2), (118, 7, 3), (128, 3, 2), (176, 4, 2), (222, 5, 2), (L_ - 12, 12, 4)):     # 一道道箍，炮口一圈最厚
        ring = (a_ > a0) & (a_ < a0 + w) & (np.abs(b_) < hw + ex)
        c.put(ring, R_CAN, np.select([t < -.6, t < -.1, t < .5], [2., 3., 0.], -2.) - 1. * (a_ < a0 + 1.2))
        c.add(brl & (a_ >= a0 + w) & (a_ < a0 + w + 2.5) & ~ring, -1.)
    mouth = (a_ > L_ - 1.5) & (a_ < L_ + 1.5) & (np.abs(b_) < hw - 1); c.put(mouth, R_CAN, -3)
    for a0 in range(40, int(L_) - 20, 9):                         # 侧面一排检修灯，青的
        if a0 % 4: 
            px, py = ax + ux * a0 + nx * 3, ay + uy * a0 + ny * 3
            c.put(c.pts([(px, py)]), CYD, 0)
    lad = (np.abs(b_ - hw * .45) < .6) & (a_ > 10) & (a_ < L_ - 20) & ((a_.astype(int) % 3) != 0); c.add(lad & brl, -2.)     # 炮身上的爬梯
    # 托架：两副 A 字架和一道斜撑，后面是一圈矮的机房
    sup = np.zeros_like(brl)
    for a0, base in ((96, 322), (176, 372)):
        px, py = ax + ux * a0, ay + uy * a0
        for dx in (-16, 16): sup |= c.line([(px, py), (base + dx, 240)], 3)
        for f in (.35, .65): sup |= c.line([(px + (base - 16 - px) * f, py + (240 - py) * f), (px + (base + 16 - px) * f, py + (240 - py) * f)], 1)
    sup |= c.line([(ax + ux * 140, ay + uy * 140), (420, 240)], 2)
    c.put(sup & ~brl, R_CAN, -2)
    hut = c.rrect(212, 206, 300, 250, 8) | c.rect(300, 220, 438, 250) | c.rrect(350, 208, 388, 250, 10) | c.poly([(220, 207), (234, 190), (252, 190), (262, 207)])
    c.put(hut & ~brl, R_CAN, np.where(Y < 211, 1., -1.) - 1. * (X > 380) - 1. * spots(X, Y, 15, 7, 705, .5))
    for x in range(222, 430, 13): c.put(c.rect(x, 226 + (x % 3), x + 2, 227 + (x % 3)) & hut & ~brl, CYD if x % 4 else WARMD, 0)
    # 烟：炮口上面一团刚散开的，硬边，三层；再远一点还有上一发留下的两小团
    sm = Mat(.90, .020, 80, lo=-3, hi=2)
    for (cx, cy, r, k0) in ((474, 30, 13, 0), (486, 22, 10, 1), (466, 22, 8, 1), (492, 34, 8, -1), (480, 12, 7, 1), (500, 14, 6, 0), (458, 34, 6, -1)):
        m = c.ell(cx - r, cy - r * .8, cx + r, cy + r * .8); c.put(m, sm, k0 + q(1.3 * relief(m, r * .7)))
    for (cx, cy, r) in ((530, -2, 9), (541, 3, 6), (566, -8, 7)):
        m = c.ell(cx - r, cy - r * .7, cx + r, cy + r * .7); c.put(m, sm, q(1.0 * relief(m, r * .7)) - 1)
    return c.render(fog=(HAZE, .20))


def build_midfar():
    """远处的镇子：只有轮廓和两三档明暗，零星几扇亮着的窗。"""
    c = Lay(960, 270); X, Y = c.XX, c.YY
    r = np.random.default_rng(21); base = 232
    x = 6
    while x < 930:
        kind = r.choice(['dome', 'dome', 'tree', 'box', 'gap', 'donut'])
        if kind == 'dome':
            w = int(r.integers(34, 64)); h = int(w * r.uniform(.62, .8))
            m = c.ell(x, base - h, x + w, base + h * .5) & (Y <= base)
            for sx in (.22, .74): m |= c.poly([(x + w * sx - 6, base - h * .86), (x + w * sx + r.integers(-2, 3), base - h - 9), (x + w * sx + 6, base - h * .84)])
            c.put(m, R_TOWN, q(1.6 * relief(m, 12)) - 1. * (X > x + w * .62))
            d = c.rect(x + w * .42, base - h * .5, x + w * .58, base) | c.ell(x + w * .42, base - h * .5 - 4, x + w * .58, base - h * .5 + 5); c.put(d & m, R_TOWN2, -2)
            if r.uniform() < .6: c.put(c.rect(x + w * .47, base - h * .5 - 6, x + w * .47 + 2, base - h * .5 - 5), CYD, 0)
            x += w + int(r.integers(-6, 10))
        elif kind == 'donut':
            w = int(r.integers(40, 56)); m = c.rrect(x, base - 16, x + w, base, 8) | c.rrect(x + 8, base - 30, x + w - 8, base - 12, 8)
            c.put(m, R_TOWN, q(1.5 * relief(m, 6)) - 1. * (X > x + w * .6)); c.put(c.ell(x + w / 2 - 5, base - 26, x + w / 2 + 5, base - 16), R_TOWN2, -2)
            x += w + 4
        elif kind == 'tree':
            h = int(r.integers(70, 150)); w = int(r.integers(26, 40))
            for px in (x + 4, x + w - 6): c.put(c.rect(px, base - h, px + 3, base), R_TOWN2, np.where(X == px, 1., -1.))
            yy = base - int(r.integers(18, 30))
            while yy > base - h + 6:
                ext = int(r.integers(2, 12)); side = int(r.integers(-1, 2))
                c.put(c.rect(x - ext * (side <= 0), yy, x + w + ext * (side >= 0), yy + 2), R_TOWN, np.where(Y == yy, 2., -1.))
                if r.uniform() < .65:
                    bw = int(r.integers(12, 20)); bx = x + int(r.integers(6, max(7, w - bw - 4))); bh = int(r.integers(10, 16))
                    bm = c.rrect(bx, yy - bh, bx + bw, yy - 1, 2); c.put(bm, R_TOWN, 0 - 1. * (X > bx + bw * .6)); c.put(c.ell(bx + bw / 2 - 3, yy - bh + 3, bx + bw / 2 + 3, yy - bh + 9), WARMD if r.uniform() < .3 else R_TOWN2, 0 if True else -2)
                yy -= int(r.integers(22, 34))
            x += w + int(r.integers(2, 12))
        elif kind == 'box':
            n = int(r.integers(2, 5)); xx = x
            for i in range(n):
                w = int(r.integers(16, 30)); h = int(r.integers(14, 26)); lv = int(r.integers(0, 2))
                bm = c.rect(xx, base - h - lv * 18, xx + w, base); c.put(bm, R_TOWN2, 0 + 1. * (Y < base - h - lv * 18 + 2) - 1. * (X > xx + w - 4) - 1. * spots(X, Y, 9, 9, 800 + xx, .5))
                xx += w - int(r.integers(0, 6))
            x = xx + 6
        else:
            lx = x + 8; h = int(r.integers(48, 70))                         # 一盏逗猫棒灯的影子
            P = spline([(lx, base), (lx, base - h * .6), (lx + 5, base - h * .92), (lx + 14, base - h), (lx + 20, base - h + 6)], False, 8)
            c.put(c.line(P, 1), R_TOWN2, -1); c.put(c.rect(lx + 19, base - h + 8, lx + 21, base - h + 11), WARM, 0); c.glow(lx + 20, base - h + 10, (7, 4), WARMRGB, (.10, .2))
            x += 30
    c.put(c.rect(0, base, 960, 270), R_TOWN2, -1 - 1. * (Y > base + 3))
    return c.render(fog=(HAZE, .58))


# ---------------------------------------------------------------- 中景：后街
M_WALL = Mat(.70, .046, 78, lo=-5, hi=4); M_YEL = Mat(.70, .070, 86, lo=-5, hi=4); M_DK = Mat(.48, .040, 330, lo=-3, hi=2)
M_WOOD = Mat(.56, .040, 58, lo=-4, hi=3); M_CL = Mat(.76, .035, 30, lo=-4, hi=3); M_CL2 = Mat(.70, .035, 240, lo=-4, hi=3)


def build_mid():
    c = Lay(960, 270); X, Y = c.XX, c.YY
    base = 228
    # 一道矮墙：抓板拼的，后街的东西都从它后面露出来
    wall = c.rect(0, base - 22, 960, 270)
    pl = np.floor(X / 19); k = q((cellrand(pl, 1, 901) - .5) * 1.6) - 1. * (X.astype(int) % 19 == 0) - 1. * (Y > base - 6) + 1. * (Y == base - 22)
    # 甜甜圈窝（大的，一半在墙后）
    def donut(x, w, h, mat, seed):
        m = c.rrect(x, base - 22 - h, x + w, base, h // 2)
        c.put(m, mat, q(1.8 * relief(m, 14)) - 1. * spots(X, Y, 16, 10, seed, .55))
        hole = c.ell(x + w * .3, base - 22 - h * .72, x + w * .7, base - 22 - h * .12); c.put(hole & m, M_DK, q(.7 * bnoise(X, Y, 8, 8, seed + 1)))
        c.add(grow(hole, 2) & ~hole & m, 1.)
        for sx in (.2, .5, .8): seam(c, [(x + w * sx, base - 22 - h + 2), (x + w * sx + 2, base - 22 - h * .75)], on=m, dk=-1., lip=0)
        c.put(c.rect(x + w * .47, base - 22 - h * .5, x + w * .47 + 4, base - 22 - h * .5 + 3) & hole, WARMD, 0); c.glow(x + w * .5, base - 22 - h * .45, (10, 5), WARMRGB, (.10, .18), clip=hole)
    donut(20, 96, 52, M_YEL, 910); donut(640, 110, 60, M_WALL, 912)
    # 两座后街的猫爬架，比前面的更高更旧
    for (x, w, seed) in ((196, 30, 920), (862, 34, 922)):
        r = np.random.default_rng(seed)
        for px in (x, x + w - 4):
            pm = c.rect(px, -4, px + 3, base); c.put(pm, M_WOOD, cylk(X, px, 4) - 1. * ((Y + (X - px) * .5).astype(int) % 3 == 0) * (cellrand(np.floor(Y / 3), 1, seed) < .6))
        yy = base - 46
        while yy > 0:
            ext = int(r.integers(6, 18)); side = r.choice([-1, 1])
            x0 = x - (ext if side < 0 else 4); x1 = x + w + (ext if side > 0 else 4)
            bm = c.rrect(x0, yy, x1, yy + 4, 1); c.put(bm, M_WALL, np.where(Y == yy, 2., np.where(Y >= yy + 3, -2., 0.)) - 1. * spots(X, Y, 8, 2, seed + yy, .5))
            fr = (cellrand(X, 1, seed + yy) < .6) & (Y >= yy + 5) & (Y <= yy + 5 + (cellrand(X, 2, seed + yy) * 3)) & (X > x0 + 1) & (X < x1 - 1); c.put(fr, M_WALL, -2)
            c.cast(bm, 1, 4, 1.5, on=c.mid == M_WOOD.id)
            if r.uniform() < .75:
                bw = int(r.integers(18, 26)); bh = int(r.integers(16, 22)); bx = x + int(r.integers(6, max(7, w - bw - 2)))
                mat = [M_YEL, M_WALL, M_CL][int(r.integers(0, 3))]
                cm = c.rrect(bx, yy - bh, bx + bw, yy - 1, 2); c.put(cm, mat, q(1.3 * relief(cm, 3)) - 1. * spots(X, Y, 9, 7, seed + yy + 1, .55))
                hm = c.ell(bx + bw / 2 - 5, yy - bh + 4, bx + bw / 2 + 5, yy - bh + 14); c.put(hm, M_DK, 0); c.add(grow(hm, 1) & ~hm & cm, 1.)
                if r.uniform() < .4: c.put(hm & c.rect(bx + bw / 2 - 1, yy - bh + 8, bx + bw / 2 + 1, yy - bh + 10), WARMD, 0)
                elif r.uniform() < .4: c.put(hm & c.rect(bx + bw / 2 - 2, yy - bh + 10, bx + bw / 2 + 2, yy - bh + 10), CYD, 0)
            yy -= int(r.integers(34, 48))
    # 宣传牌：两根杆子撑着一块板，画的是一只带耳朵的胶囊和往上的箭头。一个角掉了漆
    bx0, by0, bw, bh = 392, 96, 96, 58
    for x in (bx0 + 14, bx0 + bw - 18): c.put(c.rect(x, by0 + bh, x + 3, base), M_WOOD, np.where(X == x, 1., -1.))
    for x in (bx0 + 14, bx0 + bw - 18): c.put(c.line([(x + 2, by0 + bh + 2), (x + (26 if x < bx0 + 40 else -26), by0 + bh + 34)], 1), M_WOOD, -1)
    bd = c.rect(bx0, by0, bx0 + bw, by0 + bh)
    c.put(bd, M_WALL, 1 + q(.8 * bnoise(X, Y, 22, 16, 930)) - 1. * (X.astype(int) % 24 == 0) - 1. * spots(X, Y, 10, 12, 931, .6))
    c.put(bd & ~shrink(bd, 2), M_WOOD, np.where((Y < by0 + 2) | (X < bx0 + 2), 1., -1.))
    sunr = bd & shrink(bd, 3) & (((np.degrees(np.arctan2(Y - (by0 + 34), X - (bx0 + 36))) + 360) % 30) < 12) & (np.hypot(X - (bx0 + 36), Y - (by0 + 34)) > 20)
    c.put(sunr, M_YEL, 1)
    capm = c.rrect(bx0 + 24, by0 + 16, bx0 + 48, by0 + 50, 11); c.put(capm, M_CL2, q(1.4 * relief(capm, 8)) + 1)
    for sx in (-1, 1): c.put(c.poly([(bx0 + 36 + sx * 4, by0 + 30), (bx0 + 36 + sx * 9, by0 + 21), (bx0 + 36 + sx * 10, by0 + 31)]), M_CL, 0)
    face = c.ell(bx0 + 28, by0 + 28, bx0 + 44, by0 + 44); c.put(face, M_CL, 1); c.put(c.pts([(bx0 + 32, by0 + 36), (bx0 + 33, by0 + 37), (bx0 + 34, by0 + 36), (bx0 + 38, by0 + 36), (bx0 + 39, by0 + 37), (bx0 + 40, by0 + 36)]), M_DK, 0)   # 闭着的眼睛
    ar = c.poly([(bx0 + 62, by0 + 28), (bx0 + 72, by0 + 12), (bx0 + 82, by0 + 28)]) | c.rect(bx0 + 68, by0 + 28, bx0 + 76, by0 + 44); c.put(ar, CYX.new(L=.62), 0)
    scribble(c, bx0 + 56, by0 + 48, 34, 2, M_DK, 932, gap=3, on=bd)
    peel = bd & spots(X, Y, 9, 8, 933, .35) & (X > bx0 + 60) & (Y < by0 + 22); c.put(peel, M_WOOD, -1)
    c.add(bd & (wave(X, 3, 934) > .7) & (Y > by0 + bh - 16 + 8 * wave(X, 5, 935)), -1.)                    # 雨水淌的道
    lampb = c.rect(bx0 + 20, by0 - 5, bx0 + 23, by0 - 1) | c.rect(bx0 + bw - 24, by0 - 5, bx0 + bw - 21, by0 - 1); c.put(lampb, M_WOOD, -1)
    c.put(c.pts([(bx0 + 21, by0 - 1), (bx0 + 22, by0 - 1), (bx0 + bw - 23, by0 - 1), (bx0 + bw - 22, by0 - 1)]), CY, 0)
    c.tint(bd & (Y < by0 + 10), CYRGB, .08)
    # 后街的晾衣绳和电线：从这座架子拉到那座
    def wire(xa, ya, xb, yb, sag, mat, lv, hang=()):
        f = lambda x: ya + (yb - ya) * (x - xa) / (xb - xa) + sag * 4 * ((x - xa) / (xb - xa)) * (1 - (x - xa) / (xb - xa))
        c.put(c.line([(x, f(x)) for x in range(xa, xb + 1, 4)], 1), mat, lv)
        for (x, w, h, m_) in hang:
            y = int(f(x + w / 2)) + 1
            g = c.poly([(x, y), (x + w, y), (x + w + 1, y + h - 2), (x + w * .5, y + h), (x, y + h - 1)])
            c.put(g, m_, q(1.0 * wave(X + .3 * Y, max(3, w / 4), x)) + 1. * (X < x + 2))
    wire(226, 60, 392, 100, 8, M_DK, 0)
    wire(116, 150, 196, 120, 8, M_WOOD, -1, hang=((130, 30, 40, M_CL), (168, 8, 10, M_CL2)))
    wire(488, 110, 640, 150, 12, M_WOOD, -1, hang=((540, 26, 36, M_WALL), (590, 7, 9, M_CL)))
    wire(750, 150, 862, 96, 10, M_WOOD, -1, hang=((762, 9, 10, M_CL2), (776, 28, 34, M_CL), (822, 7, 8, M_WALL)))
    # 矮墙（压在它们前面）
    c.put(wall, M_WOOD, k - 1. * spots(X, Y, 7, 12, 902, .5))
    for x in range(30, 960, 133):                                               # 墙上贴的旧告示
        pp = c.rect(x, base - 17, x + 8, base - 7); c.put(pp, M_WALL, 1); scribble(c, x + 1, base - 15, 7, 2, M_DK, 940 + x, gap=3, on=pp)
    cond = c.rect(0, base - 25, 960, base - 24); c.put(cond, TECHD, np.where(Y == base - 25, 1., -1.))            # 墙头一根线管，隔一段一只灯
    for x in range(48, 960, 96): c.put(c.rect(x, base - 27, x + 2, base - 26), CYD, 0); c.glow(x + 1, base - 26, (5,), CYRGB, (.12,))
    return c.render(fog=(HAZE, .50))


# ---------------------------------------------------------------- 前景
F_DK = Mat(.34, .040, 318, lo=-3, hi=3, warm=(.05, 60)); F_DK2 = Mat(.30, .045, 290, lo=-3, hi=3)
F_GR = Mat(.36, .045, 165, lo=-3, hi=3)
FW = 1376


def build_front():
    c = Lay(FW, 270); X, Y = c.XX, c.YY
    # 毛线团：比人还大，线一圈圈缠着，朝光那边亮一道；一根线头拖到地上
    def yarn(cx, cy, r, seed):
        m = c.ell(cx - r, cy - r, cx + r, cy + r)
        dx, dy = (X - cx) / r, (Y - cy) / r
        band = ((dx * 9 + np.sin(dy * 2.2 + seed) * 2.5 + dy * 4).astype(int) % 3 == 0)
        band2 = ((dy * 8 - dx * 3 + np.cos(dx * 2 + seed)).astype(int) % 3 == 0) & (dx * .6 + dy * .8 > .1)
        c.put(m, F_DK, q(1.7 * relief(m, r * .8)) - 1. * (band | band2))
        st = c.curve([(cx + r * .7, cy + r * .6), (cx + r * 1.3, cy + r * 1.05), (cx + r * 2.0, cy + r * .9), (cx + r * 2.6, cy + r * 1.1)], 2); c.put(st, F_DK, -1)
    yarn(70, 262, 62, 1); yarn(880, 282, 44, 4)
    # 猫草盆：一只旧浴盆，草长得比人高
    def grass(x0, x1, y, seed, hmax=70):
        r = np.random.default_rng(seed)
        tub = c.rrect(x0 - 6, y, x1 + 6, 280, 6); c.put(tub, F_DK2, q(1.4 * relief(tub, 6)) + 1. * (Y == y))
        for i in range((x1 - x0) // 2):
            x = x0 + i * 2 + r.uniform(-1, 1); h = r.uniform(.35, 1) * hmax; lean = r.uniform(-.35, .35) * h
            P = spline([(x, y + 2), (x + lean * .3, y - h * .55), (x + lean, y - h)], False, 6)
            c.put(c.line(P, 2 if h > hmax * .6 else 1), F_GR, int(r.integers(-2, 2)))
    grass(300, 362, 257, 11, 30); grass(1250, 1330, 255, 12, 40)
    return c.render()


LAYERS = [('sky', 0.), ('ridge', .06), ('far', .18), ('midfar', .38), ('mid', .62), ('main', 1.), ('front', 1.4)]


def compose(L, cam, w=480):
    out = Image.new('RGBA', (w, 270))
    for name, f in LAYERS:
        im = L[name]; off = int(round(cam * f)) % im.width if name != 'sky' else 0
        t = Image.new('RGBA', (w, 270)); x = -off
        while x < w: t.paste(im, (x, 0)); x += im.width
        out = Image.alpha_composite(out, t)
    return out


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True); (OUT / '_preview').mkdir(exist_ok=True)
    L = {}
    L['sky'] = build_sky(); L['ridge'] = build_ridge(); L['far'] = build_far(); L['midfar'] = build_midfar(); L['mid'] = build_mid()
    L['main'] = build_main().render(); L['front'] = build_front()
    L = {k: Image.fromarray(v) for k, v in L.items()}
    for k, im in L.items(): im.save(OUT / f'{k}.png')
    strip = compose(L, 0, MW); strip.save(OUT / '_preview' / '整条街.png'); strip.resize((MW * 3, 810), Image.NEAREST).save(OUT / '_preview' / '整条街_3倍.png')
    for i, x in enumerate(range(0, 1200, 240)): strip.crop((x, 30, x + 240, 270)).resize((960, 960), Image.NEAREST).save(f'/tmp/z{i}.png')
    # 尺寸对照：人物先用纯色占位（人物另有线程在画），只为了看门、路灯、踏脚的大小对不对
    ph = Image.new('RGBA', (MW, 270)); from PIL import ImageDraw; d = ImageDraw.Draw(ph); col = (*oklch(.42, .05, 320), 255)
    def person(x, h):
        w = h * .74 if h > 80 else h * .42
        d.rounded_rectangle((x - w / 2, G - h * .72, x + w / 2, G - 1), w * .3, fill=col); d.ellipse((x - h * .19, G - h * .98, x + h * .19, G - h * .62), fill=col)
        for sx in (-1, 1): d.polygon([(x + sx * h * .17, G - h * .86), (x + sx * h * .15, G - h * 1.08), (x + sx * h * .04, G - h * .94)], fill=col)
    for x, h in ((392, 124), (620, 108), (930, 116), (570, 56), (860, 56), (236, 56)): person(x, h)
    sc = Image.alpha_composite(strip, ph); sc.resize((MW * 3, 810), Image.NEAREST).save(OUT / '_preview' / '尺寸对照_占位人物_3倍.png')
    for cam in (40, 330, 640):
        im = compose(L, cam); im.save(OUT / '_preview' / f'cam_{cam}.png'); im.resize((1440, 810), Image.NEAREST).save(OUT / '_preview' / f'cam_{cam}_3倍.png')
