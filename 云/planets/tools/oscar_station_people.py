"""奥斯卡星两站的人：股民、顾客、探监的家属，和从作者的兜帽人里挑出来的、提公文包的律师。

    "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" -B planets/tools/oscar_station_people.py

作者 2026-12-29：「兜帽员工都是律师」。所以这里的人都不戴兜帽，也不是人类，一种一个身形。
帧图是灰度档，和 art/city/hood_*.png 同一套（40..166 身子、200 湿反光、240 屏幕、255 轮廓光），
上明度的算法和 scripts/city_crowd_ramp.gdshader 一样，所以和兜帽大街的人是同一种剪影。
每格存两份光：红通道是光从身后（左）来，绿通道是光从身前（右）来。oscar_folk.gd 按最近的灯挑。
一个人先分一大块亮面、一大块暗面，再加几道斜褶；亮边只在朝光那一侧，背光那侧不勾。
输出 planets/art/oscar/station/people/：
  walk.png   每行一种，12 帧，朝右；骨架是 folk3d/ 算的，踩着的脚匀速往后，走一圈正好 STRIDE 像素，不打滑
  wait.png   每行一种，4 帧：平时、吸气、动作一、动作二
  yard.png   放风的犯人，14×11，8 帧
  lawyer.png        作者的提公文包那一行，包重画得亮一点
  lawyer_near.png   作者的大黑影里提公文包的那一行，原样裁出来
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "planets/tools")]
import city_art as ca  # noqa: E402
from folk3d.bones import V, turn  # noqa: E402
from folk3d.stride import Bone  # noqa: E402

OUT = ROOT / "planets/art/oscar/station/people"
W, H = 112, 100
STEPS = np.array([40, 58, 76, 94, 112, 130, 148, 166])
WALK = ["heron", "walrus", "toad", "ibex", "mice", "tortoise"]
STRIDE = dict(heron=36, walrus=22, toad=18, ibex=30, mice=20, tortoise=14)
FRAMES = 12
# 每种怎么走，参数见 folk3d/bones.py 的 Gait。stride = 踩着地那段（六成）走的
GAIT = {
    "heron": dict(hip=45, stride=21.6, lift=8, bob=1.3, sway=.8, lean=2, twist=8, swing=10, back=True, wide=2, foot=2.5, toe=8),
    "walrus": dict(hip=19, stride=13.2, lift=4, bob=1.5, sway=2.4, lean=0, twist=8, swing=12, roll=3.4, soft=1.0, wide=6, foot=4.5, toe=8),
    "toad": dict(hip=12, stride=10.8, lift=3.6, bob=1.1, sway=2, lean=0, twist=8, swing=10, roll=3.4, wide=5, foot=2.5, toe=9),
    "ibex": dict(hip=35, stride=18, lift=6, bob=1.4, sway=.9, lean=3, twist=9, swing=14, back=True, wide=2, foot=4, toe=3.4),
    "mouse": dict(hip=12, stride=12, lift=3.4, bob=1.2, sway=1.2, lean=2, twist=7, swing=10, roll=2, wide=3, foot=2.4, toe=6),
    "kid": dict(hip=12, stride=12, lift=4.4, bob=2.0, sway=1.6, lean=6, twist=9, swing=16, roll=3, wide=3, foot=2.4, toe=6),
    "tortoise": dict(hip=15, stride=8.4, lift=3, bob=.8, sway=1.6, lean=3, twist=5, swing=8, roll=2.2, wide=6, foot=4, toe=6),
}


def curve(pts, closed=True, n=7):
    """过每个点的圆滑线（Catmull-Rom）。"""
    p = np.array(pts, float)
    k = len(p)
    at = (lambda i: p[i % k]) if closed else (lambda i: p[min(max(i, 0), k - 1)])
    out = []
    for i in range(k if closed else k - 1):
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        for t in np.arange(n) / n:
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed:
        out.append(p[-1])
    return np.array(out)


def clumps(m):
    """连在一起的像素一团一团地给出来。"""
    left = set(zip(*np.nonzero(m)))
    while left:
        group = [left.pop()]
        for y, x in group:
            for q in ((y + i, x + j) for i in (-1, 0, 1) for j in (-1, 0, 1)):
                if q in left:
                    left.remove(q); group.append(q)
        yield group


class Fig:
    """坐标：脚底中间是 (0, 0)，x 往前（右），y 往上，单位是 100 高那一格的像素。k 放大。up = 上身抬几像素。"""

    def __init__(s, k=1.0, cx=0.5):
        s.k, s.w, s.h = k, round(W * k), round(H * k)
        s.cx = s.w * cx
        s.blank()
        s.up = 0
        s.soft = np.zeros((s.h, s.w), bool)          # 不勾轮廓光的地方
        s.bone = None

    def blank(s):
        z = (s.h, s.w)
        s.part = np.zeros(z, int)                     # 这一格是第几个部件，0 = 空
        s.off = np.zeros(z, int)                      # 比整个人的光亮几档、暗几档
        s.own = np.zeros(z, int)                      # 自己定死的灰度：眼睛、屏幕、牙
        s.core = np.zeros(z, bool)                    # 躯干：亮面暗面按它来分
        s.folds = []
        s.count = 0

    def walk(s, kind, t, top, hem=None):
        """走起来：之后画的每一点都跟着骨架挪。top 肩高（再往上算头，头稳着）；hem：衣服从多高往下被腿顶着、拖着"""
        if t is None:
            return False
        s.bone = Bone(GAIT[kind], t); s.bone.top, s.hem = top, hem
        return True

    def limbs(s, w, r0, r1, r2, amb, shoe, splay=.15):
        """两条腿：先远后近。splay：两脚左右岔多开（胖的岔得开）。shoe：鞋的轮廓，脚踝是 (0, 0)"""
        b, s.bone = s.bone, None
        for side, h, k, a, tilt in b.o["legs"][::-1]:
            d = V(-side * w, 0, 0); h, k, a = h + d, k + d * max(.5, splay), a + d * splay; near = side > 0
            s.lit(s.tube([h[:2], k[:2]], r0, r1) | s.tube([k[:2], a[:2]], r1, r2), amb[near], .4, 0)
            r = turn("z", tilt); s.lit(s.shape([tuple((a + r @ V(x, y, 0))[:2]) for x, y in shoe], True), amb[near] + .1, .4, 0)
        s.bone = b

    def P(s, p):
        b = s.bone
        if b:
            p = b.cloth(*p, s.hem) if s.hem and p[1] < s.hem else b.warp(*p)
            return s.cx + p[0] * s.k, s.h - p[1] * s.k
        return s.cx + p[0] * s.k, s.h - (p[1] + s.up) * s.k

    # 形状
    def shape(s, pts, sharp=False):
        return ca._poly_mask(s.h, s.w, [s.P(p) for p in (pts if sharp else curve(pts))])

    def oval(s, x, y, rx, ry):
        return ca._ell_mask(s.h, s.w, s.P((x, y)), rx * s.k, ry * s.k)

    def tube(s, pts, r0, r1=None):
        """一根粗细渐变的软管：脖子、角、尾巴、胳膊。"""
        r1 = r0 if r1 is None else r1
        q = curve(pts, False, 6)
        m = np.zeros((s.h, s.w), bool)
        for i in range(len(q) - 1):
            r = r0 + (r1 - r0) * i / max(1, len(q) - 2)
            m |= ca._seg_mask(s.h, s.w, s.P(q[i]), s.P(q[i + 1]), max(0.6, r * s.k))
        return m

    # 上色
    def lit(s, m, amb, con=0, press=1):
        """一个部件。amb 只说它比整个人亮还是暗，明暗面由 render 统一分。压在别的部件上时，底下留一道暗。"""
        if not m.any():
            return m
        if press:
            u = np.zeros_like(m)
            u[1:] = m[:-1]
            s.off[u & ~m & (s.part > 0)] -= 1
        s.count += 1
        s.part[m] = s.count
        s.off[m] = int(np.clip(round((amb - 0.58) * 7), -3, 1))
        s.own[m] = 0
        if m.sum() > 420 * s.k * s.k:
            s.core |= m
        return m

    def flat(s, m, step):
        """0..2 和 200 以上是定死的颜色；3..7 跟着光走，只差几档。"""
        if 2 < step < 8:
            return s.lit(m, 0.58 + (step - 4) / 7, 0, 0)
        s.count += 1
        s.part[m] = s.count
        s.own[m] = STEPS[step] if step < 8 else step
        return m

    def step(s, m, d):
        s.off[m & (s.part > 0)] += d

    def fold(s, inside, a, b, w=3.0):
        """衣褶：一条斜的楔子，暗面往下收细，朝光那侧贴一道亮。"""
        s.folds.append((np.where(inside, s.part, 0), s.P(a), s.P(b), w * s.k))

    def leg(s, hip, foot, l0, l1, r0, r1, amb=0.3, back=False):
        """两截的腿，按胯和脚的位置反算膝盖。back = 膝盖朝后（鸟、羊的那种）。"""
        hx, hy = hip; fx, fy = foot
        d = min(np.hypot(fx - hx, fy - hy), l0 + l1 - 0.01)
        a = np.arctan2(fy - hy, fx - hx)
        b = np.arccos(np.clip((l0 * l0 + d * d - l1 * l1) / (2 * l0 * d), -1, 1))
        q = a + (-b if back else b)
        knee = (hx + np.cos(q) * l0, hy + np.sin(q) * l0)
        m = s.tube([hip, knee], r0, (r0 + r1) / 2) | s.tube([knee, foot], (r0 + r1) / 2, r1)
        s.lit(m, amb, 0.4)
        return knee

    def render(s, L, low):
        """L = -1 光从左上来，1 从右上来。"""
        on = s.part > 0
        yy, xx = np.mgrid[:s.h, :s.w].astype(float)
        rows = np.nonzero(s.core.any(1))[0]
        lo = np.array([np.nonzero(s.core[y])[0].min() for y in rows], float)
        hi = np.array([np.nonzero(s.core[y])[0].max() for y in rows], float)
        n = max(3, int(7 * s.k)) | 1                                   # 边界抹平，亮面的边才是一整条
        soft = lambda q: np.convolve(np.pad(q, n // 2, "edge"), np.ones(n) / n, "valid")
        lo, hi = (np.interp(np.arange(s.h), rows, soft(q))[:, None] for q in (lo, hi))
        u = np.clip((xx - (lo + hi) / 2) / np.maximum(4, (hi - lo) / 2), -1.3, 1.3) * L
        mine = np.zeros_like(u)                                        # 每个部件自己也有一点圆，分界线才不会一刀切到底
        for i in np.unique(s.part[on]):
            y, x = np.nonzero(s.part == i)
            mine[y, x] = 2 * (x - x.min()) / max(6, x.max() - x.min()) - 1
        u = 0.62 * u + 0.38 * mine * L
        top = np.nonzero(on.any(1))[0].min()
        v = (yy - top) / (s.h - top)
        edge = -0.5 + 1.15 * v                                         # 上头亮得宽，往下收窄
        w = np.clip(v - 0.1 * u, 0, 1)
        tone = np.where(u > edge, 6.4 - 3.4 * w, np.where(u > edge - 0.34, 4.0 - 2.4 * w, 2.0 - 2.0 * w))
        tone = np.round(tone) + s.off
        for ids, (x0, y0), (x1, y1), wide in s.folds:
            dx, dy = x1 - x0, y1 - y0
            m = np.hypot(dx, dy) or 1
            nx, ny = -dy / m, dx / m
            if nx * L > 0:                                             # 暗的那半边朝背光
                nx, ny = -nx, -ny
            a = ((xx + 0.5 - x0) * dx + (yy + 0.5 - y0) * dy) / m / m
            d = (xx + 0.5 - x0) * nx + (yy + 0.5 - y0) * ny
            here = (ids > 0) & (ids == s.part) & (a >= 0) & (a <= 1)
            tone[here & (d >= 0) & (d < wide * (1 - 0.6 * np.clip(a, 0, 1)))] -= 2
            tone[here & (d >= -1.2) & (d < 0)] += 1
        g = STEPS[np.clip(tone, 0, 7).astype(int)]
        g = np.where(s.own > 0, s.own, g)
        # 亮边：轮廓上朝光的那一段。朝向从抹糊的外形上量，转过去就断，不绕圈
        r = max(2, round(2.5 * s.k))
        q = np.pad(on.astype(float), r)
        q = sum(np.roll(q, (a, b), (0, 1)) for a in range(-r, r + 1) for b in range(-r, r + 1))[r:-r, r:-r]
        gy, gx = np.gradient(q)
        size = np.hypot(gx, gy) + 1e-6
        face = (-gx * L * 0.78 + gy * 0.62) / size
        air = np.zeros((s.h + 2, s.w + 2), bool)                        # 只勾外轮廓，不勾胳膊弯里的窟窿
        air[0] = air[:, 0] = air[:, -1] = True
        free = np.pad(~on, 1, constant_values=True)
        while True:
            more = air.copy()
            more[1:] |= air[:-1]; more[:-1] |= air[1:]; more[:, 1:] |= air[:, :-1]; more[:, :-1] |= air[:, 1:]
            more &= free
            if (more == air).all():
                break
            air = more
        rim = on & (air[:-2, 1:-1] | air[2:, 1:-1] | air[1:-1, :-2] | air[1:-1, 2:])
        ok = rim & ~s.soft & (s.own == 0) & ((s.h - yy) / s.k > low) & (s.off > -2)
        for group in clumps(ok & (face > 0.6)):                         # 零碎几格不勾，免得成点子
            if len(group) >= 6 * s.k:
                y, x = np.array(group).T
                g[y, x] = np.where(face[y, x] > 0.8, 255, 200)
        return np.where(on, g, 0)

    def finish(s, low=0.0):
        a = np.zeros((s.h, s.w, 4), np.uint8)
        a[..., 0] = a[..., 2] = s.render(-1, low)
        a[..., 1] = s.render(1, low)
        a[..., 3] = np.where(s.part > 0, 255, 0)
        return a


def _arm(s, on, pts, r0, r1):
    """贴在大衣上的一条胳膊：先在身子上压一道影，再画袖子；肘窝一道褶，袖口一圈，看得出从肩到手是一条。"""
    (x0, y0), (x1, y1), (x2, y2) = pts; h = (x0 + (x1 - x0) * .55, y0 + (y1 - y0) * .55)      # 影子从上臂中段才开始：肩膀和大衣是一整片，不露圆头
    s.step(s.tube([(x - 1.0, y - 2.0) for x, y in (h, (x1, y1), (x2, y2))], r0 + .1, r1 + .4) & on, -2)
    m = s.tube(pts, r0, r1); s.lit(m, 0.58, 0.9); n = math.hypot(x2 - x1, y2 - y1); u, v = (x2 - x1) / n, (y2 - y1) / n
    s.step(m & s.tube([(x1 + r0 * .9, y1 + r0 * .9), (x1 + .4, y1 + .4)], .9, .7), -2)
    a, b = x2 - u * 2.6, y2 - v * 2.6; s.step(m & s.tube([(a - v * 5, b + u * 5), (a + v * 5, b - u * 5)], .8, .8), -2)


Fig.arm = _arm


def gait(t, d, lift):
    """一只脚这一刻在哪：前半圈踩在地上匀速往后，后半圈抬起来往前送。"""
    t %= 1
    if t < 0.5:
        return d / 2 - d * t * 2, 0.0
    q = (t - 0.5) * 2
    return -d / 2 + d * (q * q * (3 - 2 * q)), lift * np.sin(np.pi * q)


def feet(t, d, lift, rest=(3, -4)):
    return [(rest[0], 0), (rest[1], 0)] if t is None else [gait(t, d, lift), gait(t + 0.5, d, lift)]


def sway(t, n=1):
    return 0.0 if t is None else np.sin(2 * np.pi * t * n)


def lift_of(t):
    """两脚并拢的那两帧，上身抬一像素。"""
    return 0 if t is None else int(abs(np.cos(2 * np.pi * t)) < 0.4)


# ---------------------------------------------------------------- 七种身形

def heron(t=None, k=1.0, pose=0, up=0, sit=False):
    """细高的鹭：两条反关节的长腿，燕尾大衣，腋下夹一份报纸。抬头时嘴朝天。"""
    s = Fig(k)
    f = feet(None, 18, 7, (4, -3))
    hip = (-3, 45)
    go = s.walk("heron", t, 72)
    if go:
        s.limbs(1.5, 2.2, 1.35, 1.25, (0.25, 0.45), [(-3, -2.5), (-1, .4), (2, .4), (9, -1.6), (9, -2.9), (-3, -2.9)])
    if sit:                                                    # 坐在自己的皮箱上，长腿折起来，膝盖支在前头
        s.lit(s.shape([(-20, -1), (-20, 13), (6, 13), (6, -1)], True), 0.5)
        s.flat(s.shape([(-20, 9.6), (6, 9.6), (6, 8.6), (-20, 8.6)], True), 0)
        for x, amb in ((3, 0.25), (0, 0.5)):
            s.lit(s.tube([(-4, 16), (6 + x, 17), (14 + x, 21)], 2.4, 1.5), amb)
            s.lit(s.tube([(14 + x, 21), (12 + x, 11), (11 + x, 2)], 1.4, 1.2), amb, 0, 0)
            s.lit(s.shape([(9 + x, -1), (9 + x, 2), (13 + x, 2), (20 + x, -1)], True), amb, 0, 0)
        up -= 31
    for i in () if sit or go else (1, 0):
        x, y = f[i]
        s.leg(hip, (x, y + 2.5), 21, 24, 2.0, 1.25, 0.25 + 0.2 * (i == 0), True)
        s.lit(s.shape([(x - 3, y), (x - 1, y + 2.6), (x + 2, y + 2.6), (x + 9, y + 0.8), (x + 9, y - 0.4), (x - 3, y - 0.4)], True), 0.4, 0.3, 0)
    s.up = up + lift_of(t)
    w = sway(t)
    tail = s.shape([(-4, 60), (-14, 52), (-23, 36), (-27 - w, 25), (-21 - w, 26), (-12, 36), (0, 42)])
    s.lit(tail, 0.3, 0.7)
    body = s.shape([(1, 74), (9, 69), (13, 60), (10, 49), (2, 41), (-8, 39), (-15, 45), (-16, 56), (-9, 68)])
    s.lit(body, 0.55, 1.25)
    s.fold(body, (6, 68), (7, 44), 3.5)
    wing = s.shape([(-3, 68), (4, 60), (3, 50), (-6, 40), (-20, 31), (-16, 44), (-11, 58)])
    s.lit(wing, 0.62, 1.1)
    s.fold(wing, (-3, 60), (-13, 38), 3); s.fold(wing, (1, 58), (-4, 43), 2.4)
    if pose == 1 or pose == 2:                                # 仰着脖子看
        n = 2 * (pose == 2)
        neck, hd, bk = [(3, 69), (12, 75), (11, 83), (7, 89 + n)], (8, 91 + n), [(11, 93.5 + n), (25, 98 + n * .6), (12, 89.5 + n)]
    elif pose == 3:
        neck, hd, bk = [(3, 69), (12, 74), (10, 81), (10, 86)], (12, 88), [(15, 90), (29, 84), (15, 86)]
    else:
        neck, hd, bk = [(3, 69), (12, 74), (9, 83), (11, 90)], (13, 92), [(16, 94), (31, 88), (16, 90)]
    s.lit(s.tube(neck, 4.0, 2.6), 0.5, 0.7)
    s.lit(s.tube([(hd[0] - 3, hd[1] + 1), (hd[0] - 11, hd[1] + 0.5), (hd[0] - 16, hd[1] - 4)], 1.1, 0.7), 0.4, 0.4, 0)
    s.lit(s.oval(*hd, 5, 3.8), 0.55, 0.8)
    s.lit(s.shape(bk, True), 0.5, 0.5, 0)
    s.flat(s.oval(hd[0] + 1.6, hd[1] + 0.6, 0.9, 0.9), 0)
    s.lit(s.shape([(-4, 67), (4, 76), (11, 73), (13, 66), (6, 63)]), 0.62, 0.9)     # 竖起来的领子
    news = s.shape([(-13, 51), (15, 57), (16, 52), (-12, 46)], True)
    s.lit(news, 0.75, 0.5); s.flat(s.tube([(-12, 48.6), (15, 54.6)], 0.5), 2)
    s.lit(s.tube([(-7, 60), (-3, 52), (4, 51)], 3, 2), 0.5, 0.8)
    return s.finish(12 if sit else 40)


def walrus(t=None, k=1.0, pose=0, up=0, bags=True):
    """又高又宽的海象：小圆帽，两根长牙，一手一个购物袋。"""
    s = Fig(k)
    f = feet(None, 11, 3, (7, -8))
    if s.walk("walrus", t, 58):
        s.limbs(6, 6.4, 5.8, 5, (0.22, 0.36), [(-6, -4.9), (-5, .6), (3, .6), (9, -2.4), (9, -4.9)], 1.15)
    for i in () if s.bone else (1, 0):
        x, y = f[i]; x += (2 if i == 0 else -1)
        s.lit(s.tube([(x * 0.6 - 1, 18), (x, y + 4)], 5.5, 5), 0.22 + 0.12 * (i == 0), 0.3, 0)
        s.lit(s.shape([(x - 6, y - 0.5), (x - 5, y + 5), (x + 3, y + 5), (x + 9, y + 2), (x + 9, y - 0.5)], True), 0.3, 0.6, 0)
    s.up = up + lift_of(t)
    w = sway(t)
    if bags:                                                   # 远侧那只手
        q = 3 * w
        s.lit(s.tube([(16, 48), (22, 38), (23, 32)], 4.5, 3), 0.25, 0.4)
        s.lit(s.shape([(15 + q, 27), (31 + q, 27), (32 + q, 7), (14 + q, 7)], True), 0.32, 0.5)
        s.flat(s.tube([(19 + q, 27), (21, 32), (25, 32), (27 + q, 27)], 0.6), 4)
    body = s.shape([(-6, 71), (8, 70), (19, 60), (24, 44), (25, 28), (22, 12), (0, 9), (-21, 12), (-25, 30), (-24, 48), (-17, 62)])
    s.lit(body, 0.56, 1.4)
    s.fold(body, (2, 46), (17, 14), 4.4); s.fold(body, (-4, 32), (4, 10), 3)
    s.step(body & s.shape([(10, 58), (27, 58), (27, 34), (15, 32)]), -2)                              # 牙后头那片影子
    s.step(body & s.shape([(-26, 17), (26, 17), (26, 8), (-26, 8)], True), -1)
    a, b = (0, 0) if pose != 2 else (1, -2)
    o = lambda *pts: [(x + a, y + b) for x, y in pts]
    s.lit(s.shape([(-15, 61), (-4, 64), (10, 58), (20, 56), (22, 49), (6, 47), (-15, 53)]), 0.62)       # 大衣领子
    head = s.shape(o((-8, 58), (-8, 69), (-3, 76), (6, 79), (14, 77), (19, 71), (20, 62), (12, 54), (0, 53)))
    s.lit(head, 0.6)
    s.fold(head, o((-3, 72))[0], o((0, 57))[0], 2.4)                                                   # 后颈的肉褶
    for x, n in ((22.5, 0), (16.5, 1)):                                                                # 两根长牙
        s.flat(s.tube(o((x, 60), (x + 2.4, 48), (x + 0.6, 35)), 2.1, 0.8), 200 if n else 6)
    pad = s.shape(o((9, 66), (13, 70), (21, 70.5), (27, 66), (28.5, 60), (25, 55.5), (17, 54.5), (11, 58)))
    s.lit(pad, 0.76)                                                                                   # 胡子垫，鼓出来一大团
    s.step(pad & s.shape(o((9, 60), (29, 60), (29, 53), (9, 53)), True), -2)
    for x in (12.5, 20, 27):
        m = s.tube(o((x, 57.5), (x - 0.6 + (x > 25) * 1.6, 53)), 0.6)                                   # 硬胡子
        s.lit(m, 0.75, 0, 0); s.soft |= m
    s.flat(s.oval(24 + a, 68.4 + b, 1.7, 1), 0)
    s.flat(s.oval(12 + a, 72.6 + b, 1.2, 1), 0)
    q = -3.2 * w
    s.lit(s.tube([(-9, 54), (-13, 42), (-9 + q * .5, 32)], 6, 4), 0.6, 0.9)
    s.flat(s.oval(-8 + q * .5, 30, 3, 2.6), 5)
    if bags:
        x = -8 + q
        s.flat(s.tube([(x - 5, 25), (x - 3, 31), (x + 3, 31), (x + 5, 25)], 0.6), 5)
        m = s.shape([(x - 10, 25), (x + 9, 25), (x + 10, 5), (x - 11, 5)], True)
        s.lit(m, 0.66, 0.7); s.step(m & s.shape([(x + 3, 25), (x + 9, 25), (x + 10, 5), (x + 5, 5)], True), -2)
        s.flat(s.shape([(x - 5, 18), (x, 18), (x, 12), (x - 5, 12)], True), 2)
    return s.finish(12)


def toad(t=None, k=1.0, pose=0, up=0, broker=True):
    """矮墩墩的蛤蟆：比它脑袋还高的礼帽，手里拄一根铜头手杖。不是股民的那位光着头，捧一个点心盒。"""
    s = Fig(k)
    f = feet(t, 9, 3.5, (6, -7))
    s.walk("toad", t, 32)
    x, y = f[1]
    s.lit(s.tube([(2, 12), (x, y + 2)], 4, 3), 0.2, 0.3, 0)
    s.lit(s.shape([(x - 5, y - 0.5), (x - 4, y + 3), (x + 4, y + 3), (x + 10, y - 0.5)], True), 0.2, 0.3, 0)
    s.up = up + lift_of(t)
    w = sway(t)
    body = s.shape([(-14, 6), (-19, 20), (-15, 31), (-4, 36), (10, 33), (16, 22), (13, 7), (0, 3)])
    s.lit(body, 0.52, 1.2)
    vest = s.shape([(6, 30), (16, 24), (15, 11), (5, 6), (2, 16)])
    s.lit(vest, 0.7, 0.6)
    for a in (22, 16, 11):
        s.flat(s.oval(10, a, 0.8, 0.8), 2)
    s.lit(s.shape([(6, 32), (1, 18), (4, 5), (-14, 7), (-20, 18), (-15, 31), (-5, 36)]), 0.52, 1.1)
    s.fold(body, (-4, 32), (-10, 8), 3)
    n = {0: 0, 1: 1.5, 2: 3, 3: -1.5}[pose]
    head = s.shape([(-9, 30), (-7, 38 + n * .4), (3, 41 + n * .7), (15, 38 + n), (21, 33 + n), (19, 28 + n), (8, 26), (-5, 26)])
    s.lit(head, 0.6, 1.0)
    s.flat(s.tube([(2, 29 + n * .5), (11, 30 + n), (20, 32.5 + n)], 0.6), 1)
    for a, b, r in ((13, 39.5 + n, 4), (3, 41 + n * .8, 4.6)):
        s.lit(s.oval(a, b, r, r), 0.6, 0.9)
        s.flat(s.oval(a + 1.8, b + 0.6 + n * .3, 1.5, 1.2), 0)
    if broker:
        hx, hy = -3.5 - n * .4, 40.6 + n * .2
        s.lit(s.shape([(hx - 6, hy), (hx - 7, hy + 15), (hx + 7, hy + 16), (hx + 6, hy)], True), 0.5, 1.0)
        s.step(s.shape([(hx - 6, hy + 4), (hx + 6, hy + 4), (hx + 6, hy), (hx - 6, hy)], True), -2)
        s.lit(s.shape([(hx - 11, hy + 1.6), (hx + 10, hy + 1.6), (hx + 10, hy - 0.8), (hx - 11, hy - 0.8)], True), 0.72, 0.3)
    s.up -= lift_of(t)
    x, y = f[0]
    s.lit(s.tube([(-6 + x * .4, 8), (x - 3, y + 2)], 4.4, 3), 0.4, 0.5)
    s.lit(s.oval(-8 + x * .3, 11, 9, 7.5), 0.55, 1.1)
    s.lit(s.shape([(x - 7, y - 0.5), (x - 6, y + 3.4), (x + 3, y + 3.4), (x + 12, y + 0.8), (x + 12, y - 0.5)], True), 0.45, 0.5, 0)
    s.up += lift_of(t)
    if broker:
        tip = (26, 0) if t is None else (gait(t + 0.1, 8, 1.6)[0] + 26, gait(t + 0.1, 8, 1.6)[1])
        cane = s.tube([(25, 23), (tip[0], tip[1] - 0.5 - s.up)], 0.95)                              # 手杖：直的，深色，跟衣服分得开；一头在拳头里，一头着地
        s.flat(cane, 0); s.soft |= cane
        knob = s.oval(25, 25.5, 2.1, 2.1); s.flat(knob, 210); s.soft |= knob                           # 铜杖头，从拳头上面露出来
        s.lit(s.oval(24.5, 20.5, 3.2, 3.2), 0.8, 0.8)
        s.lit(s.tube([(-2, 28), (9, 18.5), (22, 20)], 3.4, 2.4), 0.6, 0.9)
    else:
        box = s.shape([(13, 26), (30, 26), (30, 16), (13, 16)], True)
        s.lit(box, 0.72, 0.6); s.flat(s.tube([(21, 26), (21, 16.5)], 0.6), 2); s.flat(s.tube([(18, 28), (21, 26), (24, 28)], 0.7), 5)
        s.lit(s.tube([(-2, 27), (8, 17), (19, 15.5)], 3.4, 2.4), 0.6, 0.9)
    return s.finish(7)


def ibex(t=None, k=1.0, pose=0, up=0, phone=True):
    """高个的羊：一对往后弯的大角，长大衣，细蹄子，低头看手机。"""
    s = Fig(k)
    f = feet(None, 15, 5, (4, -5))
    if s.walk("ibex", t, 68, 34):
        s.limbs(1.5, 3.4, 2.3, 1.9, (0.2, 0.38), [(-2.4, .6), (2, .6), (4.6, -4.4), (-2.8, -4.4)])
    for i in () if s.bone else (1, 0):
        x, y = f[i]
        s.leg((0, 34), (x, y + 4), 16, 17, 3.2, 1.7, 0.2 + 0.18 * (i == 0), True)
        s.lit(s.shape([(x - 2.4, y + 4.6), (x + 2, y + 4.6), (x + 4.6, y - 0.5), (x - 2.8, y - 0.5)], True), 0.4, 0.5, 0)
    s.up = up + lift_of(t)
    w = sway(t)
    lean = 0
    s.lit(s.tube([(6, 60), (12, 47), (18, 47)], 3.4, 2.4), 0.25, 0.4)
    coat = s.shape([(-3, 71), (6, 68), (10, 58), (8, 44), (11 + lean, 21), (0, 17), (-13 - lean * .8 - w, 18), (-12, 40), (-13, 58), (-9, 67)])
    s.lit(coat, 0.56, 1.4)
    s.fold(coat, (-7, 42), (5, 19), 3.6); s.fold(coat, (5, 42), (9, 24), 2.4)
    s.step(coat & s.shape([(-20, 25), (24, 25), (24, 10), (-20, 10)], True), -1)
    s.step(coat & s.shape([(-14, 45), (10, 44), (10, 41.5), (-14, 42.5)], True), -2)
    n = {0: 0, 1: 0, 2: -2.5, 3: 3}[pose]
    s.lit(s.tube([(-2, 64), (3, 71), (7, 77)], 5, 4), 0.55, 0.8)
    s.lit(s.shape([(-9, 65), (-5, 75), (3, 73), (8, 66), (2, 61)]), 0.62, 0.9)
    for dx, amb in ((3.2, 0.2), (0, 0.62)):                    # 远近两只角
        horn = s.tube([(7 + dx, 81 + n * .4), (6 + dx, 89 + n * .2), (-2 + dx, 95), (-13 + dx, 93), (-19 + dx, 84)], 3.1, 1.0)
        s.lit(horn, amb, 0.7)
        if dx == 0:
            for a, b in ((6.4, 86), (2.6, 92), (-4.5, 94.8), (-11, 93.6), (-15.6, 89.6)):
                r = s.oval(a, b, 1.1, 3.6) & horn
                s.step(r, -2)
    head = s.shape([(1, 76), (3, 83), (10, 84 + n * .2), (18, 77 + n), (24, 70 + n * 1.6), (22, 66 + n * 1.6), (14, 68 + n), (6, 70)])
    s.lit(head, 0.6, 1.0)
    s.lit(s.shape([(4, 80), (-4, 80), (-8, 75), (0, 75)]), 0.5, 0.7)
    s.lit(s.shape([(14, 69 + n), (19, 67 + n * 1.5), (15.6, 61 + n * 1.5)], True), 0.45, 0.5, 0)
    s.flat(s.oval(11.5, 78.5 + n * .5, 1.1, 1), 0)
    if phone:
        a = 1 if pose == 3 else 0
        s.arm(coat, [(-5, 60), (-3, 48), (13, 47.6 + a)], 4.2, 2.8)
        m = s.shape([(14, 55 + a), (19.4, 56.4 + a), (21, 48.4 + a), (15.6, 47 + a)], True)
        s.flat(m, 1); s.soft |= m
        s.flat(s.shape([(14.6, 54 + a), (17.4, 54.8 + a), (18.6, 49 + a), (15.8, 48.2 + a)], True), 240)
        s.flat(s.oval(16, 47.6 + a, 2.4, 2), 5)
    else:
        a = -w * 5
        s.arm(coat, [(-5, 60), (-6 + a * .5, 48), (-2 + a, 38)], 4.2, 2.8)
        s.flat(s.oval(-1.6 + a, 36, 2.3, 2.6), 5)
    return s.finish(20)


def mouse(s, x, k, t, d, up, look=0, small=False):
    """一只老鼠，画在 x 处，k 是个子。"""
    f = feet(None, d / k, 3, (3, -4))
    P0, kk = s.P, s.k
    def at(p):
        b = s.bone
        p = p if not b else b.cloth(*p, 24) if p[1] < 24 else b.warp(*p)
        return s.cx + (x + p[0] * k) * kk, s.h - (p[1] + (0 if b else s.up)) * k * kk
    s.P = at
    s.k = kk * k
    s.up = 0
    s.walk("kid" if small else "mouse", t, 46)
    if s.bone:
        s.limbs(3, 2.8, 2.5, 2.3, (0.25, 0.4), [(-3, -2.9), (-2, .4), (3, .4), (7, -1.8), (7, -2.9)], .6)
    w = sway(t)
    s.lit(s.tube([(-9, 8), (-19, 3), (-28, 3.5), (-35, 9 + w * 2)], 1.6, 0.8), 0.45, 0.3, 0)
    for i in () if s.bone else (1, 0):
        a, b = f[i]
        s.lit(s.tube([(a * .5, 10), (a, b + 2)], 2.4), 0.25 + 0.15 * (i == 0), 0.3, 0)
        s.lit(s.shape([(a - 3, b - 0.6), (a - 2, b + 2.6), (a + 3, b + 2.6), (a + 7, b + 0.6), (a + 7, b - 0.6)], True), 0.4, 0.4, 0)
    s.up = up / k
    s.lit(s.oval(9, 61 + look, 6.6, 7), 0.25, 0.5)
    dress = s.shape([(-3, 47), (5, 45), (10, 36), (11, 24), (15, 8), (0, 5), (-15, 8), (-12, 24), (-11, 37)])
    s.lit(dress, 0.56, 1.3)
    s.fold(dress, (-6, 34), (4, 7), 3.6); s.fold(dress, (6, 28), (12, 9), 2.4)
    s.step(dress & s.shape([(-20, 12), (20, 12), (20, 4), (-20, 4)], True), -1)
    s.lit(s.shape([(-7, 48), (-5, 57 + look), (3, 60 + look), (11, 57 + look), (20, 49 + look * 1.6), (20, 47.4 + look * 1.6), (10, 45 + look), (0, 44)]), 0.6, 1.0)
    s.flat(s.oval(20, 48.4 + look * 1.6, 1.3, 1.3), 1); s.flat(s.oval(10.6, 53 + look * 1.2, 1.1, 1.1), 0)
    e = s.oval(-3, 62 + look * .7, 8, 8.4)
    s.lit(e, 0.62, 0.9); s.step(s.oval(-2, 61 + look * .7, 4.6, 5.2), -2)
    if not small:
        s.lit(s.shape([(-9, 47), (1, 49), (9, 45), (10, 41), (0, 42), (-10, 41)]), 0.7, 0.7)       # 披肩
    s.P, s.k = P0, kk; s.bone = None


def mice(t=None, k=1.0, pose=0, up=0):
    """老鼠妈妈牵着孩子。妈妈挎一个包袱，孩子一步要倒两步，跟在后头。"""
    kid, s = Fig(k, 0.56), Fig(k, 0.56)
    look = {0: 0, 1: 0, 2: -3, 3: 0}[pose]
    mouse(kid, -27, 0.5, None if t is None else t * 2 + 0.25, 5, up if t is None else lift_of(t * 2), 5 if pose == 3 else 2, True)
    under = kid.finish(4)
    s.up = 0
    if t is not None:                                          # 牵着的两只手：孩子那头跟着孩子颠
        c = Bone(GAIT["kid"], t * 2 + .25).warp(8, 34); s.lit(s.tube([(-27 + c[0] * .5, c[1] * .5), (-20, 21), (-15, 26)], 1.7), 0.5)
    else:
        s.lit(s.tube([(-23, 17), (-19, 22), (-15, 26)], 1.7), 0.5)
    mouse(s, 0, 1.0, t, 10, up + lift_of(t), look)
    s.up = up + lift_of(t); s.hem = None
    s.walk("mouse", t, 46)
    s.lit(s.tube([(-6, 42), (-12, 34), (-15, 27)], 3, 2), 0.6)
    s.flat(s.oval(-15.4, 26, 1.9, 1.9), 5)
    b = s.shape([(10, 32), (18, 34), (25, 28), (24, 19), (15, 16), (8, 21)])                      # 怀里的包袱
    s.lit(b, 0.66)
    s.flat(s.tube([(14, 33), (17, 37), (20, 33)], 1), 5); s.fold(b, (17, 32), (14, 18), 2.2)
    s.lit(s.tube([(3, 41), (8, 27), (17, 23)], 3, 2.2), 0.6)
    a = s.finish(6)
    return np.where(a[..., 3:] > 0, a, under)


def tortoise(t=None, k=1.0, pose=0, up=0):
    """老乌龟：壳外头罩一件旧毛衣，伸着脖子，拄拐，壳边挂着送饭的提盒。"""
    s = Fig(k)
    f = feet(None, 7, 2.5, (6, -9))
    if s.walk("tortoise", t, 46):
        s.limbs(7, 5, 4.6, 4.1, (0.25, 0.4), [(-5, -4.4), (-4.4, .2), (4, .2), (7, -2.6), (7, -4.4)], 1.0)
    for i in () if s.bone else (1, 0):
        x, y = f[i]; x += 3 if i == 0 else -4
        s.lit(s.tube([(x * .7, 15), (x, y + 4)], 4.6, 4), 0.25 + 0.15 * (i == 0), 0.4, 0)
        s.lit(s.shape([(x - 5, y - 0.5), (x - 4.4, y + 4), (x + 4, y + 4), (x + 7, y + 1.4), (x + 7, y - 0.5)], True), 0.35, 0.6, 0)
    s.up = up + lift_of(t)
    w = sway(t)
    n = {0: 0, 1: 0.6, 2: 4, 3: -3}[pose]
    s.lit(s.shape([(2, 40), (13, 36), (16, 22), (11, 10), (0, 9)]), 0.45, 0.7)                     # 肚子
    s.lit(s.tube([(6, 32), (17, 34), (22, 42 + n * .6), (25, 48 + n)], 5.4, 4), 0.52, 0.8)
    s.lit(s.shape([(20, 47 + n), (21, 54 + n), (28, 56 + n), (34, 52 + n), (35, 48 + n), (29, 45.6 + n)]), 0.6, 1.0)
    s.flat(s.tube([(28, 48 + n), (34, 49 + n)], 0.5), 1)
    s.flat(s.oval(29, 52 + n, 1.9, 1.9), 6); s.flat(s.oval(29.4, 51.8 + n, 1, 1), 0)              # 眼镜
    shell = s.shape([(9, 10), (13, 24), (9, 40), (-3, 51), (-15, 50), (-25, 38), (-28, 22), (-22, 11), (-8, 8)])
    s.lit(shell, 0.56, 1.5)
    for a, b in (((-2, 50), (-6, 34)), ((-6, 34), (-18, 30)), ((-6, 34), (4, 26)), ((-18, 30), (-26, 34)), ((-18, 30), (-17, 11)), ((4, 26), (3, 10)), ((4, 26), (12, 26))):
        ln = s.tube([a, b], 0.7) & shell
        s.step(ln, -2); s.step(np.roll(ln, 1, 0) & shell & ~ln, 1)
    s.lit(s.shape([(5, 39), (14, 42), (20, 37), (19, 30), (10, 28)]), 0.72, 0.8)                    # 围巾
    s.lit(s.shape([(12, 31), (17, 30), (15 - w, 14), (10 - w, 15)]), 0.62, 0.6)
    hx, hy = 23, 24
    tip = (28, 0) if t is None else (gait(t + 0.1, 8, 2)[0] + 28, gait(t + 0.1, 8, 2)[1])
    q = s.bone.warp(tip[0], 0)[0] - tip[0] if s.bone else 0                                       # 拐尖踩在地上，不跟身子晃
    cane = s.tube([(hx - 3, hy + 3), (hx + 1, hy + 4), (hx + 2, hy), (tip[0] - q, tip[1])], 0.95)
    s.flat(cane, 5); s.soft |= cane
    s.lit(s.tube([(7, 27), (14, 20), (hx, hy)], 3.8, 2.6), 0.6, 0.9)
    q = w * 1.2
    s.flat(s.tube([(-19, 33), (-21 + q, 27), (-21 + q, 24)], 0.7), 5)
    for i, (a, h) in enumerate(((12, 5), (17, 4), (21, 3))):
        s.lit(s.shape([(-26 + q, a + h), (-15 + q, a + h), (-15 + q, a), (-26 + q, a)], True), 0.72, 0.5)
        s.flat(s.shape([(-26 + q, a + 1), (-15 + q, a + 1), (-15 + q, a), (-26 + q, a)], True), 1)
    return s.finish(10)


def hare(k=1.0, pose=0, up=0, seat=True):
    """兔子坐着等，两只长耳朵耷拉在背后，手搭在膝盖上。"""
    s = Fig(k)
    hy = 37
    for x, amb in ((3, 0.18), (0, 0.42)):
        s.lit(s.tube([(-4, hy + 2), (16 + x, hy + 1)], 5, 4), amb, 0.6)
        s.lit(s.tube([(16 + x, hy), (14 + x, 5)], 3.6, 2.4), amb, 0.5)
        s.lit(s.shape([(10 + x, -0.5), (10 + x, 4.4), (17 + x, 4.4), (27 + x, 1.4), (27 + x, -0.5)], True), amb, 0.6, 0)
    s.up = up
    n = {0: 0, 1: 0, 2: 3, 3: -2}[pose]
    coat = s.shape([(-2, 71), (6, 66), (9, 54), (12, 42), (6, 35), (-9, 34), (-14, 36), (-14, 50), (-11, 64)])
    s.lit(s.tube([(5, 77 + n), (0, 80 + n * .5), (-8, 74), (-12, 60), (-12, 50)], 2.6, 2.4), 0.2, 0.4)
    s.lit(coat, 0.56, 1.3)
    s.fold(coat, (3, 62), (6, 38), 3.4); s.fold(coat, (-6, 58), (-8, 36), 3)
    s.lit(s.shape([(-14, 37), (-2, 41), (12, 41), (18, 36), (16, 27), (4, 25), (-4, 21), (-14, 24)]), 0.5, 1.0)   # 大衣下摆搭在腿上
    lap = s.shape([(-14, 37), (-2, 41), (12, 41), (18, 36), (16, 27), (4, 25), (-4, 21), (-14, 24)])
    s.fold(lap, (13, 40), (6, 26), 3); s.fold(lap, (4, 39), (-3, 23), 2.6)
    s.lit(s.shape([(0, 66), (1, 75 + n * .6), (7, 80 + n), (14, 77 + n), (20, 70 + n), (18, 66 + n), (10, 64)]), 0.6, 1.0)
    s.flat(s.oval(12, 73.4 + n, 1.2, 1.2), 0); s.flat(s.oval(19.4, 69.6 + n, 1.1, 1.1), 1)
    s.lit(s.shape([(-7, 66), (-3, 73), (5, 70), (8, 65), (1, 61)]), 0.64, 0.8)
    s.lit(s.shape([(-5, 70), (-4, 77), (4, 79 + n * .6), (6, 72 + n * .4), (3, 68)]), 0.5, 0.6)              # 后脑勺：耳朵根底下是头，不漏一个洞
    ear = s.shape([(5, 78 + n), (7, 82 + n), (0, 86 + n * .6), (-9, 82), (-17, 70), (-20, 56), (-17, 48), (-12, 50), (-9, 62), (-4, 74)])
    s.lit(ear, 0.62, 1.0); s.fold(ear, (-6, 80), (-16, 53), 2.6)
    s.arm(coat | lap, [(-6, 60), (-3, 47), (13, 43)], 4, 2.6)
    s.flat(s.oval(14, 42.4, 2.8, 2), 5)
    return s.finish(26)


# ---------------------------------------------------------------- 放风的犯人：远处十来个像素高

YARD = ["""
..............
....2...2.....
....22.22.....
....11111.....
....11111.....
.....111......
....11111.....
....11111.....
....11111.....
""", """
......22......
......112.....
......1.......
......1.......
....111.......
...1111.......
..11111.......
....11........
....11........
""", """
..............
..............
..............
.....222......
....11111.....
...1111111....
...1111111....
...1111111....
...1111111....
""", """
...22.........
..2..2........
.....211......
....11111.....
....1111......
....1111......
....1111......
....1111......
....1111......
"""]


def yard():
    rows = []
    for text in YARD:
        g = [list(r) for r in text.strip("\n").split("\n")]
        cells = []
        for f in range(8):
            a = np.zeros((11, 14, 4), np.uint8)
            for y, r in enumerate(g):
                for x, c in enumerate(r):
                    if c != ".":
                        a[y, x] = (76,) * 3 + (255,) if c == "1" else (255,) * 3 + (255,)
            under = [x for x in range(14) if a[8, x, 3]]                      # 腿只许从身子底下长出来
            u, v = (5, 7) if {5, 7} <= set(under) else (min(under), max(under))
            for hip, k, g_ in ((v, f + 4, 40), (u, f, 58)):                   # 一只脚踩着往后退，另一只提起来往前迈
                k %= 8
                off = (1, 1, 0, 0, -1, -1, 0, 1)[k]
                up = k > 4
                a[9, hip + (off if up else 0)] = (g_,) * 3 + (255,)
                if not up:
                    a[10, hip + off] = (g_ - 14 if g_ > 50 else g_,) * 3 + (255,)
            cells.append(a)
        rows.append(np.concatenate(cells, 1))
    return np.concatenate(rows, 0)


# ---------------------------------------------------------------- 站着、坐着等的：四帧

WAIT = {
    "heron_up": lambda p, u: heron(None, 1, (1, 1, 2, 3)[p], u, True),
    "toad_up": lambda p, u: toad(None, 1, (1, 1, 2, 0)[p], u),
    "tortoise": lambda p, u: tortoise(None, 1, p, u),
    "toad_box": lambda p, u: toad(None, 1, (0, 0, 1, 3)[p], u, False),
    "hare": lambda p, u: hare(1, p, u),
    "ibex": lambda p, u: ibex(None, 1, p, u),
    "mice": lambda p, u: mice(None, 1, p, u),
}


def lawyer():
    """作者的「宽肩·公文包」那一行。只在这份副本上把包重画大一圈、亮两档，不然在站台上看不出他提着包。"""
    a = np.array(Image.open(ROOT / "art/city/hood_100.png").convert("RGBA"))[200:300]
    tp = ca.HOOD_TYPES[2]
    a = np.concatenate([a, ca.person_frame(100, tp, 0.0, stand=True)[0]], 1)      # 第 9 格：站着
    k = 100 * tp["s"]
    for f in range(9):
        s, c = (np.sin(f / 4 * np.pi), np.cos(f / 4 * np.pi)) if f < 8 else (0.0, 0.0)
        q = 0.04 * s                                    # 手的位置照 city_art.person_frame
        u, v = -0.005 + np.sin(q) * 0.31, 0.185 + np.cos(q) * 0.31
        x = round(f * 72 + 72 * 0.47 + (u + tp["lean"] * (1 - v) - 0.07 + 0.01 * s) * k) - 1
        y = round(100 - (1 - v - 0.02) * k) - (c * c > 0.6)
        def box(x0, y0, w, h, g):
            a[y0:y0 + h, x0:x0 + w] = (g, g, g, 255)
        box(x + 6, y - 2, 6, 1, 166); box(x + 6, y - 1, 1, 1, 166); box(x + 11, y - 1, 1, 1, 166)
        box(x, y, 18, 12, 130); box(x + 11, y + 1, 7, 11, 94); box(x, y + 11, 18, 1, 58)
        box(x, y, 18, 1, 200); box(x, y + 4, 18, 1, 58); box(x + 8, y + 4, 2, 2, 255)
    return a


def save(name, a):
    OUT.mkdir(parents=True, exist_ok=True)
    Image.fromarray(a).save(OUT / (name + ".png"))


def main():
    save("walk", np.concatenate([np.concatenate([globals()[n](f / FRAMES) for f in range(FRAMES)], 1) for n in WALK], 0))
    save("wait", np.concatenate([np.concatenate([fn(p, p == 1) for p in range(4)], 1) for fn in WAIT.values()], 0))
    save("yard", yard())
    save("lawyer", lawyer())
    save("lawyer_near", np.asarray(Image.open(ROOT / "art/city/passer.png").convert("RGBA"))[270:540])


if __name__ == "__main__":
    main()
