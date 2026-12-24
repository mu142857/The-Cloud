#!/usr/bin/env python3
"""陶瓦镇「槐树下」晌午的八个人和一头牛 → art/characters/sand_<名字>/。以后改他们只改这一个文件。

zhengyi 蒸姨、dakeng 大坑、erkeng 二坑、manyi 满姨、yange 檐哥、dunzi 墩子、piaojie 漂姐、zhiyuan 小职员、niu 牛。
后来补的三个：diansao 店嫂（车马店）、bianshu 鞭叔（赶牛车）、jiaoshu 焦叔（守窑，豆子的爹）。
画布、明暗、手脚、出图都借 sand_folk_art.py（前六个人）的，那边一个字没改，所以画风和格式一样。

家具不画在人身上，由场景摆：凳面离地 SEAT 格，桌面约 16 格。绳子、水桶、转盘这类跟着动作走的画在图里。
姿势写在「脚底坐标」里：x 往前（右），h 离地多高。一律 100ms 一帧，图里朝右，正侧面。

用法（在 云/ 下）：
  "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" tools/sand_town_folk_art.py [名字 ...]
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sand_folk_art as A  # noqa: E402
from sand_folk_art import Cel, folds, hand, ik, keys, near, ramp, rot, smooth, step  # noqa: E402

SEAT = 10
A.MATS.update({
    "peach":  ramp(.56, .82, .056, 32, 62),       # 蒸姨的衣裳：浅杏
    "apron":  ramp(.62, .91, .024, 40, 86),       # 围裙、餐巾、碗：米白
    "coral":  ramp(.50, .74, .074, 22, 44),       # 满姨：陶土粉
    "rust":   ramp(.48, .70, .076, 28, 50),       # 大坑的褂子
    "ochre":  ramp(.52, .77, .070, 62, 82),       # 二坑的褂子
    "sand":   ramp(.52, .80, .046, 58, 82),       # 檐哥
    "wheat":  ramp(.55, .83, .056, 72, 94),       # 墩子
    "mauve":  ramp(.52, .79, .042, 345, 385),     # 漂姐：洗旧的藕粉
    "grey":   ramp(.50, .78, .012, 40, 80),       # 小职员的外套：干净的灰
    "teal":   ramp(.42, .66, .070, 205, 188),     # 只有小职员有
    "tile":   ramp(.42, .64, .088, 24, 42),       # 瓦
    "slacks": ramp(.40, .57, .030, 30, 62),       # 居民的裤子：比看守的浅、暖
    "noodle": ramp(.72, .92, .062, 72, 94),
    "water":  ramp(.64, .87, .020, 250, 220),
    "ox":     ramp(.34, .56, .036, 30, 56),
    "horn":   ramp(.55, .84, .030, 50, 86),
    "mud":    ramp(.36, .50, .050, 28, 40),
    "brown":  ramp(.37, .54, .050, 30, 55),       # 浅一点的棕头发
    "honey":  ramp(.52, .79, .074, 66, 86),       # 店嫂的大裙子：蜜色
    "auburn": ramp(.35, .56, .062, 22, 44),       # 店嫂的头发
    "hay":    ramp(.50, .82, .078, 74, 98),
    "fleece": ramp(.58, .86, .030, 62, 88),       # 鞭叔的羊皮坎肩
})
A.NAMES[:] = list(A.MATS)
A.MID.clear()
A.MID.update({n: i + 1 for i, n in enumerate(A.NAMES)})
MID = A.MID
SIZE = {"niu": (100, 68, 50, 63), "bianshu": (100, 68, 42, 63)}      # 别人都是 80×68，脚底 (36,63)


def canvas(name):
    A.W, A.H, A.FX, A.FY = SIZE.get(name, (80, 68, 36, 63))
    yy, xx = np.mgrid[0:A.H * A.S, 0:A.W * A.S]
    Cel.yy, Cel.xx = yy, xx
    Cel.X = (xx + .5) / A.S - A.FX - .5
    Cel.Y = A.FY + 1 - (yy + .5) / A.S


# ===================================================================== 公用
def limb(c, a, b, l, w, mat, near_, side, bare=None, k=1.0):
    """胳膊或腿的两节；bare = 从哪儿开始露肉（0~1）"""
    e, z = ik(a, b, l, l, side)
    m = (lambda s, t: np.where(t > bare, MID["skin"], MID[mat])) if bare is not None else mat
    dim = .04 if near_ else -.24
    c.ribbon([a, e, z], lambda t: w - .35 * w * t, lambda t: w - .35 * w * t, m, dim,
             lambda s, t: np.where(np.abs(t - (bare or 2)) < .03, .14, 0))
    return e, z


def arm(c, sh, spec, mat, near_, side=-1, l=7.5, w=2.5, k=.9, bare=.52, over=True):
    """spec = (手 x, 手 h, 手的朝向, 手型)。袖子挽到肘"""
    e, z = ik(sh, spec[:2], l, l, side)
    dim = .04 if near_ else -.24
    if over:
        hand(c, z, spec[2], spec[3], dim, k)
    limb(c, sh, spec[:2], l, w, mat, near_, side, bare)
    if not over:
        hand(c, z, spec[2], spec[3], dim, k)
    return z


def leg(c, hip, foot, mat, near_, l=8.0, w=2.8, shoe="wood", side=1, bare=None):
    """foot = (x, 离地, 仰角)。布鞋或光脚，比看守的靴子小"""
    P = rot((foot[0], foot[1]), foot[2])
    ank = P(0, 2.4)
    kn, z = ik(hip, ank, l, l, side)
    m = (lambda s, t: np.where(t > bare, MID["skin"], MID[mat])) if bare is not None else mat
    dim = 0 if near_ else -.24
    c.ribbon([hip, kn, z], lambda t: w - .36 * w * t, lambda t: w - .36 * w * t, m, dim)
    P = rot((z[0], z[1] - 2.4), foot[2])
    d = 0 if near_ else 1
    c.poly([P(-2.3, 3), P(1.9, 3), P(4.6, 1.7), P(5.4, .6), P(5.4, 0), P(-2.6, 0)], shoe, lambda x, y: np.where(x - z[0] < -.6, 3, 2) - d)


def bowl(c, x, h, noodles=True):
    x, h = near(x), near(h)
    if noodles:
        c.ell(x, h + 2.6, 3.8, 1.6, "noodle", .1)
    c.poly([(x - 4.5, h + 3), (x + 4.5, h + 3), (x + 2.6, h - 1), (x - 2.6, h - 1)], "apron", lambda X, Y: np.where(X < x - 1.4, 3, np.where(X > x + 2, 1, 2)))
    c.poly([(x - 4.5, h + 3), (x + 4.5, h + 3), (x + 4.5, h + 2), (x - 4.5, h + 2)], "rust", 2)


def thread(c, pts, mat="noodle", w=.55, bias=.1):
    c.ribbon(pts, w, w, mat, bias)


def cord(c, pts, mat="straw", tone=1, w=.6):
    """绳子：从头到尾一个颜色，一格粗，不断开"""
    p = A.spline(pts, 400)
    j = np.floor((A.FX + .5 + p[:, 0]) * A.S).astype(int)
    i = np.floor((A.FY + 1 - p[:, 1]) * A.S).astype(int)
    r = int(w * A.S)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            a, b = i + dy, j + dx
            ok = (a >= 0) & (a < A.H * A.S) & (b >= 0) & (b < A.W * A.S)
            c.m[a[ok], b[ok]], c.t[a[ok], b[ok]] = MID[mat], tone


def sticks(c, x0, h0, x1, h1):
    """筷子：一根连着的细线，两头各露一点"""
    c.ribbon([(x0, h0), ((x0 + x1) / 2, (h0 + h1) / 2), (x1, h1)], .66, .66, "tile", -.1)


# ===================================================================== 蒸姨：胖，头巾在头顶扎成一个包子
Z_HEAD = [
    "......EDC.......",
    ".....FEEDC......",
    ".....EEDDC......",
    "....DEDDCC......",
    "...FFEEDDDCC....",
    "..FFEEEDDDDCC...",
    ".FFEEEDDDDDCCC..",
    ".EEEDDDCCCCcccb.",
    ".DDCxcddddddcc..",
    "..xxcddddddOoc..",
    "..bccdddcddOocd.",
    ".bccdeeddccdddde",
    ".bcddeeeddccddd.",
    ".bccdeeddddbbc..",
    "..bccdddddddcc..",
    "..ccbccccccbb...",
    "..cddcbbbbcb....",
    "...ccddddcb.....",
]
Z_HEAD_UP = Z_HEAD[:9] + ["..xxcddddddcc...", "..bccdddcaaaacd."] + Z_HEAD[11:]          # 眯着眼
ZHENG = dict(hip=(0, 14), chest=(-.5, 28.5), head=(2.5, 32), shut=False, nhand=(13, 26, 20, "fist"), fhand=(-1, 0, 0, None), tool=(0, 0), noodle=0, lift=0)


def noodles_on(c, x, h, n, sway=0.0):
    """笊篱里捞着一把面，n = 垂下来多长"""
    c.ell(x, h, 5.0, 2.6, "noodle", .1)
    if n > 1:
        c.ribbon([(x, h), (x + sway * .5, h - n * .5), (x + sway, h - n)], lambda t: 4.0 - 1.2 * t, lambda t: 4.0 - 1.4 * t, "noodle", .05,
                 lambda s, t: np.where(np.abs(np.abs(s) - .42) < .13, -.26, 0), lambda s, t: t < .86 + .14 * np.sin(s * 5 + 1.3))
    c.ribbon([(x - 5.4, h), (x, h - 2.8), (x + 5.4, h)], lambda t: .9, lambda t: .9, "straw", 0)


def zhengyi(**kw):
    p = {**ZHENG, **kw}
    c = Cel()
    hip, ch, hd = p["hip"], p["chest"], p["head"]
    if p["fhand"][3]:
        arm(c, (ch[0] + 4, ch[1] - 3.5), p["fhand"], "peach", False, -1, 7.4, 3.0, 1.0)
    leg(c, (hip[0] - 3, hip[1] - 3), (-3.4, 0, 0), "slacks", False, 5.6, 3.4)
    leg(c, (hip[0] + 2, hip[1] - 3), (2.6, 0, 0), "slacks", True, 5.6, 3.6)

    def mat(s, t):
        m = np.full(s.shape, MID["peach"])
        m[(s > .12 - .2 * np.sin(t * 3)) & (t > .22)] = MID["apron"]
        m[(np.abs(t - .60) < .035) & (s < .2)] = MID["apron"]                     # 围裙带子
        return m
    c.ribbon([ch, ((ch[0] + hip[0]) / 2 + .6, (ch[1] + hip[1]) / 2), (hip[0], hip[1] - 7)],
             lambda t: 5.4 + 5.0 * math.sin(min(1, t * 1.25) * 1.6), lambda t: 5.6 + 6.0 * math.sin(min(1, t * 1.2) * 1.7), mat, 0,
             folds([(.55, .62, .55, .12), (-.4, -.5, .7, .1)]))
    k = keys(cloth="coral", hair="brown")
    c.rows(Z_HEAD_UP if p["shut"] else Z_HEAD, hd[0] - 7, hd[1] + 12, k)
    n = p["nhand"]
    tx, th = p["tool"]
    if tx:
        c.pole(n[0], n[1], tx - 4.5, th + .5)
        if p["noodle"]:
            noodles_on(c, tx, th, p["noodle"], p["lift"])
        else:
            c.ell(tx, th, 5.0, 2.8, "wood", -.1, 0, None, lambda u, v: v < .1)
            c.ribbon([(tx - 5.4, th), (tx, th - 2.8), (tx + 5.4, th)], .9, .9, "straw", 0)
    arm(c, (ch[0] - 1.5, ch[1] - 4), n, "peach", True, -1, 7.6, 3.4, 1.05)
    return c.down(), None


# ===================================================================== 双胞胎：粗脖子、板寸，坐着埋头吃面。大坑扎布条、二坑翘一撮毛
T_HEAD = [
    "...............",
    "....zyyxx......",
    "..zyyyxxxxw....",
    "..yyyxxxxwwc...",
    ".zyyxxxwcccc...",
    ".yyxxwccccOoc..",
    ".xxdeccvccOoc..",
    ".xwcedcccccddd.",
    ".cccddddccdddd.",
    "..cccddddcbbc..",
    "..bccdddddcc...",
    "...bbccccbb....",
]
T_CHEW = T_HEAD[:5] + [".yyxxwccccccc..", ".xxdeccvbaabc..", ".xwceddddccddd.", ".ccddeeddcdddd.", "..cddeeddccbc..", "..bcddddddcc...", "...bbccccbb...."]     # 闭眼，腮帮子鼓着


def twin_head(rows, who):
    r = [list(x) for x in rows]
    if who == "da":                                     # 一条布带子，后脑勺打个结
        for x, ch in zip(range(1, 12), "FFEEEDDDCCB"):
            r[3][x] = ch
        for x, ch in zip(range(1, 12), "EEEDDDDCCBB"):
            r[4][x] = ch
        r[5][0], r[4][0], r[6][0] = "E", "E", "D"
    else:
        r[0][4:6] = ["z", "y"]
        r[1][2:4] = ["z", "."]
        r[0][3] = "z"
    return ["".join(x) for x in r]


TWIN = dict(chest=(4, 25.5), head=(9, 28), chew=False, nhand=(16.5, 25, 60, "fist"), fhand=(14, 19.5, 0, "flat"), bowl=(17, 21), stick=(18, 23), up=0)


def twin(who, **kw):
    p = {**TWIN, **kw}
    c = Cel()
    cloth = "rust" if who == "da" else "ochre"
    ch, hd, hip = p["chest"], p["head"], (-3, SEAT + 4.0)
    leg(c, (hip[0] + 2, hip[1]), (11.5, 0, 0), "slacks", False, 8.2, 3.2)
    main = p["nhand"] if who == "da" else p["fhand"]    # 拿筷子的手：二坑是左撇子，用里侧那只，挑面时不挡脸
    arm(c, (ch[0] + 2.5, ch[1] - 3.5), p["fhand"], "skin", False, -1, 8.2, 2.9, 1.0, None)
    c.ribbon([ch, ((ch[0] + hip[0]) / 2 - 2.4, (ch[1] + hip[1]) / 2 + 1), (hip[0], hip[1] - 4)], lambda t: 4.6 + 2.4 * math.sin(t * 2.4), lambda t: 4.8 + 1.4 * math.sin(t * 2.6), cloth, 0,
             folds([(.0, .3, .45, .14)]), lambda s, t: t < .985)
    leg(c, (hip[0] + 1, hip[1] - .4), (7.0, 0, 0), "slacks", True, 8.4, 3.6)
    c.ribbon([(hd[0] - 2.5, hd[1] + 2), (ch[0] + .5, ch[1] - 1.5)], 3.6, 3.6, "skin", -.05)          # 粗脖子
    if p["bowl"]:
        bowl(c, *p["bowl"])
    c.rows(twin_head(T_CHEW if p["chew"] else T_HEAD, who), hd[0] - 7, hd[1] + 9, keys(hair="brown", cloth="apron"))
    if p["up"]:                                         # 从碗里挑起来的面
        sx, sh = p["stick"]
        for q in (-1.3, .1, 1.5):
            thread(c, [(sx + q, sh), (sx + q * .8, sh - p["up"] / 2), (sx + q * .6, sh - p["up"])], w=.62)
    if p["stick"]:
        sticks(c, main[0] - 1, main[1] + 1, *p["stick"])
    arm(c, (ch[0] - 1.8, ch[1] - 3.4), p["nhand"], "skin", True, -1, 8.4, 3.3, 1.0, None)
    return c.down(), None


# ===================================================================== 满姨：像晾着的衣裳一样趴在长凳上，辫子垂下来
M_HEAD = [
    "...zyyxx.......",
    "..zyyyyxxx.....",
    ".zyyyyxxxxx....",
    ".yyyyxxxxwcb...",
    ".yyyxxwccccc...",
    ".xyxxwcccOoc...",
    ".xxxwdcccOocc..",
    "..xwcddccdddde.",
    "...wccddddddd..",
    "....bccdddbc...",
    ".....bccccc....",
    "......bbbb.....",
]
M_SLEEP = M_HEAD[:5] + [".xyxxwccccccc..", ".xxxwdcaaaccd..", "..xwcddddddddde", "...wccdeddddd..", "....bccdddbbc..", ".....bccccc....", "......bbbb....."]
MAN = dict(pose="sleep", breath=0, head=(15, 12), braid=0.0, dangle=(8.5, 5.4, 270), foot=0.0, shut=True,
           lean=0, pot=8, wide=4.0, nhand=(15, 17), fhand=(20, 17), chest=(2, 26))


def braid(c, pts, w=2.0):
    c.ribbon(pts, lambda t: w * (1 - .35 * t), lambda t: w * (1 - .35 * t), "dark", .1, lambda s, t: np.where((t * 6) % 1 < .3, -.28, .04))
    x, h = pts[-1]
    c.ell(x, h, 1.5, 1.2, "coral", 0)


def manyi(**kw):
    p = {**MAN, **kw}
    c = Cel()
    hd = p["head"]
    if p["pose"] == "sleep":
        b = p["breath"]
        T = SEAT + 4.4
        arm(c, (8, T - .5), (15, SEAT + 1.2, 0, "flat"), "coral", False, -1, 6.4, 2.4, .9)           # 垫在脸底下的那只
        for near_, x, h in ((False, -26.5, 1.2), (True, -24.5, 0)):                                    # 两条腿摊在凳面上，脚尖搭在凳子头
            c.ribbon([(-9, T), (-17, T - .8 + h), (x, SEAT + 2.6 + h)], lambda t: 3.6 - 1.7 * t, lambda t: 3.6 - 1.7 * t, "slacks", 0 if near_ else -.24)
            q = SEAT + h + p["foot"]
            c.poly([(x + 1, q + 4.4), (x + 1, q + .6), (x - 2.2, q - .6), (x - 4.6, q - .8), (x - 4.8, q + .6), (x - 2.6, q + 4.0)], "wood", 3 if near_ else 1)
        c.ribbon([(10, T - .4), (0, T + .6 + b * .6), (-11.5, T + .8)], lambda t: 3.6 + 1.1 * math.sin(t * 3.1) + b * .8 * (t < .6), lambda t: 5.8, "coral", 0,
                 lambda s, t: np.where(np.abs(t - .55) < .035, -.2, 0))
        c.m[Cel.Y < SEAT] = 0                           # 身子贴着凳面
        c.rows(M_SLEEP, hd[0] - 6, hd[1] + 9, keys(hair="dark"))
        braid(c, [(hd[0] - 4, hd[1] + 3), (hd[0] - 1.6 + p["braid"] * .3, hd[1] - 4), (hd[0] - 1.2 + p["braid"], hd[1] - 10)])
        dx, dh, da = p["dangle"]
        arm(c, (6.5, T + .4), (dx, dh, da, "flat"), "coral", True, -1, 6.6, 2.7, .95)
        return c.down(), None
    # 拉坯：坐在矮凳上，两只手捧着转盘上的泥
    ch, hip = p["chest"], (-3, SEAT + 4)
    leg(c, (hip[0] + 2, hip[1]), (9, 0, 0), "slacks", False, 8.0, 3.0)
    wx, wh = 20, 12
    c.ribbon([(wx, wh - 1.5), (wx, 5), (wx, 0)], lambda t: 2.4 + 2 * t, lambda t: 2.4 + 2 * t, "wood", -.05)
    c.ribbon([(wx, wh + .6), (wx, wh - 1.6)], 9, 9, "wood", .12)
    fx, fh = p["fhand"]
    arm(c, (ch[0] + 2.4, ch[1] - 4), (fx + 1, fh, 120, "flat"), "coral", False, -1, 8.6, 2.3, .9)
    n, w = p["pot"], p["wide"]
    c.ribbon([(wx, wh + .4 + n), (wx, wh + .4 + n * .45), (wx, wh + .3)], lambda t: w * (.72 + .38 * math.sin(t * 2.9 + .1)), lambda t: w * (.72 + .38 * math.sin(t * 2.9 + .1)), "mud", .2,
             lambda s, t: np.where(np.abs((t * n / 3.2) % 1 - .5) < .13, .16, 0))
    c.ribbon([ch, ((ch[0] + hip[0]) / 2 - 1.6, (ch[1] + hip[1]) / 2 + .8), (hip[0], hip[1] - 4)], lambda t: 3.2 + 2.6 * math.sin(t * 1.9), lambda t: 3.6 + 1.6 * t, "coral", 0, folds([(.1, .3, .5, .13)]))
    leg(c, (hip[0] + 1, hip[1] - .3), (5, 0, 0), "slacks", True, 8.2, 3.2)
    c.ribbon([(hd[0] - 1, hd[1]), (ch[0] + .4, ch[1] - 1)], 2.3, 2.3, "skin", -.05)
    braid(c, [(hd[0] - 5, hd[1] + 2), (hd[0] - 8 + p["braid"] * .4, hd[1] - 5), (hd[0] - 9.4 + p["braid"], hd[1] - 13)])
    c.rows(M_SLEEP if p["shut"] else M_HEAD, hd[0] - 6, hd[1] + 9, keys(hair="dark"))
    arm(c, (ch[0] - 1, ch[1] - 3.4), (*p["nhand"], 10, "flat"), "coral", True, -1, 8.6, 2.5, .95)
    return c.down(), None


# ===================================================================== 檐哥：瘦长，仰在屋脊上跷着腿，拿一片瓦盖脸
Y_HEAD = [                                              # 仰着：脸朝天，后脑勺枕在手上；鼻子被瓦挡住
    "....ccdd.......",
    "..Bccddddcc....",
    ".CDccdddddcc...",
    "CDDwccddddddc..",
    "DDCwwcdedddcc..",
    "CCBxwwccccccb..",
    ".BBxxxwccbbb...",
    "..xxxxwwbb.....",
]
Y_SIDE = [                                              # 侧躺：脸朝镜头这边，闭着眼
    "...DDEFF.......",
    "..CDDEEFEw.....",
    ".BCDDDEExxw....",
    ".BCCDDwwcccc...",
    "..CCxwcdddcdd..",
    "..xxwcddaaadde.",
    "...xwccdddddd..",
    "...wwccddcdbc..",
    ".....bccccc....",
]
YAN = dict(pose="back", breath=0, toe=0.0, tile=(-16, 10.0, 4), knee=0, elbow=0)


def tile(c, x, h, ang, l=8.2):
    P = rot((x, h), ang)
    c.ribbon([P(-l, -1.3), P(-l * .45, .5), P(l * .45, .5), P(l, -1.3)], 1.7, 1.7, "tile", .05, lambda s, t: np.where(s < -.1, .16, -.1) + np.where((t < .07) | (t > .93), -.12, 0))


def yange(**kw):
    p = {**YAN, **kw}
    c = Cel()
    b = p["breath"]
    if p["pose"] == "back":
        arm(c, (-9, 3.8), (-17, 2.4, 180, "flat"), "sand", False, 1, 4.4, 2.0, .85)
        leg(c, (4, 3.4), (14.5, 0, 0), "slacks", False, 9.6, 2.4)
        c.ribbon([(-11, 4.0), (-3, 4.2 + b * .5), (6, 3.6)], lambda t: 4.6, lambda t: 3.0 + b * .8 * math.sin(t * 3.1), "sand", 0,
                 lambda s, t: np.where(np.abs(t - .86) < .05, -.22, 0))
        c.rows(Y_HEAD, -24, 9, keys(hair="brown", cloth="rust"))
        tile(c, *p["tile"])
        # 上面那条腿：膝盖撑起来，小腿横在另一只膝盖上，脚尖晃
        kn = (11.4, 14.2 + p["knee"])
        an = (20.2, 12.6 + p["knee"] + p["toe"] * .5)
        c.ribbon([(5, 4.0), kn, an], lambda t: 2.7 - .8 * t, lambda t: 2.7 - .8 * t, "slacks", 0)
        P = rot(an, 62 + p["toe"] * 9)
        c.poly([P(-2.0, 1.2), P(1.8, 1.4), P(5.4, .4), P(5.6, -1.2), P(-2.4, -1.6)], "wood", 3)
        arm(c, (-9.5, 4.6), (-18, 2.8, 180, "flat"), "sand", True, 1, 4.4 + p["elbow"], 2.0, .85, .52, False)
        return c.down(), None
    # 侧过来：背弓着、腿蜷着，瓦垫在脸底下
    leg(c, (3, 3.0), (3.5, 0, 0), "slacks", False, 8.0, 2.5, "wood", 1)
    tile(c, *p["tile"])
    c.ribbon([(-10, 5.0), (-4, 5.6 + b * .5), (4, 5.0)], lambda t: 4.2, lambda t: 4.0 + b * .7 * math.sin(t * 3.1), "sand", 0, lambda s, t: np.where(np.abs(t - .88) < .05, -.22, 0))
    c.ribbon([(3.6, 5.0), (14, 4.4 + p["knee"]), (6.5, 1.8)], lambda t: 3.4 - 1.2 * t, lambda t: 3.2 - 1.2 * t, "slacks", 0)
    c.poly([(3.0, 3.2), (7, 3.2), (7, 0), (1.2, 0), (1.2, 1.2)], "wood", 2)
    c.rows(Y_SIDE, -24, 12, keys(hair="brown", cloth="rust"))
    arm(c, (-8.5, 5.4), (-13.5, 2.6, 170, "flat"), "sand", True, -1, 2.9, 2.0, .85)
    return c.down(), None


# ===================================================================== 墩子：又矮又方，光脚，瓢不离手
U_HEAD = [
    ".....ddddc.....",
    "...deeedddcc...",
    "..deeeddddccc..",
    "..deedddddcccc.",
    ".dedddcwwwwwwc.",
    ".edcycccccOocc.",
    ".ddcyddcccOocd.",
    "..cyycddccdddde",
    "..xyyycdcccddd.",
    "..xxyyyyyxxxxc.",
    "...xxyyyyxxxx..",
    "....xxxyyxxx...",
    "......xxxx.....",
]
DUN = dict(hip=(0, 11), chest=(0, 22), head=(2, 24), nhand=(12, 16, 0, "fist"), fhand=(-1, 0, 0, None), ladle=25, full=False, arc=None, dip=False, nfoot=(3.6, 0, 0), ffoot=(-4.4, 0, 0), wipe=None)


def ladle(c, x, h, ang, full):
    P = rot((x, h), ang)
    c.ribbon([P(-2, 0), P(2, .3), P(5.5, .2)], 1.1, 1.1, "straw", 0)
    q = P(9.4, .4)
    c.ell(*q, 4.9, 4.4, "straw", .16, ang, None, lambda u, v: v < .32)              # 半个葫芦，口朝上
    m = P(9.4, 1.7)
    c.ell(*m, 4.4, 1.3, "water" if full else "wood", .2 if full else -.3, ang)


def bucket(c, x, w=6.0, hh=9):
    c.ribbon([(x, hh), (x, 0)], lambda t: w - 1.0 * t, lambda t: w - 1.0 * t, "wood", .12, lambda s, t: np.where(np.abs(t - .3) < .06, -.2, 0) + np.where(np.abs(t - .78) < .06, -.2, 0))
    c.ell(x, hh, w - .6, 1.0, "water", .1)


def dunzi(**kw):
    p = {**DUN, **kw}
    c = Cel()
    hip, ch, hd = p["hip"], p["chest"], p["head"]
    if p["fhand"][3]:
        arm(c, (ch[0] + 4, ch[1] - 4), p["fhand"], "wheat", False, -1, 6.0, 3.0, 1.05, .35)
    leg(c, (hip[0] - 3, hip[1]), p["ffoot"], "slacks", False, 5.2, 3.8, "skin", 1, .55)
    leg(c, (hip[0] + 2.6, hip[1]), p["nfoot"], "slacks", True, 5.2, 4.0, "skin", 1, .55)

    def mat(s, t):
        m = np.full(s.shape, MID["wheat"])
        m[(s > .42 + .15 * t) & (t < .9)] = MID["skin"]                           # 敞着怀，露肚皮
        m[t > .90] = MID["rust"]                                                  # 裤腰带
        return m
    c.ribbon([ch, ((ch[0] + hip[0]) / 2, (ch[1] + hip[1]) / 2), (hip[0], hip[1] - 1.5)], lambda t: 8.0 + 1.0 * math.sin(t * 3.1), lambda t: 7.8 + 2.4 * math.sin(t * 2.5), mat, 0, folds([(-.3, -.35, .4, .12)]))
    c.rows(U_HEAD, hd[0] - 7, hd[1] + 10, keys(hair="brown"))
    if not p["dip"]:
        bucket(c, 17)
    if p["arc"]:
        for pts, w in p["arc"]:
            if len(pts) == 1:
                x, h = pts[0]                           # 水珠：2 格宽，w > 1.15 的高一格
                for i in range(2):
                    for q in range(3 if w > 1.15 else 2):
                        c.cell(A.FX + near(x) + i, A.FY - near(h) + q, "water", 3 if q < 2 and i == 0 else 2)
            else:
                c.ribbon(pts, lambda t, w=w: w * math.sin(.35 + 2.5 * t), lambda t, w=w: w * math.sin(.35 + 2.5 * t), "water", .15)
    n = p["nhand"]
    if p["ladle"] is not None:
        ladle(c, n[0], n[1], p["ladle"], p["full"])
    if p["dip"]:                                        # 瓢在桶里，桶盖在前面
        bucket(c, 17)
    arm(c, (ch[0] - 2.5, ch[1] - 3.5), n, "wheat", True, -1, 6.4, 3.4, 1.1, .35)
    return c.down(), None


# ===================================================================== 漂姐：最高，长裙，头发高高盘着，两手倒绳子
J_HEAD = [
    "..zyyx.........",
    ".zyyyxx........",
    ".yyyyxxx.......",
    ".yyxxxFFEDC....",
    "..xxFFEEDDCC...",
    "...FEEDDDCCcb..",
    "...yxxwwccccc..",
    "...yxwcccccOo..",
    "....wdccccdOoc.",
    "....wccdeccdde.",
    ".....ccdddcddd.",
    ".....bccdddbc..",
    "......bcccc....",
]
ROPE = 12                                               # 绳子在脚底前面几格，一直通到画面顶上；场景里的辘轳对准它
PIAO = dict(hip=(0, 25), chest=(-1, 40), head=(2, 41.5), nhand=(ROPE, 36, 60, "fist"), fhand=(ROPE, 46, 60, "fist"), flare=0.0, slack=0.0, nfoot=(4, 0, 0), ffoot=(-4.5, 0, 0), mark=0)


def piaojie(**kw):
    p = {**PIAO, **kw}
    c = Cel()
    hip, ch, hd = p["hip"], p["chest"], p["head"]
    leg(c, (hip[0] - 1, 12), p["ffoot"], "skin", False, 6, 1.9)
    leg(c, (hip[0] + 2, 12), p["nfoot"], "skin", True, 6, 2.0)
    lo = p.get("lo", min(p["nhand"][1], p["fhand"][1]))
    # 绳子：上半截绷直，手底下那截松松垂到地上盘着
    c.ell(ROPE + 5, 1.6, 6.0, 1.9, "straw", -.1)
    c.ell(ROPE + 5, 2.2, 3.2, .8, "wood", -.3)
    cord(c, [(ROPE + .5, lo), (ROPE + 5.2 + p["slack"], lo * .62), (ROPE + 1.4 + p["slack"] * .6, lo * .28), (ROPE + 2.5, 1.6)])
    cord(c, [(ROPE + .5, 64), (ROPE + .5, (64 + lo) / 2), (ROPE + .5, lo)])
    arm(c, (ch[0] + 2.6, ch[1] - 3.2), p["fhand"], "mauve", False, -1, 8.6, 2.4, .95)

    def mat(s, t):
        m = np.full(s.shape, MID["mauve"])
        m[np.abs(t - .335) < .035] = MID["apron"]                                 # 腰带
        return m
    c.ribbon([ch, ((ch[0] + hip[0]) / 2, (ch[1] + hip[1]) / 2), hip, (hip[0] - .5 + p["flare"] * .5, 14), (hip[0] - 1 + p["flare"], 5)],
             lambda t: (5.0 - 1.4 * math.sin(min(1, t / .5) * 3.1) if t < .5 else 5.0 + (t - .5) * 8), lambda t: (5.2 - 1.2 * math.sin(min(1, t / .5) * 3.1) if t < .5 else 5.2 + (t - .5) * 6), mat, 0,
             folds([(-.2, -.45, .42, .16), (.35, .5, .45, .14)]), lambda s, t: t < .97 + .03 * np.sin(s * 5))
    c.ribbon([(hd[0] - .6, hd[1] + 1), (ch[0] + .2, ch[1] - 1.5)], 2.5, 2.5, "skin", -.05)
    c.rows(J_HEAD, hd[0] - 7, hd[1] + 11, keys(hair="dark", cloth="apron"))
    arm(c, (ch[0] - 1.6, ch[1] - 3.2), p["nhand"], "mauve", True, -1, 8.8, 2.7, 1.0)
    return c.down(), None


# ===================================================================== 小职员：细长一条，坐得笔直，领口塞着餐巾
R_HEAD = [
    "....4433.......",
    "...443332......",
    "...433322......",
    "...EDDCCB......",
    "444333322221...",
    "...xxccccc.....",
    "...xwccccOo....",
    "...xdccccOocd..",
    "...wcddccccdde.",
    "....ccdddcbb...",
    "....bccddcc....",
    ".....bccb......",
]
R_LOW = R_HEAD[:6] + ["...xwccccccc...", "...xdcccaaacd.."] + R_HEAD[8:]             # 垂着眼
CLERK = dict(chest=(-1, 28), head=(1, 31.4), low=False, nhand=(9.5, 25.5, 60, "fist"), fhand=(9.5, 20.5, 0, "flat"), bowl=(13, 22), stick=(14, 25.5), up=0)


def zhiyuan(**kw):
    p = {**CLERK, **kw}
    c = Cel()
    ch, hd, hip = p["chest"], p["head"], (-2.5, SEAT + 3.2)
    leg(c, (hip[0] + 1.6, hip[1]), (7.6, 0, 0), "grey", False, 8.0, 2.1, "dark")
    arm(c, (ch[0] + 1.6, ch[1] - 3), p["fhand"], "grey", False, -1, 6.6, 1.9, .8, .84)
    c.ribbon([ch, ((ch[0] + hip[0]) / 2 - .3, (ch[1] + hip[1]) / 2), (hip[0], hip[1] - 3.2)], lambda t: 3.2 + .7 * t, lambda t: 3.0 + 1.0 * t, "grey", 0, folds([(.2, .1, .5, .12)]))
    c.poly([(ch[0] + .2, ch[1] + .6), (ch[0] + 3.4, ch[1] - .6), (ch[0] + 3.4, ch[1] - 8), (ch[0] + 1.0, ch[1] - 6.5)], "apron", 3)          # 餐巾
    leg(c, (hip[0] + .8, hip[1] - .2), (5.6, 0, 0), "grey", True, 8.2, 2.3, "dark")
    c.ribbon([(hd[0] - .8, hd[1] + 1), (ch[0], ch[1] - .6)], 1.6, 1.6, "skin", -.05)
    c.ribbon([(ch[0] - 1.8, ch[1] + .8), (ch[0] + 2.2, ch[1] + .4)], 1.1, 1.1, "teal", .1)                                                    # 领巾
    bowl(c, *p["bowl"])
    c.rows(R_LOW if p["low"] else R_HEAD, hd[0] - 6, hd[1] + 11, keys(hat="grey", hair="dark", cloth="teal"))
    if p["up"]:
        sx, sh = p["stick"]
        thread(c, [(sx, sh), (sx + .1, sh - p["up"] / 2), (sx, sh - p["up"])], w=.62)
    sticks(c, p["nhand"][0] - 1, p["nhand"][1] + 1, *p["stick"])
    arm(c, (ch[0] - 1.0, ch[1] - 3), p["nhand"], "grey", True, -1, 6.8, 2.1, .85, .84)
    return c.down(), None


# ===================================================================== 牛：大、慢，角往后弯，腿上糊着泥
NIU = dict(up=0, head=(33, 33), tail=((-29, 27), (-28, 15)), legs=None, ear=0.0, shut=False, jaw=0, sx=1.0, face="side", front=False, whip=False)


def over(c, d, flip=False, sx=1.0, x0=0.0):
    """把另一层叠上来；flip 绕脚底左右翻，sx 横着压窄（转身时身子缩短）"""
    j = np.arange(A.W * A.S)
    x = (j + .5) / A.S - A.FX - .5
    src = np.floor((((x - x0) / sx * (-1 if flip else 1)) + A.FX + .5) * A.S).astype(int)
    ok = (src >= 0) & (src < A.W * A.S)
    m, t = d.m[:, src[ok]], d.t[:, src[ok]]
    M, T = c.m[:, ok], c.t[:, ok]
    M[m > 0], T[m > 0] = m[m > 0], t[m > 0]
    c.m[:, ok], c.t[:, ok] = M, T


def oxleg(c, root, f, near_, hind):
    P = rot((f[0], f[1]), f[2])
    kn, z = ik(root, P(0, 3), 10.9, 10.1, -1 if hind else 1)
    c.ribbon([root, kn, z], lambda t: (5.6 if hind else 4.6) * (1 - t) ** 1.4 + 2.3, lambda t: (4.6 if hind else 4.0) * (1 - t) ** 1.4 + 2.3,
             lambda s, t: np.where(t > .66 + .05 * np.sin(s * 4), MID["mud"], MID["ox"]), 0 if near_ else -.24)
    P = rot((z[0], z[1] - 3), f[2])
    c.poly([P(-2.8, 3.6), P(2.6, 3.6), P(3.8, 0), P(-3.0, 0)], "mud", 1 if near_ else 0)
    if f[1] > 1.6:                                      # 脚从泥里拔出来，带起一条泥
        c.ribbon([(z[0] - .6, z[1] - 2.6), (z[0] - 1.0, max(1.6, z[1] - 3.4 - f[1] * .5))], lambda t: 1.7 - 1.0 * t, lambda t: 1.7 - 1.0 * t, "mud", -.1)


def oxbody(p):
    c, u = Cel(), p["up"]
    L = p["legs"] or [(20, 0, 0), (-11.5, 0, 0), (11.5, 0, 0), (-20, 0, 0)]       # 远前、远后、近前、近后
    oxleg(c, (14, 23 + u), L[0], False, False)
    oxleg(c, (-14, 23 + u), L[1], False, True)
    t0, t1 = p["tail"]

    def tail():
        c.ribbon([(-24 if p["whip"] else -23, 36 + u), t0, t1], 1.3, 1.3, "ox", -.35 if p["whip"] else -.1)
        c.ell(t1[0], t1[1] - 1.2, 1.9, 3.0, "dark", 0)
    if not p["whip"]:
        tail()
    # 身子：肩高、背平、肚子坠
    c.ribbon([(20, 32.5 + u), (9, 29.6 + u), (-7, 27.6 + u), (-21, 30 + u)], lambda t: 9.6 + 3.2 * math.sin(t * 3.0), lambda t: 7.6 + .9 * math.sin(t * 6.2), "ox", 0)
    c.ell(-20, 30.5 + u, 8.2, 9.0, "ox", .06)
    c.ell(14.5, 30.5 + u, 7.6, 10.4, "ox", .05)
    oxleg(c, (13, 22.5 + u), L[2], True, False)
    oxleg(c, (-18, 24 + u), L[3], True, True)
    if p["whip"]:                                       # 尾巴搭在背上，画在身子前面
        tail()
    return c


def oxhead(p, neck=(16, 33)):
    c, hd, u = Cel(), p["head"], p["up"]
    c.ribbon([(hd[0] - 1, hd[1] + 5), (hd[0] - 1, hd[1] + 10), (hd[0] - 6, hd[1] + 12.5)], lambda t: 1.6 - .9 * t, lambda t: 1.6 - .9 * t, "horn", -.24)          # 远处那只角
    if neck:
        c.ribbon([(neck[0], neck[1] + u), ((neck[0] + hd[0]) / 2, (neck[1] + hd[1]) / 2 + .5 + u * .5), (hd[0] - .5, hd[1] + 1)], lambda t: 9.0 - 3.6 * t, lambda t: 7.0 - 2.4 * t, "ox", 0)
    P = rot(hd, -52)
    c.ribbon([P(-4, 0), P(3, .2), P(10, 0), P(13.4, -.2 - p["jaw"] * .7)], lambda t: 5.2 - 1.9 * t, lambda t: 4.6 - 1.3 * t + p["jaw"] * .5 * t, lambda s, t: np.where(t > .74, MID["horn"], MID["ox"]), .02)
    n, e = P(12.6, 1.4), P(2.0, 2.2)
    c.cell(A.FX + near(n[0]), A.FY - near(n[1]), "mud", 0)
    ex, ey = A.FX + near(e[0]), A.FY - near(e[1])
    for i in (0, 1):
        if p["shut"]:
            c.cell(ex + i, ey + 1, "dark", 0)
        else:
            c.cell(ex, ey + i, "eye", 3)
            c.cell(ex + 1, ey + i, "eye", 0)
    a = p["ear"]
    c.ribbon([(hd[0] - 3.5, hd[1] + 3.0), (hd[0] - 6.5, hd[1] + 1.6 + a), (hd[0] - 9.0, hd[1] - .4 + a * 2)], lambda t: .8 + 1.3 * math.sin(t * 3), lambda t: .8 + 1.0 * math.sin(t * 3), "ox", .5)
    c.ribbon([(hd[0] - 2, hd[1] + 5), (hd[0] - 3.4, hd[1] + 10), (hd[0] - 10, hd[1] + 12)], lambda t: 2.0 - 1.2 * t, lambda t: 2.0 - 1.2 * t, "horn", .05)
    return c


def oxface(x, h):
    """正脸：两只角往两边弯，耳朵耷着"""
    c = Cel()
    for d in (-1, 1):
        c.ribbon([(x + d * 3, h + 5), (x + d * 8, h + 6.5), (x + d * 10.5, h + 12)], lambda t: 2.0 - 1.2 * t, lambda t: 2.0 - 1.2 * t, "horn", .05 if d < 0 else -.1)
        c.ribbon([(x + d * 4, h + 2.6), (x + d * 7.4, h + 1.6), (x + d * 10, h - .4)], lambda t: .8 + 1.3 * math.sin(t * 3), lambda t: .8 + 1.0 * math.sin(t * 3), "ox", .3 if d < 0 else 0)
    c.ribbon([(x, h + 6.5), (x, h), (x, h - 9.5)], lambda t: 5.6 - 1.5 * t, lambda t: 5.6 - 1.5 * t, lambda s, t: np.where(t > .70, MID["horn"], MID["ox"]), .05)
    X, Y = A.FX + near(x), A.FY - near(h)
    for i in (0, 1):
        for dx, tone in ((-4, 0), (-3, 3), (3, 0), (4, 3)):                       # 眼珠看向要去的那边
            c.cell(X + dx, Y + i, "eye", tone)
    for dx in (-2, 2):
        c.cell(X + dx, Y + 7, "mud", 0)
    return c


def niu(**kw):
    p = {**NIU, **kw}
    c = Cel()
    if p["front"]:                                      # 正对镜头：一只圆桶
        for x, near_ in ((-5.5, False), (5.5, False), (-7, True), (7, True)):
            c.ribbon([(x, 24), (x * (1.0 if near_ else .8), 12), (x * (1.0 if near_ else .8), 2.6)], lambda t: 4.2 - 1.4 * t, lambda t: 4.2 - 1.4 * t,
                     lambda s, t: np.where(t > .62, MID["mud"], MID["ox"]), 0 if near_ else -.3)
            X = x if near_ else x * .8
            c.poly([(X - 2.8, 3.4), (X + 2.8, 3.4), (X + 3.2, 0), (X - 3.2, 0)], "mud", 1 if near_ else 0)
        c.ell(0, 30.5, 12.6, 12.4, "ox", 0)
    else:
        over(c, oxbody(p), False, p["sx"])
    if p["face"] == "front":
        over(c, oxface(*p["head"]))
    elif p["face"] == "back":                           # 头已经朝反方向
        q = {**p, "head": (-p["head"][0], p["head"][1])}
        over(c, oxhead(q, p.get("neck", (0, 33))), True)
    else:
        over(c, oxhead(p, p.get("neck", (16, 33))))
    return c.down(), None


# ===================================================================== 店嫂：钟形大裙子，叉着腰，后脑勺一个大发髻
D_HEAD = [
    ".....zyyxx......",
    "...zyyyyxxxx....",
    "..zyyyyxxxxxw...",
    ".zyyyyxxxxwccw..",
    ".yyyyxxxwccccc..",
    ".yyyxxwcccccOoc.",
    ".yyxxwwdccccOocc",
    ".xxxwcddcccdddde",
    "..xx.cddeedcddd.",
    ".....bcdddcaab..",
    "......bccccbb...",
]
D_FRONT = [
    "....zyyxxx....",
    "..zyyyyxxxxx..",
    ".zyyyyxxxxxxw.",
    ".yyywcccccxxw.",
    ".yywccccccccw.",
    ".yxcOoccccOow.",
    ".xwcOodddcOow.",
    ".xccddeedddcw.",
    "..cdeeddddcb..",
    "...cddaaacb...",
    "....bccccb....",
]
DIAN = dict(hip=(0, 21), chest=(0, 34.5), head=(2.5, 37), face="side", nhand=(-3.6, 23.5, 200, "fist"), nside=-1, fhand=(9, 22, 300, "flat"), flare=0.0, hay=None, fly=None, pile=1.0)


def haystack(c, x, h, rx, ry, seed=0):
    """一抱草：中间一团，边上一根根支出来"""
    for i, a in enumerate((176, 156, 132, 108, 84, 58, 34, 14, -6)):
        q = math.radians(a + (seed * 13 + i * 5) % 12 - 6)
        k = 1.6 + 1.2 * ((i + seed) % 2)
        c.ribbon([(x, h), (x + (rx + k) * math.cos(q), h + (ry + k) * math.sin(q))], .8, .8, "hay", .25 if i % 2 else -.1)
    c.ell(x, h, rx, ry, "hay", .14, 0, lambda u, v: np.where(np.abs((u * 1.6 + v * (.9 if seed % 2 else -.9) + 4) % .8 - .4) < .13, -.26, 0))


def diansao(**kw):
    p = {**DIAN, **kw}
    c = Cel()
    hip, ch, hd = p["hip"], p["chest"], p["head"]
    fl = p["flare"]
    for near_, x in ((False, 5.6), (True, -3.4)):
        d = 0 if near_ else 1
        c.poly([(x - 2, 4), (x + 2, 4), (x + 5, 1.6), (x + 5, 0), (x - 2.4, 0)], "wood", lambda X, Y: np.where(X < x, 3, 2) - d)
    if p["hay"] is None or p["face"] != "side":
        arm(c, (ch[0] + 3, ch[1] - 3), p["fhand"], "apron", False, -1, 7.0, 2.5, .95, .45)
    # 裙子：一口钟
    c.ribbon([(hip[0], hip[1] + 2.5), (hip[0] + fl * .3, hip[1] * .55), (hip[0] + fl, 2.4)], lambda t: 5.4 + 8.2 * math.sin(min(1, t * 1.25) * 1.5), lambda t: 5.4 + 7.4 * math.sin(min(1, t * 1.25) * 1.5), "honey", 0,
             folds([(-.2, -.5, .25, .13), (.15, .12, .35, .11), (.45, .62, .3, .12)]), lambda s, t: t < .97 + .03 * np.sin(s * 6))
    c.ribbon([(hip[0], hip[1] + 2.5), (hip[0] + 5.4 + fl * .3, hip[1] * .55), (hip[0] + 6.4 + fl, 6.4)], lambda t: 1.0 + 4.2 * t, lambda t: 3.6 + 1.2 * t, "apron", .02, lambda s, t: np.where(t > .93, -.16, 0))    # 围裙在前头
    c.ribbon([ch, ((ch[0] + hip[0]) / 2, (ch[1] + hip[1]) / 2 + 1), (hip[0], hip[1] + 1.5)], lambda t: 4.6 + 1.2 * math.sin(t * 3) - .4 * t, lambda t: 4.6 + 2.6 * math.sin(t * 2.6) * (t < .9), "apron", .04, folds([(.0, .1, .5, .12)]))
    c.ribbon([(hip[0] - 5.4, hip[1] + 2.6), (hip[0] + 5.4, hip[1] + 2.2)], 1.3, 1.3, "coral", .1)
    c.ribbon([(hd[0] - 1, hd[1] + 1), (ch[0], ch[1] - 1)], 2.4, 2.4, "skin", -.05)
    if p["face"] == "front":
        c.ell(hd[0] - 5.6, hd[1] + 3, 3.4, 3.6, "auburn", 0)
        c.rows(D_FRONT, hd[0] - 7, hd[1] + 10, keys(hair="auburn"))
    else:
        d = -1 if p["face"] == "back" else 1
        c.ell(hd[0] - d * 6.6, hd[1] + 2.4, 4.4, 4.2, "auburn", .02)
        c.rows(D_HEAD, hd[0] - (8 if d < 0 else 7), hd[1] + 10, keys(hair="auburn"), d < 0)
    if p["pile"]:                                       # 脚边一堆草
        haystack(c, 19, 1.4, 7.2, 4.0 * p["pile"], 3)
    if p["hay"]:
        haystack(c, *p["hay"], 5.6, 4.0)
        arm(c, (ch[0] + 3, ch[1] - 3), p["fhand"], "apron", False, -1, 7.4, 2.4, .95, .45)
    if p["fly"]:
        for x, h, a in p["fly"]:
            q = rot((x, h), a)
            c.ribbon([q(-4, 0), q(0, .8), q(4, -.4)], 1.0, 1.0, "hay", .25)
    arm(c, (ch[0] - 2, ch[1] - 3), p["nhand"], "apron", True, p["nside"], 7.4, 2.8, 1.0, .45)
    return c.down(), None


# ===================================================================== 鞭叔：大缠头、长胡子、罗圈腿，鞭子斜扛在肩上
B_HEAD = [
    ".....FEED.......",
    "...FFEEEDDD.....",
    "..FEDDEEEDDCC...",
    ".FEEEDDCEEDDCC..",
    ".EEDDCCEEEDDDCC.",
    ".DDCCDEEEDDCCCB.",
    "..CDEEEDDCCCBB..",
    "...wcbbbbbbbb...",
    "...wcccccOoc....",
    "...ccddccOocdd..",
    "....cddzzydcddd.",
    "....cczzzzyyxd..",
    ".....zzzyyyyx...",
    "......zzyyyx....",
    ".......zyyx.....",
    ".......yyx......",
]
B_FRONT = [
    ".....FEED.....",
    "...FEEEDDDC...",
    "..FEEDDDEDDC..",
    ".FEEDDCEEDDCC.",
    ".EEDCDEEEDDCC.",
    ".DDCEEEDDCCCB.",
    "..DEEEDDCCCB..",
    "..cbbbbbbbbb..",
    "..cOoccccOoc..",
    "..cOocddcOoc..",
    "...ccdeedcb...",
    "...zzzyzzyx...",
    "..zyybbbbyyx..",
    "..yy......yx..",
    "..yx......yx..",
]
HANG = [(-3.4, -6), (-5, -14), (-4.4, -22), (-6.2, -28)]
BIAN = dict(sit=True, hip=(-2, 13), chest=(0, 27), head=(1.5, 28), nhand=(7, 22, 120, "fist"), fhand=(9, 16, 330, "flat"), stick=120, lash=HANG, face="side", front=False,
            nfoot=(8, 0, 0), ffoot=(14, 0, 0), ntoe=1, ftoe=1, dust=None, shut=False, down=False)


def whip(c, hnd, ang, lash):
    """鞭杆两格粗；鞭梢是一条连着的细绳，lash 是从杆头算起的位移"""
    P = rot(hnd, ang)
    a, b = P(-6, 0), P(29, 0)
    cord(c, [b, *[(b[0] + x, b[1] + y) for x, y in lash]], "wood", 1, .6)
    c.pole(a[0], a[1], b[0], b[1])
    return b


def bagleg(c, hip, foot, near_, l, side, toe=1, w=3.2):
    """肥裤腿，脚踝扎紧；膝盖往外拐"""
    P = rot((foot[0], foot[1]), foot[2] * toe)
    kn, z = ik(hip, P(0, 3), l, l, side)
    dim = 0 if near_ else -.34
    d = 0 if near_ else 1
    P = rot((z[0], z[1] - 3), foot[2] * toe)
    c.poly([P(-2.2 * toe, 3.4), P(1.9 * toe, 3.4), P(5.4 * toe, 1.6), P(6.2 * toe, 2.6), P(6.4 * toe, 0), P(-2.6 * toe, 0)], "wood", lambda X, Y: np.where((X - z[0]) * toe < -.4, 3, 2) - d)
    c.ribbon([hip, kn, z], lambda t: w + 1.0 * math.sin(t * 3.1) - 1.5 * t * t, lambda t: w + 1.0 * math.sin(t * 3.1) - 1.5 * t * t, "linen", dim, lambda s, t: np.where(t > .92, -.2, 0))


def bianshu(**kw):
    p = {**BIAN, **kw}
    c = Cel()
    hip, ch, hd = p["hip"], p["chest"], p["head"]
    fr = p["front"]
    if p["sit"]:                                        # 屁股底下是自己的铺盖卷
        c.ribbon([(6, 4.6), (-10, 4.6)], 4.7, 4.7, "mauve", 0, lambda s, t: np.where((np.abs(t - .3) < .05) | (np.abs(t - .74) < .05), -.3, 0))
        c.ell(-10, 4.6, 4.2, 4.8, "mauve", .12, 0, lambda u, v: np.where(np.abs(np.hypot(u, v) - .55) < .15, -.4, 0))
    l = 7.6 if p["sit"] else 7.4
    bagleg(c, (hip[0] + (-3 if fr else 1.6), hip[1]), p["ffoot"], fr, l, 1 if p["sit"] else p["ftoe"] if not fr else -1, p["ftoe"])
    if not fr:
        arm(c, (ch[0] + 3, ch[1] - 4), p["fhand"], "sand", False, -1, 6.6, 2.4, .95, .9)
    if not p["down"] and not fr:                        # 扛着：鞭子从脖子后头过去，画在身子后面
        whip(c, p["nhand"][:2], p["stick"], p["lash"])
    w0, w1 = (6.4, 6.4) if fr else (5.4, 5.0)
    if not p["sit"]:
        bagleg(c, (hip[0] + (3 if fr else 0), hip[1]), p["nfoot"], True, l, p["ntoe"] if not fr else 1, p["ntoe"])

    def mat(s, t):
        m = np.full(s.shape, MID["fleece"])
        m[t > .80 + .05 * np.sin(s * 9)] = MID["sand"]
        return m
    c.ribbon([ch, ((ch[0] + hip[0]) / 2 - .6, (ch[1] + hip[1]) / 2), (hip[0], hip[1] - 2)], lambda t: w0 + 1.2 * math.sin(t * 2.8) + .5 * math.sin(t * 24) * (t < .8), lambda t: w1 + 1.0 * math.sin(t * 2.6) + .5 * math.sin(t * 24 + 2) * (t < .8), mat, 0,
             lambda s, t: np.where(np.abs(t - .80) < .04, -.22, 0) + np.where(np.abs((t * 5 + s * .8) % 1 - .5) < .10, -.14, 0) * (t < .76))
    if p["sit"]:
        bagleg(c, (hip[0] + 1, hip[1]), p["nfoot"], True, l, 1)
    if fr:
        arm(c, (ch[0] - 5, ch[1] - 4), p["fhand"], "sand", True, -1, 6.4, 2.5, .95, .9)
        whip(c, p["nhand"][:2], p["stick"], p["lash"])
    c.rows(B_FRONT if p["face"] == "front" else B_HEAD, hd[0] - (7 if p["face"] != "back" else 8), hd[1] + 13, keys(cloth="apron"), p["face"] == "back")
    if p["down"] and not fr:                            # 甩出去：画在身子前面
        whip(c, p["nhand"][:2], p["stick"], p["lash"])
    if p["dust"]:
        for x, h in p["dust"]:
            for i in range(2):
                for j in range(2):
                    c.cell(A.FX + near(x) + i, A.FY - near(h) + j, "apron", 4 - i)
    arm(c, (ch[0] + (5 if fr else -1.6), ch[1] - 4), p["nhand"], "sand", True, 1 if fr else -1, 6.6, 2.7, 1.0, .9)
    return c.down(), None


# ===================================================================== 焦叔：长手长脚，抱着膝盖缩在小床上；头发和豆子一个模子，落了一层灰
C_HEAD = [
    "....y.33.x....",
    "..y33xy33xx...",
    ".y3xyyyx33xw..",
    ".yxyyxxxxwxw..",
    "yxxyxxwwccww..",
    ".yxxwwcddddc..",
    ".yxwdddddOod..",
    ".ywceddddOode.",
    "..ycddedbbddde",
    "..wccddddddcd.",
    "...wwcddwwbb..",
    "....wwwwwww...",
    ".....wwwww....",
]
C_SHUT = C_HEAD[:6] + [".yxwddddddddd.", ".ywcedddaaade."] + C_HEAD[8:]
BED = 9
JIAO = dict(chest=(-6, 31), head=(-1, 32), shut=False, nhand=(7, 20, 330, "fist"), nside=-1, fhand=(9, 22, 330, "fist"), knee=0.0, ash=None, neck=0)


def jiaoshu(**kw):
    p = {**JIAO, **kw}
    c = Cel()
    ch, hd, hip = p["chest"], p["head"], (-9, BED + 4.6)

    def foot(x, near_, l=13.4):
        kn, z = ik((hip[0] + 1.5, hip[1]), (x, BED + 2.6), l, l - .6, 1)
        dim = 0 if near_ else -.24
        c.ribbon([(hip[0] + 1.5, hip[1]), kn, z], lambda t: 3.5 - 1.5 * t, lambda t: 3.5 - 1.5 * t, "slacks", dim)
        c.poly([(z[0] - 1.8, BED + 3.4), (z[0] + 1.6, BED + 3.4), (z[0] + 5.6, BED + 1.4), (z[0] + 5.8, BED), (z[0] - 2.4, BED)], "skin", 3 if near_ else 1)
        return kn
    foot(9.5 + p["knee"], False)
    arm(c, (ch[0] + 2.4, ch[1] - 4), p["fhand"], "cream", False, -1, 9.6, 2.2, .95, .55)

    def mat(s, t):
        m = np.full(s.shape, MID["cream"])
        m[t > .84 + .07 * np.sin(s * 5 + 1)] = MID["linen"]          # 灰蹭脏了的一片
        return m
    c.ribbon([ch, ((ch[0] + hip[0]) / 2 - 2.6, (ch[1] + hip[1]) / 2 + 1), (hip[0], hip[1] - 4)], lambda t: 3.8 + 1.8 * math.sin(t * 2.2), lambda t: 3.8 + 1.4 * math.sin(t * 2.4), mat, 0, folds([(.0, .2, .45, .14)]))
    foot(6 + p["knee"], True)
    c.ribbon([(hd[0] - 1, hd[1] + 1), (ch[0] + .6, ch[1] - 1)], 2.2, 2.2, "skin", -.08)
    c.rows(C_SHUT if p["shut"] else C_HEAD, hd[0] - 6, hd[1] + 11, keys(hair="wood", hat="hair"))
    c.ribbon([(ch[0] - 2.6, ch[1] - .6), (ch[0] + 1.4, ch[1] + .4), (ch[0] + 3.8, ch[1] - 2.4), (ch[0] + 3.4, ch[1] - 7.5)], 1.5, 1.5, "apron", .06)      # 脖子上搭的汗巾
    if p["ash"]:
        for x, h in p["ash"]:
            for i in range(2):
                for j in range(2):
                    c.cell(A.FX + near(x) + i, A.FY - near(h) + j, "hair", 3 - i)
    arm(c, (ch[0] - 1.4, ch[1] - 3.6), p["nhand"], "cream", True, p["nside"], 9.8, 2.5, 1.0, .55)
    return c.down(), None


# ===================================================================== 动作。idle 前两拍用同一帧（代码里就不会放慢一倍）
def zhengyi_anims():
    An = {}
    An["idle"] = [dict(tool=(19 + a, 23.5 + b), nhand=(11 + a * .8, 25.5 + b * .6, 10, "fist"), chest=(-.5, 28.5 - d), head=(2.5, 32 - d))
                  for a, b, d in ((0, 0, 0), (1.5, .6, 0), (2.2, 0, 1), (.8, -.6, 1))], True, "拿笊篱在锅里慢慢搅", [0, 0, 1, 1, 2, 2, 2, 3, 3]
    T = lambda x, h, n=0, sway=0.0, **k: dict(tool=(x, h), noodle=n, lift=sway, nhand=(min(12.6, x - 8), h - 2.5, 15, "fist"), **k)
    An["scoop"] = [
        T(20, 22, chest=(1, 27.5), head=(4.5, 31)),
        T(20.5, 23, 2, chest=(1, 27.5), head=(4.5, 31)),
        T(20.5, 30, 8, chest=(0, 28.5), head=(3, 32)),
        T(21, 37, 14, .6, chest=(-1.2, 29.2), head=(1.2, 33), shut=True),
        T(21, 34, 13, 2.0, chest=(-1, 28.5), head=(1.4, 32), shut=True),
        T(21, 37.5, 11, -1.6, chest=(-1.2, 29.2), head=(1.2, 33), shut=True),
        T(21, 34.5, 13, 1.4, chest=(-1, 28.5), head=(1.4, 32), shut=True),
        T(17.5, 31, 10, -2.0, chest=(-.8, 28.5), head=(1.6, 32)),
        T(16, 26, 4, 0, chest=(.2, 28), head=(3.6, 31)),
        T(16, 27.5, chest=(.2, 28), head=(3.6, 31)),
    ], False, "招牌动作：捞起一把面，颠两下甩干水，扣进碗里", [0, 1, 2, 3, 3, 4, 5, 6, 3, 7, 8, 8, 9]
    return An


def dakeng_anims():
    An = {}
    An["idle"] = [dict(chew=True), dict(chew=True, head=(9, 27)), dict(chew=False, head=(8.6, 28))], True, "埋着头嚼，不抬眼", [0, 0, 1, 1, 0, 0, 1, 1, 0, 0, 2, 2, 2]
    B = dict(chest=(4.4, 25.5), head=(9, 29), bowl=(17, 23), fhand=(14, 21, 10, "flat"))
    An["eat"] = [
        dict(chew=False, bowl=(17, 22), fhand=(14, 20.5, 0, "flat"), nhand=(17, 25, 60, "fist"), stick=(18.6, 24)),
        dict(B, nhand=(19, 27.5, 150, "fist"), stick=(16.4, 26)),
        dict(B, chew=True, nhand=(18, 26.6, 150, "fist"), stick=(14.6, 26)),
        dict(B, chest=(4, 25.4), head=(8, 30.4), bowl=(16.5, 25.4), fhand=(13.6, 23.4, 15, "flat"), chew=True, nhand=(18, 29, 150, "fist"), stick=(14.4, 28.6)),
        dict(chest=(3, 26), head=(7.4, 30), chew=True, nhand=(12.6, 26, 40, "flat"), stick=None),
        dict(chest=(3, 26), head=(7.4, 30), chew=False, nhand=(16, 26, 20, "flat"), stick=None),
    ], False, "招牌动作：端起碗往嘴里扒，扒完拿手背抹嘴", [0, 1, 2, 1, 2, 1, 2, 3, 3, 3, 4, 5, 4, 0]
    return An


def erkeng_anims():
    An = {}
    H = dict(nhand=(13, 20, 0, "flat"), fhand=(17.5, 25, 60, "fist"), stick=(18.6, 23.5))
    An["idle"] = [dict(H, chew=True, head=(8, 29), chest=(3.4, 26)), dict(H, chew=True, head=(8, 28), chest=(3.4, 26)), dict(H, chew=False, head=(7, 30), chest=(3, 26.4))], True, "嚼着，抬头看别处，就是不看他哥", [0, 0, 0, 1, 1, 0, 0, 1, 1, 2, 2, 2, 2, 2]
    An["eat"] = [
        dict(H),
        dict(H, chest=(3.4, 26), head=(8, 29), fhand=(18, 28.5, 50, "fist"), stick=(17.8, 28), up=5),
        dict(H, chest=(2.6, 26.4), head=(6.6, 30), fhand=(17.6, 34, 50, "fist"), stick=(17.8, 33.5), up=10.5),
        dict(H, chest=(2.2, 26.6), head=(5.8, 30.6), fhand=(16.6, 38, 50, "fist"), stick=(18, 38.5), up=15.5),
        dict(H, chest=(3, 26.4), head=(8, 30.4), fhand=(18.4, 34.5, 90, "fist"), stick=(17, 34), up=11),
        dict(H, chest=(3.4, 26), head=(8.4, 29.6), chew=True, fhand=(18.6, 30, 90, "fist"), stick=(17, 29.5), up=6.5),
        dict(H, chest=(3.8, 25.8), head=(8.8, 28.6), chew=True, fhand=(18.6, 26, 60, "fist"), stick=(17.4, 25.6), up=2.4),
    ], False, "招牌动作：把面挑得老高，看一眼，再一口吸进去", [0, 1, 2, 3, 3, 3, 4, 5, 6, 6, 0]
    return An


def manyi_anims():
    An = {}
    An["idle"] = [dict(), dict(breath=1, braid=.4), dict(breath=1, braid=.8, dangle=(8.9, 5.6, 270))], True, "趴在长凳上睡午觉", [0, 0, 0, 0, 0, 1, 1, 2, 2, 2, 2, 1, 1]
    An["shoo"] = [
        dict(dangle=(11, 6.4, 290)),
        dict(dangle=(17.5, 9, 330), foot=1.5),
        dict(dangle=(18.2, 19, 60), foot=1.5),
        dict(dangle=(14.5, 25, 110), braid=.8),
        dict(dangle=(18.6, 22, 50), braid=-.4),
        dict(dangle=(15.5, 10, 300)),
        dict(dangle=(10, 5.4, 278), braid=1.4),
        dict(dangle=(6.8, 5.6, 262), braid=-1.0),
        dict(dangle=(9.2, 5.4, 274), braid=.6),
    ], False, "招牌动作：闭着眼赶苍蝇，手一松又垂下去", [0, 1, 2, 3, 4, 3, 4, 3, 2, 5, 6, 6, 7, 7, 8]
    W = lambda pot, wide, h, x=0.0, **k: dict(pose="wheel", pot=pot, wide=wide, shut=False, head=(8, 28), nhand=(20 - wide - 1.2 + x, 12.6 + h), fhand=(20 + wide + .2 - x, 12.6 + h), **k)
    An["throw"] = [
        W(5, 6.6, 2, chest=(3.4, 25.5)), W(6.5, 6.0, 3, chest=(3.6, 25.3), braid=.3), W(9, 5.0, 5, chest=(3.4, 25.6), braid=.5), W(11.5, 4.4, 7.5, chest=(3, 26), braid=.3),
        W(13, 4.2, 9.5, chest=(2.8, 26.2)), W(13, 4.8, 9.5, -.6, chest=(2.8, 26.2), braid=-.3), W(11, 5.6, 7, chest=(3.2, 25.8)), W(7.5, 6.2, 4, chest=(3.5, 25.4)),
    ], True, "以后用：坐着拉坯，泥在手里长高又压下去", [0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 5, 6, 6, 7, 7]
    An["wheel"] = [W(12, 4.6, 6, -3.4, chest=(1.8, 27)), {**W(12, 4.6, 6, -3.4, chest=(1.8, 26.4)), "head": (7.6, 27.4), "shut": True}], True, "以后用：坐在转盘前，看着刚拉好的坯", [0] * 7 + [1] * 4
    return An


def yange_anims():
    An = {}
    An["idle"] = [dict(), dict(breath=1), dict(breath=1, toe=1.4), dict(toe=2.2)], True, "瓦盖着脸，脚尖一晃一晃", [0, 0, 0, 1, 1, 2, 3, 2, 1, 1, 0, 0]
    Sd = dict(pose="side", tile=(-17, 2.8, 0))
    An["roll"] = [
        dict(toe=-1.5, knee=-1.5),
        dict(knee=-3, toe=-2, tile=(-13.5, 9.4, -20)),
        dict(Sd, knee=5.5, tile=(-11, 6, -38)),
        dict(Sd, knee=2),
        dict(Sd),
        dict(Sd, breath=1),
    ], False, "招牌动作：翻个身，拿瓦当枕头睡一会儿，又翻回来", [0, 1, 2, 3] + [4] * 5 + [5] * 5 + [4] * 5 + [5] * 5 + [4] * 2 + [3, 2, 1, 0]
    return An


def dunzi_anims():
    An = {}
    An["idle"] = [dict(), dict(chest=(0, 21.4), head=(2, 23), nhand=(12, 15, 0, "fist"))], True, "拿着瓢喘气", [0] * 5 + [1] * 5
    Lo = dict(hip=(-.5, 9.4), nfoot=(4.2, 0, 0), ffoot=(-5, 0, 0))
    Up = dict(hip=(.6, 11.4), nfoot=(5, 0, 0), ffoot=(-5, 0, 0))
    An["splash"] = [
        dict(Lo, chest=(2.4, 19), head=(5.4, 20), nhand=(12.6, 15.5, -30, "fist"), ladle=-48),
        dict(Lo, chest=(3, 18), head=(6.4, 18.6), nhand=(13.2, 12.6, -40, "fist"), ladle=-66, dip=True),
        dict(chest=(1, 21), head=(3, 22.6), nhand=(12.5, 15.5, 0, "fist"), ladle=8, full=True),
        dict(Up, chest=(-1.8, 22), head=(-.6, 24), nhand=(8.5, 18, 0, "fist"), ladle=10, full=True),
        dict(Up, chest=(1.4, 22), head=(4, 24), nhand=(13.6, 20, 20, "fist"), ladle=42, arc=[([(24, 27), (29, 31), (33, 32)], 2.2)]),
        dict(Up, chest=(2, 22), head=(4.6, 24), nhand=(13.6, 24, 40, "fist"), ladle=62, arc=[([(25, 32), (32, 36), (40, 32)], 2.3), ([(23, 30)], 1.1)]),
        dict(Up, chest=(2, 22), head=(4.6, 24), nhand=(13.6, 24, 40, "fist"), ladle=62, arc=[([(33, 35), (39, 32), (42, 24)], 2.0), ([(29, 31)], 1.2)]),
        dict(Up, chest=(1.6, 21.6), head=(4, 23.4), nhand=(13.6, 21, 30, "fist"), ladle=50, arc=[([(40, 22), (41, 17)], 1.6), ([(35, 25)], 1.2), ([(38, 11)], 1.1)]),
        dict(chest=(.8, 21.6), head=(2.8, 23.4), nhand=(13, 17.5, 10, "fist"), ladle=34, arc=[([(36, 8)], 1.2), ([(41, 5)], 1.1)]),
    ], False, "招牌动作：舀一瓢，抡起来泼出去。牛站在他前面 35~50 格正好泼着", [0, 1, 1, 2, 3, 3, 4, 5, 6, 7, 8]
    return An


def piaojie_anims():
    An = {}
    An["idle"] = [dict(), dict(chest=(-1, 39.4), head=(2, 40.6), slack=.5)], True, "两手攥着绳子歇口气", [0] * 5 + [1] * 5
    fr = []
    for i in range(8):                                  # 一只手往下拉，另一只松开往上够；每只手拉 5 帧、够 3 帧
        def grip(p):
            p %= 8
            if p < 5:
                return ROPE, 47 - 3.6 * p, True
            q = (p - 4) / 4
            return ROPE - 3.0 * math.sin(math.pi * q), 32.6 + 14.4 * smooth(q), False
        (nx, nh, ng), (gx, gh, gg) = grip(i), grip(i + 4)
        w = math.cos(2 * math.pi * i / 4)               # 每拉一把，身子往后坐一下
        lo = min([h for h, g in ((nh, ng), (gh, gg)) if g])
        fr.append(dict(nhand=(nx, nh, 60, "fist"), fhand=(gx, gh, 60, "fist"), lo=lo, chest=(-1.4 + .8 * w, 39.4 + .6 * w), head=(1.6 + .8 * w, 41 + .6 * w), hip=(-.6 - .4 * w, 25),
                       flare=-.8 * w, slack=1.6 * math.sin(2 * math.pi * i / 4), nfoot=(4.5, 0, 0), ffoot=(-5, 0, 0)))
    An["haul"] = fr, True, "招牌动作：两手倒着往下拉绳。放整遍接得上"
    return An


def zhiyuan_anims():
    An = {}
    An["idle"] = [dict(low=True), dict(low=False), dict(low=True, chest=(-1, 27.6), head=(1, 31))], True, "坐得笔直，低头看着碗，偶尔抬眼看看别人", [0] * 6 + [2] * 4 + [1] * 5
    An["eat"] = [
        dict(low=True),
        dict(low=True, nhand=(9.5, 28, 60, "fist"), stick=(13.5, 28.5), up=4),
        dict(low=False, nhand=(8.6, 31, 70, "fist"), stick=(12, 32), up=7),
        dict(low=True, head=(1.6, 31), nhand=(7.6, 32, 80, "fist"), stick=(9.8, 32), up=4),
        dict(low=True, head=(1.6, 31), nhand=(8.4, 30.5, 70, "fist"), stick=(11, 30)),
        dict(low=False, nhand=(6.2, 29.6, 100, "fist"), stick=(8, 32)),
        dict(low=True, nhand=(6.2, 29.0, 100, "fist"), stick=(8, 31.6)),
    ], False, "招牌动作：只挑一根，小口吃，吃完按按嘴角，看一眼有没有人看他", [0, 1, 2, 2, 3, 3, 4, 0, 0, 5, 6, 5, 6, 1 - 1]
    An["eat"][3][:] = [0, 1, 2, 2, 3, 3, 4, 4, 5, 6, 5, 6, 0]
    return An


def niu_anims():
    An = {}
    An["idle"] = [dict(), dict(jaw=1), dict(up=-.5, jaw=0, head=(33, 32.4), shut=True), dict(ear=1.6), dict(ear=-1.0, jaw=1)], True, "嚼着，扇一下耳朵", [0, 0, 1, 1, 0, 0, 1, 1, 0, 0, 2, 2, 2, 0, 0, 3, 4, 3, 0, 0]
    tl = [((-29, 28), (-30, 17)), ((-31, 31), (-37, 25)), ((-29, 36), (-38, 38)), ((-27, 41), (-29, 47)), ((-24, 42), (-15, 38)), ((-26, 38), (-16, 32)), ((-28, 32), (-23, 22)), ((-29, 27), (-29, 15))]
    An["swish"] = [dict(tail=t, ear=e, shut=2 < i < 6, whip=i in (4, 5, 6)) for i, (t, e) in enumerate(zip(tl, (0, 0, .8, 1.6, 0, -1, 0, 0)))], False, "招牌动作：尾巴甩上来抽一下背，再甩下去", [0, 1, 2, 3, 4, 5, 5, 6, 7]
    fr = []
    N, V = 12, 1.4
    for i in range(N):
        p = i / N
        g = lambda ph, x0: (lambda q: (q[0], q[1], q[2] * .6))(step(p + ph, V, N, .70, 4.0, x0))
        w = math.sin(2 * math.pi * p)
        w2 = math.sin(4 * math.pi * p)
        fr.append(dict(legs=[g(.75, 15.5), g(.5, -15.5), g(.25, 14.5), g(0, -17)], up=.45 * w2 - .2, head=(33.4 + .5 * w2, 31.6 + 1.2 * math.sin(4 * math.pi * p - 1.2)), tail=((-29, 27), (-28.5 - 2 * w, 15 + .6 * abs(w)))))
    An["walk"] = fr, True, "踩泥走，每帧往前 1.4 像素。脚拔出来带着泥"
    M = dict(mirror=True)
    An["turn"] = [
        dict(face="front", head=(29, 31), neck=None),
        dict(face="front", head=(17, 32), sx=.80, neck=None, legs=[(20, 2.6, 0), (-11.5, 0, 0), (11.5, 0, 0), (-20, 0, 0)], tail=((-29, 28), (-31, 17))),
        dict(front=True, face="front", head=(-2, 31)),
        dict(front=True, face="back", head=(-14, 33), neck=(0, 34)),
        dict(M, sx=.80, head=(27, 33), neck=(11, 33), legs=[(20, 0, 0), (-11.5, 0, 0), (11.5, 0, 0), (-20, 2.6, 0)], tail=((-28, 30), (-34, 21))),
        dict(M, tail=((-30, 28), (-32, 17)), head=(33, 32)),
        dict(M),
    ], False, "牛大，转得慢。最后一帧已经朝左：放完再翻面", [0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6]
    return An


def diansao_anims():
    An = {}
    An["idle"] = [dict(), dict(chest=(0, 33.9), head=(2.5, 36.2)), dict(face="front", head=(.5, 37)), dict(face="back", head=(-2, 37)), dict(face="back", head=(-3, 36.4), chest=(-.6, 34.5))], True, \
        "叉着腰喘口气，扭头看看后头谁来了", [0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 2, 3, 3, 4, 4, 4, 4, 4, 3, 2, 0, 0]
    B = lambda x, h, a=0: (x, h, a, "flat")
    An["feed"] = [
        dict(chest=(3, 32.6), head=(7, 34), nhand=B(12, 17, 300), fhand=B(15, 17, 300)),
        dict(hip=(-1.5, 19.6), chest=(7, 27.4), head=(11.5, 27.6), nhand=B(14, 7, 300), fhand=B(20, 8, 300)),
        dict(hip=(-.6, 20.4), chest=(4, 31.6), head=(7.8, 33), hay=(17, 17), nhand=B(12, 14, 10), fhand=B(19, 13, 20)),
        dict(chest=(-1.4, 34.6), head=(.4, 37), hay=(10.5, 27), nhand=B(6.5, 23.6, 10), fhand=B(13, 23, 20), flare=1),
        dict(chest=(2.4, 34), head=(5.8, 36), nhand=B(15, 32, 40), fhand=B(17, 33.5, 40), fly=[(24, 30, 10), (25, 38, 60), (31, 34, -20)], flare=-1.6),
        dict(chest=(2.4, 34), head=(5.8, 36), nhand=B(15, 29, 20), fhand=B(17, 30.5, 20), fly=[(29, 23, -10), (32, 32, 40), (38, 25, -40)], flare=-1),
        dict(chest=(1.4, 34.2), head=(4.4, 36.4), nhand=B(12, 25, 0), fhand=B(14, 26, 0), fly=[(32, 9, -20), (37, 17, 20), (35, 5, 0)]),
        dict(chest=(.6, 34.4), head=(3.4, 36.6), nhand=B(10, 28.5, 60), fhand=B(12, 27.5, 60)),
        dict(chest=(.6, 34.4), head=(3.4, 36.6), nhand=B(9, 31, 60), fhand=B(13, 25, 40)),
        dict(),
    ], False, "招牌动作：弯腰抱起一把草，扔给前面的牛，拍拍手上的草屑", [0, 1, 1, 2, 3, 3, 4, 5, 6, 7, 8, 7, 8, 9]
    return An


def bianshu_anims():
    An = {}
    sway = lambda d: [(x + d * (i + 1) * .4, y) for i, (x, y) in enumerate(HANG)]
    An["idle"] = [dict(), dict(chest=(0, 26.4), head=(1.5, 27.2), lash=sway(.5)), dict(ffoot=(14, 0, 16)), dict(chest=(0, 26.4), head=(1.5, 27.2), ffoot=(14, 0, 16), lash=sway(.5))], True, \
        "扛着鞭子坐在铺盖卷上，脚尖打拍子", [0, 0, 0, 2, 0, 2, 1, 1, 1, 3, 1, 3, 1, 1, 0, 0]
    D = lambda x, h, stick, lash, lean=0.0, **k: dict(down=True, nhand=(x, h, stick, "fist"), stick=stick, lash=lash, chest=(lean, 27), head=(1.5 + lean * 1.4, 28), **k)
    An["crack"] = [
        dict(D(7, 27, 116, [(-4, -7), (-6, -16), (-5, -24), (-7, -30)]), down=False),
        dict(D(3.5, 29, 140, [(-5, -6), (-7, -15), (-3, -24), (3, -31)], -1.6), down=False),
        D(10, 31, 82, [(-9, 0), (-19, -4), (-27, -12), (-32, -20)], .4),
        D(13, 28, 38, [(-7, 9), (1, 15), (9, 10), (13, 3)], 2),
        D(14, 24, 14, [(4, 1.6), (8, 1), (12, -1)], 2.6, dust=[(54, 35), (51, 25), (55, 29)]),
        D(14, 22, 9, [(5, -5), (4, -14), (8, -22), (12, -25)], 2.4),
        D(11, 26, 62, [(4, -8), (6, -18), (3, -28), (6, -36)], .8),
    ] + [dict()], False, "招牌动作：抡起鞭子往前甩一鞭，啪的一声，再慢慢收回肩上", [0, 0, 1, 1, 2, 3, 4, 4, 5, 5, 5, 6, 0, 7]
    ST = dict(sit=False, hip=(-.4, 15.4), chest=(1.4, 29.4), head=(3, 30.4), nhand=(8.6, 24, 120, "fist"), fhand=(4, 16, 280, "fist"), nfoot=(4, 0, 0), ffoot=(-4.6, 0, 0))
    An["stand"] = [ST, dict(ST, chest=(1.4, 28.8), head=(3, 29.6), lash=sway(.5))], True, "站着歇脚：走路的地方把它当待机用", [0] * 6 + [1] * 6
    fr = []
    N, V = 14, 1.4
    for i in range(N):
        p = i / N
        w, w2 = math.sin(2 * math.pi * p), math.sin(4 * math.pi * p + .6)
        u = .5 * w2
        fr.append(dict(ST, hip=(-.4, 15.2 + u), chest=(1.8, 29.2 + u), head=(3.6 + .3 * w2, 30.2 + u), nhand=(8.8, 23.8 + u, 120, "fist"), fhand=(2.4 - 4.6 * w, 16.4 + abs(w), 270 - 20 * w, "fist"),
                       nfoot=step(p + .25, V, N, .62, 2.4), ffoot=step(p + .75, V, N, .62, 2.4), lash=sway(1.6 * w2), stick=120 + .8 * w2))
    An["walk"] = fr, True, "跟着牛走，每帧往前 1.4 像素，和牛一样快"
    F = dict(ST, front=True, hip=(0, 15.4), chest=(0, 29.4), nhand=(6.4, 23, 90, "fist"), fhand=(-6.6, 17, 250, "fist"), nfoot=(4, 0, 0), ffoot=(-4, 0, 0), ftoe=-1)
    An["turn"] = [
        dict(ST, face="front", head=(2.4, 30.4)),
        dict(F, face="front", head=(0, 30.4), stick=88, lash=[(2, -6), (4, -14), (3, -23), (5, -30)]),
        dict(F, face="back", head=(-2, 30.4), stick=68, lash=[(4, -6), (5, -15), (3, -24), (5, -31)]),
        dict(ST, mirror=True, lash=sway(-1.4)),
    ], False, "鞭子从这边肩膀倒到那边。最后一帧已经朝左：放完再翻面", [0, 0, 1, 1, 2, 2, 3]
    return An


def jiaoshu_anims():
    An = {}
    An["idle"] = [dict(), dict(shut=True, head=(-.6, 31)), dict(shut=True, head=(.6, 29.6), chest=(-5.6, 30.4)), dict(head=(-1.6, 33), chest=(-6.4, 31.4))], True, \
        "困得头往下点，点到底又惊醒", [0, 0, 0, 0, 0, 1, 1, 1, 2, 2, 2, 2, 2, 2, 3, 3, 0, 0]
    An["peer"] = [
        dict(head=(0, 33), chest=(-5.4, 31.6)),
        dict(head=(3, 35.6), chest=(-3.6, 32.8), fhand=(9, 42, 8, "flat")),
        dict(head=(5, 36.6), chest=(-2.6, 33.6), fhand=(11, 43.4, 4, "flat")),
        dict(shut=True, head=(-1.4, 30), chest=(-6.8, 30)),
        dict(shut=True, head=(-1.4, 30.4), chest=(-6.4, 30.4), nhand=(-3.4, 41.6, 30, "flat"), nside=1, ash=[(-10, 38), (5, 42)]),
        dict(shut=True, head=(-1.4, 30.4), chest=(-6.4, 30.4), nhand=(-.6, 42.4, 20, "flat"), nside=1, ash=[(-11, 33), (7, 37), (-9, 41)]),
        dict(head=(-1.2, 31.4), chest=(-6.2, 30.8), ash=[(-13, 26), (9, 30), (-12, 34)]),
    ], False, "招牌动作：伸长脖子、手搭着额头看饭来了没有；没来，缩回去挠头，挠下一头灰", [0, 1, 2, 2, 2, 2, 2, 1, 3, 3, 3, 4, 5, 4, 5, 6, 0]
    return An


WHO = {"zhengyi": zhengyi, "dakeng": lambda **k: twin("da", **k), "erkeng": lambda **k: twin("er", **k), "manyi": manyi, "yange": yange,
       "dunzi": dunzi, "piaojie": piaojie, "zhiyuan": zhiyuan, "niu": niu,
       "diansao": diansao, "bianshu": bianshu, "jiaoshu": jiaoshu}
INFO = {
    "zhengyi": dict(note="蒸姨：面铺窗口里捞面，不抓人", works="窗台约 22 格高，腰以下会被挡住"),
    "dakeng": dict(note="大坑（头上扎布条）：坐着吃面，不抓人", seat=SEAT),
    "erkeng": dict(note="二坑（翘一撮头发）：坐着吃面，不抓人", seat=SEAT),
    "manyi": dict(note="满姨：趴在长凳上午睡，不抓人", seat=SEAT, works="长凳从脚底往左 27 格到往右 19 格；throw / wheel 坐矮凳，转盘已经画在图里"),
    "yange": dict(note="檐哥：仰在屋脊上睡觉，不抓人", works="脚底那条线就是屋脊"),
    "dunzi": dict(note="墩子：拿瓢给牛泼水，不抓人", works="水桶已经画在图里"),
    "piaojie": dict(note="漂姐：拉绳吊水，不抓人", works="绳子在脚底往右 12 格，直通画面顶上，场景里的绳子接着往上画"),
    "zhiyuan": dict(note="小职员：拘谨地吃面，不抓人", seat=SEAT),
    "niu": dict(note="牛，不抓人", walk=14),
    "diansao": dict(note="店嫂：车马店的，喂牛，不抓人", works="脚边的草堆已经画在图里"),
    "bianshu": dict(note="鞭叔：赶牛车的，坐在路边等装货，不抓人", walk=14, works="屁股底下的铺盖卷已经画在图里，别再放凳子"),
    "jiaoshu": dict(note="焦叔：守窑的，抱着膝盖坐在小床上等饭，不抓人", seat=BED, works="坐在 9 格高的小床上，床从脚底往左 23 格到往右 21 格"),
}
ANIMS = {n: globals()[n + "_anims"] for n in WHO}


def render(job):
    name, kw = job
    kw = dict(kw)
    canvas(name)
    mir = kw.pop("mirror", False)
    a, eye = WHO[name](**kw)
    a[A.FY + 1:] = 0                                    # 不许伸进地面
    if mir:                                             # 绕脚底那一列翻
        b = np.zeros_like(a)
        for x in range(A.W):
            if 0 <= 2 * A.FX - x < A.W:
                b[:, 2 * A.FX - x] = a[:, x]
        a = b
    return a, eye


def group(path, k=4):
    """十四个人、牛和章鱼站两排。凳子、桌子、灶台只是垫着看的，不是正式的图"""
    from PIL import ImageDraw
    o = Image.new("RGBA", (480, 172), (222, 200, 184, 255))
    d = ImageDraw.Draw(o)
    Y = (82, 166)
    for y in Y:
        d.rectangle((0, y + 1, 480, y + 3), fill=(150, 95, 100))
    d.rectangle((0, Y[1] + 4, 480, 172), fill=(128, 78, 86))
    top, low = (152, 114, 86), (116, 86, 68)

    def plank(x, y, a, b, h):
        d.rectangle((x + a, y - h + 1, x + b, y - h + 2), fill=top)
        for q in (x + a + 2, x + b - 3):
            d.rectangle((q, y - h + 3, q + 1, y), fill=low)

    def put(n, x, row, anim="idle", i=0, flip=False):
        f = A.OUT / n / f"{n}.png"
        j = json.loads(f.with_suffix(".json").read_text(encoding="utf-8"))
        (w, h), (ax, ay), q = j["frame"], j["anchor"], j["anims"][anim]["frames"][i] if n != "octo" else 0
        c = j.get("cols", 1)
        im = Image.open(f).convert("RGBA").crop((q % c * w, q // c * h, q % c * w + w, q // c * h + h))
        if flip:
            im, ax = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT), w - 1 - ax
        b = im.getbbox()
        o.alpha_composite(im.crop(b), (x - ax + b[0], Y[row] - ay + b[1]))
    put("sand_piaojie", 20, 0, "haul", 4)
    d.rectangle((86, 63, 118, 82), fill=low), d.rectangle((84, 61, 120, 63), fill=top)          # 灶台
    put("sand_zhengyi", 78, 0, "scoop", 3)
    plank(150, Y[0], -10, 2, SEAT), plank(208, Y[0], -2, 10, SEAT), plank(236, Y[0], -9, 2, SEAT)
    put("sand_dakeng", 150, 0, "eat", 7), put("sand_erkeng", 208, 0, "eat", 4, True), put("sand_zhiyuan", 236, 0, "eat", 2)
    put("sand_dunzi", 292, 0, "splash", 7)
    put("sand_niu", 392, 0, "swish", 3, True)
    put("sand_yange", 30, 1)
    plank(92, Y[1], -26, 19, SEAT)
    put("sand_manyi", 92, 1)
    for n, x in dict(kid=136, counter=172, porter=234, pacer=276, sentry=320, dozer=366).items():
        put("sand_" + n, x, 1)
    put("octo", 432, 1)
    o.resize((o.width * k, o.height * k), 0).convert("RGB").save(path)


def group2(path, k=5):
    """后来补的三个，和豆子、满姨、牛站在一起。小床、长凳只是垫着看的"""
    from PIL import ImageDraw
    o = Image.new("RGBA", (400, 76), (222, 200, 184, 255))
    d = ImageDraw.Draw(o)
    d.rectangle((0, 71, 400, 76), fill=(150, 95, 100))
    for x, a, b, h in ((222, -23, 21, BED), (320, -26, 19, SEAT)):
        d.rectangle((x + a, 71 - h, x + b, 72 - h), fill=(152, 114, 86))
        for q in (x + a + 2, x + b - 3):
            d.rectangle((q, 73 - h, q + 1, 70), fill=(116, 86, 68))
    for n, x, anim, i, flip in (("diansao", 24, "feed", 4, False), ("niu", 104, "idle", 0, True), ("bianshu", 172, "idle", 0, False), ("jiaoshu", 222, "idle", 0, False),
                                ("kid", 268, "idle", 0, True), ("manyi", 320, "idle", 0, False), ("bianshu", 370, "walk", 11, False)):
        f = A.OUT / f"sand_{n}" / f"sand_{n}.png"
        j = json.loads(f.with_suffix(".json").read_text(encoding="utf-8"))
        (w, h), (ax, ay), c, q = j["frame"], j["anchor"], j["cols"], j["anims"][anim]["frames"][i]
        im = Image.open(f).convert("RGBA").crop((q % c * w, q // c * h, q % c * w + w, q // c * h + h))
        if flip:
            im, ax = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT), w - 1 - ax
        b = im.getbbox()
        o.alpha_composite(im.crop(b), (x - ax + b[0], 70 - ay + b[1]))
    o.resize((o.width * k, o.height * k), 0).convert("RGB").save(path)


if __name__ == "__main__":
    from multiprocessing import Pool
    A.WHO, A.ANIMS, A.INFO, A.render = WHO, ANIMS, INFO, render
    with Pool(4) as pool:
        for n in [a for a in sys.argv[1:] if a in ANIMS] or list(ANIMS):
            canvas(n)
            print(n, A.build(n, pool), "帧")
            f = A.OUT / f"sand_{n}" / f"sand_{n}.json"
            f.write_text(f.read_text(encoding="utf-8").replace("tools/sand_folk_art.py", "tools/sand_town_folk_art.py"), encoding="utf-8")
    group(A.OUT / "sand_zhengyi" / "_preview" / "槐树下_合影.png")
    group2(A.OUT / "sand_diansao" / "_preview" / "后补三个_合影.png")
