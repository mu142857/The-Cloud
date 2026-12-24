#!/usr/bin/env python3
"""砂岩星球（白天）的六个人 → art/characters/sand_<名字>/sand_<名字>.png + .json。以后改这些人只改这一个文件。

抓人的三个（冷色、深）：pacer 背着手来回踱步的瘦高个；dozer 坐地上打瞌睡的胖子；sentry 杵着长杆站岗的大块头。
居民三个（暖色、浅，不抓人）：counter 整天数陶片的老人；kid 抛陶片玩的小孩；porter 背一大筐陶片的人。

画法（xiao-oscar 色块派，和 octo.png 同一套光）：不描边、没有半透明、光从左上来（低角度的斜阳）。细节少，靠剪影认人。
  身上每一块是一条「带子」（中线 + 两边宽度）或一个椭球，明暗写在它自己的坐标里，动起来花纹跟着走，不闪。
  先在 5 倍大的格子上画，再一格一格投票缩回 1 倍。头和帽子是手写字符画，整像素挪。
姿势写在「脚底坐标」里：x 往前（右），h 离地多高。一律 100ms 一帧，图里朝右。

用法（在 云/ 下）：
  "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" tools/sand_folk_art.py            全部重画
  ... tools/sand_folk_art.py pacer kid      只画这几个
  ... tools/sand_folk_art.py --still 目录   每人只出一张站姿
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, "/Users/jiamulin/Desktop/程序programs/AI Oscar")
from oscarkit.palette import from_lch  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "art" / "characters"
W, H = 80, 68
FX, FY = 36, 63                    # 脚底那一格
COLS = 10                          # 一行放几帧
S = 5
LIGHT = (-0.50, 0.68, 0.53)        # 左、上、朝外


def ramp(L0, L1, C, h0, h1, n=5):
    return [from_lch(L0 + (L1 - L0) * i / (n - 1), C, (h0 + (h1 - h0) * i / (n - 1)) % 360)[:3] for i in range(n)]


MATS = {
    "slate":  ramp(.33, .53, .032, 275, 228),     # 踱步的：洗旧的灰蓝
    "olive":  ramp(.35, .56, .044, 128, 104),     # 瞌睡的：旧军绿
    "dusk":   ramp(.36, .60, .088, 26, 44),      # 站岗的：砖红（12-24 从暗紫灰换的，免得和紫色的警察混）
    "cream":  ramp(.58, .88, .054, 55, 82),       # 小孩：暖米黄，比老人的披肩浅一大截（青绿只留给上层的东西，居民不用）
    "rose":   ramp(.45, .69, .050, 350, 390),     # 背筐的头巾：褪色的玫瑰
    "mustard": ramp(.50, .75, .075, 55, 85),      # 老人的披肩、围巾：土黄
    "linen":  ramp(.52, .79, .026, 20, 80),       # 粗麻布
    "wood":   ramp(.36, .60, .048, 40, 75),       # 靴子、杆子、筐
    "clay":   ramp(.42, .64, .095, 25, 45),       # 废陶片
    "dark":   ramp(.29, .44, .030, 10, 45),       # 站岗的：深褐短发和胡子
    "pants":  ramp(.32, .46, .024, 330, 410),
    "straw":  ramp(.38, .64, .045, 50, 88),
    "skin":   ramp(.49, .77, .062, 18, 60),
    "hair":   ramp(.50, .78, .014, 320, 440),
    "eye":    [(64, 29, 36), (64, 29, 36), (205, 170, 112), (249, 222, 167), (249, 222, 167)],   # 和章鱼的眼睛同一套
}
NAMES = list(MATS)
MID = {n: i + 1 for i, n in enumerate(NAMES)}


# ===================================================================== 画布
class Cel:
    yy, xx = np.mgrid[0:H * S, 0:W * S]
    X = (xx + .5) / S - FX - .5
    Y = FY + 1 - (yy + .5) / S

    def __init__(self):
        self.m = np.zeros((H * S, W * S), np.int16)
        self.t = np.zeros((H * S, W * S), np.int16)

    def ribbon(self, pts, wb, wf, mat, bias=0.0, shade=None, cut=None):
        """中线 pts（从上往下）、后边宽 wb(t)、前边宽 wf(t)。shade(s,t) 明暗增量；cut(s,t) 留哪些；mat 可以是函数 (s,t)->材质号"""
        n, k = 300, 180
        c = spline(pts, n)
        d = np.gradient(c, axis=0)
        L = np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-6)
        nx, nh = (-d[:, 1] / L)[:, None], (d[:, 0] / L)[:, None]
        tt = np.linspace(0, 1, n)
        T, Q = np.meshgrid(tt, np.linspace(-1, 1, k), indexing="ij")
        fb = wb if callable(wb) else (lambda t: wb)
        ff = wf if callable(wf) else (lambda t: wf)
        wid = np.where(Q < 0, np.array([fb(t) for t in tt])[:, None], np.array([ff(t) for t in tt])[:, None])
        px = c[:, 0][:, None] + nx * Q * wid
        ph = c[:, 1][:, None] + nh * Q * wid
        v = LIGHT[0] * Q * nx + LIGHT[1] * Q * nh + LIGHT[2] * np.sqrt(np.maximum(0, 1 - Q ** 2 * .92)) + bias
        if shade is not None:
            v = v + shade(Q, T)
        i = np.floor((FY + 1 - ph) * S).astype(int)
        j = np.floor((FX + .5 + px) * S).astype(int)
        keep = (i >= 0) & (i < H * S) & (j >= 0) & (j < W * S)
        if cut is not None:
            keep &= cut(Q, T)
        M = mat(Q, T) if callable(mat) else np.full(v.shape, MID[mat])
        self.m[i[keep], j[keep]] = M[keep]
        self.t[i[keep], j[keep]] = np.digitize(v, [-.02, .20, .42, .66])[keep]

    def poly(self, pts, mat, tone):
        """多边形，tone 是数或 f(x,h)->档"""
        X, Y = self.X, self.Y
        ins = np.zeros(X.shape, bool)
        k = len(pts) - 1
        for q in range(len(pts)):
            (x0, y0), (x1, y1) = pts[q], pts[k]
            ins ^= ((y0 > Y) != (y1 > Y)) & (X < (x1 - x0) * (Y - y0) / ((y1 - y0) or 1e-9) + x0)
            k = q
        self.m[ins] = MID[mat]
        self.t[ins] = np.clip(np.floor(tone(X, Y)), 0, 4)[ins] if callable(tone) else tone

    def ell(self, x, h, rx, ry, mat, bias=0.0, ang=0.0, shade=None, cut=None):
        """椭球；mat / shade / cut 可以是 (u,v) 的函数，u 往前、v 往上，都在 -1~1"""
        a = math.radians(ang)
        dx, dy = self.X - x, self.Y - h
        U = (dx * math.cos(a) + dy * math.sin(a)) / rx
        V = (-dx * math.sin(a) + dy * math.cos(a)) / ry
        r = U * U + V * V
        ins = r <= 1
        if cut is not None:
            ins &= cut(U, V)
        v = LIGHT[0] * (U * math.cos(a) - V * math.sin(a)) + LIGHT[1] * (U * math.sin(a) + V * math.cos(a)) \
            + LIGHT[2] * np.sqrt(np.maximum(0, 1 - r)) + bias
        if shade is not None:
            v = v + shade(U, V)
        self.m[ins] = mat(U, V)[ins] if callable(mat) else MID[mat]
        self.t[ins] = np.digitize(v, [-.10, .18, .44, .72])[ins]

    def rows(self, rows, x, h, key, flip=False):
        """字符画：左上角那一格在 (x, h)，整像素"""
        x, h = near(x), near(h)
        for r, line in enumerate(rows):
            line = line.ljust(len(rows[0]), ".")
            for q, ch in enumerate(line[::-1] if flip else line):
                if ch in key:
                    i, j = (FY - h + r) * S, (FX + x + q) * S
                    if 0 <= i < H * S and 0 <= j < W * S:
                        self.m[i:i + S, j:j + S] = MID[key[ch][0]]
                        self.t[i:i + S, j:j + S] = key[ch][1]

    def cell(self, x, y, mat, tone):
        if 0 <= y < H and 0 <= x < W:
            self.m[y * S:y * S + S, x * S:x * S + S] = MID[mat]
            self.t[y * S:y * S + S, x * S:x * S + S] = tone

    def pole(self, x0, h0, x1, h1, mat="wood"):
        """一根杆子：永远两格粗（亮一格、暗一格），直接按整像素画，动起来不会忽粗忽细"""
        a, b, c, d = near(x0) + FX, FY - near(h0), near(x1) + FX, FY - near(h1)
        n = max(abs(c - a), abs(d - b), 1)
        steep = abs(d - b) >= abs(c - a)
        for dark in (True, False):
            for i in range(n + 1):
                x, y = near(a + (c - a) * i / n), near(b + (d - b) * i / n)
                self.cell(x + (dark and steep), y + (dark and not steep), mat, 1 if dark else 3)

    def down(self):
        m = self.m.reshape(H, S, W, S).transpose(0, 2, 1, 3).reshape(H, W, S * S)
        t = self.t.reshape(H, S, W, S).transpose(0, 2, 1, 3).reshape(H, W, S * S)
        out = np.zeros((H, W, 4), np.uint8)
        for y, x in zip(*np.nonzero((m > 0).sum(2) * 2 >= S * S)):
            mm = m[y, x]
            k = np.bincount(mm[mm > 0]).argmax()
            out[y, x] = (*MATS[NAMES[k - 1]][int(round(float(np.median(t[y, x][mm == k]))))], 255)
        return tidy(out)


EYES = {tuple(c) for c in MATS["eye"]}


def tidy(a):
    """只有一格的凸起去掉、只有一格的凹口补上；周围一圈都没有同色的一格并到旁边。眼睛不动"""
    N4 = [(0, 1), (0, -1), (1, 0), (-1, 0)]
    for _ in range(2):
        b = a.copy()
        for y in range(1, H - 1):
            if not a[y - 1:y + 2, :, 3].any():
                continue
            for x in range(1, W - 1):
                me = tuple(int(v) for v in a[y, x])
                nb = [tuple(int(v) for v in a[y + i, x + j]) for i, j in N4]
                on = [n for n in nb if n[3]]
                if not on or me[:3] in EYES and me[3]:
                    continue
                if me[3] and len(on) <= 1:
                    b[y, x] = 0
                elif not me[3] and len(on) >= 3:
                    b[y, x] = max(sorted(set(on)), key=on.count)
                elif me[3] and me not in nb:
                    d8 = [tuple(int(v) for v in a[y + i, x + j]) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j]
                    if me not in d8:
                        b[y, x] = max(on, key=lambda n: (on.count(n), -sum(abs(p - q) for p, q in zip(n, me))))
        a = b
    return a


def near(v):
    """四舍五入。round() 遇到 .5 会往偶数靠，头和帽子会差一格"""
    return int(math.floor(v + .5))


def spline(pts, n=70):
    p = np.array([pts[0]] + list(pts) + [pts[-1]], float)
    segs = len(p) - 3
    u = np.linspace(0, segs, n)
    k = np.minimum(u.astype(int), segs - 1)
    t = (u - k)[:, None]
    a, b, c, d = p[k], p[k + 1], p[k + 2], p[k + 3]
    return .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)


def ik(a, b, l1, l2, side):
    """两节骨头从 a 到 b；side=+1 关节往前拐，-1 往后"""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d = max(1e-6, math.hypot(dx, dy))
    far = l1 + l2 - .05
    if d > far:
        b = (a[0] + dx * far / d, a[1] + dy * far / d)
        dx, dy, d = dx * far / d, dy * far / d, far
    q = max(-l1, min(l1, (l1 * l1 - l2 * l2 + d * d) / (2 * d)))
    r = math.sqrt(max(0, l1 * l1 - q * q))
    return (a[0] + dx * q / d - side * dy * r / d, a[1] + dy * q / d + side * dx * r / d), b


def rot(o, ang):
    a = math.radians(ang)
    ca, sa = math.cos(a), math.sin(a)
    return lambda x, y: (o[0] + x * ca - y * sa, o[1] + x * sa + y * ca)


# ===================================================================== 公用的手脚
def boot(c, ank, pitch, mat, dim=0, k=1.0, toe=1):
    """toe=-1：鞋尖朝左（转身用）"""
    Q = rot((0, 0), pitch)
    P = lambda x, y: (ank[0] + toe * Q(x, y)[0], ank[1] + Q(x, y)[1])
    a = math.radians(pitch)
    pts = [P(x * k, y * k) for x, y in [(-2.4, 2.4), (2.2, 2.4), (2.5, 0), (5, -.8), (6.3, -2.2), (6.3, -4), (-3, -4), (-3, -1.4)]]

    def tone(x, y):
        lx = (toe * (x - ank[0]) * math.cos(a) + (y - ank[1]) * math.sin(a)) / k
        ly = (-toe * (x - ank[0]) * math.sin(a) + (y - ank[1]) * math.cos(a)) / k
        return np.where(ly < -2.9, 1, np.where((lx < -.4) | (lx > 2.6) & (ly > -2.3), 3, 2)) - dim
    c.poly(pts, mat, tone)


def ankle(foot, k=1.0):
    """foot = (脚中间踩在哪 x, 离地, 仰角)：仰角 >0 用脚跟撑，<0 用脚尖撑。返回脚踝"""
    x, h, pitch = foot
    px = (-2.6 if pitch > 0 else 5.2) * k
    q = rot((0, 0), pitch)(px, -4 * k)
    return x + px - q[0], h - q[1]


def leg(c, hip, foot, mat, bmat, near, l=9.6, w=2.6, k=1.0, side=1, toe=1):
    ax, ah = ankle((0, foot[1], foot[2]), k)
    kn, ank = ik(hip, (foot[0] + toe * ax, ah), l, l, side)
    c.ribbon([hip, kn, ank], lambda t: w - .9 * t, lambda t: w - .9 * t, mat, 0 if near else -.24)
    boot(c, ank, foot[2], bmat, 0 if near else 1, k, toe)


def hand(c, p, ang, kind, dim=0.0, k=1.0):
    P = rot(p, ang)
    if kind == "fist":
        c.ell(*P(1.4 * k, 0), 2.5 * k, 2.4 * k, "skin", dim)
    elif kind == "flat":
        c.ell(*P(2.2 * k, 0), 3.5 * k, 1.9 * k, "skin", dim, ang)
    else:                                               # 张开的大手：三根粗手指 + 拇指
        c.ell(*P(1.8, 0), 2.6, 2.6, "skin", dim)
        for off, ln in ((2.3, 5.6), (.1, 6.8), (-2.1, 5.8)):
            c.ribbon([P(1.5, off * .6), P(4, off), P(ln, off * 1.1 - .5)], .95, .95, "skin", dim + .1)
        c.ribbon([P(.8, 1.6), P(1.6, 3.8), P(2.8, 5.0)], .95, .95, "skin", dim + .1)


def arm(c, sh, spec, mat, near, side=-1, l=9.0, w=2.6, k=1.0):
    """spec = (手 x, 手 h, 手的朝向, 手型)"""
    e, wr = ik(sh, spec[:2], l, l, side)
    dim = .04 if near else -.24
    hand(c, wr, spec[2], spec[3], dim, k)
    c.ribbon([sh, e, (e[0] * .12 + wr[0] * .88, e[1] * .12 + wr[1] * .88)], lambda t: w - .4 * t, lambda t: w - .4 * t, mat, dim,
             shade=lambda s, t: np.where(t > .92, -.16, 0))


def folds(lst):
    """褶子：暗楔 + 朝光那边一道亮棱，越往下越宽。lst = [(上端 s, 下端 s, 从 t 开始, 宽)]"""
    def f(s, t):
        v = np.zeros(s.shape)
        for s0, s1, t0, w in lst:
            q = np.clip((t - t0) / (1 - t0), 0, 1)
            cx = s0 + (s1 - s0) * q
            v = v + np.where((t > t0) & (np.abs(s - cx) < w * q), -.24, 0)
            v = v + np.where((t > t0 + .1) & (s < cx - w * q) & (s > cx - w * q - .16), .14, 0)
        return v
    return f


def keys(**kw):
    """字母 → (材质, 档)。0-4 帽子、a-e 皮肤、v-z 头发、B-F 帽带 / 布，O 眼白、o 眼珠"""
    k = {"O": ("eye", 3), "o": ("eye", 0)}
    for ch, mat in (("01234", kw.get("hat", "straw")), ("abcde", "skin"), ("vwxyz", kw.get("hair", "hair")), ("BCDEF", kw.get("cloth", "pants"))):
        k.update({q: (mat, i) for i, q in enumerate(ch)})
    return k


# ===================================================================== 1. 踱步的：瘦高、驼背、破宽檐帽、大鼻子、背着手
PK = keys()
P_HAT = [
    "......3443..........",
    ".....3444332........",
    ".....34433321.......",
    "....344433221.......",
    "....334332221.......",
    "....DEEDDCCCB.......",
    ".3444DDDCCCBB221....",
    "34444433333222222...",
    "3322233332222221111.",
    ".21....111111111111.",
    "..............00001.",
]
P_HAT_F = [                        # 正面
    ".......3443........",
    "......344433.......",
    ".....34443322......",
    ".....34433322......",
    ".....33433221......",
    ".....DEEDDCCB......",
    "...333DEDDCB222....",
    ".3444433333222221..",
    "3332222222222211111",
    ".11111111111111110.",
]
P_HEAD = [
    "....xyybbbaab.........",
    "....wxccbOOob.........",
    "....wxcccOOobccc......",
    ".....wbccccbcddddc....",
    ".....bbcccbbcdeeddc...",
    ".....abbccxbbccddcb...",
    "......abbxyyyxbbbb....",
    "......aabxyzyyyx......",
    ".......aawxyxwxx......",
    "........awx..wx.......",
    ".........w............",
]
P_HEAD_WIDE = [                    # 吓一跳：眼睛瞪圆、嘴张开。多两行头顶，帽子飞起来时露出来
    "......yzdddcc.........",
    "....xyyccccccb........",
    "....xyyaaaOOOa........",
    "....wxbbaaOOoa........",
    "....wxcccbOOObccc.....",
    ".....wbcccbbcddddc....",
    ".....bbcccbbcdeeddc...",
    ".....abbccxbbccddcb...",
    "......abbxyyyxbbbb....",
    "......aabxyzyyyx......",
    ".......aavvvvxx.......",
    "........avvvv.........",
    ".........aab..........",
]
P_HEAD_F = [
    ".....xbbbbbbbbx......",
    ".....wOobccOobw......",
    ".....wOobddOobw......",
    "......ccbdeedcb......",
    "......bccdeddcb......",
    "......bbxcddcxa......",
    "......bxyyccxyx......",
    "......xyzyxxyyxw.....",
    "......xyxbbaxyxw.....",
    ".......x.abb.xw......",
    ".........aa..........",
]
PACER = dict(hip=(-1, 22.5), chest=(2.6, 38.5), head=(7.5, 40.5), hat=(0, 0), sway=0.0, hem=8.5, flare=0.0,
             nfoot=(2.6, 0, 0), ffoot=(-4.6, 0, 0), nhand=(-9.0, 24.5, 200, "fist"), fhand=None,
             tail=(5.6, 32, 4.6, 26), face="side", body="side", hatkind="side", gaze=0)


def pacer(**kw):
    p = dict(PACER)
    p.update(kw)
    c = Cel()
    hip, ch, hd = p["hip"], p["chest"], p["head"]
    front = p["body"] == "front"
    if p["fhand"]:
        arm(c, (ch[0] + 1.2, ch[1] - 3.0), p["fhand"], "slate", False)
    leg(c, (hip[0] - (3 if front else .6), hip[1]), p["ffoot"], "pants", "wood", front)
    leg(c, (hip[0] + (3 if front else .8), hip[1]), p["nfoot"], "pants", "wood", True)
    fl = p["flare"]
    top, mid = (ch[0] - .4, ch[1] + .8), ((ch[0] + hip[0]) / 2 - (0 if front else .7), (ch[1] + hip[1]) / 2)

    def wb(t):
        if front and t < .3:
            return 2.0 + 4.0 * (t / .3) ** .5
        return min(6.4, 2.2 + 21 * t) if t < .2 else 6.4 - 1.1 * math.sin((t - .2) * 3.9) + (t - .2) * (1.8 + fl)

    def wf(t):
        if front:
            return wb(t)
        return min(4.7, 1.8 + 17 * t) if t < .17 else 4.7 - .7 * math.sin((t - .17) * 3.8) + (t - .17) * (1.9 + fl)
    fd = folds([(-.25, -.40, .50, .12), (.40, .50, .46, .14)] if not front else [(0, .04, .1, .07), (.55, .62, .5, .12)])

    def mat(s, t):
        m = np.full(s.shape, MID["slate"])
        m[(s > -.92 + .1 * t) & (s < -.22 + .12 * t) & (t > .62 + .03 * s) & (t < .82 - .03 * s)] = MID["olive"]     # 一块补丁
        return m
    c.ribbon([top, mid, (hip[0] + p["sway"] - .4, p["hem"])], wb, wf, mat, 0,
             lambda s, t: fd(s, t) + np.where(t > .94, -.14, 0) + np.where(t < .08, .14, 0),
             lambda s, t: t < .955 + .045 * np.sin(s * 7.3 + 1.0) * np.sin(s * 3.1 + .4))
    # 围巾
    nk = (ch[0] + .6, ch[1] + 1.2)
    x0, y0, x1, y1 = p["tail"]
    if not front:
        c.ribbon([(nk[0] - 2.5, nk[1] - .5), ((nk[0] + x0) / 2 - 1, (nk[1] + y0) / 2 + 1), (x0, y0), (x1, y1)],
                 lambda t: 2.3 - 1.0 * smooth(t * 2), lambda t: 1.7 - .4 * t, "mustard", .12)
    c.ribbon([(nk[0] - 4.2, nk[1] - .2), (nk[0] + .4, nk[1] - 2.4), (nk[0] + 4.6, nk[1] - (.2 if front else 2.4))], 1.7, 1.7, "mustard", .06)
    kind = p["face"]
    fx = hd[0] - 9
    flip = kind == "back"
    if flip:
        fx = hd[0] - 12
    c.rows({"side": P_HEAD, "back": P_HEAD, "wide": P_HEAD_WIDE, "front": P_HEAD_F}[kind], fx - (1 if kind == "front" else 0), hd[1] + (4 if kind == "wide" else 2), PK, flip)
    if p["hatkind"] == "front":
        c.rows(P_HAT_F, hd[0] - 9 + p["hat"][0], hd[1] + 12 + p["hat"][1], PK)
    else:
        c.rows(P_HAT, hd[0] - (10 if flip else 9) + p["hat"][0], hd[1] + 12 + p["hat"][1], PK, flip)
    if p["nhand"] and not front:
        arm(c, (ch[0] - 1.2, ch[1] - 3.6), p["nhand"], "slate", True, p.get("nside", -1))
    ex = {"side": 11, "wide": 11, "front": 9, "back": 10}[kind]
    eye = None if p["gaze"] is None else [near(fx) + ex + FX, FY - near(hd[1] + 2) + 1, p["gaze"], {"front": 0, "back": -1}.get(kind, 1)]
    return c.down(), eye


# ===================================================================== 2. 打瞌睡的：矮胖一坨，坐地上
D_CAP = [
    "....2333321.......",
    "...333332221......",
    "..33333222211.....",
    "..322222221111....",
    "....1111110011....",
]
D_FACE = [
    "..xbbbbcccbb......",
    "..xccbbaaaab......",
    "..wccccbbcddc.....",
    "...cccccbcdeedc...",
    "...bcccccbccddc...",
    "....bbccxxxxbb....",
    "....abbcccbbb.....",
    ".....aabbbba......",
]
D_FACE_UP = ["..xbbbbbOOob......", "..xccbbbOOob......"] + D_FACE[2:]
D_FACE_WIDE = ["....zdddcc........", "..xccccbOOOb......", "..xcccbbOOob......", "..wccccbOObcc.....", "...cccccbcdeedc...", "...bcccccbccddc...",
               "....bbccvvvvb.....", "....abbcvvvbb.....", ".....aabbbba......"]


def belly(u, v):
    m = np.full(u.shape, MID["olive"])
    m[(u > .28 - .25 * (v + .2) ** 2) & (v < .72)] = MID["linen"]
    return m


DOZER = dict(sit=True, body=(-1, 11.6, 12.2, 12.2, 0), head=(5, 21), cap=(0, 0), face="sleep", nhand=(8.5, 11, 10, "flat"), fhand=None,
             nfoot=(13.0, 0, 70), ffoot=(15.5, 0, 62), gaze=None)


def dozer(**kw):
    p = dict(DOZER)
    p.update(kw)
    c = Cel()
    x, h, rx, ry, ang = p["body"]
    B = rot((x, h), ang)
    if p["fhand"]:
        arm(c, B(5, ry * .56), p["fhand"], "olive", False, -1, 7.6, 3.0)
    if p["sit"]:
        leg(c, B(5, -7.1), p["ffoot"], "pants", "wood", False, 7.0, 3.6)
    else:
        leg(c, B(-2.6, -ry * .66), p["ffoot"], "pants", "wood", False, 5.9, 3.6)
        leg(c, B(2.0, -ry * .66), p["nfoot"], "pants", "wood", True, 5.9, 3.8)
    c.ell(x, h, rx, ry, belly, 0, ang, None, lambda u, v: v > -.93)
    if p["sit"]:
        leg(c, B(2, -7.8), p["nfoot"], "pants", "wood", True, 7.0, 3.8)
    hd = p["head"]
    k = keys(hat="wood", hair="wood")
    q = rot((hd[0] - .5, hd[1] + .5) if ang < 65 else (hd[0] + 11, hd[1] - 10), 0 if ang < 45 else 60)
    c.ribbon([q(-.5, 2), q(-1.2, -1.5), q(-1.8, -4)], 4.2, 4.4, "linen", -.1)          # 衣领，把头和身子接上
    face = {"sleep": D_FACE, "up": D_FACE_UP, "wide": D_FACE_WIDE}[p["face"]]
    if ang > 65:                                        # 躺平：脸朝天
        g = np.array([list(l.ljust(18, ".")) for l in D_CAP[:-1] + face])
        c.rows(["".join(l) for l in np.rot90(g)], hd[0], hd[1], k)
    else:
        c.rows(face, hd[0] - 7, hd[1] + (8 if p["face"] == "wide" else 7), k)
        up = max(1, p["cap"][1]) if p["face"] == "up" else p["cap"][1]      # 睁着眼时帽子往上让一格，别压住眼睛
        c.rows(D_CAP, hd[0] - 7 + p["cap"][0], hd[1] + 11 + up, k)
    arm(c, B(-3.5, ry * .56), p["nhand"], "olive", True, -1, 7.6, 3.2)
    eye = None if p["gaze"] is None else [near(hd[0] - 7) + 10 + FX, FY - near(hd[1] + 7) + 1, p["gaze"], 1]
    return c.down(), eye


# ===================================================================== 3. 站岗的：宽肩小脑袋，杵一根长杆
S_HEAD = [
    "...33222......",
    "..3332221.....",
    "..332222cb....",
    "..32ccccccb...",
    "..2cbbcOOob...",
    "..2ccbcOOobb..",
    "..1cccbbcddd..",
    "..2xcccbcddb..",
    "..xxwwwwwbb...",
    "...xxwwwwb....",
    "....xwwww.....",
]


S_HEAD_F = [
    "....33222.....",
    "...3333222....",
    "...3222222....",
    "...3cccccb2...",
    "...2OocdOob...",
    "...cOocdOob...",
    "...ccbddcbb...",
    "...xccddcbx...",
    "...xxwwwwxx...",
    "....xxwwwx....",
    ".....xwwx.....",
]
S_HEAD_SHUT = S_HEAD[:4] + ["..2cbbccccb...", "..2ccbbaaabb.."] + S_HEAD[6:]
S_HEAD_WIDE = S_HEAD[:3] + [
    "..32ccOOOcb...",
    "..2cbbOOobb...",
    "..2ccbOOobbb..",
    "..1cccOOOddd..",
    "..2xcccbcddb..",
    "..xxwvvvvbb...",
    "...xxvvvvb....",
    "....xwwww.....",
]
SENTRY = dict(body="front", hip=(0, 18), chest=(0, 44), head=(1.5, 45), face="side", gaze=0, pole=(13, 58, 13, 0),
              nfoot=(2.8, 0, 0), ffoot=(-5.6, 0, 0), nhand=(-11.6, 21, 270, "fist"), fhand=(12.4, 30, 0, "fist"), fside=1, hem=13, sway=0)


def sentry(**kw):
    p = dict(SENTRY)
    p.update(kw)
    c = Cel()
    hip, ch, hd = p["hip"], p["chest"], p["head"]
    front = p["body"] == "front"
    x0, h0, x1, h1 = p["pole"]
    c.pole(x0, h0, x1, h1)
    leg(c, (hip[0] - (3.6 if front else 1.5), hip[1]), p["ffoot"], "pants", "wood", False, 7.4, 3.4, 1.05)
    leg(c, (hip[0] + (3.6 if front else 1.5), hip[1]), p["nfoot"], "pants", "wood", True, 7.4, 3.4, 1.05)
    lean = (ch[0] - hip[0]) / 26
    S1 = rot(ch, -math.degrees(math.atan(lean)))
    fs, ns = S1(9.5 if front else 5, -6), S1(-9.6 if front else -3, -5.5)
    fh = p["fhand"]
    arm(c, fs, fh, "dusk", False, p["fside"], 8.4, 3.2, 1.15)
    if fh[3] == "fist":
        hand(c, fh[:2], 0, "fist", -.1, 1.15)          # 握在杆子前面
    fd = folds([(-.10, -.02, .30, .07), (.52, .46, .55, .12)])

    def wb(t):
        if not front:
            return min(8.6, 3 + 5.8 * smooth(t / .34) + 2 * t)
        k = 11.8
        return 4 + 60 * t if t < (k - 4) / 60 else k - (t - (k - 4) / 60) * 5.2

    def wf(t):
        return wb(t) if front else 3.5 + 46 * t if t < .1 else 8.1 - (t - .1) * 1.6
    c.ribbon([ch, ((ch[0] + hip[0]) / 2 - (0 if front else 1), (ch[1] + p["hem"]) / 2 + 1.5), (hip[0] + p["sway"], p["hem"])], wb, wf,
             lambda s, t: np.where(np.abs(t - .70) < .045, MID["linen"], MID["dusk"]), 0,
             lambda s, t: fd(s, t) + np.where(t > .95, -.14, 0) + np.where(t < .14, .10, 0))
    k = keys(hat="dark", hair="dark")
    kind = p["face"]
    fx = near(hd[0] - (7 if kind == "back" else 6))
    c.rows({"front": S_HEAD_F, "wide": S_HEAD_WIDE, "shut": S_HEAD_SHUT}.get(kind, S_HEAD), fx, hd[1] + 9, k, kind == "back")
    c.ribbon([S1(-5, .5), S1(.5, -1.8), S1(6, .3)], 1.8, 1.8, "linen", .04)
    arm(c, ns, p["nhand"], "dusk", True, p.get("nside", -1), 9.2, 3.4, 1.2)
    ex = {"front": 5, "back": 4, "wide": 8}.get(kind, 9)
    eye = None if p["gaze"] is None else [fx + ex + FX, FY - near(hd[1] + 9) + 4, p["gaze"], {"front": 0, "back": -1}.get(kind, 1)]
    return c.down(), eye


# ===================================================================== 4. 数陶片的老人：披肩堆成一个三角
C_HEAD = [
    "..xyx...........",
    ".wyyyx..........",
    ".wxyxxxyyx......",
    "..wwyyyyyyx.....",
    "...yyyyxxxbb....",
    "...xyxccbbOoc...",
    "...wxddddcOodd..",
    "....cdddddcdeeed",
    "....ccdddddcdded",
    ".....bcddccbc...",
    "......bccccc....",
]
SHARDS = [
    "......32......",
    "....324321....",
    "...3214332.2..",
    ".32133221321..",
    "2321321321321.",
]


COUNTER = dict(rise=0, head=(4, 18), nhand=(12.5, 14.5, 40, "fist"), chip=(14.2, 18.5))


def shard(c, x, h, k=0):
    """一片陶片，k = 转到第几面"""
    pts = [[(-1.6, -1.4), (-1.3, 1.6), (1.4, 1.4), (1.7, -1.2)], [(-1.2, -1.6), (-1.6, .6), (.4, 1.7), (1.6, -.2)], [(-1.8, -.7), (-1.6, .7), (1.7, .9), (1.8, -.6)]][k % 3]
    c.poly([(near(x) + a, near(h) + b) for a, b in pts], "clay", 3)


def counter(**kw):
    p = dict(COUNTER)
    p.update(kw)
    c = Cel()
    r = p["rise"]
    fd = folds([(-.35, -.55, .30, .12), (.25, .35, .35, .13)])
    c.ribbon([(1, 21 + r), (-1.5, 11), (-2.5, 0)], lambda t: 3 + 9.5 * t ** .75, lambda t: 3 + 11 * t ** .9, "mustard", 0,
             lambda s, t: fd(s, t) + np.where(t > .9, -.12, 0), lambda s, t: t < .94 + .02 * s)
    hd = p["head"]
    c.rows(C_HEAD, hd[0] - 7, hd[1] + 9, keys(hat="rose"))
    c.rows(SHARDS, 11, 4, {str(i): ("clay", i) for i in range(5)})
    if p["chip"]:
        shard(c, *p["chip"])
    arm(c, (-1, 16.5 + r), p["nhand"], "mustard", True, -1, 8.2, 2.8, .85)
    return c.down(), None


# ===================================================================== 5. 抛陶片的小孩
K_HEAD = [
    "....y.xx.x....",
    "..yxxxxyxxx...",
    ".yxxyyyxxxxw..",
    ".yxyyxxxxwxw..",
    "yxxyxxwwccww..",
    ".yxxwwcddddc..",
    ".yxwdddddOod..",
    ".ywceddddOode.",
    "..ycddedddddd.",
    "...ccddddcbc..",
    "....bccddcc...",
]


K_HEAD_UP = [
    "...xx.xx......",
    ".yxxxyxxxdd...",
    "yxxyyxxccdOod.",
    "yxyyxxwcddOoe.",
    "yxxyxwddddddd.",
    ".yxxwceddddd..",
    ".yxwwcdddccc..",
    "..ywccddccc...",
    "...ccddddc....",
    "....cdddc.....",
    ".....ccc......",
]
KID = dict(dh=0, head=(1, 18), up=False, nhand=(8.5, 14, 20, "flat"), fhand=(-6, 9.5, 230, "fist"), chip=(10, 17), heel=0)


def kid(**kw):
    p = dict(KID)
    p.update(kw)
    c = Cel()
    d, e = p["dh"], p["heel"]
    arm(c, (1.5, 14.5 + d), p["fhand"], "cream", False, -1, 5.0, 2.0, .7)
    for near_, x in ((False, -2.6), (True, 1.6)):
        c.ribbon([(x * .7, 8 + d), (x + (.8 if d < 0 else 0), 4 + d * .5 + e * .5), (x, 1 + e)], 1.4, 1.4, "skin", 0 if near_ else -.24)
        c.ell(x + 1.3, .9 + e * .5, 2.6, 1.3, "skin", 0 if near_ else -.24, -14 * e)
    c.ribbon([(.6, 17 + d), (0, 11 + d), (-.4, 5 + d)], lambda t: 2.6 + 3.2 * t, lambda t: 2.4 + 3.0 * t, "cream", 0, folds([(.2, .3, .4, .16)]))
    hd = p["head"]
    c.rows(K_HEAD_UP if p["up"] else K_HEAD, hd[0] - 6, hd[1] + 9 + d, keys(hair="wood"))
    if p["chip"]:
        shard(c, *p["chip"])
    arm(c, (0, 14.2 + d), p["nhand"], "cream", True, -1, 5.2, 2.1, .7)
    return c.down(), None


# ===================================================================== 6. 背筐的：筐比人还大
O_HEAD = [
    "...DEEEDC.....",
    "..DEEDDDCC....",
    "..EEDDCCCCB...",
    "..FEEEDDDCCC..",
    "..DccbbbOoc...",
    "..CcddccOoed..",
    "...cddddcdeee.",
    "...ccdddddcdc.",
    "....bccddcbc..",
    ".....bbccc....",
]

O_HEAD_F = [                                            # 正脸，眼珠已经看向要去的那边
    "...EEDDC...",
    "..EEDDDCC..",
    ".EEDDDDCCB.",
    ".FEEEDDDCC.",
    ".coObbcoOb.",
    ".coOdedoOb.",
    ".cddeeddcb.",
    "..cddedccb.",
    "..bccccbb..",
    "...bbbb....",
]


PORTER = dict(head=(11, 26), hip=(0, 15.5), chest=(10, 27.5), nfoot=(4.5, 0, 0), ffoot=(-4, 0, 0), bask=(0, 0, 14), nhand=(9.5, 19, 60, "fist"), pile=0, chip=None,
              face="side", front=False, ntoe=1, ftoe=1, flat=0.0)      # flat：筐的左右明暗抹平多少，转身过中间时用


def porter(**kw):
    p = dict(PORTER)
    p.update(kw)
    c = Cel()
    hip, ch = p["hip"], p["chest"]
    fr = p["front"]
    leg(c, (hip[0] - (2.6 if fr else 1.6), hip[1]), p["ffoot"], "pants", "wood", fr, 6.6, 2.5, 1.0, p["ftoe"], p["ftoe"])
    leg(c, (hip[0] + (2.6 if fr else 0), hip[1]), p["nfoot"], "pants", "wood", True, 6.6, 2.6, 1.0, p["ntoe"], p["ntoe"])
    bx, bh, ba = p["bask"]
    B, j = rot((-4 + bx, 18 + bh), ba), p["pile"]       # 筐：上大下小，斜背着；陶片从口上冒出来，颠的时候 pile > 0
    c.ell(*B(0, 27.5), 10.5, 5.2, "clay", .05, ba)
    for x, y, r in ((-6, 30.5 + j, 3.2), (.5, 32.5 + j * 1.6, 3.6), (6.2, 30.4 + j * .6, 3.0)):
        a, b = B(x, y)
        c.poly([(a - r, b - 1.6 - j), (a - r * .5, b + r * .8), (a + r * .7, b + r * .6), (a + r, b - r * .7 - j)], "clay",
               lambda X, Y, a=a, b=b: np.where((X - a) * .7 - (Y - b) < -.2, 4, 2))
    c.ribbon([B(0, 27), B(0, 13), B(0, -1)], lambda t: 11.6 - 3.4 * t, lambda t: 11.6 - 3.4 * t, "wood", .05,
             lambda s, t: p["flat"] * s + np.where(np.abs(t - .06) < .055, .16, 0) + np.where(np.abs(t - .40) < .035, -.17, 0) + np.where(np.abs(t - .72) < .035, -.17, 0))
    hd = p["head"]
    if fr:                                              # 正对镜头：两只手都攥在胸前
        c.ribbon([ch, ((ch[0] + hip[0]) / 2, (ch[1] + hip[1]) / 2), (hip[0], hip[1] - 2.5)], lambda t: 4.6 + 1.2 * math.sin(t * 2.6), lambda t: 4.6 + 1.2 * math.sin(t * 2.6),
                 "linen", 0, lambda s, t: np.where(t > .90, -.14, 0))
        arm(c, (ch[0] + 4.2, ch[1] - 3), (ch[0] + 2.0, ch[1] - 8.6, 160, "fist"), "linen", True, 1, 4.4, 2.5, .9)
        arm(c, (ch[0] - 4.2, ch[1] - 3), (ch[0] - 2.0, ch[1] - 8.0, 20, "fist"), "linen", True, -1, 4.4, 2.5, .9)
        c.rows(O_HEAD if p["face"] == "back" else O_HEAD_F, hd[0] - (7 if p["face"] == "back" else 5), hd[1] + 9, keys(cloth="rose"), p["face"] == "back")
        return c.down(), None
    c.ribbon([ch, ((ch[0] + hip[0]) / 2, (ch[1] + hip[1]) / 2 + 3), (hip[0], hip[1] - 2.5)], lambda t: 3.4 + 2.2 * t, lambda t: 3.6 + 1.2 * t, "linen", 0, folds([(.1, .2, .4, .16)]))
    if p["face"] == "front":
        c.rows(O_HEAD_F, hd[0] - 5, hd[1] + 9, keys(cloth="rose"))
    else:
        c.rows(O_HEAD, hd[0] - (7 if p["face"] == "back" else 6), hd[1] + 9, keys(cloth="rose"), p["face"] == "back")
    arm(c, (ch[0] - 3.5, ch[1] - 4), p["nhand"], "linen", True, -1, 6.6, 2.5, .95)
    if p["chip"]:
        shard(c, *p["chip"])
    return c.down(), None


WHO = {"pacer": pacer, "dozer": dozer, "sentry": sentry, "counter": counter, "kid": kid, "porter": porter}


# ===================================================================== 动作
def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def step(p, speed, n, duty, lift, x0=0.0, kick=0.0, toe=-32, heel=16):
    """一只脚在一圈里的第 p 段（0~1）：踩地时每帧往后 speed 像素，脚不滑；抬脚时往前摆"""
    p %= 1.0
    a = speed * n * duty / 2
    if p < duty:
        q = p / duty
        return x0 + a - 2 * a * q, 0, heel * max(0, 1 - q * 4) + toe * max(0, q * 3.2 - 2.2)
    q = (p - duty) / (1 - duty)
    return x0 - a + 2 * a * smooth(q), lift * math.sin(math.pi * q) + kick * math.sin(math.pi * min(1, q * 1.6)) * (1 - q), toe * (1 - q) ** 2 + heel * q


def shift(base, dx=0, dh=0, **kw):
    """上半身整个挪一挪"""
    p = {k: (base[k][0] + dx, base[k][1] + dh) for k in ("chest", "head")}
    n = base["nhand"]
    p["nhand"] = (n[0] + dx, n[1] + dh, *n[2:])
    t = base["tail"]
    p["tail"] = (t[0] + dx, t[1] + dh, t[2] + dx, t[3] + dh)
    p.update(kw)
    return p


def pacer_anims():
    B, A = PACER, {}
    A["idle"] = [shift(B, 0, -d, tail=(5.6, 32 - d, 4.6 + w, 26 - d)) for d, w in ((0, 0), (0, 0), (0, 1), (1, 1), (1, 1), (1, 0))], True, "代码里每帧放两拍（200ms），呼吸不要急"
    fr = []
    for i in range(8):                                  # 每帧往前 2.6 像素（26 像素 / 秒）
        p = i / 8
        up = (0, 1, 1, 0)[i % 4]
        nod = (1, 0, 0, 0)[i % 4]                       # 落脚时脑袋往前一点，像鸽子
        w = math.sin(2 * math.pi * p)
        fr.append(shift(B, 0, up - 1, hip=(-1, 22.0 + up), head=(7.5 + nod, 40.5 + up - 1), hat=(0, 0),
                        nfoot=step(p, 2.6, 8, .62, 2.4), ffoot=step(p + .5, 2.6, 8, .62, 2.4), sway=.4 - 1.2 * w, flare=1.2,
                        tail=(5.6, 31 + up, 5 - 1.8 * w, 25 + up)))
    A["walk"] = fr, True, "每帧往前 2.6 像素"
    F = dict(body="front", nfoot=(1.6, 0, 0), ffoot=(-7.6, 0, 0), hip=(0, 22), chest=(0, 38.5), sway=0)
    A["turn"] = [
        dict(face="front", hatkind="front", head=(5, 40.5)),
        dict(F, face="front", hatkind="front", head=(1, 40.5)),
        dict(F, face="back", head=(-5, 40.5)),
        dict(mirror=True, nfoot=(1.5, 0, 0), ffoot=(-3, 0, 0), sway=-1.5, head=(8, 40), chest=(2.6, 38)),
    ], False, "头先转、身子再转。最后一帧已经朝左：放完再翻面，接 idle / walk"
    # 张望：远处那只手搭在帽檐前，身子往前探，再抬头往高处看
    lk = dict(hip=(-2, 22.5), nhand=(-6.5, 24, 200, "fist"))
    A["search"] = [
        shift(B, 1, 0, fhand=(14, 34, 60, "flat")),
        dict(lk, chest=(4.5, 38), head=(10, 40), fhand=(18, 41, 12, "flat"), tail=(7.5, 32, 7.5, 26)),
        dict(lk, chest=(5.5, 37), head=(12, 38), fhand=(20, 39, 8, "flat"), tail=(9, 31, 9.5, 25)),
        dict(lk, chest=(5.5, 37), head=(13, 38), fhand=(21, 39, 8, "flat"), tail=(9, 31, 10, 25)),
        dict(lk, chest=(5.5, 37), head=(13, 38), fhand=(21, 39, 8, "flat"), tail=(9, 31, 9.5, 25)),
        dict(lk, chest=(5.0, 38), head=(11, 41), fhand=(19, 42.5, 22, "flat"), tail=(8, 32, 8, 26), gaze=15),
        dict(lk, chest=(5.0, 38), head=(11, 41), fhand=(19, 42.5, 22, "flat"), tail=(8, 32, 8.5, 26), gaze=15),
        shift(B, 1, 0, fhand=(14, 34, 60, "flat")),
    ], False, "停下张望。放完接 idle / walk / turn"
    # 发现：往后一弹，帽子跳起来，再压低身子
    bk = dict(face="wide", hip=(-2, 22.5), nfoot=(4, 0, 0), ffoot=(-6, 0, 0))
    A["alert"] = [
        dict(bk, chest=(0, 40), head=(3.5, 42), hat=(0, 2), nhand=(8.5, 23.5, 0, "open"), fhand=(17, 30, 15, "open"), tail=(-8, 36, -12, 33)),
        dict(bk, chest=(-1, 40.5), head=(2.5, 42.5), hat=(0, 5), nhand=(9, 23, 0, "open"), fhand=(17.5, 32, 25, "open"), tail=(-8, 38, -13, 38)),
        dict(bk, chest=(-1, 40.5), head=(2.5, 42.5), hat=(0, 4), nhand=(9, 22.5, 0, "open"), fhand=(17.5, 31, 25, "open"), tail=(-8, 37, -13, 34)),
        dict(bk, chest=(1.5, 38), head=(6, 39.5), hat=(0, -1), nhand=(9, 24, 20, "open"), fhand=(16, 28, 30, "open"), hip=(-2, 21), tail=(-6, 33, -9, 27)),
        dict(chest=(5, 36), head=(10.5, 37), hip=(-2, 20.5), nfoot=(5, 0, 0), ffoot=(-7, 0, -14), nhand=(3, 22, 20, "fist"), fhand=(17, 27, 10, "open"), tail=(-4, 33, -8, 30)),
    ], False, "愣一下。帽子会弹起来。放完接 run"
    fr = []
    for i in range(6):                                  # 每帧往前 6.4 像素（64 像素 / 秒）；一手按着帽子
        p = i / 6
        up = (0, 1, 2)[i % 3]
        w = math.sin(2 * math.pi * p * 2)
        fr.append(dict(hip=(-3, 19.4 + up), chest=(5.5, 34.5 + up), head=(13.5, 36.5 + up), hat=(0, 0),
                       nfoot=step(p, 6.4, 6, .42, 4, -1, 6, -40, 14), ffoot=step(p + .5, 6.4, 6, .42, 4, -1, 6, -40, 14),
                       sway=-4.5 + w, hem=11.5 + up, flare=2.4,
                       nhand=(6, 47 + up, 25, "flat"), fhand=(22, 25 + up + (1 if i % 3 == 1 else 0), 5, "open"),
                       tail=(-5, 35 + up + w, -13, 35 + up - 1.6 * w)))
    A["run"] = fr, True, "每帧往前 6.4 像素；一只手按着帽子"
    A["grab"] = [
        dict(hip=(-3, 21), chest=(1, 37.5), head=(6, 39.5), nfoot=(5, 0, 0), ffoot=(-7, 0, 0), nhand=(-8, 31, 150, "open"), fhand=(14, 38, 70, "open"), tail=(-6, 33, -10, 30)),
        dict(hip=(0, 18.5), chest=(10, 32), head=(17, 32.5), nfoot=(12, 0, 0), ffoot=(-9, 0, -30), nhand=(24, 24, -20, "open"), fhand=(27, 30, -5, "open"), sway=-5, flare=1.5, hem=8, tail=(0, 34, -7, 36)),
        dict(hip=(1, 17.5), chest=(12, 30), head=(19, 30), nfoot=(13, 0, 0), ffoot=(-9, 0, -30), nhand=(25, 17, -30, "fist"), fhand=(28, 20, -30, "fist"), sway=-4, flare=1.2, hem=8, tail=(2, 33, -4, 32)),
        dict(hip=(1, 17.5), chest=(11.5, 30), head=(18, 30), nfoot=(13, 0, 0), ffoot=(-9, 0, -30), nhand=(23, 16, -30, "fist"), fhand=(26, 19, -30, "fist"), sway=-3, flare=1.0, hem=8, tail=(1, 31, -2, 25)),
        dict(hip=(1, 19), chest=(8, 34), head=(13.5, 35), nfoot=(9, 0, 0), ffoot=(-6, 0, -16), nhand=(16, 22, 0, "fist"), fhand=(19, 24, 0, "fist"), sway=-1.5, tail=(-1, 31, -3, 24)),
    ], False, "第 1~2 帧是够到的时候；放完接 idle"
    ko = dict(face="front", gaze=None)
    A["knocked"] = [
        dict(face="wide", gaze=None, hip=(-5, 20), chest=(-9, 35), head=(-7, 38), hat=(2, 5), nfoot=(6, 1, 30), ffoot=(1, 3, 40), nhand=(3, 27, 20, "open"), fhand=(8, 32, 40, "open"), sway=4, hem=9, tail=(-15, 31, -17, 25)),
        dict(face="wide", gaze=None, hip=(-9, 9), chest=(-15, 23), head=(-12, 26), hat=(1, 5), nfoot=(9, 3, 55), ffoot=(5, 6, 60), nhand=(-2, 15, 20, "open"), fhand=(3, 21, 40, "open"), sway=6, hem=4, tail=(-21, 21, -23, 15)),
    ], False, "被弹开，一屁股坐下。放完接 stunned"
    sit = dict(hip=(-9, 6.5), nfoot=(9.5, 0, 66), ffoot=(5.5, 0, 72), sway=4, hem=2.5, gaze=None)
    fr = []
    for i in range(6):
        w = math.sin(2 * math.pi * i / 6)
        q = math.cos(2 * math.pi * i / 6)
        x = round(1.4 * w)
        fr.append(dict(sit, chest=(-11 + x * .5, 20.5), head=(-6.5 + x * 1.4, 21.5 - abs(x)), hat=(1 + (x > 0), -5), nhand=(-15.5, 4.2, 200, "flat"),
                       tail=(-18, 15, -20 + .6 * q, 8)))
    A["stunned"] = fr, True, "坐在地上转圈，帽子盖住脸，看不见人"
    A["recover"] = [
        dict(sit, chest=(-9, 21), head=(-3.5, 23), hat=(0, 0), nhand=(1, 26, 80, "flat"), tail=(-16, 16, -18, 9)),
        dict(hip=(-6, 13), chest=(0, 27), head=(6, 28), nfoot=(4, 0, 0), ffoot=(-9, 0, -30), nhand=(4, 11, -20, "flat"), hem=4, sway=0, tail=(-8, 22, -11, 15)),
        dict(hip=(-2, 19), chest=(3, 34.5), head=(8.5, 36), nfoot=(3, 0, 0), ffoot=(-5, 0, 0), nhand=(1, 19, 0, "fist"), hem=7, tail=(-5, 28, -8, 21)),
    ], False, "把帽子推回去，爬起来。放完接 search 或 idle"
    A["watch"] = "search", list(range(8)), False, "停下张望（和 search 同一套图）"
    A["notice"] = "search", [0, 1, 2, 3, 3], False, "觉得不对：手搭帽檐往前探"
    return A


def dozer_anims():
    B, A = DOZER, {}

    def slp(r, dh=0, dx=0, **kw):
        return dict(body=(-1, 11.6 + r * .5, 12.2, 12.2 + r * .5, 0), head=(5 + dx, 21 + r + dh), nhand=(8.5, 11 + r * .5, 10, "flat"), **kw)
    A["sleep"] = [slp(0), slp(1), slp(2), slp(2, 0, 0, cap=(0, 1)), slp(1), slp(0, -1)], True, "打瞌睡，看不见人。前三帧吸气、后三帧呼气", \
        [0, 0, 0, 1, 1, 2, 2, 2, 3, 3, 4, 4, 5, 5, 5]
    A["watch"] = [slp(1, 1, 0, cap=(0, 1), face="up", gaze=0), slp(1, 2, 1, cap=(0, 1), face="up", gaze=0), slp(1, 2, 2, cap=(0, 1), face="up", gaze=0),
                 slp(1, 1, 1), slp(0, 0, 1), slp(0, -1, 1)], False, "抬头看一眼，又睡过去。睁眼那几帧才看得见人", \
        [0, 1, 1, 1, 1, 2, 2, 2, 2, 2, 2, 1, 1, 1, 3, 3, 4, 5, 5]
    st = dict(sit=False, gaze=0)

    def stand(h=0.0, dx=0.0, ang=0, hx=4, hh=31, **kw):
        q = dict(st, body=(dx, 20.5 + h, 11.4, 12.6, ang), head=(hx + dx, hh + h), face="up", nfoot=(2.6, 0, 0), ffoot=(-5, 0, 0), nhand=(-6, 13 + h, 260, "fist"))
        q.update(kw)
        return q
    A["alert"] = [
        dict(body=(-1, 12.6, 12.0, 13.0, 0), head=(4, 24), cap=(0, 3), face="wide", nhand=(9, 18, 10, "open"), fhand=(15, 21, 20, "open"), gaze=0),
        stand(3, -1, -6, 3, 33, cap=(0, 5), face="wide", nfoot=(5, 3, 20), ffoot=(-2, 4, -20), nhand=(9.5, 25, 10, "open"), fhand=(14.5, 29, 20, "open")),
        stand(-2.4, 0, 0, 4, 30, cap=(0, 3), face="wide", nfoot=(4, 0, 0), ffoot=(-6, 0, 0), nhand=(10, 17, 10, "open"), fhand=(14, 20, 10, "open")),
        stand(.6, -1, -4, 3, 32, face="wide", nfoot=(4, 0, 0), ffoot=(-6, 0, 0), nhand=(10, 24, 30, "open"), fhand=(14, 27, 30, "open")),
        stand(-1, 1, -8, 6, 29, nfoot=(4, 0, 0), ffoot=(-6, 0, 0), nhand=(9, 14, 0, "fist"), fhand=(15, 18, 10, "fist")),
    ], False, "从坐着惊醒跳起来。放完接 run"
    fr = []
    for i in range(6):                                  # 64 像素 / 秒：肚子上下颠
        p = i / 6
        up = (0, 2, 1)[i % 3]
        w = math.sin(2 * math.pi * p)
        fr.append(stand(up - 1.6, 1, -10, 6, 29.5 + (up == 1), nfoot=step(p, 6.4, 6, .44, 3, 1, 2, -30, 14), ffoot=step(p + .5, 6.4, 6, .44, 3, 1, 2, -30, 14),
                        cap=(0, 1 if i % 3 == 2 else 0),
                        nhand=(1 - 9 * w, 15 + up + abs(w) * 2, -20 - 60 * w, "fist"), fhand=(14 + 4 * w, 22 + up, 20, "open")))
    A["run"] = fr, True, "每帧往前 6.4 像素"
    fr = []
    for i in range(8):
        p = i / 8
        up = (0, 1, 1, 0)[i % 4]
        w = math.sin(2 * math.pi * p)
        fr.append(stand(up - 1.4, .5 * w, 0, 4, 30.4, nfoot=step(p, 2.6, 8, .62, 2.4), ffoot=step(p + .5, 2.6, 8, .62, 2.4), nhand=(-5 - 3 * w, 13 + up, 260, "fist")))
    A["walk"] = fr, True, "每帧往前 2.6 像素：追丢了，挪回去接着睡"
    A["search"] = [
        stand(-3 + d, 2, -20, 9, 26, nfoot=(4, 0, 0), ffoot=(-6, 0, 0), nhand=(10.5, 11.5, 250, "flat"), fhand=(14, 12, 250, "flat"), face=fc, gaze=None)
        for d, fc in ((0, "wide"), (.6, "wide"), (1.2, "sleep"), (.6, "sleep"))], True, "追丢了，撑着膝盖喘气，看不见人", [0, 0, 1, 1, 2, 2, 3, 3]
    A["grab"] = [
        stand(-1, -2, 6, 3, 31, nfoot=(4, 0, 0), ffoot=(-6, 0, 0), nhand=(-9, 30, 120, "open"), fhand=(13, 32, 50, "open")),
        stand(-3.5, 5, -26, 13, 24, nfoot=(9, 0, 0), ffoot=(-6, 0, -30), nhand=(20.5, 13, -20, "open"), fhand=(25, 17, -10, "open")),
        stand(-4.5, 6, -30, 15, 22, nfoot=(10, 0, 0), ffoot=(-6, 0, -30), nhand=(22, 12, -30, "fist"), fhand=(25, 14, -30, "fist")),
        stand(-4.5, 6, -30, 15, 21, nfoot=(10, 0, 0), ffoot=(-6, 0, -30), nhand=(21, 11, -30, "fist"), fhand=(24, 13, -30, "fist")),
        stand(-2, 3, -12, 8, 27, nfoot=(6, 0, 0), ffoot=(-5, 0, 0), nhand=(13, 14, 0, "fist"), fhand=(17, 16, 0, "fist")),
    ], False, "整个人扑过去。第 1~2 帧够到"
    A["knocked"] = [
        dict(sit=True, body=(-5, 17, 11.8, 12.2, 28), head=(-6, 27), cap=(-1, 4), face="wide", nhand=(5, 20, 20, "open"), fhand=(10, 25, 30, "open"), nfoot=(7, 6, 50), ffoot=(10, 8, 50)),
        dict(sit=True, body=(-6, 12.4, 12.2, 11.8, 58), head=(-17, 17), cap=(-3, 3), face="wide", nhand=(-6, 27, 80, "open"), fhand=(0, 28, 80, "open"), nfoot=(9, 14, 75), ffoot=(12, 11, 75)),
    ], False, "被弹开，仰面朝天"
    fr = []
    for i in range(6):                                  # 翻不过身的乌龟：肚子朝天，手脚乱划
        w = math.sin(2 * math.pi * i / 6)
        q = math.cos(2 * math.pi * i / 6)
        fr.append(dict(sit=True, body=(-5 + near(w), 12.4, 12.2, 11.6, 74 + 5 * w), head=(-27 + near(w), 17), face="sleep",
                       nhand=(-9 + 3 * q, 27 + w, 90 - 25 * q, "open"), fhand=(-3 - 3 * q, 27 - w, 90 + 25 * q, "open"),
                       nfoot=(10 + 2 * w, 14 + 2 * q, 72), ffoot=(13 - 2 * w, 11 - 2 * q, 72)))
    A["stunned"] = fr, True, "仰在地上翻不过来，看不见人"
    A["recover"] = [
        dict(sit=True, body=(-5, 12.5, 12.2, 12.0, 34), head=(-6, 21), face="up", nhand=(-15, 5, 200, "flat"), nfoot=(9, 2, 70), ffoot=(12, 3, 70)),
        dict(sit=True, body=(-1, 12, 12.2, 12.2, 0), head=(5, 22), face="up", nhand=(-9, 4, 250, "flat"), gaze=0),
        stand(-3.5, 1, -14, 8, 26, nfoot=(4, 0, 0), ffoot=(-6, 0, -20), nhand=(9, 9, 260, "flat")),
    ], False, "翻过来，坐起来，站起来。放完接 walk 或 search"
    A["sit_down"] = [
        stand(-3.5, 0, -8, 6, 27, nhand=(-9, 12, 250, "flat"), nfoot=(4, 0, 0), ffoot=(-4, 0, 0)),
        dict(body=(-1, 14.5, 12.2, 12.4, 0), head=(5, 24), cap=(0, 1), face="up", nhand=(-9, 6, 250, "flat"), nfoot=(12, 0, 40), ffoot=(14, 1, 40), gaze=0),
        dict(body=(-1, 10.8, 12.8, 11.4, 0), head=(5, 19), cap=(0, 1), nhand=(8.5, 10, 10, "flat")),
        slp(1), slp(0),
    ], False, "一屁股坐回去。放完接 sleep"
    A["idle"] = "watch", [1] * 8 + [0] * 8, True, "坐着，醒着"
    A["stir"] = "watch", [5, 5, 4, 3, 4, 3, 3, 0, 0], False, "要醒了：头一点一点往上抬，最后两帧睁眼"
    A["notice"] = "watch", [0, 1, 2, 2, 2], False, "觉得不对：坐着伸长脖子"
    return A


def sentry_anims():
    A = {}

    def br(d, **kw):                                    # 呼吸：肩膀起伏一格
        return dict(chest=(0, 44 - d), nhand=(-11.6, 21 - d, 270, "fist"), fhand=(12.4, 30 - d, 0, "fist"), **{"head": (1.5, 45 - d), **kw})
    A["watch"] = [br(0), br(1), br(0, face="front", head=(0, 45)), br(0, face="back", head=(-1.5, 45)), br(1, face="back", head=(-1.5, 44))], True, \
        "平时就放这个：站着不走，看一会儿右边，看一会儿左边。朝左的帧 look = 180", \
        [0] * 6 + [1] * 6 + [0] * 6 + [2, 2] + [3] * 6 + [4] * 6 + [3] * 6 + [2, 2]
    sd = dict(body="side", nside=-1)
    up = (9, 58, 14, 4)
    A["alert"] = [
        dict(face="wide", chest=(-1, 45), head=(0, 46), nhand=(-13, 24, 240, "open"), pole=(13, 60, 13, 2), fhand=(12, 33, 0, "fist")),
        dict(face="wide", chest=(-1, 45), head=(0, 46), nhand=(-14, 27, 220, "open"), pole=(13, 62, 13, 4), fhand=(12, 35, 0, "fist")),
        dict(face="wide", chest=(0, 42), head=(1.5, 43), hip=(0, 16.5), hem=12, nhand=(-12, 20, 260, "fist"), pole=(13, 58, 13, 0), fhand=(12.4, 28, 0, "fist")),
        dict(sd, chest=(4, 41), hip=(-1, 17), head=(8, 41), nhand=(-6, 22, 270, "fist"), fhand=(14, 26, 0, "fist"), pole=(13, 58, 15, 0), nfoot=(5, 0, 0), ffoot=(-6, 0, 0), hem=12),
    ], False, "长杆往地上一杵。放完接 run"
    fr = []
    for i in range(6):                                  # 64 像素 / 秒：重，一步一顿；杆子横拎着
        p = i / 6
        u = (0, 2, 1)[i % 3]
        w = math.sin(2 * math.pi * p)
        fr.append(dict(sd, hip=(-2, 16 + u), chest=(6, 39.5 + u), head=(11, 39 + u), hem=12 + u, sway=-2,
                       nfoot=step(p, 6.4, 6, .44, 4, 0, 3, -34, 14), ffoot=step(p + .5, 6.4, 6, .44, 4, 0, 3, -34, 14),
                       nhand=(1 - 9 * w, 23 + u + 2 * abs(w), -10 - 50 * w, "fist"), fhand=(15, 24 + u, 0, "fist"), pole=(-15, 20 + u, 42, 27 + u)))
    A["run"] = fr, True, "每帧往前 6.4 像素"
    fr = []
    for i in range(8):
        p = i / 8
        u = (0, 1, 1, 0)[i % 4]
        w = math.sin(2 * math.pi * p)
        fr.append(dict(sd, hip=(-.5, 16.8 + u), chest=(1.5, 42.5 + u), head=(5, 43 + u), hem=12 + u, nfoot=step(p, 2.6, 8, .62, 2.8), ffoot=step(p + .5, 2.6, 8, .62, 2.8),
                       nhand=(-3 - 5 * w, 20 + u, 260, "fist"), fhand=(12.5, 29 + u, 0, "fist"), pole=(13, 59 + u, 13, 1 + u)))
    A["walk"] = fr, True, "每帧往前 2.6 像素：追丢了走回岗位"
    A["grab"] = [
        dict(sd, chest=(-1, 43), hip=(-2, 17), head=(3, 44), nhand=(-12, 32, 140, "open"), fhand=(11, 27, 0, "fist"), pole=(9, 58, 13, 0), nfoot=(4, 0, 0), ffoot=(-7, 0, 0), hem=12),
        dict(sd, chest=(10, 36), hip=(0, 15.5), head=(16, 34), nhand=(27, 22, -15, "open"), fhand=(12, 21, 0, "fist"), pole=(-15, 45, 32, 4), nfoot=(11, 0, 0), ffoot=(-9, 0, -26), hem=11, sway=-2),
        dict(sd, chest=(12, 34), hip=(1, 14.5), head=(18, 31), nhand=(27, 14, -35, "fist"), fhand=(13, 19, 0, "fist"), pole=(-15, 41, 34, 3), nfoot=(12, 0, 0), ffoot=(-9, 0, -26), hem=10, sway=-2),
        dict(sd, chest=(12, 33.5), hip=(1, 14.5), head=(18, 30), nhand=(26, 13, -35, "fist"), fhand=(13, 18.5, 0, "fist"), pole=(-15, 41, 34, 3), nfoot=(12, 0, 0), ffoot=(-9, 0, -26), hem=10, sway=-2),
        dict(sd, chest=(6, 39), hip=(0, 16.5), head=(10.5, 39), nhand=(16, 20, 0, "fist"), fhand=(14, 26, 0, "fist"), pole=(12, 58, 15, 0), nfoot=(7, 0, 0), ffoot=(-6, 0, -10), hem=12),
    ], False, "大手一把捞。第 1~2 帧够到"
    A["knocked"] = [
        dict(sd, face="wide", gaze=None, chest=(-9, 41), hip=(-3, 17), head=(-7, 42), nhand=(-1, 34, 40, "open"), fhand=(9, 32, 0, "fist"), pole=(5, 60, 13, 2), nfoot=(6, 2, 30), ffoot=(-6, 0, 0), hem=12, sway=1),
        dict(sd, face="wide", gaze=None, chest=(-5, 40), hip=(-3, 16), head=(-3, 41), nhand=(4, 30, 20, "open"), fhand=(11, 29, 0, "fist"), pole=(9, 58, 13, 0), nfoot=(4, 0, 0), ffoot=(-9, 0, 0), hem=11),
    ], False, "往后踉跄两步，靠杆子撑住"
    fr = []
    for i in range(6):                                  # 抱着杆子转圈
        w = math.sin(2 * math.pi * i / 6)
        q = math.cos(2 * math.pi * i / 6)
        fr.append(dict(sd, face="shut", gaze=None, chest=(2 + 3 * w, 36.5 + .8 * q), hip=(-2 + w, 13.5), head=(6.5 + 4 * w, 36 + q), hem=9.5,
                       nhand=(11, 33, 20, "fist"), fhand=(11.6, 26, 0, "fist"), pole=(12.6 + 1.2 * w, 58, 13, 0), nfoot=(5, 0, 0), ffoot=(-8, 0, 0)))
    A["stunned"] = fr, True, "抱着杆子打转，看不见人"
    A["recover"] = [
        dict(sd, face="shut", gaze=None, chest=(1, 39), hip=(-1, 15.5), head=(5, 39), hem=11, nhand=(4, 24, 0, "fist"), fhand=(12, 28, 0, "fist"), nfoot=(4, 0, 0), ffoot=(-7, 0, 0)),
        dict(sd, chest=(1, 42), hip=(0, 17), head=(4, 43), hem=12, nhand=(-6, 21, 270, "fist"), fhand=(12.4, 29, 0, "fist"), nfoot=(3.5, 0, 0), ffoot=(-6, 0, 0)),
    ], False, "站直。放完接 watch"
    A["idle"] = "watch", [0] * 6 + [1] * 6, True, "只看前面"
    A["search"] = "watch", [0] * 6 + [2] + [3] * 6 + [2], True, "追丢了，左右看，比 watch 快"
    A["turn"] = "watch", [0, 2, 2, 3, 3, 3], False, "头先转过去，然后翻面"
    A["notice"] = "alert", [0] * 5, False, "觉得不对：眼睛瞪圆，手往后一撤"
    return A


def counter_anims():
    A = {}
    A["idle"] = [dict(rise=d, head=(4, 18 + d), nhand=(12.5, 14.5 + d, 40, "fist"), chip=(14.2, 18.5 + d)) for d in (0, 1)], True, "把陶片举到眼前看", [0] * 6 + [1] * 6
    A["count"] = [
        dict(),
        dict(head=(5, 17), nhand=(13.5, 10, 0, "fist"), chip=(16, 10)),
        dict(head=(6, 15), rise=-1, nhand=(14, 6.5, -20, "fist"), chip=(16.6, 5.6)),
        dict(head=(6, 15), rise=-1, nhand=(13.5, 8, 0, "fist"), chip=None),
        dict(head=(6, 16), rise=-1, nhand=(11, 7.5, -40, "fist"), chip=None),
        dict(head=(6, 15), rise=-1, nhand=(11.5, 5, -40, "fist"), chip=(12.8, 3.6)),
        dict(head=(5, 17), nhand=(12.5, 10, 10, "fist"), chip=(14.8, 11.5)),
        dict(head=(4, 19), rise=1, nhand=(12.5, 15.5, 40, "fist"), chip=(14.2, 19.5)),
    ], True, "招牌动作：看一片，放到堆上，再摸一片。数不完", [0] * 5 + [1, 2, 2, 3, 4, 5, 5, 6] + [7] * 5
    return A


def kid_anims():
    A = {}
    A["idle"] = [dict(), dict(dh=-1, nhand=(8.5, 13, 20, "flat"), fhand=(-6, 8.5, 230, "fist"), chip=(10, 16))], True, "手心里掂着陶片", [0] * 5 + [1] * 5
    fr = [dict(dh=-2, nhand=(8, 9, 0, "flat"), fhand=(-6.5, 9, 210, "fist"), chip=(10, 12)),
          dict(dh=1, heel=1.6, up=True, nhand=(9.5, 19, 40, "flat"), fhand=(-7, 12, 190, "fist"), chip=(12.5, 25.5))]
    for i, h in enumerate((36, 42, 45.5, 47, 45.5, 41, 34)):
        fr.append(dict(dh=0 if i < 5 else -1, up=True, head=(1, 18), nhand=(8.5, 15 if i < 5 else 17, 40, "flat"), fhand=(-6.5, 11, 200, "fist"), chip=(10, h, i)))
    fr += [dict(dh=-2, nhand=(8.5, 12, 10, "flat"), fhand=(-6.5, 9, 210, "fist"), chip=(10, 15)), dict()]
    A["toss"] = fr, True, "招牌动作：把陶片高高抛起来，再接住"
    return A


def porter_anims():
    A = {}
    A["idle"] = [dict(), dict(chest=(10, 26.5), head=(11, 25), bask=(0, -1, 14), nhand=(9.5, 18, 60, "fist"))], True, "弯着腰喘气", [0] * 5 + [1] * 5
    fr = []
    for i in range(8):
        p = i / 8
        u = (-1, 0, 0, -1)[i % 4]
        w = (0, 1, 2, 1, 0, -1, -2, -1)[i] * .7
        fr.append(dict(hip=(0, 15.2 + u), chest=(10, 27.5 + u), head=(11 + (i % 4 == 0), 26 + u), bask=(0, (u if i % 4 else 0), 14 + w),
                       nfoot=step(p, 1.8, 8, .66, 2.4), ffoot=step(p + .5, 1.8, 8, .66, 2.4), nhand=(9.5, 19 + u, 60, "fist")))
    A["walk"] = fr, True, "每帧往前 1.8 像素。筐比人晚半拍，左右晃"
    A["hitch"] = [
        dict(hip=(-.5, 13), chest=(9.5, 24), head=(11, 22), bask=(-1, -3, 17), nhand=(9.5, 15, 60, "fist")),
        dict(hip=(-.5, 12), chest=(9.5, 23), head=(11, 21), bask=(-1, -4, 18), nhand=(9.5, 14, 60, "fist")),
        dict(hip=(.5, 17), chest=(9.5, 30), head=(10.5, 29), bask=(1, 2, 10), pile=0, nhand=(9.5, 22, 60, "fist")),
        dict(hip=(.5, 16.5), chest=(9.8, 29), head=(10.5, 28), bask=(1, 3, 11), pile=2, nhand=(9.5, 21, 60, "fist"), chip=(-14, 51)),
        dict(hip=(0, 14.5), chest=(10, 26), head=(11, 24), bask=(0, -1, 15), pile=1, nhand=(9.5, 17, 60, "fist"), chip=(-19, 38, 1)),
        dict(hip=(0, 15), chest=(10, 26.8), head=(11, 25), bask=(0, -1, 14), nhand=(9.5, 18, 60, "fist"), chip=(-22, 15, 2)),
        dict(chip=(-24, 1, 2)),
        dict(chip=(-24, 1, 2)),
    ], False, "招牌动作：蹲一下，把筐往上颠，掉了一片。没回头捡"
    # 转身：两只脚原地各挪一下。头先转，身子跟上，筐晚半拍才荡过来，荡过头再坠回去
    M = dict(mirror=True)
    A["turn"] = [
        dict(face="front", head=(10, 25), chest=(9.5, 26.8), hip=(0, 14.5), bask=(0, -1, 15), nhand=(9.5, 18, 60, "fist")),
        dict(face="front", head=(7, 26.5), chest=(7, 28), hip=(-.3, 15), bask=(0, -1, 16), nhand=(7.5, 19.5, 60, "fist"), ffoot=(-4, 1.8, -14)),
        dict(front=True, face="back", head=(0, 26.5), chest=(1.5, 27), hip=(0, 15), bask=(.6, 0, 13), ftoe=-1, flat=.12),
        dict(front=True, face="back", head=(-3.5, 26), chest=(-1.2, 26.5), hip=(0, 14.8), bask=(2.2, 0, 7), ftoe=-1, flat=.35),
        dict(M, chest=(6.5, 27), head=(8, 26), bask=(4.2, 0, -2), nhand=(7, 19, 60, "fist"), ffoot=(-4, 1.8, -14), ftoe=-1, flat=.40),
        dict(M, chest=(8.5, 27.5), head=(10, 26.5), bask=(2, 0, 6), nhand=(8.5, 19.5, 60, "fist"), flat=.15),
        dict(M, chest=(8.5, 26.5), head=(9.5, 25.5), hip=(-.4, 14), bask=(-1.2, -1, 19), pile=1, nhand=(8.5, 18, 60, "fist")),
        dict(M, chest=(9.6, 25.6), head=(11, 24), hip=(-.2, 14), bask=(-.4, -2, 17), nhand=(9.5, 17, 60, "fist")),
        dict(M),
    ], False, "筐沉，转得慢：头先转，身子跟上，筐晚半拍荡过来。最后一帧已经朝左：放完再翻面，接 idle / walk", [0, 0, 1, 2, 3, 3, 4, 5, 6, 6, 7, 8]
    return A


ANIMS = {"pacer": pacer_anims, "dozer": dozer_anims, "sentry": sentry_anims, "counter": counter_anims, "kid": kid_anims, "porter": porter_anims}
INFO = {
    "pacer": dict(note="踱步的巡逻人", walk=26, run=64),
    "dozer": dict(note="打瞌睡的巡逻人，平时坐着不动。左右转直接翻面", walk=26, run=64),
    "sentry": dict(note="站岗的巡逻人，平时不走，头左右转。左右转身直接翻面", walk=26, run=64),
    "counter": dict(note="居民：数陶片的老人，不抓人"),
    "kid": dict(note="居民：抛陶片的小孩，不抓人"),
    "porter": dict(note="居民：背一大筐陶片的人，不抓人", walk=18),
}


def render(job):
    name, kw = job
    kw = dict(kw)
    mir = kw.pop("mirror", False)
    a, eye = WHO[name](**kw)
    if mir:                                             # 绕脚底那一列翻
        b = np.zeros_like(a)
        for x in range(W):
            if 0 <= 2 * FX - x < W:
                b[:, 2 * FX - x] = a[:, x]
        a = b
        eye = eye and [2 * FX - eye[0], eye[1], eye[2], -eye[3]]
    return a, eye


def build(name, pool):
    d = OUT / f"sand_{name}"
    (d / "_preview").mkdir(parents=True, exist_ok=True)
    (d / "_preview" / ".gdignore").touch()
    for g in (d / "_preview").glob("*.gif"):            # 动作改了名，旧的动图别留着
        g.unlink()
    anims, jobs, table = ANIMS[name](), [], {}
    local = {k: len(v[0]) for k, v in anims.items() if not isinstance(v[0], str)}
    first = {}
    for k, v in anims.items():
        if isinstance(v[0], str):                       # 借另一个动作的图，换个顺序放
            src, seq, loop, note = v
            assert max(seq) < local[src]
            table[k] = {"frames": [first[src] + i for i in seq], "loop": loop, "note": note}
            continue
        first[k] = len(jobs)
        fr, loop, note, *seq = v
        table[k] = {"frames": [len(jobs) + i for i in (seq[0] if seq else range(len(fr)))], "loop": loop}
        if note:
            table[k]["note"] = note
        jobs += [(name, f) for f in fr]
    out = pool.map(render, jobs)
    n = len(out)
    sheet = np.zeros((H * math.ceil(n / COLS), W * COLS, 4), np.uint8)
    for i, (a, _) in enumerate(out):
        sheet[i // COLS * H:(i // COLS + 1) * H, i % COLS * W:(i % COLS + 1) * W] = a
    Image.fromarray(sheet).save(d / f"sand_{name}.png")
    lines = ",\n".join(f'  "{k}": {json.dumps(v, ensure_ascii=False)}' for k, v in table.items())
    head = {"_comment": "tools/sand_folk_art.py 生成，别手改。图里朝右，100ms 一帧，一行 cols 帧。frames 里重复的帧号 = 停住。"
                        "eyes：每帧眼睛的位置 [x, y]（这一帧里的像素）；null = 看不见人（闭着眼、发晕、脸正对镜头）。"
                        "look：每帧头朝哪，度数，0 = 正前方、往下为正、180 = 扭头看身后。",
            "frame": [W, H], "sheet": f"sand_{name}.png", "count": n, "cols": COLS, "anchor": [FX, FY], "faces": "right", "ms": 100, **INFO[name]}
    txt = json.dumps(head, ensure_ascii=False, indent=1)[:-2]
    (d / f"sand_{name}.json").write_text(txt + ',\n "anims": {\n' + lines + '\n },\n "eyes": ' + json.dumps([e[:2] if e and e[3] else None for _, e in out])
                                         + ',\n "look": ' + json.dumps([(180 if e[3] < 0 else -e[2]) if e else 0 for _, e in out]) + "\n}\n", encoding="utf-8")
    for k, v in table.items():
        gif([out[i][0] for i in v["frames"]], d / "_preview" / f"{k}.gif", v["loop"], 200 if k == "idle" and name == "pacer" else 100)
    board(name, table, out, d / "_preview" / "全部动作_4倍.png")
    return n


def board(name, table, out, path, k=4, bg=(196, 160, 160), soil=(150, 95, 100)):
    """4 倍大图：一个动作一行，重复的帧只放一次"""
    from PIL import ImageDraw
    rows, seen = [], set()
    for a, v in table.items():                          # 借来的动作不重复排
        fr = sorted(set(v["frames"]))
        if not set(fr) <= seen:
            rows.append((a, fr))
        seen |= set(fr)
    n = max(len(f) for _, f in rows)
    im = Image.new("RGBA", (W * n, H * len(rows)), (*bg, 255))
    d = ImageDraw.Draw(im)
    for r, (_, fr) in enumerate(rows):
        d.rectangle((0, r * H + FY + 1, W * n, r * H + H - 1), fill=soil)
        for q, i in enumerate(fr):
            im.alpha_composite(Image.fromarray(out[i][0]), (q * W, r * H))
    im = im.resize((im.width * k, im.height * k), 0)
    d = ImageDraw.Draw(im)
    for r, (a, _) in enumerate(rows):
        d.text((8, r * H * k + 6), a, fill=(64, 29, 36), font_size=26)
    im.convert("RGB").save(path)


def group(path, k=3):
    """六个人和章鱼一起站在红土地上"""
    bg = Image.new("RGBA", (480, 270))
    for n in ("sky", "distant", "ridge", "far", "midfar", "mid", "main"):
        bg.alpha_composite(Image.open(ROOT / "art" / "canyon" / f"{n}.png").convert("RGBA").crop((0, 0, 480, 270)))
    o = ROOT / "art" / "characters" / "octo"
    oj = json.loads((o / "octo.json").read_text(encoding="utf-8"))
    (ow, oh), (ax, ay) = oj["frame"], oj["anchor"]
    bg.alpha_composite(Image.open(o / "octo.png").convert("RGBA").crop((0, 0, ow, oh)), (215 - ax, 229 - ay))
    for n, x in dict(dozer=30, pacer=85, sentry=140, porter=290, counter=350, kid=410).items():
        bg.alpha_composite(Image.open(OUT / f"sand_{n}" / f"sand_{n}.png").crop((0, 0, W, H)), (x - FX, 229 - FY))
    bg.resize((480 * k, 270 * k), 0).convert("RGB").save(path)


def gif(frames, path, loop, ms, k=4, bg=(196, 160, 160)):
    ims = []
    for a in frames:
        im = Image.new("RGBA", (W, H), (*bg, 255))
        im.alpha_composite(Image.fromarray(a))
        ims.append(im.convert("RGB").resize((W * k, H * k), 0))
    dur = [ms] * len(ims)
    if not loop:
        dur[-1] = 900
    pal = Image.new("RGB", (W * k, H * k * len(ims)))
    for i, im in enumerate(ims):
        pal.paste(im, (0, i * H * k))
    pal = pal.quantize(255, dither=0)
    ims = [im.quantize(palette=pal, dither=0) for im in ims]
    ims[0].save(path, save_all=True, append_images=ims[1:], duration=dur, loop=0, disposal=1)


if __name__ == "__main__":
    if "--still" in sys.argv:
        d = Path(sys.argv[sys.argv.index("--still") + 1])
        for n, f in WHO.items():
            Image.fromarray(f()[0]).save(d / f"{n}.png")
    else:
        from multiprocessing import Pool
        with Pool(4) as pool:
            for n in [a for a in sys.argv[1:] if a in ANIMS] or list(ANIMS):
                print(n, build(n, pool), "帧")
        group(OUT / "sand_pacer" / "_preview" / "六人合影.png")
