#!/usr/bin/env python3
"""章鱼怪（躲藏原型的主角，2026-12-23）→ art/characters/octo/octo.png + octo.json。

作者：「我觉得就应该是一个章鱼怪，这样就能解释多个触手，就能解释隐藏环境，章鱼这种身份也比较好解释星际大盗的身份」。
躲藏原型（scripts/octo.gd）专用的独立形象，不影响正篇里的晨。皮肤的砖红直接取自晨的斗篷，两边看着是一家的。

画法：触手是一条样条（5 个控制点），身子是两个揉在一起的椭球；每个像素算一个法线 → 受光 → 落到 5 档色阶，
没有抗锯齿、没有半透明、不描边。姿势之间插值的是控制点，不是像素，所以每一帧都是重新画的。
帧（一行横排，72×60，脚底 y=56，朝右，100ms 一帧）：
  idle 0~5   呼吸，触手尖慢慢卷
  look 6~7   眯眼 / 闭眼（眨眼）
  run 8~13   两条触手当腿跑，其余拖在后面
  curl 14~19 触手收拢裹住身子，蜷成一团（19 = 最后那团，拟态从它开始变形）
另有 tip 4 帧 12×12（octo_tip.png）：伪装以后偷偷伸出来的触手尖。

用法：python3 tools/octo_art.py [--preview 目录]
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "art", "characters", "octo")
W, H = 72, 60
FX, FY = 36, 56
RAMP = [(66, 24, 42), (103, 36, 48), (137, 56, 48), (165, 84, 62), (203, 125, 91)]
SUCK = (236, 190, 156)
SUCK_D = (188, 122, 104)
EYE = (243, 226, 168)
EYE_D = (205, 170, 112)
PUPIL = (38, 16, 34)
LIGHT = np.array([-0.45, -0.72, 0.53])
YY, XX = np.mgrid[0:H, 0:W].astype(float)


def spline(pts, n=70):
    """Catmull-Rom，端点重复"""
    p = np.array([pts[0]] + list(pts) + [pts[-1]], float)
    out = []
    segs = len(p) - 3
    for i in range(n):
        u = i / (n - 1) * segs
        k = min(int(u), segs - 1)
        t = u - k
        a, b, c, d = p[k:k + 4]
        out.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out)


class Cel:
    def __init__(self, w=W, h=H):
        self.a = np.zeros((h, w, 4), np.uint8)
        self.yy, self.xx = np.mgrid[0:h, 0:w].astype(float)

    def put(self, m, rgb):
        self.a[m] = (*rgb, 255)

    def shade(self, m, lv):
        lv = np.clip(lv, 0, 4).astype(int)
        for k in range(5):
            self.put(m & (lv == k), RAMP[k])

    def arm(self, pts, r0=3.4, r1=0.75, dark=0, side=1, suck=True):
        """side：吸盘长在走向的哪一侧（1 = 右手边）"""
        s = spline(pts)
        n = len(s)
        rr = r1 + (r0 - r1) * (1 - np.linspace(0, 1, n)) ** 0.85
        best = np.full(self.xx.shape, 9.0)
        idx = np.zeros(self.xx.shape, int)
        for i in range(n):
            d = np.hypot(self.xx - s[i, 0], self.yy - s[i, 1]) / rr[i]
            q = d < best
            best[q] = d[q]
            idx[q] = i
        m = best <= 1.0
        tan = np.gradient(s, axis=0)
        tan /= np.hypot(tan[:, 0], tan[:, 1])[:, None] + 1e-6
        nx = (self.xx - s[idx, 0]) / rr[idx]
        ny = (self.yy - s[idx, 1]) / rr[idx]
        nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))
        li = nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2]
        lv = np.where(li > 0.80, 4, np.where(li > 0.42, 3, np.where(li > -0.08, 2, 1)))
        self.shade(m, np.maximum(lv - dark, 0))
        if suck:
            ln = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(s, axis=0).T))])
            next_at = 7.0
            for i in range(n):
                if ln[i] < next_at or rr[i] < 1.25:
                    continue
                next_at = ln[i] + 3.2
                q = s[i] + side * np.array([-tan[i, 1], tan[i, 0]]) * (rr[i] - 0.9)
                x, y = int(round(q[0])), int(round(q[1]))
                if 0 <= x < m.shape[1] and 0 <= y < m.shape[0] and m[y, x]:
                    self.a[y, x] = (*(SUCK_D if dark else SUCK), 255)

    def body(self, cx, cy, rx, ry, tilt, hx, hy, hr):
        """外套膜（后上方的大袋子）+ 头，揉成一块"""
        ct, st = math.cos(tilt), math.sin(tilt)
        dx, dy = self.xx - cx, self.yy - cy
        u, v = (dx * ct + dy * st), (-dx * st + dy * ct)
        # 袋子上宽下窄一点，顶上有一点点尖
        ww = rx * (1.0 - 0.16 * v / ry)
        d1 = np.hypot(u / ww, v / ry)
        d2 = np.hypot((self.xx - hx) / hr, (self.yy - hy) / (hr * 0.86))
        f = -np.log(np.exp(-6 * (d1 - 1)) + np.exp(-6 * (d2 - 1))) / 6
        m = f <= 0
        gy, gx = np.gradient(f)
        g = np.hypot(gx, gy) + 1e-6
        k = np.clip(1 + f, 0, 1)
        nz = np.sqrt(np.clip(1 - k ** 2, 0, 1))
        li = gx / g * k * LIGHT[0] + gy / g * k * LIGHT[1] + nz * LIGHT[2]
        lv = np.where(li > 0.87, 4, np.where(li > 0.60, 3, np.where(li > 0.12, 2, np.where(li > -0.36, 1, 0))))
        self.shade(m, lv)
        # 皮肤上的疣和斑：跟着袋子的坐标走，不会在身上乱滑
        for a, b, big in [(-0.42, -0.50, 1), (0.16, -0.66, 0), (0.42, -0.30, 1), (-0.05, -0.22, 0), (-0.60, 0.04, 0), (0.22, 0.10, 0), (-0.30, 0.30, 1)]:
            x = cx + a * rx * ct - b * ry * st
            y = cy + a * rx * st + b * ry * ct
            x, y = int(round(x)), int(round(y))
            for ox, oy, c in ([(0, 0, 1), (1, 0, 1), (0, 1, 1), (1, 1, 0), (0, -1, 4)] if big else [(0, 0, 1), (1, 0, 1)]):
                xx, yy = x + ox, y + oy
                if 0 <= xx < W and 0 <= yy < H and m[yy, xx]:
                    self.a[yy, xx] = (*RAMP[c], 255)

    def eye(self, x, y, lid, look=0, far=False):
        """鼓出来的眼：lid 0 睁 1 半眯 2 闭。横着的瞳孔"""
        x, y = int(round(x)), int(round(y))
        w = 5 if far else 7
        rows = {0: "..###..", 1: ".#####.", 2: "#######", 3: "#######", 4: "#######", 5: ".#####.", 6: "..###.."} if not far else \
               {0: ".###.", 1: "#####", 2: "#####", 3: "#####", 4: ".###."}
        h = len(rows)
        for j in rows:
            for i, c in enumerate(rows[j]):
                if c == "#":
                    top = j == 0
                    self.a[y - h // 2 + j, x - w // 2 + i] = (*RAMP[4 if top and i < w // 2 + 1 else 3 if j < h - 2 else 1], 255)
        iw = 3 if far else 5
        ih = 3 if far else 4
        x0, y0 = x - iw // 2, y - ih // 2 + (0 if far else 1) - 0
        if lid >= 2:
            for i in range(iw):
                self.a[y0 + ih // 2, x0 + i] = (*RAMP[0], 255)
            return
        for j in range(ih):
            for i in range(iw):
                if not far and j in (0, ih - 1) and i in (0, iw - 1):
                    continue
                if lid == 1 and j < ih // 2:
                    continue
                self.a[y0 + j, x0 + i] = (*(EYE_D if j == ih - 1 else EYE), 255)
        py = y0 + ih // 2
        for i in range(2 if far else 3):
            self.a[py, x0 + (1 if far else 1 + look) + i] = (*PUPIL, 255)
        if lid == 1:
            for i in range(iw):
                self.a[y0 + ih // 2 - 1, x0 + i] = (*RAMP[0], 255)


def lerp(a, b, t):
    return (np.array(a, float) * (1 - t) + np.array(b, float) * t)


G = FY - 0.4          # 触手贴地那条线


def rest_arms(ph):
    """站着：八条里看得见七条。ph = 呼吸相位"""
    w = lambda k: math.sin(ph + k)
    back = [
        [(31, 42), (22, 47), (14, 52 + w(0) * .4), (8, 51 + w(1)), (6.5 + w(1), 46 + w(1.4) * 1.2)],
        [(41, 42), (50, 47), (57, 53), (63, 52 + w(2)), (65 + w(2), 47.5 + w(2.4) * 1.2)],
        [(36, 43), (38, 49), (41, 54), (46, 55), (50, 54 + w(3) * .6)],
    ]
    front = [
        [(29, 44), (24, 51), (17, G - 1.5), (11, G - 1), (9 + w(.6) * 1.0, G - 4.5 + w(.6))],
        [(43, 44), (48, 51), (55, G - 1.5), (61, G - 1.2), (62.5 + w(2.6), G - 5 + w(2.6))],
        [(33, 45), (30, 52), (26, G - 1.6), (21, G - .8), (18.5 + w(1.7) * .8, G - 3 + w(1.7) * .6)],
        [(39, 45), (42, 52), (45, G - 1.8), (50, G - .8), (53 + w(3.3) * .8, G - 2.6 + w(3.3) * .6)],
    ]
    return back, front


def ball_arms():
    """蜷好：触手贴着身子绕一圈，尖卷在前面"""
    back = [
        [(31, 50), (23, 50), (20, 44), (22, 37), (28, 33)],
        [(41, 50), (49, 50), (52, 44), (50, 37), (44, 33)],
        [(36, 51), (38, 52), (41, 53), (44, 53), (46, 52)],
    ]
    front = [
        [(30, 52), (22, 52), (20.5, 44), (26, 37.5), (34, 36)],
        [(42, 52), (50, 52.5), (52, 45), (47, 39), (39, 39.5)],
        [(33, 53), (24, 54), (23, 47), (30, 43.5), (37, 45)],
        [(39, 53.5), (47, 53.8), (48, 49), (42, 46.5), (36, 49.5)],
    ]
    return back, front


def compose(back, front, body, eyes, lid, look=0, front_r=3.5):
    c = Cel()
    for a in back:
        c.arm(a, 3.0, 0.7, dark=1, side=-1 if a[-1][0] < a[0][0] else 1)
    c.body(*body)
    (ex, ey), (fx, fy) = eyes
    c.eye(fx, fy, lid, look, far=True)
    c.eye(ex, ey, lid, look)
    for a in front:
        c.arm(a, front_r, 0.75, side=-1 if a[-1][0] < a[0][0] else 1)
    return c.a


def frame_idle(i, n=6, lid=0):
    ph = i / n * math.tau
    b = math.sin(ph)
    back, front = rest_arms(ph)
    body = (32.5 - .3 * b, 24.5 - .7 * b, 13.2 + .35 * b, 14.6 + .7 * b, -0.30, 38, 38.5, 9.8)
    return compose(back, front, body, [(42, 35 - (b > .5)), (34, 34 - (b > .5))], lid)


def frame_run(i, n=6):
    ph = i / n * math.tau
    up = abs(math.sin(ph))
    by = -1.2 - 2.6 * up
    bx = 0

    def leg(p):
        # 着地往后蹬，抬起来往前迈
        fx = 38 + 15 * math.cos(p)
        lift = max(0.0, -math.sin(p)) * 11
        fy = G - 1 - lift
        kx = (38 + fx) / 2 + 5 + lift * .35
        return [(38, 42 + by), (kx, 46 + by * .6 - lift * .2), ((kx + fx) / 2 + 1, 51 - lift * .7), (fx, fy), (fx - 4 + lift * .2, fy + (1 if lift < 1 else 3))]

    def tail(k, y, l, amp):
        pts = []
        for j in range(5):
            t = j / 4
            pts.append((33 - l * t, y + by + 5 * t + amp * t * math.sin(ph - 3.2 * t + k)))
        return pts
    back = [leg(ph + math.pi), tail(0.4, 42, 27, 5)]
    front = [tail(1.8, 44, 29, 5.5), tail(3.4, 46, 23, 4.5), leg(ph)]
    # 一条触手往前伸着探路
    back.append([(42, 40 + by), (49, 41 + by), (55, 39 + by + math.sin(ph)), (59, 36 + by + 1.5 * math.sin(ph)), (57.5, 32.5 + by + 1.5 * math.sin(ph))])
    body = (29.5, 26 + by, 12.4, 15.2 + .6 * up, -0.72, 39, 37.5 + by, 9.6)
    c = compose(back, front, body, [(44, round(34.5 + by)), (37, round(32.5 + by))], 0, 1, 3.3)
    return c


def frame_curl(t, lid):
    rb, rf = rest_arms(0)
    bb, bf = ball_arms()
    # 触手先往外抬一下再裹进来：中途往外鼓
    def mix(a, b, k):
        tt = max(0.0, min(1.0, t * 1.25 - k * .06))
        tt = tt * tt * (3 - 2 * tt)
        out = lerp(a, b, tt)
        bow = math.sin(tt * math.pi)
        for j in range(1, 5):
            sgn = -1 if a[-1][0] < a[0][0] else 1
            out[j, 0] += sgn * bow * (2.2 if j < 4 else 1.0)
            out[j, 1] -= bow * j * 0.9
        return out
    back = [mix(rb[i], bb[i], i) for i in range(3)]
    front = [mix(rf[i], bf[i], i) for i in range(4)]
    s = t * t * (3 - 2 * t)
    body = tuple(lerp((32.5, 24.5, 13.2, 14.6, -0.30, 38, 38.5, 9.8), (35.5, 43.2, 14.6, 12.2, -0.10, 38, 46.5, 9.2), s))
    ey = 35 * (1 - s) + 43 * s
    c = Cel()
    for a in back:
        c.arm(a, 3.0, 0.8, dark=1, side=-1 if a[-1][0] < a[0][0] else 1)
    c.body(*body)
    if t < 0.95:
        c.eye(round(34 + 0 * s), round(ey - 1), lid, 0, far=True)
        c.eye(round(42 - 0 * s), round(ey), lid)
    for i, a in enumerate(front):
        # 裹紧以后吸盘朝里，看不见
        c.arm(a, 3.5 + .3 * s, 0.9 + .7 * s, side=-1 if a[-1][0] < a[0][0] else 1, suck=t < 0.7)
    c.a[FY + 1:] = 0
    return c.a


def tidy(a):
    """去掉落单的像素（同色邻居一个都没有的，换成邻居里最多的颜色），眼睛和吸盘不动"""
    keep = {EYE, EYE_D, PUPIL, SUCK, SUCK_D}
    out = a.copy()
    h, w = a.shape[:2]
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if a[y, x, 3] == 0 or tuple(int(v) for v in a[y, x, :3]) in keep:
                continue
            nb = [tuple(int(v) for v in a[y + j, x + i]) for j in (-1, 0, 1) for i in (-1, 0, 1) if i or j]
            me = tuple(int(v) for v in a[y, x])
            if nb.count(me) == 0:
                solid = [n for n in nb if n[3] and n[:3] not in keep]
                if len(solid) >= 3:
                    out[y, x] = max(set(solid), key=solid.count)
                elif sum(1 for n in nb if n[3]) <= 1:
                    out[y, x] = 0
    return out


def tips():
    out = []
    for i in range(4):
        c = Cel(12, 12)
        ph = [0, .6, 1.2, .6][i]
        c.arm([(2, 11.5), (2.6, 8), (4 + ph * .6, 5), (7 + ph * .6, 3.4 + ph * .5), (8.4 - ph * .4, 6 - ph * .4)], 2.1, 0.8, side=1, suck=False)
        for (x, y) in [(4, 9), (5, 7)]:
            if c.a[y, x, 3]:
                c.a[y, x] = (*SUCK, 255)
        out.append(c.a)
    return out


def main():
    frames = [frame_idle(i) for i in range(6)] + [frame_idle(0, lid=1), frame_idle(0, lid=2)]
    frames += [frame_run(i) for i in range(6)]
    frames += [frame_curl(t, l) for t, l in [(0.16, 1), (0.36, 1), (0.56, 1), (0.74, 1), (0.88, 2), (1.0, 2)]]
    frames = [tidy(f) for f in frames]
    os.makedirs(OUT, exist_ok=True)
    Image.fromarray(np.concatenate(frames, 1), "RGBA").save(os.path.join(OUT, "octo.png"))
    Image.fromarray(np.concatenate(tips(), 1), "RGBA").save(os.path.join(OUT, "octo_tip.png"))
    meta = {"_comment": "tools/octo_art.py 生成，别手改。图里朝右，100ms 一帧。", "frame": [W, H], "sheet": "octo.png", "anchor": [FX, FY],
            "faces": "right", "ms": 100,
            "anims": {"idle": {"frames": [0, 1, 2, 3, 4, 5], "loop": True}, "blink": {"frames": [6, 7, 6], "loop": False},
                      "run": {"frames": [8, 9, 10, 11, 12, 13], "loop": True}, "curl": {"frames": [14, 15, 16, 17, 18, 19], "loop": False}}}
    json.dump(meta, open(os.path.join(OUT, "octo.json"), "w"), ensure_ascii=False, indent=1)
    if "--preview" in sys.argv:
        d = sys.argv[sys.argv.index("--preview") + 1]
        os.makedirs(d, exist_ok=True)
        cols = 7
        rows = math.ceil(len(frames) / cols)
        b = Image.new("RGBA", (W * cols, H * rows), (92, 108, 112, 255))
        for i, f in enumerate(frames):
            b.alpha_composite(Image.fromarray(f, "RGBA"), ((i % cols) * W, (i // cols) * H))
        b.resize((b.width * 4, b.height * 4), 0).save(os.path.join(d, "octo.png"))


if __name__ == "__main__":
    main()
