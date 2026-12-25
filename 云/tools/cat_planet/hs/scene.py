"""猫娘星球 16 号 哄睡厅（hs）· 像素场景图第一版，静态图，没接进游戏。

出图：python3 tools/cat_planet/hs/scene.py        （在 云/ 目录下跑）
依赖：numpy、PIL、scipy；画图库和宝宝用隔壁发射场的 ../launch_bay/kit.py、baby.py，
这样宝宝的毛色、五官、吊牌和大炮那边是同一套。

画法：先按「平光」把每样东西的固有色画好，最后统一过一遍灯：
整间屋压成很暗的紫，只留几处灯（小窝罩子里的保温灯、呼噜椅旁的台灯、门缝），
灯的强弱是一档一档的硬边，不做软渐变。
"""
import os, sys, math
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'launch_bay'))
import kit                                              # noqa: E402

W, H = 720, 270                                         # 一屏半宽、一屏高
kit.W, kit.H = W, H
kit.YY, kit.XX = np.mgrid[0:H, 0:W].astype(float)
kit.XC, kit.YC = kit.XX + .5, kit.YY + .5
from kit import (ramp, oklch, poly, ell, disc, ring, rect, rrect, line, blob, curve, edge, grow, shrink,  # noqa: E402
                 noise, speck, Layer, big)
import baby as B                                        # noqa: E402

XX, YY, XC, YC = kit.XX, kit.YY, kit.XC, kit.YC
FLOOR = 226
OUT = os.path.join(HERE, '..', '..', '..', 'art', 'cat_planet', 'hs')

# ------------------------------------------------------------------ 色阶（平光下的固有色）
WALL = ramp((.34, .030, 325), (.42, .034, 335), (.50, .038, 348), (.57, .040, 5), (.64, .040, 25), (.70, .038, 45))
WOOD = ramp((.30, .035, 20), (.38, .045, 35), (.47, .055, 48), (.56, .060, 58), (.65, .058, 68), (.74, .05, 78))
RUG = ramp((.36, .045, 5), (.44, .055, 12), (.52, .060, 20), (.60, .058, 30), (.68, .05, 42))
RUGB = ramp((.34, .035, 250), (.42, .040, 245), (.50, .042, 240), (.58, .04, 235))
PIPE = ramp((.32, .04, 30), (.42, .06, 42), (.52, .075, 52), (.63, .08, 62), (.74, .075, 75))
BRASS = ramp((.40, .06, 60), (.52, .085, 72), (.64, .10, 82), (.76, .105, 90), (.87, .09, 97))
QUILT = ramp((.48, .03, 80), (.58, .035, 85), (.68, .035, 88), (.78, .03, 92), (.87, .025, 95))
FLEECE = ramp((.60, .025, 70), (.70, .028, 78), (.80, .028, 85), (.88, .024, 90), (.94, .018, 95))
HOOD_IN = ramp((.30, .04, 30), (.40, .055, 45), (.52, .07, 58), (.66, .08, 70), (.80, .075, 82))
METAL = ramp((.34, .02, 255), (.44, .024, 250), (.54, .026, 245), (.64, .024, 240), (.74, .02, 235))
CHAIR = ramp((.30, .035, 185), (.38, .042, 180), (.46, .048, 175), (.54, .05, 170), (.62, .045, 165))
FUR = ramp((.36, .03, 45), (.46, .038, 55), (.56, .042, 62), (.66, .042, 70), (.76, .036, 78), (.86, .028, 85))
FURW = ramp((.66, .02, 70), (.78, .02, 80), (.88, .018, 88), (.94, .012, 92))
APRON = ramp((.58, .03, 250), (.68, .032, 245), (.78, .03, 240), (.87, .022, 235), (.93, .014, 230))
PAPER = ramp((.62, .03, 70), (.74, .032, 80), (.85, .028, 88), (.92, .02, 93))
INK = oklch(.34, .04, 300)
TEAL = oklch(.82, .10, 195); TEALD = oklch(.60, .09, 205)
PINK = oklch(.74, .10, 12); PINKD = oklch(.60, .11, 8)
BULB = (255, 232, 176)
MILK = (244, 240, 228)


def hue_ramp(h, c=.06, lo=.42, hi=.86, n=5):
    return ramp(*[(lo + (hi - lo) * i / (n - 1), c * (1 - .35 * abs(i / (n - 1) - .45)), h - 14 + 22 * i / (n - 1)) for i in range(n)])


# ------------------------------------------------------------------ 灯
EMIT = np.zeros((H, W), bool)          # 自己发光的格子，不过灯
LW = np.zeros((H, W))                  # 暖灯
LC = np.zeros((H, W))                  # 门缝漏进来的白光
LT = np.zeros((H, W))                  # 小青灯


def bump(lay, mask, R, base, amp=1.3, sig=2.2, light=(-.62, -.78), nz=None):
    """鼓起来的一团：按边缘朝向打一档一档的光。"""
    f = ndi.gaussian_filter(mask.astype(float), sig)
    gy, gx = np.gradient(f)
    n = np.hypot(gx, gy) + 1e-6
    d = -(gx * light[0] + gy * light[1]) / n * np.clip(n * sig * 2.2, 0, 1)
    lv = base + amp * d
    if nz is not None:
        lv = lv + nz
    lay.put(mask, R, lv)


# ================================================================== 后墙
def draw_wall(L):
    # 软包墙：一块一块菱形的垫子，钉着扣子。整面墙就是一只大猫窝的内衬。
    P = 26.
    u, v = (XC + YC * 1.15) / P, (XC - YC * 1.15) / P
    fu, fv = u - np.floor(u), v - np.floor(v)
    hgt = np.sin(math.pi * fu) * np.sin(math.pi * fv)
    gy, gx = np.gradient(hgt)
    lv = 2.2 + 13 * (-gx * .62 - gy * .78) + noise(40, 3) * .9 + noise(9, 4) * .35
    lv -= np.clip((YC - 150) / 60, 0, 1) * .8                    # 越往下越脏
    wall = rect(0, 0, W - 1, FLOOR - 1)
    L.put(wall, WALL, lv)
    seam = ((fu < .045) | (fu > .955) | (fv < .045) | (fv > .955)) & wall
    L.put(seam & (noise(6, 8) > -.55), WALL, 1)
    iu, iv = np.floor(u + .5), np.floor(v + .5)
    bx = (iu + iv) * P / 2; by = (iu - iv) * P / 2 / 1.15
    btn = (np.abs(XC - bx) < 1.4) & (np.abs(YC - by) < 1.4) & wall
    L.put(btn, WALL, 0); L.put(btn & (XC < bx) & (YC < by), WALL, 4)
    # 掉了扣子的几处：垫子鼓出来一块
    r = np.random.default_rng(5)
    for _ in range(5):
        k = r.integers(0, 400)
    # 补丁：一块颜色不一样的布，粗线缝的
    for (x0, y0, w, h, hh) in [(248, 52, 22, 17, 60), (604, 150, 17, 14, 200)]:
        m = rect(x0, y0, x0 + w, y0 + h)
        R = hue_ramp(hh, .045, .40, .66)
        L.put(m, R, 2 + noise(7, x0) * 1.2 - (YC - y0) / h * .8)
        for x in range(x0 + 1, x0 + w, 3):
            L.flat(rect(x, y0 - 1, x, y0 - 1), WALL[5]); L.flat(rect(x, y0 + h + 1, x, y0 + h + 1), WALL[5])
        for y in range(y0 + 1, y0 + h, 3):
            L.flat(rect(x0 - 1, y, x0 - 1, y), WALL[5]); L.flat(rect(x0 + w + 1, y, x0 + w + 1, y), WALL[5])
    # 水渍
    st = (noise(30, 21) > .52) & (noise(11, 22) > -.2) & wall & (YC < 120)
    L.shade(st, .90, (.98, .96, 1.0))
    # 墙裙：木板，上沿一道压条
    wains = rect(0, 196, W - 1, FLOOR - 1)
    pl = (XX.astype(int) + 7) // 19
    pv = np.random.default_rng(11).uniform(-.7, .7, 64)[pl % 64]
    L.put(wains, WOOD, 2.0 + pv + noise(3, 31, 26) * .5 - (YC - 196) / 30 * .9)
    L.put(wains & (((XX.astype(int) + 7) % 19) == 0), WOOD, 0)
    L.put(rect(0, 194, W - 1, 195), WOOD, 4); L.put(rect(0, 196, W - 1, 196), WOOD, 0)
    L.put(rect(0, 223, W - 1, 225), WOOD, 1)
    kn = np.random.default_rng(12)
    for _ in range(14):
        x, y = kn.integers(4, W - 4), kn.integers(202, 220)
        L.put(rect(x, y, x + 1, y), WOOD, 1)


