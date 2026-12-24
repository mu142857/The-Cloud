#!/usr/bin/env python3
"""帝国警察（紫色披肩，作者 12-24 选定）→ art/characters/empire_<名字>/。以后改他们只改这一个文件。

xun_nan / xun_nv 巡逻的一男一女：同一套身子、同一套拍子，只有头发不一样，两个人走在一起是齐的。
cha 查人的（站着、坐着、午睡都在一张图里，折凳和桌子是单独的图），guan 管事的，flag 单旗。
和本地人反着来：本地人圆、歪、暖；他们直、硬、新、冷。披肩是一张单独的布：前后两条边各自算，下摆永远比身子晚半拍。

画布、手脚、缩小的办法借 sand_folk_art.py / sand_town_folk_art.py，那两个文件一个字没改。
姿势写在「脚底坐标」里：x 往前（右），h 离地多高。帧 80×68、脚底 (36,63)，一律 100ms 一帧，图里朝右，正侧面，不描边。
json 比本地人多一个 grip（hand 是同一列，给 cloud_steam 的代码用）：每帧攥着章鱼的那一点在哪 [x, y]，没抓着就是 null。

**硬规矩（12-24 主对话定的）：任何一帧都不许出现手臂伸直、斜着往前上方举。** 穿制服戴大檐帽的人摆这个姿势像行礼。
手肘要明显弯着，抓东西用拳头，手不高过下巴。加新动作以后跑 `--arms`，它会把伸得太直又往上举的帧列出来。

用法（在 云/ 下）："/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" tools/empire_folk_art.py [名字 ...]
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sand_town_folk_art as T  # noqa: E402
from sand_folk_art import Cel, hand, ik, keys, near, ramp, rot, smooth, step  # noqa: E402

A = T.A
A.MATS.update({
    "ink":    ramp(.22, .46, .030, 285, 262),     # 靴子、板子
    "white":  ramp(.62, .94, .014, 280, 240),     # 边、手套
    "violet": ramp(.28, .54, .085, 300, 288),     # 制服：镇上没有别的东西是这个颜色
    "ihair":  ramp(.26, .44, .020, 300, 330),     # 男的：很短的黑发
    "brass":  ramp(.58, .90, .070, 80, 98),       # 哨子
})
A.NAMES[:] = list(A.MATS)
A.MID.clear()
A.MID.update({n: i + 1 for i, n in enumerate(A.NAMES)})
MID = A.MID


# ===================================================================== 布
def edge(a, b, bend=(0, 0), wave=0.0, ph=0.0, n=90):
    """从 a 垂到 b 的一条边；bend 把中段推开，wave 是顺着往下传的波（上头不动，越往下越大）"""
    t = np.linspace(0, 1, n)
    k = 4 * t * (1 - t)
    d = np.array([b[0] - a[0], b[1] - a[1]], float)
    L = max(1e-6, math.hypot(*d))
    nx, nh = -d[1] / L, d[0] / L
    w = wave * t * np.sin(2 * math.pi * (t * .9 - ph))
    return np.stack([a[0] + d[0] * t + bend[0] * k + nx * w, a[1] + d[1] * t + bend[1] * k + nh * w], 1)


def sheet(c, bk, fr, mat, tone):
    """两条边中间绷一张布。mat、tone 是 (u, t) 的函数：u 从后边 0 到前边 1，t 从上 0 到下 1"""
    n = len(bk)
    k = 260
    ii = np.linspace(0, n - 1, 420)
    lo = np.minimum(ii.astype(int), n - 2)
    f = (ii - lo)[:, None]
    B, F = bk[lo] * (1 - f) + bk[lo + 1] * f, fr[lo] * (1 - f) + fr[lo + 1] * f
    TT, U = np.meshgrid(np.linspace(0, 1, 420), np.linspace(0, 1, k), indexing="ij")
    px = B[:, 0][:, None] * (1 - U) + F[:, 0][:, None] * U
    ph = B[:, 1][:, None] * (1 - U) + F[:, 1][:, None] * U
    i = np.floor((A.FY + 1 - ph) * A.S).astype(int)
    j = np.floor((A.FX + .5 + px) * A.S).astype(int)
    ok = (i >= 0) & (i < A.H * A.S) & (j >= 0) & (j < A.W * A.S)
    c.m[i[ok], j[ok]] = mat(U, TT)[ok]
    c.t[i[ok], j[ok]] = tone(U, TT)[ok]


def solid(name):
    return lambda u, t: np.full(u.shape, MID[name])


def flat(v):
    return lambda u, t: np.full(u.shape, float(v))


# ===================================================================== 头
FACE = ["wwvddcaaab.",      # 眼皮压着，一条平的
        "wvvddcOOob.",
        "wvdddccccbb",
        "vvddccccbb.",
        ".vdccbaab..",
        ".xdcccbb..."]
WIDE = ["wwvddccccb.", "wvvddcOOob.", "wvdddcOOobb", "vvddccccbb.", ".vdccbab...", ".xdcccbb..."]
SHUT = ["wwvddccccb.", "wvvddcaaab.", *FACE[2:]]
PUFF = ["wwvddcaaab.", "wvvddcOOob.", "wvdddddccbb", "vvdddeddcb.", ".vdddddcb..", ".xdcddcb..."]
FRONT = ["wvaaaccaaav",
         "wcoOdddoOcv",
         "wcdddedddcv",
         ".cddddddcb.",
         ".ccdaaadcb.",
         "..bccccbb.."]
FACES = dict(side=FACE, wide=WIDE, shut=SHUT, puff=PUFF, front=FRONT, back=FACE)


def nv(rows, kind):
    """女的：头发齐到下巴，切得很平"""
    r = [list(x) for x in rows]
    if kind == "front":
        for y in range(6):
            r[y][0], r[y][10] = "w", "v"
        for y in range(3, 6):
            r[y][1] = "w" if y == 5 else r[y][1]
        return ["".join(x) for x in r]
    for y in range(6):
        r[y][0], r[y][1] = "x", "w"
        r[y][2] = "v" if y < 5 else "w"
    return ["".join(x) for x in r]


def head(c, hd, kind, hat, woman):
    flip = kind == "back"
    x = near(hd[0]) - 5
    rows = FACES[kind]
    k = keys(hair="brown" if woman else "ihair")
    d = -1 if flip else 1
    if woman and kind != "front":                       # 脑后一个紧紧的髻：两个人的剪影就差这一点
        c.ell(near(hd[0]) - d * 6.6, near(hd[1]) - 3.0, 2.7, 2.7, "brown", .04)
    c.rows(nv(rows, kind) if woman else rows, x, hd[1], k, flip)
    cap(c, near(hd[0]) + hat[0], near(hd[1]) + 2 + hat[1], kind)


def cap(c, a, h, kind="side"):
    """平顶帽：上宽下窄，顶上一片平板"""
    flip = kind == "back"
    L, R = (a - 5, a + 5.6) if not flip else (a - 5.6, a + 5)
    face3 = lambda X, Y: np.array((3, 2, 1))[np.digitize((X - L) / (R - L), (.24, .66))]
    c.poly([(L, h + 3), (R, h + 3), (R, h - 1), (L, h - 1)], "violet", face3)
    c.poly([(L, h), (R, h), (R, h - 1), (L, h - 1)], "white", lambda X, Y: face3(X, Y) + 1)
    P = (a - 7, a + 9) if not flip else (a - 9, a + 7)
    if kind == "front":
        P = (a - 8, a + 8)
    c.poly([(P[0], h + 5), (P[1], h + 5), (P[1], h + 3), (P[0], h + 3)], "violet", lambda X, Y: np.where(Y > h + 4, 4, 1))


def eye_at(hd, kind, gaze):
    if gaze is None:                                    # 眨一下眼不算看不见；睡着、扣住头才写 gaze=None
        return None
    col = {"front": 5, "back": 2}.get(kind, 8)
    return [near(hd[0]) - 5 + col + A.FX, A.FY - near(hd[1]) + 1, gaze, {"front": 0, "back": -1}.get(kind, 1)]


# ===================================================================== 手脚
def trouser(c, hip, foot, near_, l=9.6, toe=1, side=1):
    A.leg(c, hip, foot, lambda s, t: np.where(t > .60, MID["ink"], MID["violet"]), "ink", near_, l, 2.7, 1.0, side, toe)


ARMS = []           # 这一帧画过的胳膊：(肩, 手, 伸直了几成)


def sleeve(c, sh, spec, near_, side=-1, l=9.6, w=2.3, fore=False):
    """fore=True 只画小臂和手：胳膊从披肩底下伸出来，再盖到披肩前面"""
    e, z = ik(sh, spec[:2], l, l, side)
    ARMS.append((sh, z, math.dist(sh, z) / (2 * l)))
    dim = .10 if near_ else -.16
    hand_(c, z, spec[2], spec[3], dim)
    pts = [e, z] if fore else [sh, e, z]
    q = pts[-2]
    pts[-1] = (q[0] * .1 + z[0] * .9, q[1] * .1 + z[1] * .9)
    c.ribbon(pts, w, w - .2, lambda s, t: np.where(t > (.80 if fore else .90), MID["white"], MID["violet"]), dim)
    return z


def hand_(c, p, ang, kind, dim):
    """白手套：借本地人的手，换个材质"""
    m = c.m.copy()
    c2 = Cel()
    hand(c2, p, ang, kind, dim, .95)
    on = c2.m > 0
    m[on] = MID["white"]
    c.m[:] = m
    c.t[on] = np.minimum(4, c2.t[on] + 1)


def blow(c, hd):
    """叼在嘴里的哨子：一截短管接一个圆肚子，手在底下托着，不挡它"""
    x, y = A.FX + near(hd[0]) + 5, A.FY - near(hd[1]) + 4
    for i, j, v in ((0, 0, 4), (1, 0, 4), (2, 0, 4), (3, 0, 4), (4, 0, 3), (5, 0, 3), (0, 1, 2), (1, 1, 2), (2, 1, 3), (3, 1, 4), (4, 1, 3), (5, 1, 1), (3, 2, 2), (4, 2, 2), (5, 2, 1)):
        c.cell(x + i, y + j, "brass", v)


def gust(c, lines):
    """哨音、叹气：几道短楔，往外变宽。第三项是粗细"""
    for (x0, h0), (x1, h1), *k in lines:
        k = k[0] if k else 1
        c.ribbon([(x0, h0), (x1, h1)], lambda t: k * (.6 + .6 * t), lambda t: k * (.6 + .6 * t), "white", .4)


# ===================================================================== 巡逻的
XUN = dict(hip=(0, 22.5), ch=(0, 48.5), hd=(0, 54), hat=(0, 0), face="side", body="side", gaze=0,
           hb=(-11, -19.5), hf=(10, -19.5), bb=(0, 0), bf=(0, 0), wave=0.0, ph=0.0,       # 披肩下摆的后角、前角（从脖子算起）
           tun=0.0, hem=13, nfoot=(-1.4, 0, 0), ffoot=(3.0, 0, 0), ntoe=1, ftoe=1, nhand=None, fhand=None, over=None, wh=(0, 0), grip=None, puff=None, al=9.6, tent=None, mouth=False, ol=7.6)


def cape(c, p, mat="violet"):
    x, h = p["ch"]
    fr = p.get("body") == "front"
    a, b = (x - 4.4, h), (x + 4.4, h)
    B, F = (x + p["hb"][0], h + p["hb"][1]), (x + p["hf"][0], h + p["hf"][1])
    bk, ff = edge(a, B, p["bb"], p["wave"], p["ph"]), edge(b, F, p["bf"], p["wave"] * .6, p["ph"] + .12)
    ln = max(8, (math.dist(a, B) + math.dist(b, F)) / 2)
    hem = 1 - 2.1 / ln
    sw = p["wave"] * .05
    sheet(c, bk, ff, lambda u, t: np.where(t > hem, MID["white"], MID[mat]),
          lambda u, t: np.where(t > hem, np.where(u < .5, 4, 3), 4 - np.digitize(u + sw * np.sin(6.28 * (t * .9 - p["ph"])), (.34, .62, .86))))
    if fr:                                              # 正面：前襟一道直缝
        m = (bk + ff) / 2
        q = int(len(m) * (hem - .02))
        sheet(c, m[:q] + (-.5, 0), m[:q] + (.5, 0), solid(mat), flat(0))


def xun(woman, **kw):
    p = {**XUN, **kw}
    c = Cel()
    hip, ch, hd = p["hip"], p["ch"], p["hd"]
    front = p["body"] == "front"
    if p["fhand"]:
        sleeve(c, (ch[0] + 1.6, ch[1] - 5), p["fhand"], False, l=p["al"])
    dx = 2.8 if front else 1.0
    trouser(c, (hip[0] + (-dx if front else dx), hip[1]), p["ffoot"], front, toe=p["ftoe"], side=p["ftoe"])
    trouser(c, (hip[0] + (dx if front else -dx), hip[1]), p["nfoot"], True, toe=p["ntoe"], side=p["ntoe"])
    # 长衣：直筒，下摆跟着晃一点
    top = (ch[0], ch[1] - 6)
    w0, w1 = 5.0, 5.8
    a = edge((top[0] - w0, top[1]), (hip[0] - w1 + p["tun"], p["hem"]), ((hip[0] - top[0]) * .25, 0))
    b = edge((top[0] + w0, top[1]), (hip[0] + w1 - .2 + p["tun"], p["hem"]), ((hip[0] - top[0]) * .25, 0))
    sheet(c, a, b, solid("violet"), lambda u, t: 2 - np.digitize(u, (.3, .68)))
    c.ribbon([(hd[0], hd[1] - 4), (ch[0], ch[1] - 1)], 2.8, 2.8, "skin", -.12)
    if p["tent"]:                                       # 披肩翻过来扣在头上：看不见脸，帽子还顶在尖上
        x, h = p["tent"]
        cape(c, {**p, "ch": (x, h)})
        if p["over"]:
            sleeve(c, (x + 2, h - 14), p["over"], True, 1, 7, 2.2, True)
        cap(c, near(x) + p["hat"][0], near(h) - 1 + p["hat"][1])
        return c.down(), None
    head(c, hd, p["face"], p["hat"], woman)
    if p["nhand"]:
        sleeve(c, (ch[0] - 1, ch[1] - 5), p["nhand"], True, l=p["al"])
    cape(c, p)
    # 哨子：一根细绳挂在脖子上，走路时比人晚半拍
    if p["face"] != "back" and p["wh"] is not None:
        wx, wh = near(ch[0] + (0 if front else 4.6) + p["wh"][0]), near(ch[1] - 5.4 + p["wh"][1])
        for i in range(12):
            q = i / 12
            c.cell(A.FX + near((ch[0] + (0 if front else 3.4)) * (1 - q) + wx * q), A.FY - near((ch[1] - 1) * (1 - q) + (wh + 1) * q), "white", 1)
        for i in range(2):
            for j in range(2):
                c.cell(A.FX + wx + i, A.FY - wh + j, "brass", 3 - i - j)
    if p["over"]:                                       # 胳膊从披肩底下伸到脸前头
        sleeve(c, (ch[0] + 1, ch[1] - 7), p["over"], True, -1, p["ol"], 2.2, True)
        if p["mouth"]:
            blow(c, hd)
    if p["puff"]:
        gust(c, p["puff"])
    return c.down(), eye_at(hd, p["face"], p["gaze"])


def xun_anims():
    An = {}
    # 平时站着：手在披肩里，看不见。只有下摆在动
    An["idle"] = [dict(), dict(ch=(0, 48), hb=(-11.4, -19), hf=(10.4, -19)), dict(ch=(0, 48), hb=(-11.6, -19), hf=(9.8, -19))], True, \
        "站着，只有披肩下摆在动", [0, 0, 0, 0, 0, 1, 1, 1, 2, 2, 2, 0]
    fr = []
    for i in range(8):                                  # 每帧往前 2.6 像素（26 像素 / 秒）
        q = i / 8
        up = (0, 1, 1, 0)[i % 4]
        s1, s2 = math.sin(4 * math.pi * q - 2.0), math.sin(4 * math.pi * q - 2.7)            # 晚半拍
        fr.append(dict(hip=(-.4, 22 + up), ch=(.6, 47.8 + up), hd=(1, 53 + up), nfoot=step(q, 2.6, 8, .62, 2.4), ffoot=step(q + .5, 2.6, 8, .62, 2.4),
                       hb=(-13.4 + 2.4 * s1, -18.2 - 1.5 * s2), hf=(8.8 + 2.4 * s1, -19.2 - 1.2 * s2), bb=(1.1 - 1.0 * s1, 0), bf=(.9 - 1.0 * s1, 0),
                       tun=-.8 + .9 * math.sin(2 * math.pi * q + 2.2), wh=(-.6 - .9 * s1, 0)))
    An["walk"] = fr, True, "每帧往前 2.6 像素。下摆比身子晚半拍"
    An["stop"] = [
        dict(ch=(-.4, 48), hd=(-1, 54), nfoot=(2.6, 0, 0), ffoot=(-1.6, 0, 0), hb=(-8.4, -18.8), hf=(13.4, -17.6), bb=(-1, 0), bf=(-1.2, 0), tun=1.2, wh=(2, .4)),
        dict(ch=(-.4, 48.5), nfoot=(1.2, 0, 0), ffoot=(1.0, 1, 0), hb=(-7.6, -19), hf=(14.4, -17.2), bb=(-.8, 0), bf=(-1, 0), tun=1.6, wh=(2.4, .6)),
        dict(hb=(-9.6, -19.4), hf=(11.8, -18.8), tun=.4, wh=(1, 0)),
        dict(hb=(-12.6, -18.8), hf=(8.6, -19.6), bb=(.6, 0), bf=(.6, 0), tun=-.7, wh=(-1, 0)),
        dict(hb=(-11.8, -19.3), hf=(9.4, -19.5), tun=-.3),
        dict(hb=(-10.6, -19.5), hf=(10.4, -19.4)),
    ], False, "走着停下：人先停，披肩往前荡过去再荡回来。放完接 idle"
    F = dict(body="front", hip=(0, 22.5), nfoot=(3.0, 0, 0), ffoot=(-3.0, 0, 0), ftoe=-1, hd=(0, 54))
    M = dict(mirror=True)
    An["turn"] = [
        dict(face="front", hd=(.6, 54), hb=(-10.6, -19.5), hf=(10.4, -19.5)),
        dict(F, face="front", hb=(-13, -18.8), hf=(9.0, -19.5), bb=(.6, 0), bf=(1.0, 0), tun=-.6, wh=(-1, 0)),
        dict(F, face="back", hd=(-.6, 54), hb=(-10, -19.4), hf=(13.6, -18.2), bf=(-1, 0), tun=.6),
        dict(M, hb=(-15.6, -17.0), hf=(7.0, -19.8), bb=(1.4, 0), bf=(1.2, 0), tun=-1.2, wh=(-1.4, 0)),
        dict(M, hb=(-8.6, -19.2), hf=(13.2, -18.0), bb=(-.8, 0), bf=(-1, 0), tun=1.0, wh=(1.8, .4)),
        dict(M, hb=(-12.0, -19.2), hf=(9.2, -19.5), tun=-.3),
    ], False, "头先转、身子再转、披肩最后甩过来。后三帧已经朝左：放完再翻面", [0, 0, 1, 2, 3, 4, 5]
    lk = dict(nfoot=(2.4, 0, 0), ffoot=(-2.6, 0, 0))
    An["search"] = [
        dict(lk, ch=(2, 47.8), hd=(3.4, 53), hb=(-13.4, -18.6), hf=(8.4, -19.4)),
        dict(lk, ch=(3, 47.4), hd=(5, 52), hb=(-14.6, -18.2), hf=(8.0, -19.0)),
        dict(lk, ch=(3, 47.4), hd=(5, 52), hb=(-13.8, -18.4), hf=(8.8, -19.0)),
        dict(face="front", hd=(1, 54), ch=(.6, 48.5), hb=(-10, -19.3), hf=(11.4, -19.0)),
        dict(face="back", hd=(-1.6, 54), ch=(0, 48.5), hb=(-9.4, -19.3), hf=(12.2, -18.8)),
        dict(face="back", hd=(-2.6, 53), ch=(-.8, 48.2), hb=(-10.8, -19.3), hf=(11, -19.2)),
    ], False, "找不着了：往前探，再回头看。放完接 idle / walk / turn", [0, 1, 2, 2, 3, 4, 5, 5, 5, 3, 0]
    An["watch"] = "search", [0, 1, 2, 2, 2, 3, 4, 5, 5, 5, 5, 3], False, "停下张望（和 search 同一套图）"
    An["notice"] = "search", [0, 1, 2, 2, 2], False, "觉得不对：往前探着看"
    bk = dict(face="wide", hip=(-1.6, 22.5), nfoot=(3.6, 0, 0), ffoot=(-5, 0, 0))
    An["alert"] = [
        dict(bk, ch=(-1.4, 48), hd=(-2, 53), hat=(0, 1), hb=(-13.4, -18), hf=(12.6, -17.4), wh=(1, 1)),
        dict(bk, ch=(-2, 47.6), hd=(-3, 52), hat=(0, 4), hb=(-16.0, -15.6), hf=(14.6, -15.0), bb=(0, 1.4), bf=(0, 1.4), wh=(2, 3)),
        dict(bk, ch=(-2, 47.6), hd=(-3, 52), hat=(0, 2), hb=(-15.4, -17), hf=(14, -16.6), bb=(0, 1), bf=(0, 1), wh=(1, 1)),
        dict(bk, ch=(1.4, 46.6), hd=(1.6, 52), hb=(-12.6, -19.6), hf=(11, -19.8), hip=(-1.6, 21)),
        dict(ch=(4.4, 45.6), hd=(6.4, 51), hip=(-1.6, 20.6), nfoot=(4.6, 0, 0), ffoot=(-6.6, 0, -14), hb=(-15.4, -17.6), hf=(6.6, -19.8), bb=(1, 0)),
    ], False, "愣一下，帽子和披肩都弹起来。放完接 run 或 whistle"
    fr = []
    for i in range(6):                                  # 每帧往前 6.4 像素（64 像素 / 秒）
        q = i / 6
        up = (0, 1, 2)[i % 3]
        w = math.sin(4 * math.pi * q)
        fr.append(dict(hip=(-2.6, 19.8 + up), ch=(6, 44.4 + up), hd=(8.6, 49 + up), hat=(0, 0), nfoot=step(q, 6.4, 6, .42, 4, -1, 6, -40, 14), ffoot=step(q + .5, 6.4, 6, .42, 4, -1, 6, -40, 14),
                       hb=(-25 + .8 * w, -8.6 - 1.4 * w), hf=(-5.4 + .8 * w, -18.4 + .6 * w), bb=(1, 1.4), bf=(2.0, -1), wave=2.2, ph=q * 2, tun=-4.4 + w, hem=12.4 + up,
                       nhand=(3 + 9 * math.cos(2 * math.pi * q + math.pi), 27 + up + 2 * abs(w), 40, "fist"), fhand=(8 + 10 * math.cos(2 * math.pi * q), 29 + up, 40, "fist"), wh=(-2.6, 1.6 + w)))
    An["trot"] = fr, True, "小跑，每帧往前 6.4 像素（64 像素 / 秒）"
    fr = []
    for i in range(6):                                  # 每帧往前 11.2 像素（112 像素 / 秒）：步子大，两头各有一帧腾空
        q = i / 6
        up = (0, 0, 3)[i % 3]
        w = math.sin(4 * math.pi * q)
        c_ = math.cos(2 * math.pi * q)
        fr.append(dict(hip=(-3, 19.4 + up), ch=(7.6, 42.6 + up), hd=(11.4, 46.6 + up), nfoot=step(q, 11.2, 6, .26, 6, 1, 6, -46, 16), ffoot=step(q + .5, 11.2, 6, .26, 6, 1, 6, -46, 16),
                       hb=(-28 + .8 * w, -4.6 - 1.8 * w), hf=(-10 + .8 * w, -16.0 + .8 * w), bb=(1, 2.2), bf=(2.0, -1), wave=2.6, ph=q * 2, tun=-6 + w, hem=13 + up,
                       nhand=(4 - 10 * c_, 26 + up + 2 * abs(w), 40, "fist"), fhand=(10 + 9 * c_, 28 + up, 40, "fist"), wh=(-3.4, 2 + w)))
    An["run"] = fr, True, "每帧往前 11.2 像素（112 像素 / 秒）。披肩整片往后飘，波从上往下传"
    # 吹哨：人停住，左手把哨子送到嘴边，吸一口，吹一长一短
    B = dict(nfoot=(3, 0, 0), ffoot=(-3.4, 0, 0))
    bl = lambda k: [((17.6 + k, 52.2), (22 + k * 1.6, 55 + k * .3)), ((18.4 + k, 48.6), (24 + k * 1.6, 48.6)), ((17.6 + k, 45), (22 + k * 1.6, 42.2 - k * .3))]
    O = dict(wh=None, mouth=True)
    An["whistle_long"] = [
        dict(B, ch=(.4, 48), hd=(.6, 54), over=(9.6, 40, 80, "fist"), hf=(11.6, -18.4)),
        dict({**B, **O}, ch=(-1.4, 49), hd=(-1.6, 54), over=(7.4, 45, 90, "fist"), hb=(-11.6, -18.6), hf=(12.6, -16.8)),
        dict({**B, **O}, ch=(1.4, 47.6), hd=(2, 53), over=(11.0, 44, 90, "fist"), face="puff", hb=(-13.6, -17.6), hf=(12.2, -17.0)),
        dict({**B, **O}, ch=(1.4, 47.6), hd=(2, 53), over=(11.0, 44, 90, "fist"), face="puff", hb=(-13.8, -17.4), hf=(12.6, -16.8), puff=bl(0)),
        dict({**B, **O}, ch=(1.4, 47.6), hd=(2, 53), over=(11.0, 44, 90, "fist"), face="puff", hb=(-13.2, -17.8), hf=(12.0, -17.2), puff=bl(1.6)),
        dict(B, ch=(.6, 48), hd=(1, 54), over=(10.4, 39, 70, "fist"), wh=(1, 0), hb=(-11.6, -19), hf=(11.6, -18.4)),
    ], False, "慢慢吹：一长一短，0.3 秒开始响", [0, 1, 2, 3, 4, 3, 4, 3, 1, 2, 3, 4, 5]
    An["whistle"] = "whistle_long", [2, 3, 4, 3, 4], False, "看见了：吹哨叫附近的人，0.1 秒开始响。放完接 run"
    # 抓章鱼：两只手攥住，手肘弯着，抱在胸口，身子往后仰着使劲。触手拖在地上
    two = lambda x, h: dict(over=(x, h, 10, "fist"), ol=9.6, fhand=(x + 2.4, h - 2.4, 0, "fist"), grip=(x + 3, h))
    An["grab"] = [
        dict(hip=(-2, 21), ch=(-1, 47), hd=(-.6, 52.4), nfoot=(4, 0, 0), ffoot=(-6, 0, 0), over=(8.4, 34, 10, "fist"), ol=9.6, hb=(-12, -19), hf=(11, -18)),
        dict(hip=(0, 18.5), ch=(7, 41), hd=(11, 45), nfoot=(9, 0, 0), ffoot=(-8, 0, -30), over=(19, 32, -20, "flat"), ol=9.6, fhand=(21.6, 29.6, -20, "flat"), hb=(-20, -14), hf=(9, -16), bb=(1.4, 1), tun=-4, wh=(-3, 1)),
        dict(two(19, 32), hip=(0, 18.5), ch=(7, 41), hd=(11, 45), nfoot=(9, 0, 0), ffoot=(-8, 0, -30), hb=(-17.4, -16), hf=(10, -16.4), tun=-3, wh=(1, .6)),
        dict(two(15.4, 35), hip=(0, 20.5), ch=(1.4, 45.4), hd=(2.4, 50.4), nfoot=(6, 0, 0), ffoot=(-6, 0, -10), hb=(-10, -18.8), hf=(12, -17), bf=(1, 0), tun=-1, wh=(1.6, .6)),
        dict(two(12, 38), hip=(.6, 22), ch=(-2.4, 47), hd=(-3, 52), nfoot=(4, 0, 0), ffoot=(-3.4, 0, 0), hb=(-8.6, -19.4), hf=(12.4, -16.6), bf=(1.4, 0)),
    ], False, "第 1 帧手到，第 2 帧攥住（grip 从这一帧开始有），往怀里拽。放完接 hold / carry"
    An["hold"] = [
        dict(two(12, 38), hip=(.6, 22), ch=(-2.4, 47), hd=(-3, 52), nfoot=(4, 0, 0), ffoot=(-3.4, 0, 0), hb=(-8.6, -19.4), hf=(12.4, -16.6), bf=(1.4, 0)),
        dict(two(12, 37), hip=(.6, 22), ch=(-2.4, 46.4), hd=(-3, 51), nfoot=(4, 0, 0), ffoot=(-3.4, 0, 0), hb=(-9.2, -18.8), hf=(12.6, -16.4), bf=(1.4, 0)),
    ], True, "抱在胸口站着", [0, 0, 0, 0, 1, 1, 1, 1]
    fr = []
    for i in range(8):
        q = i / 8
        up = (0, 1, 1, 0)[i % 4]
        s1, s2 = math.sin(4 * math.pi * q - 2.0), math.sin(4 * math.pi * q - 2.7)
        fr.append(dict(two(12, 37 + up), hip=(.4, 21.6 + up), ch=(-2.4, 46.4 + up), hd=(-3, 51 + up), nfoot=step(q, 2.6, 8, .62, 2.4), ffoot=step(q + .5, 2.6, 8, .62, 2.4),
                       hb=(-10.4 + 1.8 * s1, -18.6 - 1.2 * s2), hf=(12.4 + .6 * s1, -16.6), bb=(1 - .8 * s1, 0), bf=(1.4, 0), tun=-.4 + .9 * math.sin(2 * math.pi * q + 2.2), wh=(-.4 - .9 * s1, 0)))
    An["carry"] = fr, True, "抱在胸口拖着走，身子往后仰，每帧往前 2.6 像素，和 walk 同一个步子"
    An["drop"] = [
        dict(two(14.4, 32), hip=(-1, 20.6), ch=(1.6, 44.6), hd=(3, 49), nfoot=(5, 0, 0), ffoot=(-5, 0, -6), hb=(-11, -18.6), hf=(11.4, -17)),
        dict(hip=(-1, 20.6), ch=(1.6, 44.6), hd=(3, 49), nfoot=(5, 0, 0), ffoot=(-5, 0, -6), over=(13.4, 29, -40, "flat"), ol=9.6, fhand=(15.6, 27.4, -40, "flat"), hb=(-11.4, -18.4), hf=(11.6, -17)),
        dict(nfoot=(2, 0, 0), ffoot=(-3, 0, 0), over=(10, 33, 0, "flat"), fhand=(12, 30.6, 0, "flat"), hb=(-10.4, -19.4), hf=(11.6, -17.6)),
        dict(nfoot=(2, 0, 0), ffoot=(-3, 0, 0), over=(10, 31, 0, "flat"), fhand=(12, 33.4, 0, "flat"), hb=(-10.8, -19.4), hf=(11.6, -17.6)),
        dict(hb=(-11.4, -19.3), hf=(9.6, -19.4)),
    ], False, "放下，第 1 帧松手，拍拍手套。放完接 idle", [0, 1, 1, 2, 3, 2, 3, 4]
    An["putdown"] = "drop", [0, 1, 1, 2, 3, 2, 3, 4], False, "同 drop"
    # 被撞翻：一屁股坐下，披肩翻过来扣在自己头上
    SIT = dict(hip=(-6, 5.5), ch=(-6, 22), hd=(-6, 20), nfoot=(10.5, 0, 66), ffoot=(7, 0, 72), tun=5, hem=2.5)
    An["knocked"] = [
        dict(face="wide", gaze=None, hip=(-4, 19), ch=(-8, 42), hd=(-9, 47), hat=(2, 4), nfoot=(6, 1, 30), ffoot=(1, 3, 40), hb=(-12, -9), hf=(15, -3), bb=(0, 3), bf=(0, 4), tun=3, wh=(4, 3)),
        dict(SIT, tent=(-7, 30), hb=(-12, -21), hf=(13, -14), bb=(-1, 1), bf=(1, 2), hat=(1, 5), gaze=None),
    ], False, "被撞翻：坐到地上，披肩翻过来扣在头上。放完接 stunned"
    fr = []
    for i in range(6):
        w, q = math.sin(2 * math.pi * i / 6), math.sin(2 * math.pi * i / 6 - 1.1)
        fr.append(dict(SIT, tent=(-7 + 2.0 * w, 28), hb=(-12 - 1.6 * w + .6 * q, -23), hf=(12 - 1.6 * w + .8 * q, -20), bb=(-2, 0), bf=(2, 0), hat=(near(-1.4 * q), 0), gaze=None,
                       over=(11 + 2.4 * w, 7.4 + 1.6 * q, -24, "flat")))
    An["stunned"] = fr, True, "披肩扣在头上，手伸出来在地上乱摸，看不见人"
    An["recover"] = [
        dict({**SIT, "ch": (-6, 25), "hd": (-4.6, 30)}, face="shut", hat=(-1, 1), hb=(-12, -18), hf=(13, -13), wh=None),
        dict(hip=(-4, 13), ch=(0, 35), hd=(2, 40), nfoot=(4, 0, 0), ffoot=(-9, 0, -30), hb=(-13, -18), hf=(10, -19), hem=4, tun=-1),
        dict(hip=(-1, 20), ch=(1, 45), hd=(2, 50), nfoot=(3, 0, 0), ffoot=(-4, 0, 0), hb=(-10, -19.4), hf=(12.4, -18), hem=10),
    ], False, "把披肩掀下来，爬起来。放完接 search 或 idle"
    # ---- 给追人那边补的
    fr = []
    for i in range(8):
        q = i / 8
        up = (0, 1, 1, 0)[i % 4]
        s1, s2 = math.sin(4 * math.pi * q - 2.0), math.sin(4 * math.pi * q - 2.7)
        fr.append(dict(face="back", hip=(-.4, 22 + up), ch=(.2, 47.8 + up), hd=(-1.6, 53 + up), nfoot=step(q, 2.6, 8, .62, 2.4), ffoot=step(q + .5, 2.6, 8, .62, 2.4),
                       hb=(-13.0 + 2.4 * s1, -18.2 - 1.5 * s2), hf=(9.2 + 2.4 * s1, -19.2 - 1.2 * s2), bb=(1.1 - 1.0 * s1, 0), bf=(.9 - 1.0 * s1, 0), tun=-.8 + .9 * math.sin(2 * math.pi * q + 2.2)))
    An["walk_back"] = fr, True, "边走边回头看身后。脚步和 walk 一格对一格，可以走到一半换过来"
    ln = dict(hip=(-3, 21), nfoot=(4, 0, 0), ffoot=(-4.6, 0, 0), gaze=-35, wh=(-1.6, 1))
    An["lean"] = [dict(ln, ch=(6, 41), hd=(11, 43), hb=(-18, -14.6), hf=(6, -19.6), tun=-3), dict(ln, ch=(6.6, 40.4), hd=(12, 42), hb=(-18.4, -14.2), hf=(6, -19.4), tun=-3),
                  dict(ln, ch=(5.6, 41.4), hd=(10, 44), hb=(-17.4, -15), hf=(6.6, -19.6), tun=-3)], True, "弯腰凑近看：脸在脚底往前 18 像素上方，可以一直循环", [0, 0, 0, 0, 1, 1, 1, 0, 0, 2, 2, 2]
    An["giveup"] = [
        dict(ch=(0, 49.4), hd=(0, 55), hb=(-11, -20.4), hf=(10, -20.4)),
        dict(ch=(.8, 46), hd=(2, 50.6), face="shut", gaze=None, hb=(-12.6, -17), hf=(11.8, -17)),
        dict(hip=(-.6, 21.6), ch=(2, 42.4), hd=(5, 45), face="shut", gaze=None, hb=(-12, -18.6), hf=(9.6, -18.8), puff=[((14, 40), (19, 38), 1.5)]),
        dict(hip=(-.6, 21.6), ch=(2.2, 41.8), hd=(5.4, 44), face="shut", gaze=None, hb=(-11.4, -18.8), hf=(9.2, -19), puff=[((17, 39), (24, 36), 2.0)]),
        dict(ch=(.8, 46.4), hd=(2, 51), gaze=None, hb=(-10.6, -19.4), hf=(10.4, -19.4)),
    ], False, "放弃了：吸一口气，肩膀一塌，叹出来。这一段看不见人。放完接 walk 或 idle", [0, 1, 2, 2, 3, 3, 3, 4]
    return An


# ===================================================================== 查人的、管事的
SEAT = 11          # 折凳面离地
DESK = 22          # 桌面离地
BARE = ["....vv.....", ".wwwwwwww..", "wwvvwwwwwx.", "wwvvvwwwwb."]          # 摘了帽子：头发压得扁扁的，翘着一撮
BALD = ["..edddccc..", ".edddddccc.", "wwedddddccb", "wvvddddcccb"]          # 管事的没头发，只剩一圈白的


def tcap(c, p, ang=0.0, wide=16, crown=10.6):
    """拿在手里的帽子：可以斜。p 是帽圈底边正中"""
    q = rot(p, ang)
    k = crown / 2
    c.poly([q(-k, 3), q(k, 3), q(k, 0), q(-k, 0)], "violet", lambda X, Y: np.where(X < p[0], 3, 2))
    c.poly([q(-k, 1), q(k, 1), q(k, -.4), q(-k, -.4)], "white", 3)
    w = wide / 2
    c.poly([q(-w, 5), q(w, 5), q(w, 3), q(-w, 3)], "violet", lambda X, Y: np.where((X - p[0]) * math.sin(math.radians(ang)) * -1 + (Y - p[1]) * math.cos(math.radians(ang)) > 4, 4, 1))


CHA = dict(hip=(0, 22.5), ch=(0, 48.5), hd=(0, 54), hat=(0, 0), face="side", gaze=0, hb=(-14, -36.5), hf=(-3, -36.5), bb=(0, 0), bf=(-1.4, 0), wave=0.0, ph=0.0,
           tun=0.0, hem=14, nfoot=(-1.4, 0, 0), ffoot=(3.0, 0, 0), fhand=(11.6, 29.6, 0, "flat"), nhand=(12, 38, 10, "fist"), al=9.6,
           board=(11.4, 31.6, 0), bfront=True, stamp=True, pot=None, lap=None, hatoff=False, capat=None, grip=None, mouth=False, puff=None)


def cha(**kw):
    if "tent" in kw:
        return xun(False, **kw)
    p = {**CHA, **kw}
    c = Cel()
    hip, ch, hd = p["hip"], p["ch"], p["hd"]
    if p["fhand"]:
        sleeve(c, (ch[0] + 1.6, ch[1] - 5), p["fhand"], False, l=p["al"])

    def plank():
        x, h, a = p["board"]
        d = rot((0, 0), a)(7.4, 0)
        c.ribbon([(x - d[0], h - d[1]), (x + d[0], h + d[1])], 1.0, 1.0, "ink", 0, lambda s_, t: np.where(s_ < 0, .3, -.2))
    if p["board"] and not p["bfront"]:
        plank()
    trouser(c, (hip[0] + 1.0, hip[1]), p["ffoot"], False)
    trouser(c, (hip[0] - 1.0, hip[1]), p["nfoot"], True)
    top = (ch[0], ch[1] - 1.4)
    k = ((hip[0] - top[0]) * .25, 0)
    sheet(c, edge((top[0] - 4.6, top[1]), (hip[0] - 5.6 + p["tun"], p["hem"]), k), edge((top[0] + 4.4, top[1]), (hip[0] + 5.8 + p["tun"], p["hem"]), (k[0] + .8, 0)),
          solid("violet"), lambda u, t: 2 - np.digitize(u, (.3, .68)))
    if p["lap"]:                                        # 坐着：衣服下摆搭在大腿上
        c.ribbon([(hip[0] - 1, hip[1] + 1.4), p["lap"]], 4.4, 3.8, "violet", 0, lambda s_, t: np.where(s_ < -.1, .02, -.2))
    c.ribbon([(hd[0], hd[1] - 4), (ch[0], ch[1] - 1)], 2.8, 2.8, "skin", -.12)
    if p["hatoff"]:
        c.rows(FACES[p["face"]], near(hd[0]) - 5, hd[1], keys(hair="ihair"), p["face"] == "back")
        c.rows(BARE, near(hd[0]) - 5, near(hd[1]) + 3, keys(hair="ihair"), p["face"] == "back")
    else:
        head(c, hd, p["face"], p["hat"], False)
    cape(c, p)
    if p["board"] and p["bfront"]:
        plank()
        if p["fhand"]:
            hand_(c, (p["fhand"][0], p["fhand"][1] - .6), p["fhand"][2], "flat", 0)
    if p["capat"]:
        tcap(c, p["capat"][:2], p["capat"][2])
    if p["pot"]:                                        # 收来的罐子
        x, h = p["pot"]
        c.ell(x, h + 3.4, 3.6, 3.5, "rust", .08)
        c.ribbon([(x, h + 5.6), (x, h + 8)], 1.9, 2.4, "rust", .1)
        c.poly([(x - 2.5, h + 8.4), (x + 2.5, h + 8.4), (x + 2.5, h + 7.4), (x - 2.5, h + 7.4)], "rust", 4)
    if p["nhand"]:
        z = p["nhand"]
        if p["stamp"]:                                  # 章：竖着的铜柄，底下一块平的
            z = (z[0], z[1] + 2.6, *z[2:])
            x, h = near(z[0] + 1.6), near(z[1])
            for j in range(5):
                c.cell(A.FX + x, A.FY - h + j, "brass", 3)
                c.cell(A.FX + x + 1, A.FY - h + j, "brass", 1)
            for i in range(-2, 4):
                c.cell(A.FX + x + i, A.FY - h + 5, "ink", 3)
                c.cell(A.FX + x + i, A.FY - h + 6, "ink", 1)
        sleeve(c, (ch[0] - 1, ch[1] - 6), z, True, l=p["al"])
    if p["mouth"]:
        blow(c, hd)
    if p["puff"]:
        gust(c, p["puff"])
    return c.down(), eye_at(hd, p["face"], p["gaze"])


def cha_anims():
    An = {}
    sw = lambda a, b=0.0: dict(hb=(-14 + a, -36.5 + b), hf=(-3 + a, -36.5 + b * .6))         # 披肩下摆往前荡 a、抬 b
    dn = dict(ch=(0, 48), hd=(0, 53), fhand=(11.6, 29, 0, "flat"), board=(11.4, 31, 0), nhand=(12, 37.4, 10, "fist"))
    An["idle"] = [dict(), dict(dn, **sw(-.5)), dict(dn, **sw(-.9))], True, "站着，一手托板一手拿章，只有披肩下摆在动", [0, 0, 0, 0, 0, 1, 1, 1, 2, 2, 2, 0]
    An["idle_back"] = [dict(face="back", hd=(-1, 54)), dict(dn, face="back", hd=(-1, 53), **sw(-.7))], True, "身子不动，头扭到背后", [0, 0, 0, 0, 0, 1, 1, 1, 1, 1]
    An["pre"] = [dict(face="front", hd=(-.4, 54))], False, "要转头了", [0, 0]
    bd = lambda h, a=0: dict(fhand=(11.6, h - 2, 0, "flat"), board=(11.4, h, a))
    An["stamp"] = [
        dict(bd(33), nhand=(11, 41, 10, "fist"), hd=(1, 53)),
        dict(bd(33), nhand=(8.4, 42.6, 20, "fist"), hd=(1, 53), ch=(-.4, 48.5), **sw(.6)),
        dict(bd(31), nhand=(12, 35, 0, "fist"), hd=(3, 52), ch=(1.4, 47), **sw(-1.4, .8)),
        dict(bd(30.4), nhand=(12, 34.4, 0, "fist"), hd=(3, 52), ch=(1.4, 47), **sw(-.8)),
        dict(bd(32), nhand=(11, 42, 10, "fist"), hd=(2, 53), **sw(.4)),
    ], False, "盖章：举高、啪、再啪一下。第 0.3 秒和 0.9 秒落下", [0, 1, 1, 2, 3, 3, 0, 1, 1, 2, 3, 3, 4, 4]
    lk = dict(nfoot=(2.4, 0, 0), ffoot=(-2.6, 0, 0))
    ds = dict(bfront=False, stamp=False, board=None, fhand=None)          # 板子和章收到披肩底下
    An["search"] = [
        dict(lk, ch=(2, 47.8), hd=(3.4, 53), **sw(-1)), dict(lk, ch=(3, 47.4), hd=(5, 52), **sw(-1.8, .5)), dict(lk, ch=(3, 47.4), hd=(5, 52), **sw(-1)),
        dict(face="front", hd=(1, 54), ch=(.6, 48.5), **sw(1)), dict(face="back", hd=(-1.6, 54), **sw(1.6)), dict(face="back", hd=(-2.6, 53), ch=(-.8, 48.2), **sw(.4)),
    ], False, "找不着了：往前探，再回头看", [0, 1, 2, 2, 3, 4, 5, 5, 5, 3, 0]
    An["watch"] = "search", [0, 1, 2, 2, 2, 2, 2, 3, 4, 5, 5, 5, 5, 5, 5, 3], True, "站岗：看一会儿前面，扭头看一会儿后面"
    An["notice"] = "search", [0, 1, 2, 2, 2], False, "觉得不对：往前探着看"
    bk = dict(face="wide", hip=(-1.6, 22.5), nfoot=(3.6, 0, 0), ffoot=(-5, 0, 0))
    An["alert"] = [
        dict(bk, ch=(-1.4, 48), hd=(-2, 53), hat=(0, 1), nhand=(8.6, 37, 30, "fist"), stamp=False, bfront=True, fhand=(11, 31, 0, "flat"), board=(11.4, 33, 14), **sw(-1.6, 1.4)),
        dict(bk, ch=(-2, 47.6), hd=(-3, 52), hat=(0, 4), nhand=(6.4, 39, 40, "fist"), stamp=False, fhand=(10.4, 32, 0, "flat"), board=(11, 34, 24), **sw(-4, 3)),
        dict(bk, ch=(-2, 47.6), hd=(-3, 52), hat=(0, 2), nhand=(6.4, 38, 40, "fist"), stamp=False, fhand=(9, 31, 0, "flat"), board=(9.4, 33, 10), **sw(-3, 1.6)),
        dict({**bk, **ds}, ch=(1.4, 46.6), hd=(1.6, 52), hip=(-1.6, 21), nhand=(8, 32, 40, "fist"), **sw(1)),
        dict(ds, ch=(4.4, 45.6), hd=(6.4, 51), hip=(-1.6, 20.6), nfoot=(4.6, 0, 0), ffoot=(-6.6, 0, -14), nhand=(12, 32, 40, "fist"), **sw(-4, 1)),
    ], False, "愣一下，板子往披肩底下一塞。放完接 run"
    fr = []
    for i in range(6):
        q = i / 6
        up = (0, 1, 2)[i % 3]
        w = math.sin(4 * math.pi * q)
        fr.append(dict(hip=(-2.6, 19.8 + up), ch=(6, 44.4 + up), hd=(8.6, 49 + up), nfoot=step(q, 6.4, 6, .42, 4, -1, 6, -40, 14), ffoot=step(q + .5, 6.4, 6, .42, 4, -1, 6, -40, 14),
                       hb=(-35 + .8 * w, -12 - 1.8 * w), hf=(-28 + w, -25 + 1.0 * w), bb=(1, 2.4), bf=(3, -2), wave=3.0, ph=q * 2, tun=-4.4 + w, hem=12.4 + up,
                       bfront=False, stamp=False, board=None, fhand=(8 + 10 * math.cos(2 * math.pi * q), 29 + up, 40, "fist"),
                       nhand=(3 + 9 * math.cos(2 * math.pi * q + math.pi), 27 + up + 2 * abs(w), 40, "fist")))
    An["trot"] = fr, True, "小跑，每帧往前 6.4 像素（64 像素 / 秒）"
    fr = []
    for i in range(6):
        q = i / 6
        up = (0, 0, 3)[i % 3]
        w, c_ = math.sin(4 * math.pi * q), math.cos(2 * math.pi * q)
        fr.append(dict(ds, hip=(-3, 19.4 + up), ch=(7.6, 42.6 + up), hd=(11.4, 46.6 + up), nfoot=step(q, 11.2, 6, .26, 6, 1, 6, -46, 16), ffoot=step(q + .5, 11.2, 6, .26, 6, 1, 6, -46, 16),
                       hb=(-39 + .8 * w, -7 - 2.4 * w), hf=(-34 + w, -21 + 1.4 * w), bb=(1, 2.8), bf=(3, -2), wave=3.4, ph=q * 2, tun=-6 + w, hem=14 + up,
                       nhand=(4 - 10 * c_, 26 + up + 2 * abs(w), 40, "fist"), fhand=(10 + 9 * c_, 28 + up, 40, "fist")))
    An["run"] = fr, True, "每帧往前 11.2 像素（112 像素 / 秒）。长披肩在背后拉成一条"
    fr, cr = [], []
    two = lambda x, h: dict(nhand=(x, h, 10, "fist"), fhand=(x + 2.4, h - 2.4, 0, "fist"), grip=(x + 3, h))
    for i in range(8):
        q = i / 8
        up = (0, 1, 1, 0)[i % 4]
        s1, s2 = math.sin(4 * math.pi * q - 2.0), math.sin(4 * math.pi * q - 2.7)
        b = dict(ds, hip=(-.4, 22 + up), nfoot=step(q, 2.6, 8, .62, 2.4), ffoot=step(q + .5, 2.6, 8, .62, 2.4), tun=-.8 + .9 * math.sin(2 * math.pi * q + 2.2),
                 hb=(-16.4 + 2.6 * s1, -35.4 - 1.4 * s2), hf=(-4.6 + 2.6 * s1, -36.2 - .8 * s2), bb=(-1 * s1, 0), bf=(-1.4 - 1.0 * s1, 0))
        fr.append(dict(b, ch=(.6, 47.8 + up), hd=(1, 53 + up), nhand=(2 - 4 * math.sin(2 * math.pi * q + 1.2), 27 + up, -80, "fist")))
        cr.append(dict({**b, **two(12, 37 + up)}, hip=(.4, 21.6 + up), ch=(-2.4, 46.4 + up), hd=(-3, 51 + up)))
    fr_walk = fr
    An["walk"] = fr, True, "每帧往前 2.6 像素：走回自己的位置"
    An["turn"] = [dict(face="front", hd=(-.4, 54)), dict(face="back", hd=(-1, 54), **sw(1)), dict(mirror=True, **sw(-4.6, 2)), dict(mirror=True, **sw(2.4, .4)), dict(mirror=True, **sw(-.8))], False, \
        "头先转、身子再转、披肩最后甩过来。后三帧已经朝左：放完再翻面", [0, 0, 1, 2, 3, 4]
    B = dict(ds, nfoot=(3, 0, 0), ffoot=(-3.4, 0, 0))
    dt = lambda x, h: {**ds, **two(x, h)}
    An["grab"] = [
        dict(ds, hip=(-2, 21), ch=(-1, 47), hd=(-.6, 52.4), nfoot=(4, 0, 0), ffoot=(-6, 0, 0), nhand=(8, 34, 10, "fist"), **sw(-2)),
        dict(ds, hip=(0, 18.5), ch=(7, 41), hd=(11, 45), nfoot=(9, 0, 0), ffoot=(-8, 0, -30), nhand=(19, 31, -20, "flat"), fhand=(21.6, 28.6, -20, "flat"), hb=(-26, -25), hf=(-13, -31), bb=(1, 2), tun=-4),
        dict(dt(19, 32), hip=(0, 18.5), ch=(7, 41), hd=(11, 45), nfoot=(9, 0, 0), ffoot=(-8, 0, -30), hb=(-22, -28), hf=(-10, -32), tun=-3),
        dict(dt(15.4, 35), hip=(0, 20.5), ch=(1.4, 45.4), hd=(2.4, 50.4), nfoot=(6, 0, 0), ffoot=(-6, 0, -10), hb=(-13, -34.4), hf=(-2, -34.4), tun=-1),
        dict(dt(12, 38), hip=(.6, 22), ch=(-2.4, 47), hd=(-3, 52), nfoot=(4, 0, 0), ffoot=(-3.4, 0, 0), hb=(-11, -35), hf=(0, -35)),
    ], False, "第 1 帧手到，第 2 帧攥住，往怀里拽。放完接 hold / carry"
    hh = lambda h, d: dict(dt(12, h), hip=(.6, 22), ch=(-2.4, h + 9), hd=(-3, h + 14), nfoot=(4, 0, 0), ffoot=(-3.4, 0, 0), hb=(-12 - d, -h + 2.6), hf=(-1 - d, -h + 2.6))
    An["hold"] = [hh(38, 0), hh(37, .6)], True, "抱在胸口站着", [0, 0, 0, 0, 1, 1, 1, 1]
    An["carry"] = cr, True, "抱在胸口拖着走，身子往后仰，每帧往前 2.6 像素"
    An["drop"] = [
        dict(dt(14.4, 32), hip=(-1, 20.6), ch=(1.6, 44.6), hd=(3, 49), nfoot=(5, 0, 0), ffoot=(-5, 0, -6), hb=(-14.6, -33), hf=(-3.6, -33.4)),
        dict(ds, hip=(-1, 20.6), ch=(1.6, 44.6), hd=(3, 49), nfoot=(5, 0, 0), ffoot=(-5, 0, -6), nhand=(13.4, 29, -40, "flat"), fhand=(15.6, 27.4, -40, "flat"), hb=(-15, -33), hf=(-4, -33.4)),
        dict(ds, nfoot=(2, 0, 0), ffoot=(-3, 0, 0), nhand=(10, 32, 0, "flat"), fhand=(12, 30, 0, "flat"), **sw(1)),
    ], False, "放下，第 1 帧松手。放完接 idle", [0, 1, 1, 1, 2, 2]
    An["putdown"] = "drop", [0, 1, 1, 1, 2, 2], False, "同 drop"
    # ---------------------------------- 坐着。折凳是另外一张图，坐面离地 11
    Z = dict(hip=(-3, 13), ch=(-1.6, 38.6), hd=(-1, 44), nfoot=(5.4, 0, 0), ffoot=(8, 0, 0), hem=10, lap=(5.6, 13.6), hb=(-12, -30), hf=(-4, -30), bf=(-1, 0),
             board=None, stamp=False, fhand=(9.4, 18, -10, "flat"), nhand=(6.6, 18, -10, "flat"))
    z = lambda **k: {**Z, **k}
    An["sit"] = [z(), z(ch=(-1.6, 38), hd=(-1, 43), hb=(-12.4, -29.4)), z(ch=(-1.6, 38), hd=(-1, 43), face="shut", hb=(-12.4, -29.4))], True, "坐着，醒着", [0, 0, 0, 0, 0, 0, 1, 1, 1, 2, 1, 1]
    An["sit_watch"] = [z(ch=(0, 38.4), hd=(2.4, 43)), z(face="front", hd=(-.6, 44)), z(face="back", hd=(-2.4, 44)), z(face="back", hd=(-3, 43))], True, \
        "坐着左右看", [0, 0, 0, 0, 0, 0, 1, 2, 3, 3, 3, 3, 3, 1]
    pk = lambda x, h, **k: z(pot=(x, h), nhand=(x - 3.6, h + 2.4, 20, "flat"), fhand=(x + .6, h + .4, 0, "flat"), **k)
    An["desk"] = [z(pot=(22, 22)), z(pot=(22, 22), ch=(-1.6, 38), hd=(-1, 43), hb=(-12.4, -29.4)), z(pot=(22, 22), ch=(-1.6, 38), hd=(-1, 43), face="shut", hb=(-12.4, -29.4))], True, \
        "坐在桌前歇着，桌上放着一个罐子。和 rummage 接着用", [0, 0, 0, 0, 0, 0, 1, 1, 1, 2, 1, 1]
    An["rummage"] = [
        pk(21, 22, ch=(3.4, 37), hd=(5.6, 41.6), hb=(-14, -28)),
        pk(16, 27, ch=(1, 38), hd=(2, 43)),
        pk(12.6, 29, ch=(-1, 38.2), hd=(.6, 42.6), gaze=-40),
        pk(12.6, 31, ch=(-1, 38), hd=(1.6, 42), face="wide", gaze=-40),
        pk(18.4, 25, ch=(2, 37.4), hd=(4, 42), hb=(-14, -28.6)),
        z(ch=(2.6, 37), hd=(5, 42), pot=(22, 22), nhand=(14.6, 25, 0, "flat"), fhand=(16, 24, 0, "flat"), hb=(-13.6, -28.4)),
    ], False, "坐在桌前翻东西：拿过一个罐子，抱在胸前往里看，放回去。桌面离地 22，罐子画在图里", [5, 0, 1, 2, 2, 3, 3, 3, 2, 4, 0, 5]
    H = dict(hatoff=True, capat=(9.4, 17.4, 0), nhand=(1.6, 19, 0, "fist"), fhand=(10, 19.4, -10, "flat"))
    An["doze"] = [
        z(nhand=(6, 34, 50, "fist"), hd=(0, 42), ch=(-1.2, 38)), z(hatoff=True, capat=(12, 39, -20), nhand=(8.6, 38.6, 30, "fist"), fhand=(9.4, 18, -10, "flat")),
        z(hatoff=True, capat=(12, 30, -14), nhand=(8.6, 31, 0, "fist"), fhand=(9.4, 18, -10, "flat"), hd=(0, 43)), z(**H, hd=(.4, 43), ch=(-1, 38)),
    ], False, "摘下帽子搁在腿上，要睡了。放完接 sleep", [0, 0, 1, 2, 3, 3]
    sl = lambda x, h: z(**H, face="shut", gaze=None, ch=(-1 + x * .4, 37.4 + h), hd=(1.4 + x, 41 + h))
    An["sleep"] = [sl(0, .6), sl(.6, 0), sl(1.4, -1), sl(2.0, -2), sl(1.0, -.4)], True, "摘了帽子午睡，头一点一点往下掉，看不见人", [0, 0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 3, 3, 4]
    An["stir"] = [z(**H, face="shut", gaze=None, ch=(-1, 38), hd=(.4, 42)), z(**H, ch=(-1.4, 38.4), hd=(-.4, 43)), z(**H, ch=(-1.4, 38.4), hd=(-.4, 43), face="shut", gaze=None)], False, \
        "要醒了：先抬头，最后三帧睁眼", [0, 0, 0, 2, 2, 1, 1, 1]
    An["sleep_watch"] = [z(**H, ch=(-1.4, 38.4), hd=(-.4, 44)), z(**H, ch=(0, 38), hd=(2, 43)), z(**H, face="back", hd=(-2, 43)), z(**H, face="shut", gaze=None, hd=(.4, 42), ch=(-1, 38))], False, \
        "半睡半醒地看两眼，又睡过去。睁眼那几帧才看得见人", [0, 1, 1, 1, 1, 2, 2, 2, 2, 0, 0, 3, 3]
    An["wake"] = [
        z(**H, face="wide", ch=(-2.4, 39.4), hd=(-3, 45)),
        dict(ds, board=None, hatoff=True, face="wide", hip=(-2, 19), ch=(-1, 44), hd=(-1, 49), nfoot=(5, 0, 0), ffoot=(-4, 0, 0), capat=(11, 37, -20), nhand=(7.6, 36.6, 20, "fist"), hb=(-15, -31), hf=(-4, -32)),
        dict(ds, board=None, hatoff=True, face="wide", hip=(-1, 21), ch=(0, 45.6), hd=(0, 49.6), nfoot=(4, 0, 0), ffoot=(-4, 0, 0), capat=(1.6, 55, 8), nhand=(7.0, 51, 90, "fist"), fhand=(8.4, 50, 90, "fist"), hb=(-16, -34), hf=(-4, -35)),
        dict(ds, board=None, hip=(-1.6, 21), ch=(2, 46), hd=(3, 51), nfoot=(4.6, 0, 0), ffoot=(-6, 0, -10), nhand=(8, 32, 20, "fist"), **sw(1.6)),
    ], False, "惊醒：跳起来，一边扣帽子一边站直。放完接 run", [0, 0, 1, 2, 3, 3]
    An["sit_down"] = [dict(ds, board=None, hip=(-1, 19), ch=(1, 44), hd=(2, 49), nfoot=(4, 0, 0), ffoot=(7, 0, 0), nhand=(8, 27, 0, "flat"), hb=(-14, -33), hf=(-4, -34)), z(hip=(-3, 12.4), ch=(-1, 37.4), hd=(.4, 42), hb=(-14, -28.6))], False, \
        "坐回去。放完接 sit", [0, 0, 1, 1]
    SITB = dict(hip=(-6, 5.5), ch=(-6, 22), hd=(-6, 20), nfoot=(10.5, 0, 66), ffoot=(7, 0, 72), tun=5, hem=2.5, gaze=None)
    fr = []
    for i in range(6):
        w, q = math.sin(2 * math.pi * i / 6), math.sin(2 * math.pi * i / 6 - 1.1)
        fr.append(dict(SITB, tent=(-7 + 2.0 * w, 28), hb=(-15 - 1.6 * w + .6 * q, -27.4), hf=(8 - 1.6 * w + .8 * q, -23), bb=(-2, 0), bf=(4, 0), hat=(near(-1.4 * q), 0), over=(11 + 2.4 * w, 7.4 + 1.6 * q, -24, "flat")))
    An["knocked"] = [
        dict(ds, face="wide", gaze=None, hip=(-4, 19), ch=(-8, 42), hd=(-9, 47), hat=(2, 4), nfoot=(6, 1, 30), ffoot=(1, 3, 40), hb=(-22, -20), hf=(-12, -30), bb=(0, 3), tun=3, nhand=(1, 31, 0, "fist")),
        dict(SITB, tent=(-7, 30), hb=(-17, -25), hf=(9, -15), bb=(-1, 1), bf=(3, 2), hat=(1, 5)),
    ], False, "被撞翻：坐到地上，长披肩扣在头上。放完接 stunned"
    An["stunned"] = fr, True, "被撞翻以后：长披肩扣在头上乱摸，看不见人"
    An["recover"] = [
        dict(ds, board=None, hip=(-6, 6), ch=(-6, 26), hd=(-4.6, 31), face="shut", gaze=None, hat=(-1, 1), nfoot=(10.5, 0, 66), ffoot=(7, 0, 72), lap=(3, 6), hem=3, hb=(-12, -25), hf=(-3, -25), nhand=(2, 14, 0, "flat"), fhand=None),
        dict(ds, board=None, hip=(-4, 13), ch=(0, 36), hd=(2, 41), nfoot=(4, 0, 0), ffoot=(-9, 0, -30), hem=5, nhand=(6, 18, -20, "flat"), hb=(-15, -31), hf=(-5, -31)),
        dict(ds, hip=(-1, 20), ch=(1, 45.4), hd=(2, 50), nfoot=(3, 0, 0), ffoot=(-4, 0, 0), nhand=(4, 27, -60, "fist"), hem=12, **sw(1, 1)),
    ], False, "爬起来。放完接 search 或 idle"
    # ---- 给追人那边补的
    wb = lambda **k: dict({**ds, **B}, face="puff", ch=(1.4, 47.6), hd=(2, 53), nhand=(11, 44, 90, "fist"), mouth=True, **k)
    bl = lambda k: [((17.6 + k, 52.2), (22 + k * 1.6, 55 + k * .3)), ((18.4 + k, 48.6), (24 + k * 1.6, 48.6)), ((17.6 + k, 45), (22 + k * 1.6, 42.2 - k * .3))]
    An["whistle"] = [wb(**sw(-1, .6)), wb(puff=bl(0), **sw(-1.6, 1)), wb(puff=bl(1.6), **sw(-1.2, .6))], False, "吹哨叫附近的人，0.1 秒开始响。放完接 run", [0, 1, 2, 1, 2]
    bb_ = [{**x, "face": "back", "hd": (-1.6, x["hd"][1]), "ch": (.2, x["ch"][1])} for x in fr_walk]
    An["walk_back"] = bb_, True, "边走边回头看身后。脚步和 walk 一格对一格"
    ln = dict(ds, hip=(-3, 21), nfoot=(4, 0, 0), ffoot=(-4.6, 0, 0), gaze=-35, nhand=(7, 21, -60, "fist"), tun=-3)
    An["lean"] = [dict(ln, ch=(6, 41), hd=(11, 43), hb=(-19, -28), hf=(-8, -30)), dict(ln, ch=(6.6, 40.4), hd=(12, 42), hb=(-19.4, -27.6), hf=(-8.4, -29.6)),
                  dict(ln, ch=(5.6, 41.4), hd=(10, 44), hb=(-18.4, -28.4), hf=(-7.4, -30.4))], True, "弯腰凑近看：脸在脚底往前 18 像素上方，可以一直循环", [0, 0, 0, 0, 1, 1, 1, 0, 0, 2, 2, 2]
    dn = dict(ds, nhand=(3, 24, -80, "fist"))
    An["giveup"] = [
        dict(dn, ch=(0, 49.4), hd=(0, 55), **sw(0, -.8)),
        dict(dn, ch=(.8, 46), hd=(2, 50.6), face="shut", gaze=None, hb=(-15, -33), hf=(-3, -33.6)),
        dict(dn, hip=(-.6, 21.6), ch=(2, 42.4), hd=(5, 45), face="shut", gaze=None, nhand=(7, 18, -80, "fist"), hb=(-15, -31), hf=(-4, -31), puff=[((14, 40), (19, 38), 1.5)]),
        dict(dn, hip=(-.6, 21.6), ch=(2.2, 41.8), hd=(5.4, 44), face="shut", gaze=None, nhand=(7, 17.4, -80, "fist"), hb=(-14.6, -30.6), hf=(-3.6, -30.6), puff=[((17, 39), (24, 36), 2.0)]),
        dict(dn, ch=(.8, 46.4), hd=(2, 51), gaze=None, hb=(-13.6, -35), hf=(-2.6, -35)),
    ], False, "放弃了：吸一口气，肩膀一塌，叹出来。这一段看不见人。放完接 walk 或 idle", [0, 1, 2, 2, 3, 3, 3, 4]
    An["nap"] = "sleep", [0, 0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 3, 3, 4], True, "同 sleep"
    return An


GUAN = dict(ch=(0, 42.5), hd=(0, 47.6), hb=(-20, -42.5), hf=(18, -42.5), bb=(0, 0), bf=(0, 0), wave=0.0, ph=0.0, face="side", gaze=0, hat=0, capat=None, arm_=None, arm2=None, coins=0, lift=0, grip=None)


def guan(**kw):
    """管事的：坐着，一整座紫色的尖塔，看不见手脚。帽子比别人的大一圈"""
    p = {**GUAN, **kw}
    c = Cel()
    ch, hd = p["ch"], p["hd"]
    c.ribbon([(hd[0], hd[1] - 4), (ch[0], ch[1] - 1)], 2.8, 2.8, "skin", -.12)
    k = keys(hair="fleece")
    x = near(hd[0]) - 5
    c.rows(FACES[p["face"]], x, hd[1], k)
    if p["hat"] is None:
        c.rows(BALD, x, near(hd[1]) + 3, k)
    else:
        a, h = near(hd[0]), near(hd[1]) + 2 + p["hat"]
        face3 = lambda X, Y: np.array((3, 2, 1))[np.digitize((X - a + 5) / 10.6, (.24, .66))]
        c.poly([(a - 5, h + 3), (a + 5.6, h + 3), (a + 5.6, h - 1), (a - 5, h - 1)], "violet", face3)
        c.poly([(a - 5, h), (a + 5.6, h), (a + 5.6, h - 1), (a - 5, h - 1)], "white", lambda X, Y: face3(X, Y) + 1)
        c.poly([(a - 10, h + 5), (a + 12, h + 5), (a + 12, h + 3), (a - 10, h + 3)], "violet", lambda X, Y: np.where(Y > h + 4, 4, 1))
    cx, h0 = ch
    B, F = (cx + p["hb"][0], h0 + p["hb"][1]), (cx + p["hf"][0], h0 + p["hf"][1])
    bk, ff = edge((cx - 4.4, h0), B, p["bb"], p["wave"], p["ph"]), edge((cx + 4.4, h0), F, p["bf"], p["wave"], p["ph"])
    sheet(c, bk, ff, lambda u, t: np.where(t > .932, MID["white"], MID["violet"]),
          lambda u, t: np.where(t > .932, np.where(u < .5, 4, 3), np.where((u > .80) & (u < .845) & (t > .04), 0, 4 - np.digitize(u, (.36, .64, .845)) * 1.0)))
    if p["capat"]:
        tcap(c, p["capat"][:2], p["capat"][2], 22, 10.6)
    if p["arm2"]:                                       # 手从前襟那道缝里伸出来
        sleeve(c, (cx + 6.4, h0 - 9), p["arm2"], False, -1, 9.0, 2.4)
    for i in range(p["coins"]):                         # 摊在手心里的一摞钱
        for k_ in range(4):
            c.cell(A.FX + near(p["arm2"][0]) + 1 + k_, A.FY - near(p["arm2"][1]) - 2 - i, "brass", 4 - i % 2 - (k_ == 3))
    if p["arm_"]:
        sleeve(c, (cx + 5, h0 - 8), p["arm_"], True, -1, 9.0, 2.4)
    return c.down(), eye_at(hd, p["face"], p["gaze"])


def guan_anims():
    An = {}
    An["idle"] = [dict(), dict(ch=(0, 42), hd=(0, 46.6), hb=(-20.4, -42), hf=(18.4, -42)), dict(ch=(0, 42), hd=(0, 46.6), hb=(-20.4, -42), hf=(18.4, -42), face="shut")], True, "坐着，像一座塔，半天眨一下眼", \
        [0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 2, 1, 1]
    f = lambda a, **k: dict(hat=None, face="shut", gaze=None, arm_=(13.6, 35 + a * .05, 40 + a * .5, "fist"), capat=(17.6, 37 + a * .08, 78 + a * .8), **k)
    An["fan"] = [
        dict(arm_=(13, 30, 40, "fist"), hf=(18.6, -42.5)),
        dict(arm_=(11, 36, 60, "fist"), hd=(1, 46)),
        dict(hat=None, face="wide", arm_=(11.4, 41.4, 60, "fist"), capat=(14.6, 44, 20)),
        f(-26, hb=(-20, -42.5)),
        f(4, hb=(-20.8, -42.2), hd=(-1, 47.6)),
        f(30, hb=(-21.4, -42), hd=(-1, 47.6)),
        dict(arm_=(11, 36, 60, "fist"), hat=1),
    ], False, "热得受不了：伸手摘下大帽子，给自己扇风，再端端正正戴回去", [0, 1, 2, 2, 3, 4, 5, 4, 3, 4, 5, 4, 3, 4, 5, 4, 2, 6, 6, 0]
    An["watch"] = [dict(ch=(.6, 42), hd=(2, 46.6)), dict(face="front", hd=(0, 47.6))], True, "看着门口", [0] * 12 + [1, 1]
    An["notice"] = [dict(face="wide", hd=(1, 47.6)), dict(face="wide", ch=(1, 42.6), hd=(3, 47), hat=1)], False, "瞪大眼，但不站起来", [1, 1, 0, 0, 0]
    An["sit"] = "idle", [0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 2, 1, 1], True, "同 idle"
    # 低头数钱：一只手摊着，一只手一枚一枚往上放
    b = lambda n, h, **k: dict(ch=(.6, 41.6), hd=(3, 45), face="shut", gaze=None, hb=(-20.6, -41.6), hf=(17.4, -41.6), arm2=(16, 26, 0, "flat"), coins=n, arm_=(13, h, 0, "fist"), **k)
    An["busy"] = [b(2, 36), b(3, 32.6), b(3, 36), b(4, 33.6), b(4, 37), b(5, 34.6), dict(b(5, 36), hd=(2, 46), face="side")], True, "低头数钱，看不见人", \
        [0, 0, 1, 2, 2, 3, 4, 4, 5, 6, 6, 6]
    # 抓人：整座塔升高一截；走起来看不见脚，像滑过去
    G = lambda h, x=0.0, sw=0.0, **k: dict(ch=(x, h), hd=(x + .4, h + 5.1), hb=(-20 - x * .4 + sw, -h), hf=(18 - x * .4 + sw, -h), **k)
    gr = lambda x, h: dict(arm_=(x, h, 10, "fist"), arm2=(x + 2.4, h - 2.4, 0, "fist"), grip=(x + 3, h))
    An["grab"] = [
        G(46, face="wide", arm_=(12, 34, 10, "fist")),
        G(45, 3, -2, arm_=(18, 31, -20, "flat"), arm2=(20.4, 28.6, -20, "flat")),
        G(45, 3, -1, **gr(17, 32)), G(47, 1, 1, **gr(15.4, 35)), G(47.6, -.6, .6, **gr(14, 38)),
    ], False, "站起来，两只手攥住往怀里拽"
    fr, cr = [], []
    for i in range(8):
        up = (0, 1, 1, 0)[i % 4]
        s1 = math.sin(4 * math.pi * i / 8 - 2.0)
        fr.append(G(46.6 + up, 0, -1 + 1.6 * s1))
        g = G(46.6 + up, -.6, .4 + 1.4 * s1, **gr(14, 37 + up))
        cr.append(dict(g, hb=(g["hb"][0] - 3 - max(0, 1.4 * s1), g["hb"][1])))      # 后摆多拖一点，盖住章鱼拖在后面的触手尖
    An["walk"] = fr, True, "走路，看不见脚，像滑过去。每帧往前 2.6 像素"
    An["carry"] = cr, True, "抱在胸口走，每帧往前 2.6 像素"
    An["putdown"] = [G(45, 1.6, 0, **gr(15.4, 32)), G(45, 1.6, .6, arm_=(15, 28, -40, "flat"), arm2=(17, 26.4, -40, "flat")), G(46.6)], False, "放下，第 1 帧松手", [0, 1, 1, 1, 2, 2]
    return An


POLE = 82


def flag(ph=0.0, amp=3.4):
    """旗：一片横着的披肩。靠杆那头窄、外头宽，外沿一道白边。没有任何徽章"""
    c = Cel()
    c.poly([(-1, 0), (1, 0), (1, POLE), (-1, POLE)], "ink", lambda X, Y: np.where(X < 0, 4, 2))
    c.poly([(-2, POLE + 2), (3, POLE + 2), (3, POLE), (-2, POLE)], "white", lambda X, Y: np.where(X < .5, 4, 2))
    h = POLE - 2
    lift = .8 * math.sin(2 * math.pi * ph)
    up = edge((1, h), (35 + lift * .6, h + 1.4 + lift), (0, -.6), amp, ph, 160)
    lo = edge((1, h - 9), (32.4 + lift * .6, h - 20 + lift), (0, -.6), amp, ph, 160)
    fold = lambda t: np.cos(2 * math.pi * (t * .9 - ph)) * np.minimum(1, t * 2.4)       # 迎光的那面亮一档，背光的暗一档
    sheet(c, up, lo, lambda u, t: np.where(t > .925, MID["white"], MID["violet"]),
          lambda u, t: np.where(t > .925, np.where(fold(t) > -.2, 4, 3), np.clip(3 - np.digitize(fold(t) + .25 * (u - .5), (-.45, .45)) + (u < .14), 1, 4)))
    return c.down(), None


def flag_anims():
    return {"wave": ([dict(ph=i / 8) for i in range(8)], True, "风里飘。波从旗杆往外传，8 帧接得上"),
            "calm": ([dict(ph=i / 8, amp=1.3) for i in range(8)], True, "风小的时候，每帧 160 毫秒")}


ANIMS = {"flag": flag_anims, "xun_nan": xun_anims, "xun_nv": xun_anims, "cha": cha_anims, "guan": guan_anims}
WHO = {"xun_nan": lambda **k: xun(False, **k), "xun_nv": lambda **k: xun(True, **k), "cha": cha, "guan": guan, "flag": flag}
INFO = {"xun_nan": dict(note="巡逻的警察（男），和 empire_xun_nv 同一套拍子", walk=26, run=112),
        "xun_nv": dict(note="巡逻的警察（女），和 empire_xun_nan 同一套拍子", walk=26, run=112),
        "cha": dict(note="查人的警察：站着或坐着守一个口子，会追。折凳 stool.png、桌子 desk.png 是单独的图", walk=26, run=112, seat=SEAT, desk=DESK),
        "guan": dict(note="管事的：坐着不出屋，全星球一个", walk=26),
        "flag": dict(note="帝国的单旗：脚底点 = 旗杆落地的地方。要一排就摆几面，各自错开几帧")}
SIZE = {"flag": (52, 92, 6, 89)}


# ===================================================================== 出图
def canvas(name):
    T.SIZE[name] = SIZE.get(name, (80, 68, 36, 63))
    T.canvas(name)


def render(job):
    name, kw = job
    kw = dict(kw)
    canvas(name)
    mir = kw.pop("mirror", False)
    a, eye = WHO[name](**kw)
    grip = kw.get("grip")
    g = [A.FX + near(grip[0]), A.FY - near(grip[1])] if grip else None
    a[A.FY + 1:] = 0
    if mir:
        b = np.zeros_like(a)
        for x in range(A.W):
            if 0 <= 2 * A.FX - x < A.W:
                b[:, 2 * A.FX - x] = a[:, x]
        a = b
        eye = eye and [2 * A.FX - eye[0], eye[1], eye[2], -eye[3]]
    return a, eye, g


def build(name, pool):
    canvas(name)
    full = f"empire_{name}"
    d = A.OUT / full
    (d / "_preview").mkdir(parents=True, exist_ok=True)
    (d / "_preview" / ".gdignore").touch()
    for g in (d / "_preview").glob("*.gif"):
        g.unlink()
    jobs, table, first = [], {}, {}
    for k, v in ANIMS[name]().items():
        if isinstance(v[0], str):
            src, seq, loop, note = v
            table[k] = {"frames": [first[src] + i for i in seq], "loop": loop, "note": note}
            continue
        first[k] = len(jobs)
        fr, loop, note, *seq = v
        table[k] = {"frames": [len(jobs) + i for i in (seq[0] if seq else range(len(fr)))], "loop": loop, "note": note}
        jobs += [(name, f) for f in fr]
    out = pool.map(render, jobs)
    n = len(out)
    sheet_ = np.zeros((A.H * math.ceil(n / A.COLS), A.W * A.COLS, 4), np.uint8)
    for i, (a, _, _) in enumerate(out):
        y, x = i // A.COLS * A.H, i % A.COLS * A.W
        sheet_[y:y + A.H, x:x + A.W] = a
    Image.fromarray(sheet_).save(d / f"{full}.png")
    top = {"_comment": "tools/empire_folk_art.py 生成，别手改。图里朝右，100ms 一帧，一行 cols 帧。frames 里重复的帧号 = 停住。"
                       "eyes：每帧眼睛的位置 [x, y]（这一帧里的像素）；null = 看不见人。look：每帧头朝哪，度数，0 = 正前方、往下为正、180 = 扭头看身后。"
                       "grip：每帧拎着章鱼的那只手在哪 [x, y]；null = 没拎。",
           "frame": [A.W, A.H], "sheet": f"{full}.png", "count": n, "cols": A.COLS, "anchor": [A.FX, A.FY], "faces": "right", "ms": 100, **INFO[name]}
    if name == "flag":
        table["calm"]["ms"] = 160
    txt = json.dumps(top, ensure_ascii=False, indent=1)[:-2]
    lines = ",\n".join(f'  "{k}": {json.dumps(v, ensure_ascii=False)}' for k, v in table.items())
    tail = {"eyes": [e[:2] if e and e[3] else None for _, e, _ in out], "look": [(180 if e[3] < 0 else -e[2]) if e else 0 for _, e, _ in out]}
    if any(g for _, _, g in out):
        tail["grip"] = tail["hand"] = [g for _, _, g in out]
    tail["tops"] = [int(np.argmax(a[..., 3].any(1))) for a, _, _ in out]
    (d / f"{full}.json").write_text(txt + ',\n "anims": {\n' + lines + "\n }" + "".join(f',\n "{k}": {json.dumps(v)}' for k, v in tail.items()) + "\n}\n", encoding="utf-8")
    pics = [(a, e) for a, e, _ in out]
    for k, v in table.items():
        A.gif([out[i][0] for i in v["frames"]], d / "_preview" / f"{k}.gif", v["loop"], 100)
    A.board(name, table, pics, d / "_preview" / "全部动作_4倍.png")
    return n


def pair(path, k=4):
    """一男一女并排走一圈，看整不整齐"""
    fr = []
    for i in range(8):
        o = Image.new("RGBA", (120, 72), (222, 200, 184, 255))
        o.paste((150, 95, 100, 255), (0, 68, 120, 72))
        for n, x in (("xun_nv", 34), ("xun_nan", 68)):
            f = A.OUT / f"empire_{n}" / f"empire_{n}.png"
            j = json.loads(f.with_suffix(".json").read_text(encoding="utf-8"))
            q = j["anims"]["walk"]["frames"][i]
            o.alpha_composite(Image.open(f).convert("RGBA").crop((q % 10 * 80, q // 10 * 68, q % 10 * 80 + 80, q // 10 * 68 + 68)), (x - 36 + 8, 4))
        fr.append(o.resize((o.width * k, o.height * k), 0).convert("RGB"))
    fr[0].save(path, save_all=True, append_images=fr[1:], duration=100, loop=0)
    w = Image.new("RGB", (fr[0].width * 4, fr[0].height * 2))
    for i, f in enumerate(fr):
        w.paste(f, (i % 4 * f.width, i // 4 * f.height))
    return w


def props():
    """查人的折凳和桌子：单独的图，左上角对着 (脚底往前 x, 离地 h)，写在 props.json"""
    canvas("cha")
    d, rec = A.OUT / "empire_cha", {}
    c = Cel()                                           # 折凳：两条交叉的腿，坐面是绷着的布
    for a, b, dim in (((-9, 0), (2, SEAT - 1), -.2), ((2, 0), (-9, SEAT - 1), .1)):
        c.ribbon([a, b], .9, .9, "ink", dim)
    c.poly([(-10.4, SEAT), (3.4, SEAT), (3, SEAT - 2), (-10, SEAT - 2)], "violet", lambda X, Y: np.where(Y > SEAT - 1, 3, 1))
    pics = {"stool": c.down()}
    c = Cel()                                           # 桌子：薄薄一块冷灰的板，搭一条紫布，布边一道白
    for x in (13, 39):
        c.poly([(x, DESK - 2), (x + 2.4, DESK - 2), (x + 2.4, 0), (x, 0)], "ink", lambda X, Y, x=x: np.where(X < x + 1, 2, 1))
    c.poly([(11, DESK), (43, DESK), (43, DESK - 2.4), (11, DESK - 2.4)], "ink", lambda X, Y: np.where(Y > DESK - 1, 4, 2))
    c.poly([(20, DESK), (34, DESK), (35.4, 9), (18.6, 9)], "violet", lambda X, Y: 3 - np.digitize(X, (24.6, 30.4)))
    c.poly([(18.8, 11), (35.2, 11), (35.4, 9), (18.6, 9)], "white", lambda X, Y: np.where(X < 27, 4, 3))
    pics["desk"] = c.down()
    for n, a in pics.items():
        im = Image.fromarray(a)
        b = im.getbbox()
        im.crop(b).save(d / f"{n}.png")
        rec[n] = {"x": b[0] - A.FX, "top": A.FY + 1 - b[1], "size": [b[2] - b[0], b[3] - b[1]]}
    (d / "props.json").write_text(json.dumps({"_comment": "x = 图的左边在他脚底往前多少像素；top = 图的上边离地多少像素（朝右时）。凳子和桌子都画在人后面。", **rec}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def group(path, k=5):
    """全家合影：旗、巡逻的一男一女、站着查人的、坐在桌前的、午睡的、管事的"""
    o = Image.new("RGBA", (400, 100), (222, 200, 184, 255))
    o.paste((150, 95, 100, 255), (0, 94, 400, 100))

    def put(n, x, anim, i=0, props_=()):
        d = A.OUT / f"empire_{n}"
        j = json.loads((d / f"empire_{n}.json").read_text(encoding="utf-8"))
        (w, h), (ax, ay), q = j["frame"], j["anchor"], j["anims"][anim]["frames"][i]
        for m in props_:
            r = json.loads((d / "props.json").read_text(encoding="utf-8"))[m]
            o.alpha_composite(Image.open(d / f"{m}.png").convert("RGBA"), (x + r["x"], 94 - r["top"]))
        im = Image.open(d / f"empire_{n}.png").convert("RGBA").crop((q % 10 * w, q // 10 * h, q % 10 * w + w, q // 10 * h + h))
        b = im.getbbox()
        o.alpha_composite(im.crop(b), (x - ax + b[0], 93 - ay + b[1]))
    for a in (("flag", 12, "wave", 1), ("xun_nv", 66, "walk", 0), ("xun_nan", 100, "walk", 0), ("cha", 148, "idle"), ("cha", 200, "rummage", 4, ("stool", "desk")),
              ("cha", 272, "sleep", 4, ("stool",)), ("guan", 316, "idle"), ("guan", 366, "fan", 6)):
        put(*a)
    o.resize((o.width * k, o.height * k), 0).convert("RGB").save(path)


def closeup(path, k=6):
    """抓人的几个动作放大排开，不画章鱼：单看也不能像敬礼"""
    rows = []
    for n in ("xun_nan", "xun_nv", "cha", "guan"):
        j = json.loads((A.OUT / f"empire_{n}" / f"empire_{n}.json").read_text(encoding="utf-8"))
        im = Image.open(A.OUT / f"empire_{n}" / f"empire_{n}.png").convert("RGBA")
        q = [f for a, m in (("grab", 5), ("hold", 1), ("carry", 4), ("putdown", 2)) if a in j["anims"] for f in list(dict.fromkeys(j["anims"][a]["frames"]))[:m]]
        o = Image.new("RGBA", (12 * 56, 70), (222, 200, 184, 255))
        o.paste((150, 95, 100, 255), (0, 66, o.width, 70))
        for i, f in enumerate(q):
            o.alpha_composite(im.crop((f % 10 * 80 + 12, f // 10 * 68, f % 10 * 80 + 68, f // 10 * 68 + 68)), (i * 56, 2))
        rows.append(o)
    w = Image.new("RGB", (rows[0].width * k, 70 * k * len(rows)))
    for i, o in enumerate(rows):
        w.paste(o.resize((o.width * k, o.height * k), 0).convert("RGB"), (0, i * 70 * k))
    w.save(path)


def check_arms():
    """把所有动作的每条胳膊量一遍：伸得直（八成五以上）又往上抬的、手高过下巴的（吹哨、手里拿着帽子的除外），都列出来"""
    bad = 0
    for n in ("xun_nan", "xun_nv", "cha", "guan"):
        for k, v in ANIMS[n]().items():
            for i, kw in enumerate([] if isinstance(v[0], str) else v[0]):
                ARMS.clear()
                render((n, kw))
                hd = {"xun_nan": XUN, "xun_nv": XUN, "cha": CHA, "guan": GUAN}[n]["hd"] if "hd" not in kw else kw["hd"]
                for sh, z, q in ARMS:
                    rise = math.degrees(math.atan2(z[1] - sh[1], abs(z[0] - sh[0]) + 1e-6))
                    if (q > .85 and rise > -5) or (z[1] > hd[1] - 5 and not kw.get("mouth") and not kw.get("capat")):
                        bad += 1
                        print(f"  {n} {k} 第 {i} 张：伸直 {q:.0%}，抬 {rise:.0f} 度，手离地 {z[1]:.0f}，下巴 {hd[1] - 5:.0f}")
    print("胳膊检查：", "都弯着，没有斜举的" if not bad else f"{bad} 处要看")


if __name__ == "__main__":
    if "--arms" in sys.argv:
        check_arms()
        sys.exit()
    from multiprocessing import Pool
    with Pool(4) as pool:
        for n in [a for a in sys.argv[1:] if a in ANIMS] or list(ANIMS):
            print(n, build(n, pool), "帧")
    pair(A.OUT / "empire_xun_nan" / "_preview" / "两个人一起走.gif")
    props()
    group(A.OUT / "empire_xun_nan" / "_preview" / "警察合影.png")
    closeup(A.OUT / "empire_xun_nan" / "_preview" / "抓人动作_放大.png")
    check_arms()
