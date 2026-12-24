#!/usr/bin/env python3
"""暗渠的四个人 → art/characters/sand_<名字>/。以后改他们只改这一个文件。名字和 docs/砂岩星球/暗渠.json 的 people 一致。

dredger 淘叔（下井淘泥，背是在矮洞里弯出来的，头上顶一盏小油灯）、roper 绳姨（肩上斜挎一大盘绳子）、
canalkid 小渠（穿大人的褂子，袖子长出一截，怕黑）、jarkeeper 缸掌柜（长得像一口缸，帽子像缸盖）。
画布、手脚、出图都借 sand_folk_art.py 和 sand_town_folk_art.py 的，那两边一个字没改，画风和格式一样。

坐着的都是凳面离地 10 格（和陶瓦镇的面摊一样）。碗、铲子、绳子、小火炉画在图里。
用法（在 云/ 下）：
  "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" tools/sand_canal_folk_art.py [名字 ...]
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sand_town_folk_art as T  # noqa: E402
from sand_town_folk_art import A, MID, SEAT, arm, bowl, cord, leg  # noqa: E402
from sand_folk_art import Cel, folds, keys, near, ramp, rot  # noqa: E402

A.MATS.update({
    "moss":  ramp(.44, .70, .050, 128, 106),      # 绳姨的头巾、背心，一家三口身上都有一点：淡苔绿
    "glaze": ramp(.36, .62, .062, 42, 68),        # 缸掌柜的袍子：酱釉
    "flame": ramp(.70, .93, .110, 60, 92),
})
A.NAMES[:] = list(A.MATS)
MID.clear()
MID.update({n: i + 1 for i, n in enumerate(A.NAMES)})


def blob(c, x, h, r, mat="mud", bias=.1):
    c.ell(x, h, r * 1.15, r, mat, bias)


def eat_stuff(c, p):
    """端着的碗和筷子"""
    if p["bowl"]:
        bowl(c, *p["bowl"])
    if p["stick"]:
        x0, h0, (x1, h1) = p["nhand"][0], p["nhand"][1] + 1, p["stick"]
        c.ribbon([(x0, h0), ((x0 + x1) / 2, (h0 + h1) / 2), (x1, h1)], .66, .66, "wood", -.3)


# ===================================================================== 淘叔：背弯着直不起来，两撇大胡子，头上一盏小油灯
D_HEAD = [
    "....xwwwww.....",
    "..yyxxxwwwww...",
    ".yyyxxxxwwwww..",
    ".FFEEEDDDDCCC..",
    ".EEEDDDDCCCCB..",
    ".yxwdddcccOoc..",
    ".xwdeccccdOocc.",
    ".xwdecccddddde.",
    "..wcccddczydde.",
    "..bccdczyyyxc..",
    "...bccyyyxyxx..",
    "....bbyybbbyx..",
    ".....byx..yx...",
    "......x........",
]
D_SHUT = D_HEAD[:5] + [".yxwdddccccac..", ".xwdeccccaaccc."] + D_HEAD[7:]
DRE = dict(hip=(-1, 15), chest=(5, 30), head=(11, 30), shut=False, nhand=(18.4, 24, 60, "fist"), fhand=(20.4, 30, 60, "fist"), pole=(21.6, 41, 21.6, 3), scoop=-90, load=0, fall=(), splat=0,
           nfoot=(3, 0, 0), ffoot=(-5, 0, 0), flame=0, sit=False, bowl=None, stick=None, pile=0)


def scoop(c, x, h, ang, load):
    """长把淘泥勺：头上一个编的半圆兜"""
    P = rot((x, h), ang)
    if load:
        c.ell(*P(4.2, 2.0), 5.4, 3.6, "mud", .14, ang)
    c.ell(*P(4, 1.4), 6.2, 4.6, "straw", .06, ang, lambda u, v: np.where(np.abs((u * 2.2 + 4) % 1 - .5) < .14, -.22, 0), lambda u, v: v < .15)


def dredger(**kw):
    p = {**DRE, **kw}
    c = Cel()
    hip, ch, hd = p["hip"], p["chest"], p["head"]
    if p["sit"]:
        hip = (-3, SEAT + 4)
    for x, h, r in p["fall"]:
        blob(c, x, h, r)
    if p["pile"]:
        c.ell(-27, 0, 7.0, 3.4 * p["pile"], "mud", .1)
    if p["sit"]:
        leg(c, (hip[0] + 2, hip[1]), (11, 0, 0), "linen", False, 8.0, 3.2, "skin", 1, .55)
    else:
        leg(c, (hip[0] - 1.6, hip[1]), p["ffoot"], "linen", False, 7.4, 3.2, "skin", 1, .42)
        leg(c, (hip[0] + 1.6, hip[1]), p["nfoot"], "linen", True, 7.4, 3.5, "skin", 1, .42)
    behind = p["pole"] and p["pole"][2] < 0              # 甩到身后去的时候，把子从脖子后头过
    if behind:
        c.pole(*p["pole"])
        scoop(c, p["pole"][2], p["pole"][3], p["scoop"], p["load"])
    arm(c, (ch[0] + 3, ch[1] - 4), p["fhand"], "sand", False, -1, 8.4, 2.9, 1.05, .45)

    def mat(s, t):
        m = np.full(s.shape, MID["sand"])
        m[t > .80 + .05 * np.sin(s * 5 + 1)] = MID["mud"]           # 下摆常年是泥
        return m
    c.ribbon([ch, ((ch[0] + hip[0]) / 2 - 3.4, (ch[1] + hip[1]) / 2 + 3.4), (hip[0], hip[1] - 2)], lambda t: 5.0 + 3.0 * math.sin(t * 2.7), lambda t: 5.4 + 1.8 * math.sin(t * 2.6), mat, 0,
             folds([(.1, .3, .4, .13), (-.5, -.4, .5, .10)]))
    if p["sit"]:
        leg(c, (hip[0] + 1, hip[1] - .3), (6.4, 0, 0), "linen", True, 8.2, 3.5, "skin", 1, .55)
    c.ribbon([(hd[0] - 3, hd[1] + 3), (ch[0], ch[1] - 1)], 3.0, 3.0, "skin", -.08)
    eat_stuff(c, p)
    c.rows(D_SHUT if p["shut"] else D_HEAD, hd[0] - 7, hd[1] + 11, keys(hair="hair", cloth="moss"))
    x, h = near(hd[0]) + 2, near(hd[1]) + 13                         # 小油灯：一个小碟，一点火
    for i in range(6):
        c.cell(A.FX + x + i - 1, A.FY - h + 1, "clay", 4 - i // 2)
    for i in range(4):
        c.cell(A.FX + x + i, A.FY - h + 2, "clay", 2 - i // 2)
    if not p["splat"]:
        f = p["flame"]
        for i, j, v in ((2, 0, 3), (3, 0, 2), (2, 1, 4), (3, 1, 3), (2 + (f > 0), 2, 4), (2 + (f > 0), 3, 3) if f != 1 else (3, 2, 4)):
            c.cell(A.FX + x + i, A.FY - h - j, "flame", v)
    if p["splat"]:                                       # 一坨泥掉在自己头上
        c.ell(hd[0] + 1, hd[1] + 12.6, 6.6, 3.2, "mud", .12)
        c.ribbon([(hd[0] - 3, hd[1] + 12), (hd[0] - 4.4, hd[1] + 9 - p["splat"])], 1.3, 1.0, "mud", .05)
        c.ribbon([(hd[0] + 5, hd[1] + 12), (hd[0] + 6, hd[1] + 9.6 - p["splat"])], 1.2, .9, "mud", 0)
    if p["pole"] and not behind:
        c.pole(*p["pole"])
        scoop(c, p["pole"][2], p["pole"][3], p["scoop"], p["load"])
    arm(c, (ch[0] - 2, ch[1] - 4), p["nhand"], "sand", True, -1, 8.6, 3.2, 1.1, .45)
    return c.down(), None


# ===================================================================== 绳姨：肩膀宽、胳膊粗，斜挎一大盘绳子，两脚叉开站着
R_HEAD = [
    "....FFEE.......",
    "..FFFEEEDDD....",
    ".FFEEEDDDDDC...",
    ".FEEEDDDDDCCC..",
    ".EEDDDDDCCCCB..",
    ".DDxxwdcccOoc..",
    ".CCxwdeccccOocc",
    "..xwddeccdccddd",
    "..xwcdeecddcddd",
    "...bccdddbaabb.",
    "....bccddccbb..",
    ".....bbcccb....",
]
R_HEAD[6] = ".CCxwdecccOocc."
R_SHUT = R_HEAD[:5] + [".DDxxwdcccccc..", ".CCxwdeccaaacc."] + R_HEAD[7:9] + ["...bccddaccbb..", "....bccdaaab..."] + R_HEAD[11:]
ROP = dict(hip=(0, 18), chest=(.5, 34), head=(3.6, 34.6), shut=False, nhand=(11, 26, 30, "fist"), fhand=(15, 32, 30, "fist"), coil=True, rope=0.0, tail=0.0, nfoot=(6, 0, 0), ffoot=(-6.5, 0, 0),
           sit=False, bowl=None, stick=None, spare=0.0)
WELL = 17                                                # 绳子在脚底前面几格往下垂


def coil(c, x, h, ang=-20, ry=14.5):
    """一大盘绳子，斜挎着：从肩膀到另一边胯，一圈挨一圈"""
    c.ell(x, h, 9.8, ry, "hay", -.12, ang, lambda u, v: np.where(np.abs(np.hypot(u, v) - .80) < .055, -.34, 0), lambda u, v: np.hypot(u, v) > .60)


def roper(**kw):
    p = {**ROP, **kw}
    c = Cel()
    hip, ch, hd = p["hip"], p["chest"], p["head"]
    n, f = p["nhand"], p["fhand"]
    if p["sit"]:
        hip = (-3, SEAT + 4)
        leg(c, (hip[0] + 2, hip[1]), (11, 0, 0), "slacks", False, 8.0, 3.2)
    else:
        leg(c, (hip[0] - 2, hip[1]), p["ffoot"], "slacks", False, 8.6, 3.8, "wood", -1)
        leg(c, (hip[0] + 2, hip[1]), p["nfoot"], "slacks", True, 8.6, 4.0)
        cord(c, [(f[0] + 1, f[1]), (WELL + p["rope"], f[1] - 7), (WELL, 12), (WELL, -1)], "hay", 1)       # 往井里去的
    arm(c, (ch[0] + 4, ch[1] - 4), f, "apron", False, -1, 8.0, 3.0, 1.05, .30)

    def mat(s, t):
        m = np.full(s.shape, MID["apron"])
        m[(t > .16) & (s < .62)] = MID["moss"]                       # 背心
        m[t > .88] = MID["rust"]
        return m
    c.ribbon([ch, ((ch[0] + hip[0]) / 2 - (1.6 if p["sit"] else .2), (ch[1] + hip[1]) / 2), (hip[0], hip[1] - 1.5)], lambda t: 7.0 - 1.6 * t + .8 * math.sin(t * 3), lambda t: 7.0 - 1.4 * t + 1.6 * math.sin(t * 2.6) * (t < .9), mat, 0,
             folds([(.1, .15, .3, .12)]))
    if p["sit"]:
        leg(c, (hip[0] + 1, hip[1] - .3), (6.4, 0, 0), "slacks", True, 8.2, 3.6)
    c.ribbon([(hd[0] - 1.4, hd[1] + 1), (ch[0], ch[1] - 1)], 2.8, 2.8, "skin", -.06)
    a = p["tail"]                                        # 头巾在脑后打的结，两条尾巴
    c.ribbon([(hd[0] - 6, hd[1] + 6), (hd[0] - 9.6, hd[1] + 3 + a), (hd[0] - 10.6 - a, hd[1] - 2 + a)], lambda t: 1.3 + .7 * t, lambda t: 1.3 + .7 * t, "moss", -.05)
    c.ribbon([(hd[0] - 6, hd[1] + 6), (hd[0] - 9.0, hd[1] + 5.4 + a), (hd[0] - 13, hd[1] + 2.6 + a * 1.5)], lambda t: 1.2 + .7 * t, lambda t: 1.2 + .7 * t, "moss", .12)
    if p["coil"]:
        k = (ch[0] - hip[0]) * 2.4                        # 身子弯下去，绳子跟着斜
        coil(c, (ch[0] + hip[0]) / 2 - 1.0, (ch[1] + hip[1]) / 2 - .6, -18 - k)
    eat_stuff(c, p)
    c.rows(R_SHUT if p["shut"] else R_HEAD, hd[0] - 6, hd[1] + 11, keys(hair="dark", cloth="moss"))
    if not p["sit"]:
        cord(c, [(n[0] + 1, n[1]), ((n[0] + f[0]) / 2 + 2, (n[1] + f[1]) / 2 - 1.4), (f[0] + 1, f[1])], "hay", 2)       # 两手中间那段
        cord(c, [(n[0], n[1]), (n[0] - 3, n[1] - 7 - p["spare"]), (hip[0] + 3, hip[1] - 1 - p["spare"]), (hip[0] - 3, hip[1] - 1)], "hay", 1)
    arm(c, (ch[0] - 2.4, ch[1] - 4), n, "apron", True, -1, 8.2, 3.6, 1.15, .30)
    return c.down(), None


# ===================================================================== 小渠：小小一个，褂子是大人的，袖子长出一截，头顶一撮毛
K_HEAD = [
    "...zyyxxx....",
    "..zyyyxxxxw..",
    ".zyyyxxxxxww.",
    ".yyyxxwwccw..",
    ".yxxwccccOOc.",
    ".xxdeccccOoc.",
    ".xwcedcccOocc",
    "..ccdddccdddd",
    "..bccdddcbbc.",
    "...bccddccb..",
    "....bbbbb....",
]
K_WIDE = K_HEAD[:4] + [".yxxwcccOOOc.", ".xxdecccOOoc.", ".xwcedccOOocc", "..ccdddccdddd", "..bccdddaabc.", "...bccddaab.."] + K_HEAD[10:]
K_PROUD = K_HEAD[:4] + [".yxxwccccccc.", ".xxdeccccccc.", ".xwcedccaaacc", "..ccdddccdddd", "..bccddccaac.", "...bccdaacb.."] + K_HEAD[10:]
CKID = dict(hip=(0, 9), chest=(0, 18), head=(1, 19), face="ok", back=False, tuft=0.0, up=0.0, nhand=(.6, 8.4), fhand=(5.4, 9), nflap=(.6, -5.6), fflap=(1.4, -5), nfoot=(2.4, 0, 0), ffoot=(-2.4, 0, 0),
            drop=(), sit=False, bowl=None, stick=None, lamp=False, over=False)


def sleeve(c, sh, spec, flap, near_, side=-1):
    """长出手外头的袖子：手不露，袖口空着一截耷拉下来"""
    e, z = A.ik(sh, spec[:2], 4.8, 4.8, side)
    dim = .04 if near_ else -.24
    q = (z[0] + flap[0], z[1] + flap[1])
    c.ribbon([z, ((z[0] + q[0]) / 2 + .4, (z[1] + q[1]) / 2), q], lambda t: 1.9 + .5 * t, lambda t: 1.9 + .5 * t, "sand", dim - .06)
    c.ribbon([sh, e, z], 2.3, 2.1, "sand", dim)


def canalkid(**kw):
    p = {**CKID, **kw}
    c = Cel()
    u = p["up"]
    hip, ch, hd = (p["hip"][0], p["hip"][1] + u), (p["chest"][0], p["chest"][1] + u), (p["head"][0], p["head"][1] + u - 1.6)
    if p["sit"]:                                         # 凳子高，脚够不着地
        hip = (-2, SEAT + 3)
        leg(c, (hip[0] + 2, hip[1] - .5), (*p["ffoot"][:2], 0), "linen", False, 5.0, 2.0, "skin", 1, .3)
    else:
        for near_, f in ((False, p["ffoot"]), (True, p["nfoot"])):
            leg(c, (hip[0] + (1.4 if near_ else -1.4), hip[1]), (f[0], f[1] + u, f[2]), "linen", near_, 4.4, 2.0, "skin", 1, .3)
    sleeve(c, (ch[0] + 2.4, ch[1] - 3), p["fhand"] if not p["sit"] and u == 0 else (p["fhand"][0], p["fhand"][1] + u), p["fflap"], False)

    def mat(s, t):
        m = np.full(s.shape, MID["sand"])
        m[np.abs(t - .52) < .06] = MID["moss"]                       # 拿根布条当腰带
        return m
    lo = hip[1] - (4 if p["sit"] else 5.2)
    c.ribbon([ch, ((ch[0] + hip[0]) / 2 - .4, (ch[1] + lo) / 2), (hip[0] + (2 if p["sit"] else 0), lo)], lambda t: 3.8 + 2.4 * t, lambda t: 3.8 + 2.2 * t, mat, 0, folds([(-.1, -.2, .5, .14)]))
    c.ribbon([(hd[0], hd[1] + 2), (ch[0], ch[1] - 1.4)], 1.8, 1.8, "skin", -.2)
    if p["sit"]:
        leg(c, (hip[0] + 2.6, hip[1] - 1), (*p["nfoot"][:2], 0), "linen", True, 5.0, 2.1, "skin", 1, .3)
    if p["lamp"]:
        lx, lh = near(p["nhand"][0]) - 1, near(p["nhand"][1]) + 3
        for i in range(6):
            c.cell(A.FX + lx + i, A.FY - lh, "clay", 4 - i // 2)
        for i in range(4):
            c.cell(A.FX + lx + 1 + i, A.FY - lh + 1, "clay", 2 - i // 2)
        for i, j, v in ((3, 1, 3), (4, 1, 2), (3, 2, 4), (4, 2, 3), (3 + (p["lamp"] > 1), 3, 4)):
            c.cell(A.FX + lx + i, A.FY - lh - j, "flame", v)
    eat_stuff(c, p)
    t = p["tuft"]
    k = -1 if p["back"] else 1
    c.ribbon([(hd[0] - k, hd[1] + 9), (hd[0] - k * (1.4 + t * .4), hd[1] + 13), (hd[0] - k * (3.6 + t), hd[1] + 15.6 - abs(t) * .5)], lambda q: 1.5 + .5 * math.sin(q * 3), lambda q: 1.5 + .5 * math.sin(q * 3), "brown", .1)
    c.rows({"ok": K_HEAD, "wide": K_WIDE, "proud": K_PROUD}[p["face"]], hd[0] - 6, hd[1] + 10, keys(hair="brown"), p["back"])
    for x, h in p["drop"]:
        for i in range(2):
            for j in range(3):
                c.cell(A.FX + near(x) + i, A.FY - near(h) + j, "water", 4 - i if j else 3)
    sleeve(c, (ch[0] - 1.6, ch[1] - 3), (p["nhand"][0], p["nhand"][1] + (0 if p["sit"] else u)), p["nflap"], True)
    return c.down(), None


# ===================================================================== 缸掌柜：人像一口缸，肩上一圈釉往下淌，帽子像缸盖
J_HEAD = [
    ".....34......",
    ".....32......",
    "...3443221...",
    ".34443332211.",
    "2211111111100",
    "..xwccccOoc..",
    "..wcdcccOocc.",
    "..ccddccdddde",
    "..bcdddccddd.",
    "...ccddzyyx..",
    "....bczyx....",
]
J_SHUT = J_HEAD[:5] + ["..xwcccccccc.", "..wcdccaaacc."] + J_HEAD[7:]
JAR = dict(sq=0.0, lean=0.0, head=(1.4, 37), shut=False, nhand=(13, 19, 330, "fist"), fhand=(13, 26, 0, "flat"), fan=20, pot="stove", bowl=None, tea=None, puff=(), full=False)
STOVE = 20


def stove(c):
    """小火炉：敞着口，里头红的"""
    c.ribbon([(STOVE, 9.6), (STOVE, 4), (STOVE, 0)], lambda t: 5.6 - 1.4 * math.sin(t * 2.2) + .6 * t, lambda t: 5.6 - 1.4 * math.sin(t * 2.2) + .6 * t, "clay", .02)
    c.ell(STOVE - 1, 3.4, 2.6, 2.0, "flame", .1)


def teapot(c, x, h, ang):
    """长嘴茶壶，嘴在前头"""
    P = rot((x, h), ang)
    c.ribbon([P(3, -1), P(7, 1.5), P(11, 5.6), P(14.5, 7.4)], lambda t: 1.6 - .7 * t, lambda t: 1.6 - .7 * t, "tile", .12)
    c.ribbon([P(-3, 4), P(-5.4, 8.4), P(0, 10.2), P(3.4, 5)], .9, .9, "wood", .05)
    c.ell(*P(0, 0), 5.0, 4.4, "tile", .05, ang)
    c.ell(*P(0, 4.2), 2.6, 1.3, "tile", .2, ang)
    return P(14.8, 7.4)


def jarkeeper(**kw):
    p = {**JAR, **kw}
    c = Cel()
    q, ln, hd = p["sq"], p["lean"], p["head"]
    for near_, x in ((False, 3.6), (True, -4.4)):
        d = 0 if near_ else 1
        c.poly([(x - 2.4, 5), (x + 2.2, 5), (x + 5.2, 1.8), (x + 5.4, 0), (x - 2.8, 0)], "wood", lambda X, Y: np.where(X < x, 3, 2) - d)
    if p["pot"]:
        stove(c)
    top = 36 - q
    arm(c, (ln + 5, top - 7), p["fhand"], "glaze", False, -1, 7.6, 2.3, .95, .55)
    if p["pot"] == "stove":
        teapot(c, STOVE, 13.4, 0)

    def mat(s, t):
        m = np.full(s.shape, MID["glaze"])
        m[t < .33 + .07 * np.sin(s * 7 + .6) + .04 * np.sin(s * 15)] = MID["apron"]
        return m
    prof = lambda t: 4.4 + 9.0 * math.sin(min(1, t * 1.7 + .02) * 1.57) - 7.0 * max(0, t - .45) ** 1.3 * 1.7 + q * .5 * math.sin(t * 3)
    c.ribbon([(ln, top), (ln * .4, top * .55), (0, 3.4)], prof, prof, mat, 0, lambda s, t: np.where(np.abs(t - .965) < .035, -.16, 0) + np.where((s > -.62) & (s < -.44) & (t > .36) & (t < .7), .14, 0))
    c.ribbon([(ln - 4.6, top + .4), (ln + 4.6, top + .4)], 1.5, 1.5, "glaze", .2)           # 领子一圈，像缸口
    c.rows(J_SHUT if p["shut"] else J_HEAD, hd[0] - 6, hd[1] + 10, keys(hair="hair", hat="tile"))
    n = p["nhand"]
    if p["bowl"]:
        x, h = p["bowl"]
        bowl(c, x, h, False)
        if p["full"]:
            c.ribbon([(near(x) - 3, near(h) + 2.6), (near(x) + 3, near(h) + 2.6)], .8, .8, "ochre", 0)
    if p["pot"] == "hand":
        sp = teapot(c, n[0] + 1.6, n[1] - 9, p["fan"])
        if p["tea"]:
            tx, th = p["tea"]
            cord(c, [sp, (sp[0] + (tx - sp[0]) * .7, sp[1] - (sp[1] - th) * .22), (tx, sp[1] - (sp[1] - th) * .62), (tx, th)], "ochre", 3, .7)
    if p["pot"] == "stove" and p["fan"] is not None:     # 蒲扇
        P = rot(n[:2], p["fan"])
        c.ribbon([P(-2, 0), P(5, 0)], .8, .8, "wood", 0)
        c.ell(*P(9.4, 0), 5.6, 4.6, "straw", .16, p["fan"], lambda u, v: np.where(np.abs((v * 1.7 + 4) % 1 - .5) < .10, -.2, 0))
    for x, h, r in p["puff"]:
        c.ell(x, h, r * 1.3, r, "hair", .5)
    arm(c, (ln - 4.2, top - 8), n, "glaze", True, -1, 8.0, 2.7, 1.05, .55)
    return c.down(), None


# ===================================================================== 动作。idle 前两拍用同一帧
def dredger_anims():
    An = {}
    An["idle"] = [dict(), dict(chest=(5, 29.4), head=(11, 29.2), flame=1), dict(flame=2), dict(chest=(5, 29.4), head=(11, 29.2), flame=2, shut=True)], True, "拄着长把勺喘口气，头上的灯一跳一跳", [0, 0, 0, 2, 0, 0, 1, 1, 1, 3, 1, 1]
    H = lambda x, h: dict(nhand=(x, h, 30, "fist"))
    An["dredge"] = [
        dict(hip=(-1, 14), chest=(6, 27.4), head=(12.4, 27), nhand=(13, 19, 330, "fist"), fhand=(18, 16, 330, "fist"), pole=(5, 25, 29, 6), scoop=-36),
        dict(hip=(-2, 13), chest=(8, 24.6), head=(15, 23.4), nhand=(15, 15, 330, "fist"), fhand=(20, 12, 330, "fist"), pole=(8, 20, 32, 3.4), scoop=-20, nfoot=(4, 0, 0), ffoot=(-7, 0, 0)),
        dict(hip=(-2.4, 14), chest=(3, 28.4), head=(8.8, 28.6), nhand=(8, 17, 10, "fist"), fhand=(16, 19, 10, "fist"), pole=(2, 15, 29, 21), scoop=6, load=1, nfoot=(4, 0, 0), ffoot=(-7, 0, 0)),
        dict(hip=(-1, 15.4), chest=(2, 30.6), head=(7.4, 31.6), nhand=(8, 30, 60, "fist"), fhand=(12, 38, 60, "fist"), pole=(6, 25, 19, 47), scoop=52, load=1),
        dict(hip=(0, 15.4), chest=(3, 30), head=(8.6, 30.6), nhand=(5, 42, 90, "fist"), fhand=(10, 41, 90, "fist"), pole=(12, 38, -14, 47), scoop=172, load=1, fall=[(9, 50, 2.6)]),
        dict(hip=(0, 15), chest=(4.6, 29), head=(10.4, 29), nhand=(3, 39, 90, "fist"), fhand=(9, 40, 90, "fist"), pole=(11, 40, -20, 31), scoop=205, splat=.01, shut=True, fall=[(-26, 22, 3.6), (-30, 16, 2.0)]),
        dict(hip=(0, 15), chest=(4.6, 28.4), head=(10.4, 28), nhand=(3, 38, 90, "fist"), fhand=(9, 39, 90, "fist"), pole=(11, 39, -20, 29), scoop=215, splat=1.5, shut=True, pile=1),
        dict(splat=2.4, pile=1), dict(splat=2.4, shut=True, pile=1),
        dict(splat=2.4, shut=True, nhand=(12, 39.6, 120, "flat"), pile=1),
        dict(nhand=(16, 18, 300, "flat"), fall=[(19, 10, 2.6), (15, 4, 1.8)], shut=True, pile=1),
        dict(flame=1, pile=.8),
    ], False, "招牌动作：淘一勺泥往身后甩，掉了一坨在自己头上，灯也灭了，抹掉接着干", [0, 0, 1, 1, 2, 3, 4, 5, 6, 6, 7, 7, 7, 8, 7, 7, 9, 9, 10, 11, 11]
    S = dict(sit=True, pole=None, chest=(3, 27), head=(8, 27), bowl=(17, 21), fhand=(14, 19.6, 0, "flat"), nhand=(17, 25.6, 60, "fist"), stick=(18.4, 24))
    B = dict(S, chest=(4, 26.4), head=(8.6, 27), bowl=(17.6, 23.6), fhand=(14.4, 21.8, 10, "flat"), nhand=(20, 28, 150, "fist"), stick=(17, 27))
    An["sit"] = [dict(S), dict(S, chest=(3, 26.4), head=(8, 26.2), flame=1), dict(B), dict(B, shut=True, flame=1, nhand=(19.4, 27, 150, "fist"), stick=(16.4, 26)), dict(S, shut=True, flame=2)], True, \
        "坐着吃饭，灯也没摘", [0, 0, 0, 1, 1, 2, 3, 2, 3, 2, 3, 4, 4, 1, 4, 1]
    return An


def roper_anims():
    An = {}
    An["idle"] = [dict(), dict(chest=(.5, 33.4), head=(4, 33.8), tail=.6), dict(chest=(.5, 33.4), head=(4, 33.8), shut=True, tail=.6)], True, "站在井口，两手攥着往下放的绳子", [0, 0, 0, 0, 0, 1, 1, 2, 1, 1, 0, 0]
    An["tug"] = [
        dict(chest=(-1.4, 34), head=(1.6, 35.2), nhand=(9, 30, 40, "fist"), fhand=(13, 37, 40, "fist"), tail=-1),
        dict(chest=(1.4, 33.2), head=(5.2, 33.2), nhand=(11.6, 23.4, 20, "fist"), fhand=(15.4, 29, 20, "fist"), tail=1.4, rope=.8),
        dict(hip=(-2, 17), chest=(5, 30.6), head=(11, 28.6), nhand=(12.6, 22, 0, "fist"), fhand=(16.4, 26.4, 0, "fist"), tail=.4),
        dict(hip=(-2, 17), chest=(5, 30), head=(11, 27.6), nhand=(12.6, 21.6, 0, "fist"), fhand=(16.4, 26, 0, "fist"), tail=0),
        dict(hip=(-1.6, 16.6), chest=(6.6, 28.8), head=(13, 26.2), nhand=(14, 18, 340, "fist"), fhand=(17, 21, 340, "fist"), tail=2.2, rope=-.6),
        dict(shut=True, tail=-.4), dict(shut=True, head=(4.6, 33.0), chest=(.6, 33.4), tail=1),
    ], False, "招牌动作：拽两下绳子，弯腰等着；底下也拽了两下，她点点头", [0, 0, 1, 0, 1, 2, 2, 3, 3, 3, 2, 4, 2, 4, 2, 2, 5, 6, 5, 6, 5, 5]
    S = dict(sit=True, coil=False, chest=(1.6, 28.4), head=(5.6, 28.0), bowl=(15.6, 22), fhand=(12.6, 20.6, 0, "flat"), nhand=(15.6, 27, 60, "fist"), stick=(17, 25))
    B = dict(S, chest=(2.4, 28), head=(6.4, 27.6), nhand=(17.6, 30.4, 150, "fist"), stick=(14.4, 31))
    An["sit"] = [dict(S), dict(S, chest=(1.6, 27.8), head=(5.6, 27.2), tail=.6), dict(B), dict(S, shut=True), dict(S, shut=True, head=(5.6, 27.2), tail=.6),
                 dict(S, head=(4.6, 28.6), nhand=(17, 25.4, 350, "fist"), stick=(24.6, 24))], True, "坐着吃饭，吃两口，给对面的人夹一筷子", [0, 0, 0, 1, 2, 2, 3, 4, 3, 4, 1, 5, 5, 5, 0, 1]
    return An


def canalkid_anims():
    An = {}
    An["idle"] = [dict(), dict(chest=(0, 17.4), head=(1, 18.2)), dict(back=True, head=(-1.4, 19)), dict(back=True, head=(-1.4, 18.2), chest=(0, 17.4)), dict(tuft=.8)], True, "站着，袖子耷拉着，过一会儿回头看一眼黑的地方", \
        [0, 0, 0, 1, 1, 1, 0, 0, 0, 1, 1, 1, 4, 2, 2, 3, 3, 3, 2, 4]
    P_ = dict(chest=(-.6, 19), head=(-.4, 20.6), face="proud", nhand=(-3.4, 11.4), nflap=(2.4, -4), fhand=(5, 11.4), fflap=(-1, -4.4))
    C_ = dict(hip=(0, 6.4), chest=(2, 13), head=(4, 11.4), nhand=(2.6, 20), nflap=(5, 1.6), fhand=(9, 19), fflap=(3, -4), tuft=1.6)
    An["brave"] = [
        dict(P_), dict(P_, drop=[(0, 60)]), dict(P_, drop=[(0, 50)]),
        dict(P_, face="wide", head=(-.4, 19.4), drop=[(-5, 38), (4, 39)], tuft=2),
        dict(up=9, chest=(0, 18.4), head=(.4, 20), face="wide", nhand=(-6, 20), nflap=(-3, 4), fhand=(8, 20), fflap=(3, 4), nfoot=(4, 1.4, -20), ffoot=(-4, 0, -30), tuft=-2.6),
        dict(up=4, chest=(.6, 17.4), head=(1.4, 18.6), face="wide", nhand=(-4, 22), nflap=(-2.4, 5), fhand=(8, 22), fflap=(2, 5), nfoot=(4, 0, 0), ffoot=(-4, 0, -10), tuft=-3.4),
        dict(C_), dict(C_, head=(4.4, 11.4), nhand=(3, 20)),
        dict(C_, chest=(1.6, 14), head=(3.4, 13.4), nhand=(2.4, 15), nflap=(1.4, -4.4), fhand=(9, 14), fflap=(1, -4), face="wide", tuft=.4),
        dict(C_, chest=(1, 14), head=(-1, 13.4), nhand=(2.4, 15), nflap=(1.4, -4.4), fhand=(9, 14), fflap=(1, -4), face="wide", back=True, tuft=.4),
        dict(),
    ], False, "招牌动作：叉着腰说自己不怕黑，一滴水掉在头上，吓得蹦起来抱住头；看看没人，又叉起腰", [0, 0, 0, 1, 2, 3, 4, 5, 6, 7, 6, 7, 6, 8, 8, 9, 9, 9, 10, 0, 0, 0]
    S = dict(sit=True, chest=(0, 22.6), head=(3, 23), nfoot=(5.6, 2.6), ffoot=(8, 3.4), bowl=(12.6, 18), fhand=(9, 17), fflap=(1.4, -3.4), nhand=(9.6, 20.6), nflap=(1, -3.6), stick=(13.6, 22))
    An["sit"] = [dict(S), dict(S, nfoot=(7.6, 4), ffoot=(6, 2.4)), dict(S, chest=(1, 22), head=(4.6, 21.6), nhand=(11, 21.4), stick=(9.6, 22.6)), dict(S, chest=(1, 22), head=(4.6, 21), nhand=(11, 20.6), stick=(9.6, 21.8), nfoot=(7.6, 4), ffoot=(6, 2.4)),
                 dict(S, face="proud", nfoot=(7.6, 4), ffoot=(6, 2.4)), dict(S, face="proud")], True, "坐着吃饭，脚够不着地，一晃一晃", [0, 0, 1, 1, 2, 3, 2, 3, 5, 4, 4, 5, 5, 4, 0, 1]
    L = dict(sit=True, chest=(0, 22.6), head=(2.6, 23), nfoot=(5.6, 2.6), ffoot=(8, 3.4), nhand=(8.6, 18), nflap=(1, -3.6), fhand=(10, 17.4), fflap=(1, -3.4), lamp=1)
    An["wait"] = [dict(L), dict(L, lamp=2, chest=(0, 22), head=(2.6, 22.2)), dict(L, back=True, head=(-1.4, 23), lamp=2)], True, "以后用（傍晚）：坐着，两手捧一盏灯等人", [0, 0, 1, 0, 0, 1, 1, 0, 1, 1, 2, 2, 2, 0]
    return An


def jarkeeper_anims():
    An = {}
    An["idle"] = [dict(fan=350), dict(fan=16, nhand=(12.6, 20.4, 0, "fist"), sq=.4), dict(fan=350, puff=[(34, 24, 2.0)], sq=.6, head=(1.4, 36.2)), dict(fan=16, nhand=(12.6, 20.4, 0, "fist"), puff=[(35, 30, 2.6)], sq=.4),
                  dict(fan=350, puff=[(36, 37, 2.3)], shut=True)], True, "拿蒲扇扇炉子，壶嘴冒热气", [0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 1, 1]
    K = dict(pot="hand", fhand=(14, 14, 0, "flat"), bowl=(17, 15.6))
    An["pour"] = [
        dict(fan=None, nhand=(16, 23, 0, "fist"), fhand=(11, 20, 0, "flat"), bowl=(14, 21.6), lean=1),
        dict(K, nhand=(12, 30, 0, "fist"), fan=0, bowl=(20, 17.6), fhand=(17, 16, 0, "flat")),
        dict(K, nhand=(7, 46, 60, "fist"), fan=-6, head=(1, 37), lean=-.6, bowl=(24, 15.6), fhand=(18.6, 14.6, 0, "flat")),
        dict(K, nhand=(7, 48, 60, "fist"), fan=-24, head=(1, 37), lean=-.8, bowl=(24, 14), fhand=(18.6, 13, 0, "flat"), tea=(24, 16)),
        dict(K, nhand=(7, 48, 60, "fist"), fan=-26, head=(1, 37.6), lean=-1, bowl=(24, 13), fhand=(18.6, 12, 0, "flat"), tea=(24, 15), full=True, shut=True),
        dict(K, nhand=(7, 45, 60, "fist"), fan=4, head=(1, 37), lean=-.4, bowl=(24, 15), fhand=(18.6, 14, 0, "flat"), full=True),
        dict(fan=None, nhand=(16, 23, 0, "fist"), fhand=(12, 25, 0, "flat"), bowl=(15, 26.6), full=True),
        dict(fan=None, nhand=(8, 32.6, 20, "flat"), fhand=(9, 32, 20, "flat"), bowl=(11.4, 36), head=(.4, 37), lean=-1, shut=True),
        dict(fan=None, nhand=(8, 34.6, 30, "flat"), fhand=(9, 34, 40, "flat"), bowl=(10.6, 38.4), head=(-.6, 38), lean=-1.6, shut=True),
    ], False, "招牌动作：把壶举得老高，一条线倒进碗里，一滴不洒；倒完自己喝了", [0, 1, 2, 3, 3, 4, 3, 4, 4, 5, 5, 6, 6, 7, 8, 8, 8, 7, 0]
    return An


WHO = {"dredger": dredger, "roper": roper, "canalkid": canalkid, "jarkeeper": jarkeeper}
INFO = {
    "dredger": dict(note="淘叔：淘渠的，不抓人", seat=SEAT, works="长把勺画在图里。dredge 的水在脚底往前 25 到 38 格，泥甩在往后 20 到 34 格"),
    "roper": dict(note="绳姨：在井口放绳子，不抓人", seat=SEAT, works=f"绳子在脚底往前 {WELL} 格垂到地面，井口对准它，场景里的绳子接着往下画"),
    "canalkid": dict(note="小渠：怕黑，不抓人", seat=SEAT),
    "jarkeeper": dict(note="缸掌柜：在大缸里卖茶，不抓人", works=f"小火炉和茶壶画在图里，在脚底往前 14 到 26 格，场景里别再放"),
}
ANIMS = {n: globals()[n + "_anims"] for n in WHO}


def render(job):
    T.WHO.update(WHO)
    return T.render(job)


def group(path, names, k=5, w=420):
    """站一排，和陶瓦镇的人、警察、章鱼比个头。凳子只是垫着看的"""
    from PIL import ImageDraw
    o = Image.new("RGBA", (w, 78), (222, 200, 184, 255))
    d = ImageDraw.Draw(o)
    d.rectangle((0, 73, w, 78), fill=(150, 95, 100))
    for n, x, anim, i, flip in names:
        f = A.OUT / n / f"{n}.png"
        j = json.loads(f.with_suffix(".json").read_text(encoding="utf-8"))
        (fw, h), (ax, ay), q = j["frame"], j["anchor"], j["anims"][anim]["frames"][i]
        c = j.get("cols", 999)
        im = Image.open(f).convert("RGBA").crop((q % c * fw, q // c * h, q % c * fw + fw, q // c * h + h))
        if flip:
            im, ax = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT), fw - 1 - ax
        if anim in ("sit", "wait") and j.get("seat"):
            s, a, b = j["seat"], *((-10, 2) if not flip else (-2, 10))
            d.rectangle((x + a, 73 - s, x + b, 74 - s), fill=(152, 114, 86))
            for e in (x + a + 1, x + b - 2):
                d.rectangle((e, 75 - s, e + 1, 72), fill=(116, 86, 68))
        b = im.getbbox()
        o.alpha_composite(im.crop(b), (x - ax + b[0], 72 - ay + b[1]))
    o.resize((w * k, 78 * k), 0).convert("RGB").save(path)


def main(who, anims, info, render_, script):
    from multiprocessing import Pool
    A.WHO, A.ANIMS, A.INFO, A.render = who, anims, info, render_
    with Pool(4) as pool:
        for n in [a for a in sys.argv[1:] if a in anims] or list(anims):
            T.canvas(n)
            print(n, A.build(n, pool), "帧")
            f = A.OUT / f"sand_{n}" / f"sand_{n}.json"
            f.write_text(f.read_text(encoding="utf-8").replace("tools/sand_folk_art.py", script), encoding="utf-8")


if __name__ == "__main__":
    main(WHO, ANIMS, INFO, render, "tools/sand_canal_folk_art.py")
    group(A.OUT / "sand_dredger" / "_preview" / "暗渠_合影.png", [
        ("sand_dredger", 24, "idle", 0, False), ("sand_roper", 74, "idle", 0, False), ("sand_canalkid", 118, "idle", 0, False), ("sand_jarkeeper", 150, "idle", 4, False),
        ("sand_dredger", 214, "sit", 5, False), ("sand_canalkid", 254, "sit", 0, True), ("sand_roper", 276, "sit", 0, True),
        ("empire_xun_nan", 306, "idle", 0, False), ("sand_kid", 334, "idle", 0, False), ("sand_zhengyi", 362, "idle", 0, False)])