def draw_ceiling(L):
    # 顶上压着一条暗的梁
    L.put(rect(0, 0, W - 1, 9), WOOD, 1.2 + noise(5, 40, 30) * .6)
    L.put(rect(0, 10, W - 1, 10), WOOD, 0)
    # 两根暖气管，裹着棉被，用绳子一道一道捆着：连管子都不许响
    for (y0, r, seed) in [(14, 7, 50), (31, 5, 60)]:
        m = rect(0, y0, W - 1, y0 + 2 * r)
        t = (YC - y0) / (2 * r)
        L.put(m, PIPE, 3.6 - t * 3.4 + noise(14, seed, 5) * .4)
        rr = np.random.default_rng(seed)
        x = rr.integers(10, 40)
        while x < W - 30:
            w = int(rr.integers(34, 78)); hh = [88, 20, 240, 60, 330][int(rr.integers(0, 5))]
            R = hue_ramp(hh, .03, .50, .76)
            q = rect(x, y0 - 2, x + w, y0 + 2 * r + 2)
            sag = (np.sin((XC - x) / w * math.pi) * 1.6).round()
            q = (XC >= x) & (XC <= x + w) & (YC >= y0 - 2) & (YC <= y0 + 2 * r + 1 + sag)
            tq = (YC - (y0 - 2)) / (2 * r + 4)
            stripe = 0
            L.put(q, R, 3.7 - tq * 3.3 + noise(8, seed + x, 4) * .5 + stripe)
            for k in range(1, 2 + (w > 60)):                            # 捆的绳
                xr = x + int(w * k / (2 + (w > 60)))
                L.put(q & (XX.astype(int) == xr), PAPER, 3 - tq * 2.5)
                L.put(q & (XX.astype(int) == xr + 1), WOOD, 0)
            L.put(q & (YC > y0 + 2 * r + sag), R, 0)
            # 被角耷拉下来
            if rr.random() < .6:
                cx = x + int(rr.integers(4, w - 6))
                tri = poly([(cx, y0 + 2 * r + 1), (cx + 9, y0 + 2 * r + 1), (cx + 3, y0 + 2 * r + 8)])
                L.put(tri, R, 1.6 - (XC - cx) / 9)
            x += w + int(rr.integers(10, 44))
        # 管箍
        for x in range(60 + seed, W, 190):
            L.put(rect(x, y0 - 1, x + 3, y0 + 2 * r + 1), METAL, 3 - t * 2.6)
            L.put(rect(x + 1, 10, x + 2, y0 - 1), METAL, 1)


# ================================================================== 小窝
def baby_head(i, awake=None):
    b = dict(B.BABIES[i % len(B.BABIES)])
    ears = [('up', 'up'), ('up', 'fold'), ('up', 'up'), ('fold', 'up'), ('up', 'up'), ('flat', 'up')][i % 6]
    b.update(ears=ears, flip=False, lean=0, paw=False)       # 在这里耳朵还是竖着的，没被盖子压过
    b['eyes'] = awake or 'sleep'
    if b['mouth'] in ('frown',):
        b['mouth'] = 'w'
    spr = B.make_baby(b)
    return spr[5:25].copy(), b                                # 耳朵 + 头 + 领口


def nest(L, cx, fy, i, fadeto=None, t=0., empty=False, awake=None, tag=True, lightk=1.):
    """一只带轮子的保温小窝：兜帽一样的罩子，里面一盏保温灯；甜甜圈窝；底下是暖箱。
    cx 中线，fy 轮子着地的那一行。"""
    hue = [350, 195, 60, 255, 95, 20, 150, 300][i % 8]
    Rh = hue_ramp(hue, .05, .40, .80)
    Rf = FLEECE; Rm = METAL; Ri = HOOD_IN
    if fadeto is not None:
        Rh, Rf, Rm, Ri = (kit.fade(r, fadeto, t) for r in (Rh, Rf, Rm, Ri))
    x0 = cx - 17
    # 罩子：外面一圈布，里面是暖的
    hc = (cx + .0, fy - 26.)
    outer = (((XC - hc[0]) / 17.5) ** 2 + ((YC - hc[1]) / 18.5) ** 2 <= 1) & (YC <= fy - 14)
    inner = (((XC - hc[0]) / 14.5) ** 2 + ((YC - hc[1]) / 15.5) ** 2 <= 1) & (YC <= fy - 14)
    ang = np.arctan2(YC - hc[1], XC - hc[0])
    L.put(outer, Rh, 2.4 - (XC - hc[0]) / 17 * 1.5 - (YC - (fy - 44)) / 30 * 1.0 + noise(5, 70 + i) * .5)
    L.put(outer & ~inner & (np.floor((ang + math.pi) / (math.pi / 7)) % 2 == 0) & (YC < fy - 22), Rh,
          1.6 - (XC - hc[0]) / 17 * 1.5)                                         # 罩子的几道棱
    L.put(edge(outer, 0, -1) & (XC < cx + 6), Rh, 4)
    L.put(inner, Ri, 3.6 - np.hypot(XC - cx, (YC - (fy - 40)) * 1.1) / 9.5)
    # 保温灯：罩子顶里面一粒
    bl = rect(cx - 1, fy - 41, cx, fy - 40)
    L.flat(bl, BULB); EMIT[bl] = True
    L.put(rect(cx - 2, fy - 42, cx + 1, fy - 42), Rm, 1)
    lm = inner | ((np.abs(XC - cx) < 15) & (YC > fy - 20) & (YC < fy - 9))
    for r, a in [(30, .16), (22, .22), (15, .26), (9, .30)]:
        LW[lm & (np.hypot(XC - cx, (YC - (fy - 40)) * .8) <= r)] += a * lightk
    # 宝宝
    if not empty:
        spr, b = baby_head(i, awake)
        if fadeto is not None:
            spr = spr.copy(); a = spr[..., 3] > 0
            spr[..., :3][a] = (spr[..., :3][a] * (1 - t) + np.array(fadeto) * t).round().astype(np.uint8)
        L.paste(spr, cx - 11, fy - 37)
        # 襁褓的肩：从窝里露出一点
        wr = hue_ramp(b['wrap'], .06, .50, .90)
        if fadeto is not None:
            wr = kit.fade(wr, fadeto, t)
        sh = (((XC - cx) / 11.5) ** 2 + ((YC - (fy - 16.5)) / 4.) ** 2 <= 1) & (YC < fy - 14)
        L.put(sh, wr, 3 - np.abs(XC - cx + 3) / 6)
    else:
        # 空窝：毯子掀开一角，奶嘴还在
        bl2 = (((XC - cx + 2) / 10.) ** 2 + ((YC - (fy - 17.)) / 4.5) ** 2 <= 1) & (YC < fy - 14)
        L.put(bl2, Rf, 2.5 - (XC - cx + 6) / 7)
        L.put(poly([(cx + 2, fy - 22), (cx + 10, fy - 19), (cx + 5, fy - 15)]), hue_ramp(hue + 150, .05, .5, .86), 1.5)
        L.put(rect(cx - 5, fy - 20, cx - 3, fy - 19), BRASS, 3); L.put(rect(cx - 4, fy - 21, cx - 4, fy - 21), BRASS, 4)
    # 甜甜圈窝的边：厚厚一圈绒
    rim = (((XC - cx) / 17.5) ** 2 + ((YC - (fy - 13.5)) / 5.2) ** 2 <= 1)
    L.put(rim, Rf, 3.1 - (YC - (fy - 18)) / 9 * 2.6 - np.clip((XC - cx - 6) / 10, 0, 1) * .8 + noise(4, 90 + i) * .45)
    L.put(edge(rim, 0, 1), Rf, 0)
    L.put(rim & (YY.astype(int) == fy - 14) & ((XX.astype(int) - cx) % 6 == 0), Rf, 1)      # 绗缝的针脚
    # 暖箱
    box = rect(cx - 14, fy - 9, cx + 13, fy - 3)
    L.put(box, Rm, 2.6 - (YC - (fy - 9)) / 6 * 1.4 - (XC > cx + 9) * 1.0 + (XC < cx - 12) * 1.0)
    L.put(rect(cx - 14, fy - 9, cx + 13, fy - 9), Rm, 4)
    for x in range(cx - 10, cx - 2, 2):
        L.put(rect(x, fy - 7, x, fy - 5), Rm, 0)
    led = rect(cx + 8, fy - 7, cx + 9, fy - 6)
    L.flat(led, TEAL if not empty else PINKD); EMIT[led] = True
    if not empty:
        LT[(np.hypot(XC - cx - 9, YC - (fy - 6)) <= 2.3) & (YC >= fy - 9)] += .25
    L.put(rect(cx + 2, fy - 7, cx + 5, fy - 5), PAPER, 1.6)                  # 一小条标签
    L.put(rect(cx + 3, fy - 6, cx + 4, fy - 6), Rm, 0)
    # 轮子
    for wx in (cx - 11, cx + 9):
        L.put(rect(wx, fy - 3, wx + 2, fy - 1), Rm, 0.6); L.put(rect(wx + 1, fy - 2, wx + 1, fy - 2), Rm, 3)
    # 吊牌：和大炮那边同一张
    if tag and not empty:
        tg = B.make_tag(i)
        if fadeto is not None:
            tg = tg.copy(); a = tg[..., 3] > 0
            tg[..., :3][a] = (tg[..., :3][a] * (1 - t) + np.array(fadeto) * t).round().astype(np.uint8)
        L.paste(tg, cx + 13, fy - 24)
        L.flat(rect(cx + 15, fy - 26, cx + 15, fy - 25), INK)


# ================================================================== 阶梯台 + 地毯
def draw_floor(L):
    fl = rect(0, FLOOR, W - 1, H - 1)
    t = (YC - FLOOR) / (H - FLOOR)
    weave = ((XX.astype(int) + YY.astype(int)) % 4 == 0) * -.35 + ((XX.astype(int) - YY.astype(int)) % 6 == 0) * .3
    L.put(fl, RUG, 2.9 - t * 1.6 + noise(22, 80) * .55 + weave)
    L.put(rect(0, FLOOR, W - 1, FLOOR), RUG, 4)
    # 地毯上织的一道宽边：青灰色的鱼骨纹
    bd = rect(0, FLOOR + 9, W - 1, FLOOR + 16)
    zig = ((XX.astype(int) + np.abs(((YY.astype(int) - FLOOR - 9) % 8) - 4)) % 8 < 3)
    L.put(bd, RUGB, 1.6 + zig * 1.2 + noise(18, 81) * .5)
    L.put(rect(0, FLOOR + 8, W - 1, FLOOR + 8), RUG, 1); L.put(rect(0, FLOOR + 17, W - 1, FLOOR + 17), RUG, 1)
    # 磨秃的几块、一条踩出来的路
    worn = (noise(26, 82, 7) > .35) & fl & (YC > FLOOR + 1)
    L.lit(worn, RUG[4], .22)
    # 地毯前沿：穗子
    fr = rect(0, H - 9, W - 1, H - 1)
    L.put(fr, RUG, .8 + ((XX.astype(int) % 3) == 0) * 1.4 - (YC - (H - 9)) / 9)
    L.put(rect(0, H - 10, W - 1, H - 10), RUG, 0)


def draw_tiers(L):
    """后面两级台子，像小剧场的座位，一排比一排高。"""
    for (top, x1, lv) in [(186, 372, 1.3), (206, 388, 2.0)]:
        m = rect(0, top, x1, FLOOR - 1)
        L.put(m, RUG, lv - (YC - top) / 30 + noise(20, 83 + top) * .4 + ((XX.astype(int) + YY.astype(int)) % 4 == 0) * -.3)
        L.put(rect(0, top, x1, top), RUG, lv + 2); L.put(rect(0, top + 1, x1, top + 1), RUG, lv + 1)
        L.put(rect(x1 - 1, top + 1, x1, FLOOR - 1), RUG, 0)
        L.put(rect(0, top + 5, x1 - 2, top + 5), WOOD, 3)                      # 压地毯的一根铜条


# ================================================================== 墙上的东西
def gauge(L, cx, cy):
    """吵醒表：整间屋最显眼的一样东西。针在绿区边上抖。"""
    L.put(disc(cx, cy, 21), BRASS, 2.2 - (XC - cx) / 21 * 1.2 - (YC - cy) / 21 * 1.4)
    L.put(ring(cx, cy, 20, 21), BRASS, 0.4)
    face = disc(cx, cy, 17.5)
    L.put(face, PAPER, 2.6 - (YC - cy) / 30 - (np.hypot(XC - cx, YC - cy) > 16) * 1.5)
    ang = np.degrees(np.arctan2(-(YC - (cy + 5)), XC - cx))            # 表轴在偏下的地方
    rr = np.hypot(XC - cx, YC - (cy + 5))
    arc = face & (rr > 12.5) & (rr < 16.5) & (ang > 18) & (ang < 162)
    L.flat(arc & (ang > 104), oklch(.70, .09, 150))
    L.flat(arc & (ang <= 104) & (ang > 62), oklch(.80, .11, 88))
    L.flat(arc & (ang <= 62), oklch(.62, .14, 22))
    for a in range(18, 163, 16):                                       # 刻度
        m = face & (rr > 16.5) & (rr < 19) & (np.abs(ang - a) < 2.2)
        L.flat(m, INK)
    # 针：指在绿和黄的交界往绿里一点
    a = math.radians(112)
    L.flat(line([(cx, cy + 5), (cx + math.cos(a) * 15, cy + 5 - math.sin(a) * 15)], 1), oklch(.40, .12, 20))
    L.put(disc(cx, cy + 5, 2.2), BRASS, 1); L.flat(rect(cx - 1, cy + 4, cx - 1, cy + 4), BRASS[4])
    # 红区那头画着一张哭脸
    for (dx, dy) in [(11, 9), (13, 9), (11, 11), (12, 10), (13, 11)]:
        pass
    # 玻璃的反光
    L.lit(face & (np.abs((XC - cx) + (YC - cy) + 13) < 1.6) & (YC < cy - 2), (255, 255, 250), .55)
    # 下面一块小牌子
    pl = rect(cx - 12, cy + 25, cx + 12, cy + 33)
    L.put(pl, PAPER, 2.2); L.put(rect(cx - 12, cy + 33, cx + 12, cy + 33), PAPER, 0)
    for x0, x1 in [(-9, -6), (-4, 2), (4, 9)]:
        L.flat(rect(cx + x0, cy + 28, cx + x1, cy + 28), INK)
    L.flat(rect(cx - 9, cy + 30, cx + 4, cy + 30), kit.fade(np.array([INK], np.uint8), PAPER[2], .4)[0])
    L.put(rect(cx - 13, cy + 21, cx - 12, cy + 24), BRASS, 1); L.put(rect(cx + 12, cy + 21, cx + 13, cy + 24), BRASS, 1)


def shh_sign(L, x, y):
    """「嘘」的牌子：一张猫脸，爪子竖在嘴前面。"""
    m = rrect(x, y, x + 24, y + 28, 2)
    L.put(m, PAPER, 2.4 - (YC - y) / 28 * .9 + noise(6, 95) * .3)
    L.put(edge(m, 1, 0) | edge(m, 0, 1), PAPER, 0)
    L.put(rect(x + 11, y - 3, x + 13, y), BRASS, 2)
    F = oklch(.56, .05, 300)
    cx, cy = x + 12, y + 13
    head = (((XC - cx - .5) / 8.5) ** 2 + ((YC - cy - .5) / 7.) ** 2 <= 1)
    earl = poly([(cx - 8, cy - 3), (cx - 7, cy - 11), (cx - 2, cy - 6)])
    earr = poly([(cx + 9, cy - 3), (cx + 8, cy - 11), (cx + 3, cy - 6)])
    L.flat(head | earl | earr, F)
    L.flat(rect(cx - 5, cy - 2, cx - 3, cy - 2) | rect(cx + 4, cy - 2, cx + 6, cy - 2), PAPER[3])   # 闭着的眼
    # 爪子：一根竖着的手指，压在嘴上
    L.flat(rect(cx, cy - 1, cx + 1, cy + 9), PAPER[3]); L.flat(rect(cx - 2, cy + 6, cx + 3, cy + 10), PAPER[3])
    L.flat(rect(cx, cy - 1, cx + 1, cy - 1), PINK)
    L.flat(rect(cx - 1, cy + 8, cx - 1, cy + 8) | rect(cx + 2, cy + 8, cx + 2, cy + 8), PINK)


def score(L, x, y):
    """摇篮曲的谱子：只有一小节，两头是反复记号。"""
    fr = rect(x, y, x + 44, y + 22)
    L.put(fr, WOOD, 2.5 - (YC - y) / 22); L.put(rect(x, y + 22, x + 44, y + 22), WOOD, 0)
    pp = rect(x + 2, y + 2, x + 42, y + 20)
    L.put(pp, PAPER, 2.5 + noise(8, 96) * .4)
    ink = kit.fade(np.array([INK], np.uint8), PAPER[2], .25)[0]
    for k in range(5):
        L.flat(rect(x + 5, y + 6 + k * 2, x + 39, y + 6 + k * 2), kit.fade(np.array([INK], np.uint8), PAPER[2], .55)[0])
    for xx in (x + 5, x + 39):                                       # 反复记号：粗线 + 细线 + 两点
        L.flat(rect(xx, y + 6, xx, y + 14), ink)
    L.flat(rect(x + 7, y + 6, x + 7, y + 14) | rect(x + 37, y + 6, x + 37, y + 14), ink)
    for xx in (x + 9, x + 35):
        L.flat(rect(xx, y + 9, xx, y + 9) | rect(xx, y + 11, xx, y + 11), ink)
    for (nx, ny) in [(13, 12), (18, 10), (23, 8), (29, 10)]:           # 四个音
        L.flat(rect(x + nx, y + ny, x + nx + 1, y + ny), INK)
        L.flat(rect(x + nx + 2, y + ny - 6, x + nx + 2, y + ny), INK)
    L.put(rect(x + 21, y - 3, x + 23, y), BRASS, 2)


def bottle(L, x, fy, size, hue):
    """奶瓶，底在 fy。size 0/1/2 = 小中大。"""
    w, h = [(4, 7), (6, 10), (8, 14)][size]
    G = ramp((.62, .03, 220), (.74, .03, 215), (.86, .025, 210), (.94, .015, 205))
    body = rect(x, fy - h, x + w - 1, fy - 1)
    L.put(body, G, 2.4 - (XC - x) / w * 1.8)
    mk = rect(x, fy - int(h * [.5, .7, .4][(x // 3) % 3]) - 1, x + w - 1, fy - 1)
    L.put(mk, ramp((.80, .02, 80), (.90, .02, 88), (.95, .012, 92)), 2 - (XC - x) / w * 1.8)
    L.put(rect(x, fy - 1, x + w - 1, fy - 1), G, 0)
    cap = hue_ramp(hue, .07, .50, .80, 3)
    L.put(rect(x - (size > 0), fy - h - 2, x + w - 1 + (size > 0), fy - h - 1), cap, 1.6 - (XC - x) / w * 1.4)
    tw = max(2, w // 2)
    L.put(rect(x + (w - tw) // 2, fy - h - 4 - (size == 2), x + (w - tw) // 2 + tw - 1, fy - h - 3), BRASS, 3.2 - (XC - x) / w * 1.5)
    L.flat(rect(x + 1, fy - h + 1, x + 1, fy - h + 2 + size), (252, 252, 250))


def bottle_room(L, x, y):
    """奶瓶间：三层架子，小号、中号、大号。每层贴着一对耳朵，耳朵也是小中大三号。"""
    back = rect(x, y, x + 71, y + 77)
    L.put(back, WOOD, 1.2 + noise(4, 97, 30) * .5)
    L.put(rect(x, y, x + 71, y + 1) | rect(x, y, x + 1, y + 77) | rect(x + 70, y, x + 71, y + 77), WOOD, 3)
    L.put(rect(x + 2, y + 2, x + 69, y + 2), WOOD, 0)
    ys = [y + 22, y + 46, y + 77]
    r = np.random.default_rng(33)
    for k, sy in enumerate(ys):
        L.put(rect(x, sy - 1, x + 71, sy), WOOD, 3.4); L.put(rect(x, sy + 1, x + 71, sy + 1), WOOD, 0)
        # 这一层的耳朵牌
        px = x + 4
        pl = rect(px, sy - 13 - k * 2, px + 10 + k * 2, sy - 3)
        L.put(pl, PAPER, 2.3)
        e = 2 + k * 2
        cxp, base = px + 5 + k, sy - 5
        for s in (-1, 1):
            ex = cxp + s * (e // 2 + 1)
            L.flat(poly([(ex - e / 2 - .2, base + 1), (ex + e / 2 + .8, base + 1), (ex + .3 + s * .6, base - e * 1.2)]), oklch(.52, .06, 20))
        # 瓶子
        bx = x + 20 + k * 3
        n = [9, 6, 4][k]
        for j in range(n):
            if (k, j) in ((0, 5), (1, 3)):                                   # 空着的位子
                bx += [5, 8, 11][k]; continue
            if (k, j) == (1, 1):                                             # 一只小号的放错了层
                bottle(L, bx + 1, sy - 1, 0, 350)
            else:
                bottle(L, bx, sy - 1, k, [350, 195, 60][k] if r.random() < .8 else 255)
            bx += [5, 8, 11][k]
    # 架子的影子落在墙上，后面过灯的时候再压


def lullaby(L, x, fy):
    """只会一句的摇篮曲机：手摇八音盒接了个喇叭，喇叭口塞着一只袜子。纸带是一个很短的圈。"""
    # 小柜子
    cab = rect(x, fy - 26, x + 33, fy - 1)
    L.put(cab, WOOD, 2.6 - (XC - x) / 33 * 1.2 - (YC - (fy - 26)) / 26 * .8 + noise(3, 98, 20) * .4)
    L.put(rect(x - 1, fy - 28, x + 34, fy - 27), WOOD, 4); L.put(rect(x - 1, fy - 26, x + 34, fy - 26), WOOD, 0)
    L.put(rect(x + 3, fy - 22, x + 30, fy - 5), WOOD, 1.8); L.put(rect(x + 4, fy - 21, x + 29, fy - 6), WOOD, 2.6 - (XC - x) / 40)
    L.put(rect(x + 26, fy - 14, x + 27, fy - 13), BRASS, 3)
    L.put(rect(x + 1, fy - 1, x + 3, fy - 1) | rect(x + 30, fy - 1, x + 32, fy - 1), WOOD, 0)
    # 机器：一只小木盒
    by = fy - 28
    boxm = rect(x + 8, by - 15, x + 30, by - 1)
    R = hue_ramp(22, .06, .36, .70)
    L.put(boxm, R, 2.6 - (XC - x - 8) / 22 * 1.6 - (YC - (by - 15)) / 15 * .6)
    L.put(rect(x + 8, by - 15, x + 30, by - 15), R, 4); L.put(rect(x + 8, by - 1, x + 30, by - 1), R, 0)
    # 梳齿的小窗
    L.put(rect(x + 12, by - 11, x + 22, by - 6), METAL, 0.3)
    for k in range(5):
        L.put(rect(x + 13 + k * 2, by - 10, x + 13 + k * 2, by - 7 - (k % 2)), BRASS, 3)
    # 摇把
    L.put(rect(x + 31, by - 9, x + 34, by - 8), METAL, 2.5); L.put(rect(x + 34, by - 13, x + 35, by - 8), METAL, 2)
    L.put(rect(x + 33, by - 15, x + 36, by - 13), WOOD, 3)
    # 纸带：从盒子顶上出来，绕一个小圈又回去
    lp = ring(x + 19, by - 21, 4.2, 5.6) | rect(x + 14, by - 17, x + 15, by - 15) | rect(x + 23, by - 17, x + 24, by - 15)
    L.put(lp & (YC < by - 15), PAPER, 2.6 - (XC - x - 14) / 10)
    for (dx, dy) in [(-4, -3), (0, -5), (4, -3), (5, 1)]:
        L.flat(rect(x + 19 + dx, by - 21 + dy, x + 19 + dx, by - 21 + dy), INK)
    # 喇叭：朝左，口上塞一只条纹袜子
    neck = curve([(x + 9, by - 9), (x + 3, by - 12), (x - 2, by - 20), (x - 6, by - 26)], 2)
    L.put(neck, BRASS, 2.2)
    horn = poly([(x - 5, by - 24), (x - 8, by - 27), (x - 22, by - 40), (x - 26, by - 30), (x - 16, by - 20)])
    L.put(horn, BRASS, 3.3 - (YC - (by - 40)) / 20 * 2.6 + (XC - x + 26) / 20 * .6)
    mouth = poly([(x - 22, by - 41), (x - 27, by - 30), (x - 25, by - 29), (x - 20, by - 40)])
    L.put(mouth, BRASS, 4)
    sock = blob([(x - 23, by - 39), (x - 28, by - 42), (x - 35, by - 39), (x - 38, by - 33), (x - 34, by - 29), (x - 27, by - 30)])
    S = hue_ramp(350, .06, .50, .86)
    L.put(sock, S, 2.6 - (YC - (by - 42)) / 13 * 1.6 + ((np.round(XC * .8 + YC * .6).astype(int)) % 4 == 0) * -1.3)
    L.put(blob([(x - 35, by - 39), (x - 39, by - 37), (x - 39, by - 33), (x - 36, by - 32)]), FLEECE, 2.4)       # 袜头


# ================================================================== 呼噜椅和值班的
def chair_and_guard(Lc, Lg, cx):
    """cx = 椅子中线。Lc 椅子，Lg 人（占位：巨大、全身毛、呆呆的，穿着围裙，睡着了）。"""
    # ---------- 椅子：一只坐塌了的高背大沙发椅
    back = blob([(cx - 44, 204), (cx - 47, 150), (cx - 44, 120), (cx - 30, 110), (cx, 107), (cx + 30, 110), (cx + 44, 120),
                 (cx + 47, 150), (cx + 44, 204)])
    bump(Lc, back, CHAIR, 2.0, 1.6, 3.0, nz=noise(9, 101) * .5)
    # 靠背两边的耳朵（挡风的翼）
    for s in (-1, 1):
        wing = blob([(cx + s * 40, 118), (cx + s * 52, 122), (cx + s * 56, 146), (cx + s * 52, 170), (cx + s * 42, 168)])
        bump(Lc, wing, CHAIR, 2.2 + (s < 0) * .6, 1.4, 2.0)
    # 扶手：卷起来的两卷
    for s in (-1, 1):
        arm = rrect(cx + s * 50 - 12, 166, cx + s * 50 + 12, 212, 9)
        bump(Lc, arm, CHAIR, 2.2 + (s < 0) * .5, 1.6, 2.6, nz=noise(7, 102 + s) * .4)
        sc = ring(cx + s * 50, 176, 4, 5.3) & (YC < 180)
        Lc.put(sc, CHAIR, 1)
        # 扶手磨白的地方
        Lc.lit(arm & (YC < 172) & (np.abs(XC - cx - s * 50) < 7) & (noise(5, 103) > -.2), CHAIR[4], .35)
    seat = rrect(cx - 40, 190, cx + 40, 212, 6)
    bump(Lc, seat, CHAIR, 2.1, 1.3, 2.4)
    skirt = rect(cx - 56, 210, cx + 56, 221)
    Lc.put(skirt, CHAIR, 1.5 - (YC - 210) / 12 + ((XX.astype(int) - cx) % 9 == 0) * -.9 + noise(8, 104) * .4)
    Lc.put(rect(cx - 56, 210, cx + 56, 210), CHAIR, 3.2)
    for s in (-1, 1):
        Lc.put(rect(cx + s * 50 - 3, 222, cx + s * 50 + 3, 225), WOOD, 1.5)
    # 扶手上的补丁
    pt = rect(cx - 58, 186, cx - 47, 197)
    Lc.put(pt, hue_ramp(20, .05, .42, .70), 2 + noise(5, 105) * 1.0)
    for x in range(cx - 58, cx - 46, 3):
        Lc.flat(rect(x, 185, x, 185), PAPER[3]); Lc.flat(rect(x, 198, x, 198), PAPER[3])
    # 呼噜椅的收音喇叭：扶手边伸出来一根铜管，喇叭口对着她胸口
    Lc.put(curve([(cx - 62, 214), (cx - 68, 196), (cx - 66, 170), (cx - 60, 150)], 2), BRASS, 2.4)

    # ---------- 人
    # 腿：两条粗腿垂下来，脚上一双大拖鞋
    for s, k in ((-1, 0), (1, 1)):
        leg = blob([(cx + s * 30 - 12, 192), (cx + s * 30 + 12, 192), (cx + s * 31 + 11, 214), (cx + s * 31 - 11, 214)])
        bump(Lg, leg, FUR, 2.3 - k * .3, 1.5, 2.5)
        slip = blob([(cx + s * 32 - 14, 225), (cx + s * 32 - 14, 215), (cx + s * 32 - 4, 210), (cx + s * 32 + 10, 211), (cx + s * 32 + 15, 218),
                     (cx + s * 32 + 15, 225)])
        Sl = hue_ramp(350, .06, .46, .84)
        bump(Lg, slip, Sl, 2.3, 1.4, 2.0)
        Lg.put(slip & (YC >= 224), Sl, 0)
        # 拖鞋上的猫耳朵
        for e in (-1, 1):
            Lg.put(poly([(cx + s * 32 + e * 8 - 3, 213), (cx + s * 32 + e * 8 + 3, 213), (cx + s * 32 + e * 9, 207)]), Sl, 2.6 - e * .8)
        Lg.flat(rect(cx + s * 32 - 4, 218, cx + s * 32 - 3, 218) | rect(cx + s * 32 + 3, 218, cx + s * 32 + 4, 218), INK)
    # 身子：一大团，肚子把围裙撑圆了
    body = blob([(cx - 34, 196), (cx - 40, 172), (cx - 37, 146), (cx - 26, 131), (cx, 127), (cx + 26, 131), (cx + 37, 146), (cx + 40, 172),
                 (cx + 34, 196), (cx, 201)])
    bump(Lg, body, FUR, 2.5, 1.7, 3.5, nz=noise(7, 110) * .35)
    apron = blob([(cx - 27, 198), (cx - 30, 172), (cx - 25, 148), (cx - 15, 138), (cx + 15, 138), (cx + 25, 148), (cx + 30, 172), (cx + 27, 198),
                  (cx, 201)]) & body
    bump(Lg, apron, APRON, 2.6, 1.6, 4.0, nz=noise(6, 111) * .3)
    Lg.put(edge(apron, 0, 1) & (YC > 190), APRON, 0)
    # 围裙的褶：肚子底下两道
    Lg.put(curve([(cx - 22, 186), (cx - 8, 191), (cx + 10, 190), (cx + 23, 185)], 1) & apron, APRON, 1)
    Lg.put(curve([(cx - 14, 178), (cx - 2, 181), (cx + 8, 180)], 1) & apron, APRON, 1.6)
    # 围裙口袋，插着一只奶瓶和一块口水巾
    pk = rect(cx + 6, 172, cx + 22, 185) & apron
    Lg.put(pk, APRON, 2.0 - (YC - 172) / 14); Lg.put(rect(cx + 6, 172, cx + 22, 172) & apron, APRON, .6)
    for x in range(cx + 7, cx + 22, 3):
        Lg.flat(rect(x, 174, x, 174) & apron, PINK)
    # 围裙带子
    for s in (-1, 1):
        Lg.put(line([(cx + s * 14, 139), (cx + s * 19, 129)], 3), APRON, 2.2 - s * .6)
    # 项圈
    col = rect(cx - 13, 127, cx + 13, 131)
    Lg.put(col, METAL, 2.8 - (XC - cx) / 13 * 1.3)
    led = rect(cx - 1, 128, cx, 130)
    Lg.flat(led, TEAL); EMIT[led] = True
    LT[np.hypot(XC - cx, YC - 129) <= 6] += .3
    return body


def guard_head(Lg, cx, cy):
    """头往后仰在椅背上，嘴张着。"""
    head = blob([(cx - 21, cy + 4), (cx - 19, cy - 9), (cx - 9, cy - 16), (cx + 9, cy - 16), (cx + 19, cy - 9), (cx + 21, cy + 4), (cx + 14, cy + 14),
                 (cx, cy + 18), (cx - 14, cy + 14)])
    # 耳朵
    for s in (-1, 1):
        ear = poly([(cx + s * 19, cy - 6), (cx + s * 22, cy - 28), (cx + s * 6, cy - 15)])
        bump(Lg, ear, FUR, 2.2 - s * .5, 1.2, 1.5)
        Lg.put(poly([(cx + s * 17, cy - 9), (cx + s * 20, cy - 23), (cx + s * 10, cy - 14)]), ramp((.50, .07, 10), (.62, .08, 12), (.72, .07, 15)),
               1.2 - s * .6)
    Lg.cut(poly([(cx + 22, cy - 22), (cx + 25, cy - 19), (cx + 19, cy - 18)]))            # 右耳缺一个口
    bump(Lg, head, FUR, 2.7, 1.7, 3.0, nz=noise(6, 120) * .3)
    # 腮上的毛尖：只长在轮廓外面
    for s in (-1, 1):
        for (dx, dy) in [(22, 2), (23, 6), (21, 10), (18, 13)]:
            Lg.put(rect(cx + s * dx - (s < 0), cy + dy, cx + s * dx + (s > 0) - (s < 0), cy + dy), FUR, 2.2 - s * .8)
    # 嘴边、下巴一片白
    muz = blob([(cx - 10, cy + 2), (cx, cy - 2), (cx + 10, cy + 2), (cx + 11, cy + 10), (cx, cy + 16), (cx - 11, cy + 10)])
    bump(Lg, muz, FURW, 2.0, 1.2, 2.5)
    # 额头的虎斑：三道
    for dx in (-5, 0, 5):
        Lg.put(rect(cx + dx, cy - 14, cx + dx, cy - 10 + (dx == 0)), FUR, 0.6)
    # 眼睛闭着：两道往下弯的弧
    for s in (-1, 1):
        ex = cx + s * 10
        for (dx, dy) in [(-3, 0), (-2, 1), (-1, 1), (0, 1), (1, 1), (2, 0)]:
            Lg.flat(rect(ex + dx, cy - 3 + dy, ex + dx, cy - 3 + dy), INK)
    # 鼻子
    Lg.flat(rect(cx - 2, cy + 1, cx + 1, cy + 2), PINKD); Lg.flat(rect(cx - 1, cy + 3, cx, cy + 3), PINKD)
    Lg.flat(rect(cx - 1, cy + 1, cx - 1, cy + 1), PINK)
    # 嘴张着：打呼
    mo = ell(cx - 4, cy + 6, cx + 4, cy + 13)
    Lg.flat(mo, oklch(.34, .07, 10))
    Lg.flat(rect(cx - 2, cy + 11, cx + 1, cy + 12), PINKD)                                  # 舌头
    Lg.flat(rect(cx - 3, cy + 7, cx - 3, cy + 8) | rect(cx + 3, cy + 7, cx + 3, cy + 8), (250, 248, 240))   # 两颗尖牙
    Lg.flat(rect(cx + 5, cy + 12, cx + 5, cy + 16), B.TEAR)                                 # 口水
    # 胡子
    for s in (-1, 1):
        Lg.flat(line([(cx + s * 8, cy + 5), (cx + s * 25, cy + 2)], 1), FURW[3])
        Lg.flat(line([(cx + s * 8, cy + 7), (cx + s * 24, cy + 9)], 1), FURW[3])
    # 单眼的检测镜：推到额头上，歪了
    vis = poly([(cx + 4, cy - 17), (cx + 16, cy - 13), (cx + 15, cy - 7), (cx + 3, cy - 11)])
    Lg.lit(vis, TEAL, .55); Lg.al |= vis
    Lg.flat(line([(cx + 4, cy - 17), (cx + 16, cy - 13)], 1), METAL[3])
    Lg.flat(line([(cx + 16, cy - 13), (cx + 21, cy - 8)], 1), METAL[1])
    return head


def arms(Lg, cx):
    # 左臂（画面左）：弯过来搂着肚子上的宝宝
    arm = blob([(cx - 39, 140), (cx - 30, 134), (cx - 24, 142), (cx - 30, 160), (cx - 22, 170), (cx - 4, 172), (cx - 2, 181), (cx - 26, 184),
                (cx - 42, 172), (cx - 45, 154)])
    bump(Lg, arm, FUR, 2.9, 1.6, 2.6, nz=noise(6, 130) * .3)
    Lg.put(edge(arm, 1, 0) & (XC > cx - 28) & (YC > 150), FUR, 1)
    hand = blob([(cx - 6, 170), (cx + 4, 170), (cx + 8, 176), (cx + 4, 183), (cx - 6, 183)])
    bump(Lg, hand, FURW, 2.0, 1.2, 1.8)
    for x in (cx - 1, cx + 3):
        Lg.put(rect(x, 177, x, 182), FURW, .6)
    # 右臂（画面右）：搭在扶手外面垂下去，手里还捏着奶瓶
    arm2 = blob([(cx + 30, 134), (cx + 40, 138), (cx + 52, 156), (cx + 62, 172), (cx + 66, 190), (cx + 56, 194), (cx + 48, 178), (cx + 34, 162),
                 (cx + 26, 146)])
    bump(Lg, arm2, FUR, 2.5, 1.6, 2.6, nz=noise(6, 131) * .3)
    hand2 = blob([(cx + 55, 189), (cx + 67, 187), (cx + 70, 196), (cx + 64, 203), (cx + 56, 200)])
    bump(Lg, hand2, FURW, 1.9, 1.2, 1.8)


def run():
    back, tiers, row2, row1, main, chairL, guardL, front = (Layer(n) for n in ('back', 'tiers', 'row2', 'row1', 'main', 'chair', 'guard', 'front'))
    draw_wall(back); draw_ceiling(back)
    # 墙上的东西
    score(back, 30, 58)
    gauge(back, 418, 84)
    shh_sign(back, 354, 62)
    bottle_room(back, 596, 62)
    # 呼噜管：从椅子那儿沿墙走一根细铜管，每隔一段垂一只小喇叭，把呼噜送到每排小窝上头
    back.put(rect(0, 132, 452, 133), BRASS, 2.4 + noise(30, 140, 3) * .8); back.put(rect(0, 134, 452, 134), BRASS, 0)
    for x in range(22, 440, 44):
        back.put(rect(x, 134, x, 139), BRASS, 1.5)
        back.put(poly([(x - 3, 143), (x + 4, 143), (x + 1, 139), (x, 139)]), BRASS, 3 - (XC - x) / 4)
        back.put(rect(x - 3, 144, x + 3, 144), BRASS, .6)
    for x in range(64, 452, 90):
        back.put(rect(x, 131, x + 1, 135), METAL, 1)
    back.put(curve([(452, 133), (462, 136), (466, 150), (464, 170), (466, 200)], 2), BRASS, 2.2)
    # 右边的门：软包的门，开着一条缝
    dx0 = 672
    back.put(rect(dx0 - 4, 134, W - 1, FLOOR - 1), WOOD, 1.4 + noise(4, 141, 30) * .4)            # 门框
    back.put(rect(dx0 - 4, 134, W - 1, 136), WOOD, 3.2); back.put(rect(dx0 - 4, 137, dx0 - 3, FLOOR - 1), WOOD, 3)
    door = rect(dx0 + 3, 139, W - 1, FLOOR - 1)
    P2 = 14.
    u, v = (XC + YC) / P2, (XC - YC) / P2
    hg = np.sin(math.pi * (u - np.floor(u))) * np.sin(math.pi * (v - np.floor(v)))
    gy, gx = np.gradient(hg)
    Rd = hue_ramp(350, .045, .34, .66)
    back.put(door, Rd, 2.2 + 16 * (-gx * .62 - gy * .78) + noise(12, 142) * .5)
    slit = rect(dx0, 139, dx0 + 2, FLOOR - 1)
    back.flat(slit, (255, 246, 222)); EMIT[slit] = True
    back.flat(rect(dx0 + 2, 139, dx0 + 2, FLOOR - 1), (238, 214, 170))
    # 门上方的牌子：箭头 + 一枚爪印章（那边是盖章桌）
    sg = rect(dx0 + 6, 118, dx0 + 40, 130)
    back.put(sg, PAPER, 2.3); back.put(rect(dx0 + 6, 130, dx0 + 40, 130), PAPER, 0)
    back.flat(rect(dx0 + 10, 124, dx0 + 20, 124), INK)
    for k in range(3):
        back.flat(rect(dx0 + 20 - k, 124 - k, dx0 + 20 - k, 124 + k), INK)
    px, py = dx0 + 30, 125
    back.flat(rect(px - 2, py, px + 2, py + 2) | rect(px - 3, py - 2, px - 3, py - 1) | rect(px - 1, py - 3, px - 1, py - 2)
              | rect(px + 1, py - 3, px + 1, py - 2) | rect(px + 3, py - 2, px + 3, py - 1), PINKD)
    # 吊着的床铃：一根横杆，底下挂鱼、月亮、毛线球、星星
    def mobile(L, x, y0, items, col=None):
        L.put(rect(x, 10, x, y0), PAPER, 1) if col is None else L.flat(rect(x, 0, x, y0), col)
        bar = rect(x - 26, y0, x + 26, y0 + 1)
        L.put(bar, WOOD, 3) if col is None else L.flat(bar, col)
        for k, (dx, ln, kind) in enumerate(items):
            sx = x + dx
            st = rect(sx, y0 + 2, sx, y0 + ln)
            L.put(st, PAPER, 1) if col is None else L.flat(st, col)
            yy = y0 + ln
            if kind == 'fish':
                m = ell(sx - 5, yy, sx + 4, yy + 5) | poly([(sx + 3, yy + 3), (sx + 8, yy - 1), (sx + 8, yy + 6)])
                R = hue_ramp(205, .06, .50, .84)
            elif kind == 'moon':
                m = disc(sx + .5, yy + 5, 5.2) & ~disc(sx + 3.5, yy + 3.5, 4.6)
                R = hue_ramp(88, .08, .58, .90)
            elif kind == 'yarn':
                m = disc(sx + .5, yy + 4.5, 4.6)
                R = hue_ramp(350, .07, .48, .82)
            else:
                m = poly([(sx, yy), (sx + 2, yy + 3), (sx + 5, yy + 4), (sx + 2, yy + 6), (sx + 3, yy + 9), (sx, yy + 7), (sx - 3, yy + 9), (sx - 2, yy + 6),
                          (sx - 5, yy + 4), (sx - 2, yy + 3)])
                R = hue_ramp(88, .08, .58, .90)
            if col is None:
                L.put(m, R, 3 - (XC - sx + 4) / 5 - (YC - yy) / 6)
                if kind == 'yarn':
                    L.put(m & ((np.round(XC + YC * .6).astype(int)) % 3 == 0), R, 1)
                if kind == 'fish':
                    L.flat(rect(sx - 3, yy + 2, sx - 3, yy + 2), INK)
            else:
                L.flat(m, col)
    mobile(back, 178, 52, [(-24, 14, 'fish'), (-9, 24, 'star'), (8, 12, 'moon'), (23, 20, 'yarn')])

    draw_floor(main)
    draw_tiers(tiers)
    # 三排小窝
    far2, far1 = WALL[1], WALL[1]
    for k, cx in enumerate(range(18, 370, 44)):
        nest(row2, cx, 186, k + 3, fadeto=far2, t=.42, tag=False, lightk=.55)
    for k, cx in enumerate(range(40, 380, 44)):
        nest(row1, cx, 206, k + 6, fadeto=far1, t=.22, tag=False, lightk=.75, awake='peek' if k == 5 else None)
    for k, cx in enumerate([30, 76, 120, 166, 212, 256, 302, 346]):
        nest(main, cx, FLOOR, k, empty=(k == 4))
    lullaby(main, 404, FLOOR)

    # 呼噜椅
    CX = 512
    chair_and_guard(chairL, guardL, CX)
    # 肚子上趴着一个宝宝（最黏人的那个，放不下来）
    spr, b = baby_head(7)
    wr = hue_ramp(b['wrap'], .06, .50, .90)
    bund = blob([(CX - 24, 168), (CX - 18, 160), (CX + 2, 158), (CX + 8, 166), (CX + 6, 178), (CX - 16, 180)])
    bump(guardL, bund, wr, 2.6, 1.4, 2.4)
    guardL.put(curve([(CX - 20, 171), (CX - 8, 166), (CX + 5, 170)], 1) & bund, wr, 1)
    guardL.paste(spr, CX - 23, 142)
    arms(guardL, CX)
    guard_head(guardL, CX + 5, 108)
    # 垂下去的那只手，还捏着一只倒过来的大号奶瓶，滴了一滴在地毯上
    bx = CX + 59
    G = ramp((.62, .03, 220), (.74, .03, 215), (.86, .025, 210), (.94, .015, 205))
    guardL.put(rect(bx, 199, bx + 7, 211), G, 2.6 - (XC - bx) / 8 * 2.0)
    guardL.put(rect(bx, 205, bx + 7, 211), ramp((.80, .02, 80), (.90, .02, 88), (.95, .012, 92)), 2 - (XC - bx) / 8 * 1.8)
    guardL.flat(rect(bx + 1, 200, bx + 1, 203), (252, 252, 250))
    Cp = hue_ramp(350, .07, .50, .80, 3)
    guardL.put(rect(bx - 1, 212, bx + 8, 213), Cp, 1.8 - (XC - bx) / 8 * 1.5)
    guardL.put(rect(bx + 2, 214, bx + 5, 215), BRASS, 3.2 - (XC - bx - 2) / 4 * 1.5)
    guardL.put(rect(bx + 3, 216, bx + 4, 216), BRASS, 2.4)
    guardL.flat(rect(bx + 3, 219, bx + 3, 220), MILK)
    main.flat(rect(bx + 1, 228, bx + 6, 228) | rect(bx + 2, 229, bx + 5, 229), MILK)
    h2 = blob([(CX + 55, 190), (CX + 62, 187), (CX + 69, 190), (CX + 70, 198), (CX + 64, 203), (CX + 56, 201)])
    bump(guardL, h2, FUR, 3.0, 1.3, 1.8)
    for x in (CX + 60, CX + 64):
        guardL.put(rect(x, 196, x, 201), FUR, 1.2)

    # 小茶几和台灯：整间屋唯一一盏像样的灯，灯罩是两只猫耳朵
    tx = 592
    main.put(rect(tx - 12, 198, tx + 12, 200), WOOD, 3.6); main.put(rect(tx - 12, 201, tx + 12, 201), WOOD, 0)
    main.put(rect(tx - 1, 202, tx + 1, 222), WOOD, 2); main.put(rect(tx - 8, 223, tx + 8, 225), WOOD, 1.6)
    main.put(rect(tx - 4, 190, tx - 2, 197), BRASS, 2.2); main.put(rect(tx - 7, 196, tx + 1, 197), BRASS, 1.4)
    shade = poly([(tx - 11, 190), (tx + 5, 190), (tx + 2, 178), (tx - 8, 178)])
    main.flat(shade, (250, 214, 150)); EMIT[shade] = True
    main.flat(shade & (YC < 181), (236, 190, 128)); main.flat(shade & (XC > tx + 1), (236, 190, 128))
    for s, ex in ((-1, tx - 7), (1, tx + 1)):
        e = poly([(ex - 2, 178), (ex + 3, 178), (ex + s, 172)])
        main.flat(e, (236, 190, 128)); EMIT[e] = True
    # 茶几上：一只闹钟，套着袜子
    ck = disc(tx + 7.5, 193.5, 4.2)
    main.put(ck, hue_ramp(195, .06, .46, .82), 2.6 - (XC - tx - 5) / 4 + ((XX.astype(int)) % 3 == 0) * -1)
    main.put(rect(tx + 5, 188, tx + 10, 189), FLEECE, 2.5)

    # ---------- 前景：压暗的剪影
    FG = (30, 22, 40)
    mobile(front, 566, 44, [(-22, 16, 'star'), (-6, 28, 'fish'), (12, 14, 'yarn'), (24, 24, 'moon')], col=FG)
    pile = blob([(-10, 272), (-6, 240), (14, 226), (40, 232), (62, 246), (86, 252), (96, 272)])
    front.flat(pile, FG)
    front.flat(pile & (np.abs(YC - 242 - (XC - 20) * .22) < 1) & (XC > 4) & (XC < 70), (48, 36, 60))
    front.flat(pile & (np.abs(YC - 254 - (XC - 20) * .12) < 1) & (XC > 0) & (XC < 86), (48, 36, 60))
    crate = rect(628, 244, 719, 269)
    front.flat(crate, FG); front.flat(rect(628, 244, 719, 245), (48, 36, 60))
    for k, x in enumerate(range(636, 716, 13)):                             # 奶瓶箱：一排奶嘴的剪影
        front.flat(rect(x, 236 - (k % 2) * 2, x + 6, 244), FG); front.flat(rect(x + 2, 232 - (k % 2) * 2, x + 4, 236), FG)

    layers = [back, tiers, row2, row1, main, chairL, guardL]
    base = kit.stack(layers, (0, 0, 0)).astype(float)
    wallvis = back.al.copy()
    for l in layers[1:]:
        wallvis &= ~l.al
    solid = np.zeros((H, W), bool)
    for l in (chairL, guardL):
        solid |= l.al

    # ================================================================ 过灯
    # 台灯：一圈一圈往外暗
    lx, ly = tx - 3, 186
    d = np.hypot(XC - lx, (YC - ly) * 1.15)
    for r, a in [(170, .10), (128, .12), (94, .14), (64, .16), (40, .18), (22, .20)]:
        LW[d <= r] += a
    # 摇篮曲机上一粒小夜灯
    nl = rect(432, 180, 433, 181)
    base[nl] = BULB; EMIT[nl] = True
    dn = np.hypot(XC - 432, YC - 181)
    for r, a_ in [(34, .10), (22, .12), (11, .14)]:
        LW[(dn <= r) & (XC < 448)] += a_
    # 她和椅子挡住了灯：墙上一个很大的、长着耳朵的影子
    sh = ndi.shift(solid.astype(float), (-10, -58), order=0) > .5
    sh = grow(sh, 3) & (XC < CX - 30)
    LW[sh & wallvis] *= .25
    # 她和椅子：不吃一圈一圈的地灯，只在朝灯的那一侧勾一道暖边
    LW[solid] = .30
    for l in (chairL, guardL):
        m = l.al
        LW[m & ~ndi.shift(m.astype(float), (0, -7), order=0).astype(bool)] = .44
        LW[m & ~ndi.shift(m.astype(float), (1, -3), order=0).astype(bool)] = .62
    far = chairL.al & ~guardL.al & (XC < CX - 36)
    LW[far] = np.minimum(LW[far], .22)
    # 架子、牌子在墙上的硬影
    for l, (ox, oy) in [(None, (0, 0))]:
        pass
    # 门缝的光：地上一道越走越宽的楔子，照到最近的东西上
    wedge = poly([(672, FLOOR), (675, FLOOR), (560, H - 12), (470, H - 12)]) | poly([(672, FLOOR), (675, FLOOR), (640, H - 1), (520, H - 1)])
    wedge &= (YC >= FLOOR)
    LC[wedge] += .55
    LC[wedge & (XC > 610)] += .25
    LC[rect(662, 139, 671, FLOOR - 1)] += .35
    LC[rect(650, 139, 661, FLOOR - 1) & wallvis] += .15

    amb = np.array([.34, .30, .44])
    warm = np.array([1.12, .84, .52])
    cold = np.array([1.0, .96, .86])
    teal = np.array([.35, .95, 1.0])
    I = np.round(np.clip(LW, 0, 1.2) * 12) / 12
    C = np.round(np.clip(LC, 0, 1) * 8) / 8
    T = np.round(np.clip(LT, 0, 1) * 6) / 6
    lit = base * (amb + I[..., None] * warm + C[..., None] * cold + T[..., None] * teal)
    lit = np.clip(lit, 0, 255)
    out = np.where(EMIT[..., None], base, lit).round().astype(np.uint8)
    full = out.copy()
    full[front.al] = front.a[front.al]

    os.makedirs(OUT, exist_ok=True); os.makedirs(os.path.join(OUT, '_preview'), exist_ok=True)
    Image.fromarray(out).save(os.path.join(OUT, '哄睡厅_不带前景.png'))
    Image.fromarray(full).save(os.path.join(OUT, '哄睡厅.png'))
    big(full, 2).save(os.path.join(OUT, '_preview', '哄睡厅_2倍.png'))
    big(full[:, 0:480], 3).save(os.path.join(OUT, '_preview', '镜头_一排排小窝_3倍.png'))
    big(full[:, 240:720], 3).save(os.path.join(OUT, '_preview', '镜头_呼噜椅_3倍.png'))
    Image.fromarray(base.astype(np.uint8)).save('/tmp/hs_base.png')
    return full


if __name__ == '__main__':
    run()
