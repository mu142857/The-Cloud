#!/usr/bin/env python3
"""章鱼怪（躲藏原型的主角）→ art/characters/octo/octo.png + octo.json + octo_tip.png。

作者（2026-12-23）：「我觉得就应该是一个章鱼怪，这样就能解释多个触手，就能解释隐藏环境，章鱼这种身份也比较好解释星际大盗的身份」；
同一天第二轮：「章鱼的动画有点不好，首先就是移动，感觉不是很好，还有就是章鱼没有爬坡或者跳跃动画」「美术遵从小奥斯卡，无黑边」。

画法：触手是一条样条，身子是两个揉在一起的椭球；每个像素算受光 → 落到 5 档色阶。没有抗锯齿、没有半透明。
  不描边：相邻两档只差 0.075（OKLab），最外一圈最多比里面暗一档（soften_rim）。改 RAMP 要同步 scripts/octo_mimic.gd 的 SKIN。
  吸盘只在触手卷起来、翻出底面的地方看得见；贴着地的那段不画，不然地上会出一排点线。

姿势都写在「脚底坐标」里：x 沿着地面往前，h 离地多高；at() 再按坡度摆到画面上。所以同一套走法在平地、
上坡、下坡都是重新画的，脚都踩在坡面上，没有旋转像素。

走路（三种，GAITS）：速度 150 像素 / 秒、100ms 一帧，所以着地的触手每帧正好往后 15 像素（STEP），脚不滑。
  a 扒着走：四条触手轮流往前够、扒住、把身子拉过去；头先冲出去，大脑袋慢一拍才跟上。
  c 八条一起跑（默认，12-24 作者：「没见过章鱼两只脚跑步的，应该是所有的都在跑」）：近排四条、远排四条错开节拍轮流倒腾，
    任何一帧都有几条撑地、几条在往前甩；远排暗一档。身子和大脑袋被这团腿托着往前冲，一圈颠两下，大脑袋慢一点。
  b 踮脚溜（作者否了）：两条触手当腿踮着走，其余的裹在身上、两只「手」揣在胸前。起步先收拢再撑起来，停下先撑住再坐下。
  换走法：python3 tools/octo_art.py --gait b（起步、停下、上下坡一起重画，帧号和帧的大小不变，代码不用改）。

爬梯子（climb）：脚底锚点放在梯子中线上，每帧往上 7.2 像素；往下爬把 6 帧倒着放；停住放 climb_hang。
被警察攥着头顶拖走（held_up / held / held_walk / held_down）：每帧有 grip = 头顶被攥住的点，和警察 json 的 grip 重合就对上了。

帧号（一行横排，96×80，脚底 (48, 60)，朝右，100ms 一帧）见 octo.json；0~19 和第一版的意思一样。
第一版是 72×60，坡下面那条触手会伸出画框，所以加大了。

用法：python3 tools/octo_art.py [--gait a|b|c]
      python3 tools/octo_art.py --preview-climb 名字      叠在风梯的真梯子上，存 _preview/名字.gif
      python3 tools/octo_art.py --preview-held 名字       和警察（empire_xun_nan）叠着：攥住、拖着走、放下
      python3 tools/octo_art.py [--gait a|b|c] --preview 名字 走位目录
          不重画图；拿 scripts/hide_test.gd 的 --trace=走位目录 记下的真实走位，叠在红土峡谷上，存 _preview/名字.gif
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "art", "characters", "octo")
W, H = 96, 80
FX, FY = 48, 60
G = FY - 0.4                       # 触手贴地那条线
RAMP = [(86, 40, 50), (118, 53, 58), (145, 72, 62), (172, 94, 71), (199, 118, 86)]
SUCK = (222, 166, 132)
SUCK_D = (196, 134, 108)
EYE = (249, 222, 167)
EYE_D = (205, 170, 112)
PUPIL = (64, 29, 36)
LIGHT = np.array([-0.45, -0.72, 0.53])
STEP = 15.0                        # 一帧走多远（chen.gd 的 RUN_SPEED 150 × 0.1 秒）
SLOPES = {"up1": 15, "up2": 30, "down1": -15, "down2": -30}      # 坡度（度），正 = 往前是上坡
N_RUN = 6


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def lerp(a, b, t):
    return np.array(a, float) * (1 - t) + np.array(b, float) * t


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


# ===================================================================== 画布
class Cel:
    def __init__(self, w=W, h=H, slope=0.0, ground=True):
        self.a = np.zeros((h, w, 4), np.uint8)
        self.yy, self.xx = np.mgrid[0:h, 0:w].astype(float)
        self.th = math.radians(slope)
        self.ground = ground       # 有没有踩着地（空中没有）

    # 脚底坐标 → 画面。贴地的点落在坡面上；越高越按竖直方向摆，再往上坡那边靠一点
    def at(self, p):
        x, h = p
        lean = 0.22 * self.th
        return np.array([FX + x * math.cos(self.th) + h * math.sin(lean), G - x * math.sin(self.th) - h * math.cos(lean)])

    def floor(self, px):
        return G - (px - FX) * math.tan(self.th)

    def put(self, m, rgb):
        self.a[m] = (*rgb, 255)

    def shade(self, m, lv):
        lv = np.clip(lv, 0, 4).astype(int)
        for k in range(5):
            self.put(m & (lv == k), RAMP[k])

    calm = None

    def press(self, m):
        """压在别的触手 / 身子上：贴着右下边的那一格暗一档，几条叠在一起才分得开（只在身上，不碰外轮廓）"""
        sh = np.zeros_like(m)
        sh[1:, :] |= m[:-1, :]
        sh[:, 1:] |= m[:, :-1]
        if self.calm is not None:
            sh &= self.yy >= self.calm
        old = self.a.copy()
        for k in range(4, 0, -1):
            hit = sh & ~m & (old[..., 3] > 0) & np.all(old[..., :3] == RAMP[k], axis=-1)
            self.put(hit, RAMP[k - 1])

    def arm(self, pts, r0=3.4, r1=0.9, dark=0, side=1, suck=True, world=False):
        """side：吸盘长在走向的哪一侧（1 = 右手边）"""
        s = spline(pts if world else [self.at(p) for p in pts])
        n = len(s)
        rr = r1 + (r0 - r1) * (1 - np.linspace(0, 1, n)) ** 0.85
        if self.ground and not world:              # 不许插进地里
            for i in range(n):
                s[i, 1] = min(s[i, 1], self.floor(s[i, 0]) - rr[i] + 0.9)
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
        lv = np.where(li > 0.80, 4, np.where(li > 0.30, 3, np.where(li > -0.30, 2, 1)))
        lv = np.where(idx < n * 0.14, np.minimum(lv, 2), lv)         # 根上被头压着，暗一档
        if self.calm is not None:                 # 脸底下不留弧形的影子：看着像在笑
            lv = np.where((self.yy < self.calm) & (lv < 2), 2, lv)
        self.press(m)
        self.shade(m, np.maximum(lv - dark, 0))
        if not suck:
            return
        # 底面翻出来的地方：先一条连着的浅边，再在上面点吸盘，越往尖上越小越密
        ln = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(s, axis=0).T))])
        next_at, gap, k = 8.0, 4.6, 0
        for i in range(n):
            q = s[i] + side * np.array([-tan[i, 1], tan[i, 0]]) * (rr[i] - 0.7)
            x, y = int(round(q[0])), int(round(q[1]))
            if rr[i] < 1.2 or ln[i] < 7 or not (0 <= x < m.shape[1] and 0 <= y < m.shape[0] and m[y, x]):
                continue
            if self.ground and not world and s[i, 1] + rr[i] > self.floor(s[i, 0]) - 2.5:
                continue
            self.a[y, x] = (*RAMP[2 if dark else 3], 255)
            if ln[i] >= next_at:
                self.a[y, x] = (*(SUCK_D if dark else SUCK), 255)
                next_at = ln[i] + gap
                gap = max(2.6, gap * 0.82)
                k += 1

    def body(self, c, rx, ry, tilt, h, hr, pinch=0.0):
        """外套膜（后上方的大袋子，中心 c）+ 头（中心 h），揉成一块"""
        (cx, cy), (hx, hy) = c, h
        ct, st = math.cos(tilt), math.sin(tilt)
        dx, dy = self.xx - cx, self.yy - cy
        u, v = (dx * ct + dy * st), (-dx * st + dy * ct)
        ww = rx * (1.0 - 0.16 * v / ry)            # 袋子上宽下窄一点
        if pinch:                                  # 被捏住头顶：上面收成水滴尖，肉往下坠
            ww = ww * (1 - pinch * np.clip((.35 - v / ry) / 1.35, 0, 1) ** 1.3) * (1 + .10 * pinch)
        d1 = np.hypot(u / ww, v / ry)
        d2 = np.hypot((self.xx - hx) / hr, (self.yy - hy) / (hr * 0.86))
        f = -np.log(np.exp(-6 * (d1 - 1)) + np.exp(-6 * (d2 - 1))) / 6
        m = f <= 0
        gy, gx = np.gradient(f)
        g = np.hypot(gx, gy) + 1e-6
        k = np.clip(1 + f, 0, 1)
        nz = np.sqrt(np.clip(1 - k ** 2, 0, 1))
        li = gx / g * k * LIGHT[0] + gy / g * k * LIGHT[1] + nz * LIGHT[2]
        lv = np.where(li > 0.86, 4, np.where(li > 0.56, 3, np.where(li > 0.05, 2, np.where(li > -0.62, 1, 0))))
        self.shade(m, lv)
        # 皮肤上的斑：跟着袋子的坐标走，不会在身上乱滑；只比底下暗一档，大的左上沿亮一档
        for a, b, big in [(-0.42, -0.50, 1), (0.16, -0.66, 0), (0.42, -0.30, 1), (-0.05, -0.22, 0), (-0.60, 0.04, 0), (0.22, 0.10, 0), (-0.30, 0.30, 1)]:
            x = int(round(cx + a * rx * ct - b * ry * st))
            y = int(round(cy + a * rx * st + b * ry * ct))
            for ox, oy, dl in ([(0, 0, -1), (1, 0, -1), (0, 1, -1), (1, 1, -1), (2, 0, -1), (0, -1, 1), (1, -1, 1)] if big else [(0, 0, -1), (1, 0, -1), (0, 1, -1)]):
                xx, yy = x + ox, y + oy
                if 0 <= xx < W and 0 <= yy < H and m[yy, xx]:
                    self.a[yy, xx] = (*RAMP[int(np.clip(lv[yy, xx] + dl, 0, 4))], 255)

    def eye(self, p, lid, look=0, far=False):
        """鼓出来的眼：lid 0 睁 1 半眯 2 闭 3 瞪大。横着的瞳孔"""
        x, y = int(round(p[0])), int(round(p[1]))
        w = 5 if far else 7
        rows = [".###.", "#####", "#####", "#####", ".###."] if far else ["..###..", ".#####.", "#######", "#######", "#######", ".#####.", "..###.."]
        h = len(rows)
        for j, r in enumerate(rows):
            for i, c in enumerate(r):
                if c == "#":
                    self.a[y - h // 2 + j, x - w // 2 + i] = (*RAMP[4 if j == 0 and i < w // 2 + 1 else 3 if j < h - 2 else 2], 255)
        iw = 3 if far else 5
        ih = 3 if far else 4
        x0, y0 = x - iw // 2, y - ih // 2 + (0 if far else 1)
        if lid == 2:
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
        if lid == 3 and not far:
            self.a[py - 1, x0 + 1 + look:x0 + 3 + look] = (*PUPIL, 255)
        if lid == 1:
            for i in range(iw):
                self.a[y0 + ih // 2 - 1, x0 + i] = (*RAMP[0], 255)


_LV = {c: i for i, c in enumerate(RAMP)}


def soften_rim(a):
    """不描边：最外一圈最多比紧挨着的里面暗一档"""
    m = np.pad(a[..., 3] > 0, 1)
    inner = m[1:-1, 1:-1] & m[:-2, 1:-1] & m[2:, 1:-1] & m[1:-1, :-2] & m[1:-1, 2:]
    out = a.copy()
    h, w = a.shape[:2]
    for y, x in zip(*np.nonzero((a[..., 3] > 0) & ~inner)):
        me = _LV.get(tuple(int(v) for v in a[y, x, :3]))
        if me is None:
            continue
        near = []
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if 0 <= y + dy < h and 0 <= x + dx < w and inner[y + dy, x + dx]:
                near.append(_LV.get(tuple(int(v) for v in a[y + dy, x + dx, :3]), 3))
        if near and me < min(near) - 1:
            out[y, x, :3] = RAMP[min(near) - 1]
    return out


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


# ===================================================================== 摆姿势
def pose(back, front, head, bag, rx, ry, tilt, hr=9.8, lid=0, look=0, slope=0.0, ground=True, turn=None, suck=True, front_r=3.5, r1=0.9, behind=(), pinch=0.0, calm=None):
    """back / front：触手（脚底坐标）。head：头中心；bag：大脑袋中心相对头。
    turn：身子跟着坡转多少（弧度），默认坡度的六成；眼睛、大脑袋绕着头转，像素不转"""
    c = Cel(slope=slope, ground=ground)
    c.calm = calm
    tn = -0.6 * c.th if turn is None else turn
    ca, sa = math.cos(tn), math.sin(tn)
    rot = lambda x, y: np.array([x * ca - y * sa, x * sa + y * ca])
    hd = c.at(head)
    side = lambda a: -1 if a[-1][0] < a[0][0] else 1
    for a in back:
        c.arm(a, 3.0, r1 - .1, dark=1, side=side(a), suck=suck)
    for a in behind:                                # 近的一排，但从大脑袋后面绕过去
        c.arm(a, front_r, r1, side=side(a), suck=suck)
    c.body(hd + rot(bag[0], -bag[1]), rx, ry, tilt + tn, hd, hr, pinch)
    if calm is not None:                           # 头底的暗边会从触手缝里漏出来，也抹平
        chin = (c.yy > hd[1] + 2) & (c.yy < calm) & (abs(c.xx - hd[0]) < 7.5) & (c.a[..., 3] > 0)
        for k in (0, 1):
            c.put(chin & np.all(c.a[..., :3] == RAMP[k], axis=-1), RAMP[2])
    c.eye(hd + rot(-4, -4.6), lid, look, far=True)
    c.eye(hd + rot(4, -3.6), lid, look)
    for a in front:
        c.arm(a, front_r, r1, side=side(a), suck=suck)
    return c


def rest_arms(ph):
    """站着：八条里看得见七条。ph = 呼吸相位"""
    w = lambda k: math.sin(ph + k)
    back = [
        [(-5, 13.6), (-14, 8.6), (-22, 3.6 - w(0) * .4), (-28, 4.6 - w(1)), (-29.5 + w(1), 9.6 - w(1.4) * 1.2)],
        [(5, 13.6), (14, 8.6), (21, 2.6), (27, 3.6 - w(2)), (29 + w(2), 8 - w(2.4) * 1.2)],
        [(0, 12.6), (2, 6.6), (5, 1.6), (10, .8), (14, 1.6 - w(3) * .6)],
    ]
    front = [
        [(-7, 11.6), (-12, 4.6), (-19, 1.5), (-25, 1), (-27 + w(.6), 4.5 - w(.6))],
        [(7, 11.6), (12, 4.6), (19, 1.5), (25, 1.2), (26.5 + w(2.6), 5 - w(2.6))],
        [(-3, 10.6), (-6, 3.6), (-10, 1.6), (-15, .8), (-17.5 + w(1.7) * .8, 3 - w(1.7) * .6)],
        [(3, 10.6), (6, 3.6), (9, 1.8), (14, .8), (17 + w(3.3) * .8, 2.6 - w(3.3) * .6)],
    ]
    return back, front


def frame_idle(i, n=6, lid=0, slope=0.0):
    ph = i / n * math.tau
    b = math.sin(ph)
    back, front = rest_arms(ph)
    # 大脑袋比呼吸慢一拍
    lag = math.sin(ph - 0.9)
    return pose(back, front, (2, 17.6 + .5 * b), (-5.5, 14.0 + .5 * lag), 13.2 + .35 * b, 14.6 + .7 * lag, -0.30, lid=lid, slope=slope).a


def ball_arms():
    """蜷好：触手贴着身子绕一圈，尖卷在前面"""
    back = [
        [(-5, 5.6), (-13, 5.6), (-16, 11.6), (-14, 18.6), (-8, 22.6)],
        [(5, 5.6), (13, 5.6), (16, 11.6), (14, 18.6), (8, 22.6)],
        [(0, 4.6), (2, 3.6), (5, 2.6), (8, 2.6), (10, 3.6)],
    ]
    front = [
        [(-6, 3.6), (-14, 3.6), (-15.5, 11.6), (-10, 18.1), (-2, 19.6)],
        [(6, 3.6), (14, 3.1), (16, 10.6), (11, 16.6), (3, 16.1)],
        [(-3, 2.6), (-12, 1.6), (-13, 8.6), (-6, 12.1), (1, 10.6)],
        [(3, 2.1), (11, 1.8), (12, 6.6), (6, 9.1), (0, 6.1)],
    ]
    return back, front


def frame_curl(t, lid, slope=0.0):
    rb, rf = rest_arms(0)
    bb, bf = ball_arms()

    def mix(a, b, k):
        # 触手先往外抬一下再裹进来：中途往外鼓
        tt = smooth(t * 1.25 - k * .06)
        out = lerp(a, b, tt)
        bow = math.sin(tt * math.pi)
        for j in range(1, 5):
            sgn = -1 if a[-1][0] < a[0][0] else 1
            out[j, 0] += sgn * bow * (2.2 if j < 4 else 1.0)
            out[j, 1] += bow * j * 0.9
        return out
    back = [mix(rb[i], bb[i], i) for i in range(3)]
    front = [mix(rf[i], bf[i], i) for i in range(4)]
    s = smooth(t)
    c = Cel(slope=slope * (1 - s))                  # 坡上蜷起来，越蜷越坐平：最后一帧和平地的是同一团
    tn = -0.6 * c.th
    hd = c.at((2, 17.6 * (1 - s) + 9.1 * s))
    bx, by = lerp((-5.5, -14.0), (-2.5, -3.3), s)
    for a in back:
        c.arm(a, 3.0, 0.8 + .2 * s, dark=1, side=-1 if a[-1][0] < a[0][0] else 1)
    rx, ry, tilt, hr = lerp((13.2, 14.6, -0.30, 9.8), (14.6, 12.2, -0.10, 9.2), s)
    c.body((hd[0] + bx * math.cos(tn) - by * math.sin(tn), hd[1] + bx * math.sin(tn) + by * math.cos(tn)), rx, ry, tilt + tn, hd, hr)
    if t < 0.95:
        c.eye((hd[0] - 4, hd[1] - 4.6 + 1.0 * s), lid, 0, far=True)
        c.eye((hd[0] + 4, hd[1] - 3.6 + 1.0 * s), lid)
    for a in front:
        # 裹紧以后吸盘朝里，看不见
        c.arm(a, 3.5 + .3 * s, 0.9 + .7 * s, side=-1 if a[-1][0] < a[0][0] else 1, suck=t < 0.5)
    if t >= 0.95:
        c.a[FY + 1:] = 0
    return c.a


# --------------------------------------------------------------------- 走
def leg(root, p, start, stance, length=31.0, bend=1, lift=9.0, tiptoe=False, end=None):
    """一条走路的触手。p = 着地以后过了几帧（0 = 刚够到、扒住），stance = 扒着几帧。
    着地时吸住的那一点每帧往后 STEP，和身子往前走的一样多，所以在地上不动"""
    p %= N_RUN
    r = np.array(root, float)
    if p <= stance:
        x = start - STEP * p
        q = p / stance
        heel = np.array([x, 1.2])
        # 刚扒住：尖往前铺平；身子拉过去以后尖卷起来；最后从后面揭开
        fwd, mid, off = np.array([7.0, 0.8]), np.array([5.0, 2.2]), np.array([-5.0, 1.4])
        tip = heel + ((lerp(fwd, mid, q * 2) if q < .5 else lerp(mid, off, smooth(q * 2 - 1))) if not tiptoe else lerp((5, .8), (-2, .6), q)) * [1, 1] - [0, .8]
        pre = heel + (lerp((-6, 3.2), (6, 4.4), smooth(q)) if not tiptoe else lerp((-1.5, 6), (3.5, 6), q))
        give = 1.0 if not tiptoe else 1.0 - 0.9 * q       # 踮脚：蹬出去的时候腿伸直
    else:
        q = (p - stance) / (N_RUN - stance)
        x = lerp([start - STEP * stance], [start], smooth(q))[0]
        up = math.sin(q * math.pi) * lift
        heel = np.array([x, 1.2 + up])
        # 收：尖拖在后面；够：从根到尖甩开，尖翘着往前探
        tip = heel + lerp((-6, -2.0), (7, 3.5), smooth(q * 1.3))
        tip[1] = max(tip[1], 1.0)
        pre = heel + lerp((5, 4.0), (-6, 2.6), smooth(q))
        give = 1.0
    # 肘：根到脚跟多出来的长度往外拱
    d = np.hypot(*(pre - r))
    slack = math.sqrt(max(0.0, (length / 2) ** 2 - (d / 2) ** 2))
    n = np.array([-(pre - r)[1], (pre - r)[0]]) / (d + 1e-6)
    if n[0] * bend < 0:
        n = -n
    elbow = (r + pre) / 2 + n * min(slack * .55, 7.0) * give + [0, 1.0]
    elbow[1] = min(max(elbow[1], 3.5), r[1] + (1.5 if p <= stance else -1.0))      # 肘不许抬到脸上
    return [tuple(r), tuple(elbow), tuple(pre), tuple(heel), tuple(tip)]


def tail(root, l, drop, amp, ph, k):
    """不走路的触手：拖在后面，波从根往尖上传，比身子慢"""
    pts = []
    for j in range(5):
        t = j / 4
        pts.append((root[0] - l * t, root[1] - drop * t + amp * t * math.sin(ph - 2.6 * t + k)))
    return pts


def run_a(f, slope=0.0, k=1.0, d=1.0):
    """扒着走。f = 第几帧（可以是小数）；k = 走开了几成（起步、停下用）"""
    ph = f / N_RUN * math.tau
    two = 2 * ph                                    # 一圈拉两下
    up, dn = max(0, slope) / 30, max(0, -slope) / 30
    # 刚扒住（f=0、3）身子压低往前够；一拉就抬起来往前冲；大脑袋慢 1/3 拍
    surge = math.sin(two)
    dip = -math.cos(two)
    lag = -math.cos(two - 2.1)
    hx = 3.5 + 1.6 * surge * k + 1.5 * up - 2.0 * dn
    hh = 15.6 + 1.9 * dip * k - 1.6 * up - 0.8 * dn
    bag = (-7.2 - 2.3 * surge * k - 1.0 * up + 2.2 * dn, 11.8 + 1.9 * lag * k + 1.0 * dn)
    tilt = -0.50 - 0.10 * surge * k + 0.10 * dn
    ry = 14.4 + 0.9 * lag * k
    rx = 13.3 - 0.6 * lag * k
    ra = (hx + 3.0, hh - 7.0)
    rb = (hx - 6.5, hh - 6.0)
    s0 = 26 + 2 * up - 3 * dn
    s1 = 11 + 1 * up - 2 * dn
    near = [leg(rb, f + 1.5, s1, 2.9, 30, bend=-1), leg(ra, f, s0, 3.2, 31, bend=1)]
    far = [leg((rb[0] + 2, rb[1] + 1), f + 4.5, s1 + 1, 2.9, 30, bend=-1), leg((ra[0] + 2, ra[1] + 1), f + 3, s0 + 1, 3.2, 31, bend=1)]
    far.insert(0, tail((hx - 7, hh - 2.5), 24, 5.5 - 3 * up + 2 * dn, 2.6 * k, two, 0.6))
    return pose(far, near, (hx, hh), bag, rx, ry, tilt, lid=0, look=1, slope=slope, front_r=3.5, r1=1.0)


def parts_b(f, slope=0.0, k=1.0):
    """踮脚溜：两条腿，身子挺高；其余触手裹在身上，慢一拍地晃。上坡身子往前压、重心落在前脚上，下坡往后坐。
    → (后面的触手, 前面的触手, 头, 大脑袋, rx, ry, tilt)"""
    ph = f / N_RUN * math.tau
    two = 2 * ph
    up, dn = max(0, slope) / 30, max(0, -slope) / 30
    dip = -math.cos(two - 0.5)
    lag = -math.cos(two - 2.4)
    hx = 2.5 + 4.0 * up - 3.0 * dn
    hh = 24.0 + 2.2 * dip * k - 2.5 * up - 2.0 * dn
    bag = (-5.0 - 0.8 * math.sin(two) * k + 2.5 * up - 0.5 * dn, 12.6 + 1.8 * lag * k)
    r = (hx - 1.0, hh - 5.5)
    near = leg((r[0] - 1.5, r[1]), f, 15, 2.8, 28, bend=1, lift=10, tiptoe=True)
    far = leg((r[0] + 2.5, r[1] + .5), f + 3, 16, 2.8, 28, bend=1, lift=10, tiptoe=True)
    sw = 1.6 * lag * k
    wrap = [   # 裹在身上的：从背后绕到胸前；两只「手」揣在下巴底下，尖卷着
        [(hx - 7, hh - 2), (hx - 10.5, hh - 6.5), (hx - 7, hh - 10.5 + sw * .3), (hx, hh - 10.5 + sw * .6), (hx + 4, hh - 8 + sw)],
        [(hx + 5, hh - 5), (hx + 10, hh - 8), (hx + 13.5, hh - 5.5 + sw * .5), (hx + 13, hh - 1.5 + sw), (hx + 10, hh - 1.5 + sw)],
    ]
    behind = [
        [(hx - 5, hh - 1), (hx - 12, hh - 5), (hx - 16, hh - 9 + sw * .5), (hx - 20, hh - 8.5 + sw), (hx - 21, hh - 5 + sw)],
    ]
    return [far] + behind, [near] + wrap, (hx, hh), bag, 12.8 - .5 * lag * k, 14.6 + 1.0 * lag * k, -0.34 - 0.05 * math.sin(two) * k + 0.12 * up


def run_b(f, slope=0.0, k=1.0):
    return pose(*parts_b(f, slope, k), look=1, slope=slope, front_r=3.6, r1=1.2, suck=False)


def rise_b(t, f, slope=0.0, dip=0.0, sway=0.0, arms=None):
    """站着（t=0）和踮脚走的第 f 帧（t=1）中间的姿势：摊在地上的七条各自收到该去的地方，身子跟着站起来。
    dip：再压低几像素；sway：大脑袋往前（正）或往后甩；arms：各条触手先收还是后收，不写就一起"""
    rb, rf = rest_arms(0)
    bk, fr, head, bag, rx, ry, tilt = parts_b(f, slope, 1.0)
    (far, behind), (near, wrap, hand) = bk, fr
    q = arms if arms is not None else t
    mix = lambda a, b: [tuple(p) for p in lerp(a, b, q)]
    back = [mix(rb[0], behind), mix(rb[1], far), mix(rb[2], far)]
    front = [mix(rf[0], wrap), mix(rf[1], hand), mix(rf[2], near), mix(rf[3], near)]
    h = lerp((2, 17.6), head, t) - (0, dip)
    b = lerp((-5.5, 14.0), bag, t) + (sway, -dip * .4)
    x, y, a = lerp((13.2, 14.6, -0.30), (rx, ry, tilt), t)
    return pose(back, front, tuple(h), tuple(b), x + dip * .25, y - dip * .3, a + sway * .03, look=1, slope=slope, front_r=3.5, r1=1.0 + .2 * t, suck=False)


# 八条一起跑（c）：每条 = (在哪一排, 根在头底下哪儿, 落脚的中心在哪儿, 比第一条晚几帧)。近排、远排各四条，
# 根错开半格；相邻两条差一拍半，两排再差半拍多，所以同一时刻总有三四条撑地、四五条在甩
LEGS_C = [("near", -9, -15, 0.0), ("near", -3.5, -5, 1.5), ("near", 3, 6, 3.0), ("near", 8.5, 16, 4.5),
          ("far", -6.5, -20, 3.75), ("far", -.5, -1, 5.25), ("far", 5.5, 11, .75), ("far", 10, 21, 2.25)]
STANCE_C = 2.2


def leg_c(root, mid, p, out, lift=9.0):
    """八条里的一条。p = 着地以后过了几帧；out = 肘往哪边拱（-1 后 1 前）"""
    p %= N_RUN
    r = np.array(root, float)
    reach = STEP * STANCE_C / 2
    if p <= STANCE_C:
        q = p / STANCE_C
        heel = np.array([mid + reach - STEP * p, 1.0])
        tip = heel + lerp((5.5, -.3), (-3.5, .6), smooth(q))
        pre = heel + lerp((-3.0, 4.2), (3.5, 4.4), q)
        bow = 4.5 * (1 - abs(q - .5))
    else:
        q = (p - STANCE_C) / (N_RUN - STANCE_C)
        up = math.sin(q ** .8 * math.pi) * lift
        heel = np.array([lerp([mid - reach], [mid + reach], smooth(q))[0], 1.0 + up])
        tip = heel + lerp((-6, .5), (6, 4.5), smooth(q * 1.25))          # 先拖着，再往前一甩
        tip[1] = max(tip[1], .8)
        pre = heel + lerp((4.0, 4.0), (-4.5, 3.4), smooth(q))
        bow = 4.0
    elbow = lerp(r, pre, .48) + (out * bow, 1.2)
    elbow[1] = min(max(elbow[1], 3.5), r[1] - 1.5)
    return [tuple(r), tuple(elbow), tuple(pre), tuple(heel), tuple(tip)]


def parts_c(f, slope=0.0, k=1.0):
    """一团腿托着身子往前冲。头先冲，大脑袋慢 1/3 拍；一圈颠两下"""
    two = 2 * f / N_RUN * math.tau
    up, dn = max(0, slope) / 30, max(0, -slope) / 30
    surge, dip, lag = math.sin(two), -math.cos(two - .4), -math.cos(two - 2.5)
    hx = 4.0 + 1.2 * surge * k + 3.0 * up - 3.0 * dn
    hh = 23.5 + 2.2 * dip * k + 1.0 * up - .5 * dn
    bag = (-7.0 - 1.6 * surge * k + 2.0 * up + .5 * dn, 12.2 + 1.8 * lag * k)
    near, far = [], []
    for row, rx, mid, late in LEGS_C:
        a = leg_c((hx + rx - 1, hh - 7.5 + (1.0 if row == "far" else 0)), mid + 1.5 + 2 * up - 2 * dn, f - late, -1 if mid < 0 else 1, 9.0 if row == "near" else 10.5)
        (near if row == "near" else far).append(a)
    return far, near, (hx, hh), bag, 13.0 - .5 * lag * k, 14.4 + .9 * lag * k, -.46 - .08 * surge * k + .10 * up


def run_c(f, slope=0.0, k=1.0):
    return pose(*parts_c(f, slope, k), look=1, slope=slope, front_r=3.7, r1=1.2, suck=False)


def rise_c(t, f, slope=0.0, dip=0.0, sway=0.0, arms=None):
    """站着（t=0）和跑的第 f 帧（t=1）中间：摊着的触手各自收到自己那条腿的位置。参数同 rise_b"""
    rb, rf = rest_arms(0)
    far, near, head, bag, rx, ry, tilt = parts_c(f, slope, 1.0)
    q = arms if arms is not None else t
    mix = lambda a, b: [tuple(p) for p in lerp(a, b, q)]
    eighth = [(0, 12.6), (-2, 6.6), (-5, 1.6), (-10, .8), (-14, 1.6)]           # 站着时挡在后面看不见的那条
    back = [mix(a, b) for a, b in zip([rb[0], eighth, rb[2], rb[1]], far)]
    front = [mix(a, b) for a, b in zip([rf[0], rf[2], rf[3], rf[1]], near)]
    h = lerp((2, 17.6), head, t) - (0, dip)
    b = lerp((-5.5, 14.0), bag, t) + (sway, -dip * .4)
    x, y, a = lerp((13.2, 14.6, -0.30), (rx, ry, tilt), t)
    return pose(back, front, tuple(h), tuple(b), x + dip * .25, y - dip * .3, a + sway * .03, look=1, slope=slope, front_r=3.5 + .2 * t, r1=.9 + .3 * t, suck=False)


GAITS = {"a": run_a, "b": run_b, "c": run_c}


def shift(arms, f):
    """触手整条改一改：f(第几个控制点, x, h) -> (x, h)"""
    return [[f(j, x, h) for j, (x, h) in enumerate(a)] for a in arms]


def frame_start(i, gait, slope=0.0):
    """起步 3 帧：晨这 0.3 秒里走了 2.5 / 7.5 / 12.5 像素，扒着地的那一点照这个往后挪，正好接上走的第 0 帧"""
    if gait == "b":     # 往下一沉，触手收拢，撑着站起来
        return [lambda: rise_b(0.12, 4.5, slope, dip=2.5, sway=-1.2, arms=0.35), lambda: rise_b(0.62, 4.67, slope, sway=-.8, arms=0.75),
                lambda: run_b(5.17, slope, 0.85)][i]().a
    if gait == "c":     # 往下一沉，触手往回收，撑起来就开始倒腾
        return [lambda: rise_c(0.10, 4.5, slope, dip=2.5, sway=-1.2, arms=0.35), lambda: rise_c(0.60, 4.67, slope, sway=-1.0, arms=0.75),
                lambda: run_c(5.17, slope, 0.85)][i]().a
    if i == 0:          # 先往后坐一下，前面那条抬起来
        back, front = rest_arms(0)
        back[1] = [(5, 12), (13, 13), (20, 13.5), (26, 11), (30, 13)]
        up, dn = max(0, slope) / 30, max(0, -slope) / 30
        return pose(back, front, (0.5 + up, 15.4), (-6.8 + dn, 12.4), 13.9, 13.6, -0.36, look=1, slope=slope).a
    return GAITS[gait]([-1.33, -0.83][i - 1] + 6, slope, [0.5, 0.85][i - 1]).a


def frame_stop(i, gait, slope=0.0):
    """停下 2 帧（滑 11 / 4 像素）：前面几条撑住，头刹住了，大脑袋还往前晃；再往后晃回来"""
    if gait == "b":     # 裹着的触手先松开撑到地上，身子再坐下来
        return [lambda: rise_b(0.55, 6, slope, sway=2.4, arms=0.55), lambda: rise_b(0.12, 6, slope, dip=1.2, sway=-.6, arms=0.12)][i]().a
    if gait == "c":     # 腿往外撑开刹住，再坐下来
        return [lambda: rise_c(0.55, 6, slope, sway=2.6, arms=0.55), lambda: rise_c(0.12, 6, slope, dip=1.2, sway=-.6, arms=0.15)][i]().a
    back, front = rest_arms(0)
    if i == 0:
        f = lambda j, x, h: (x + (6 if x > 0 else -3) * min(j, 2) / 2, h)
        return pose(shift(back, f), shift(front, f), (3.0, 14.6), (-1.8, 13.4), 13.8, 13.8, -0.12, look=1, slope=slope).a
    f = lambda j, x, h: (x + (2 if x > 0 else -1) * min(j, 2) / 2, h)
    return pose(shift(back, f), shift(front, f), (1.6, 16.8), (-6.6, 13.6), 13.3, 14.4, -0.38, slope=slope).a


def frame_crouch(slope=0.0):
    """起跳蓄力：整个压扁，触手的肘往外拱"""
    back, front = rest_arms(0)
    bow = [0, 4.0, 3.0, 0, 0]
    f = lambda j, x, h: (x * [1, 1.12, 1.0, .9, .86][j], max(h * [.62, .8, 1, 1, 1][j] + bow[j] * .7, .8))
    return pose(shift(back, f), shift(front, f), (3, 10.6), (-5.0, 8.6), 15.6, 11.4, -0.26, lid=1, slope=slope).a


def frame_land(i, slope=0.0):
    """落地：0 压扁、触手啪地摊开；1 弹回来，大脑袋冲过头一点"""
    back, front = rest_arms(0)
    if i == 0:
        f = lambda j, x, h: (x * [1, 1.35, 1.3, 1.25, 1.24][j], [h * .55, h * .5, 1.4, .9, 2.6][j])
        return pose(shift(back, f), shift(front, f), (2.5, 9.6), (-4.0, 7.4), 16.4, 10.4, -0.16, lid=1, slope=slope).a
    f = lambda j, x, h: (x * [1, 1.05, 1.08, 1.08, 1.06][j], h)
    return pose(shift(back, f), shift(front, f), (2.2, 18.6), (-5.2, 15.4), 12.5, 15.6, -0.27, slope=slope).a


def air_arms(tips, mids, root_h, spread=6.0):
    """空中的七条：给每条的中段和尖，其余自己连。后 3 前 4"""
    xs = [-5, 5, 0, -6, 6, -2.5, 2.5]
    out = []
    for x, m, t in zip(xs, mids, tips):
        r = np.array([x * spread / 6, root_h])
        m, t = np.array(m, float), np.array(t, float)
        curl = np.array(t) + np.array([(1.8 if x >= 0 else -1.8), 2.4]) * (1 if len(t) == 2 else 0)
        out.append([tuple(r), tuple(lerp(r, m, .55) + (np.sign(x) * 1.0, .8)), tuple(m), tuple(t), tuple(curl)])
    return out[:3], out[3:]


def frame_air(kind, i):
    """跳起来：上升时触手收成一束拖在下面，最高点飘开，下落时被风掀成一把伞，快落地时往下够"""
    if kind == "rise" and i == 0:                 # 蹬直
        b, f = air_arms([(-14, 4), (14, 2.5), (1, 3), (-10.5, .5), (9.5, 2), (-5, -1), (4.5, -.5)],
                        [(-9, 9), (10, 9), (0, 9), (-8.5, 8), (9.5, 8), (-3.5, 8), (4, 8)], 19.5)
        return pose(b, f, (3, 25.5), (-4.0, 16.0), 11.8, 16.6, -0.20, look=1, ground=False).a
    if kind == "rise":                            # 收成一束
        b, f = air_arms([(-8, 0), (2, -2), (-3, -3), (-5, -2), (4, 0), (-1, -4), (1, -1)],
                        [(-7, 9), (7, 9), (-1, 8), (-6.5, 8), (6, 8), (-3, 7), (2.5, 7)], 20, 5)
        return pose(b, f, (3, 26), (-5.2, 14.6), 12.4, 15.6, -0.28, look=1, ground=False).a
    if kind == "apex" and i == 0:                 # 尖先飘起来
        b, f = air_arms([(-20, 8), (20, 9), (2, 2), (-15, 4), (16, 5), (-7, 2), (8, 2)],
                        [(-13, 11), (13, 11.5), (0, 9), (-11, 9), (11.5, 9.5), (-5, 8), (5.5, 8)], 20)
        return pose(b, f, (2.5, 26), (-5.8, 13.4), 13.4, 14.4, -0.30, ground=False).a
    if kind == "apex":                            # 张开
        b, f = air_arms([(-27, 16), (27, 17), (3, 4), (-23, 9), (24, 10), (-11, 4), (12, 4.5)],
                        [(-17, 16), (17, 16.5), (1, 10), (-15, 12), (15.5, 12.5), (-7.5, 9), (8, 9.5)], 20)
        return pose(b, f, (2.3, 26), (-5.4, 14.0), 13.4, 14.4, -0.28, ground=False).a
    if i == 0:                                    # 伞：尖被风掀上去，大脑袋也拖长了
        b, f = air_arms([(-26, 25), (27, 26), (6, 5), (-26, 16), (27, 17), (-15, 7), (16, 7.5)],
                        [(-18, 19), (18, 19.5), (3, 10), (-17, 13.5), (17.5, 14), (-9.5, 9.5), (10, 10)], 20)
        return pose(b, f, (2.3, 25.5), (-4.6, 15.4), 12.5, 15.8, -0.24, lid=3, ground=False).a
    b, f = air_arms([(-25, 9), (26, 9.5), (4, 1), (-21, 3.5), (22, 3.5), (-10, 1), (11, 1)],      # 往下够
                    [(-17, 15), (17.5, 15), (2, 9), (-15, 11), (15.5, 11), (-7, 8.5), (7.5, 8.5)], 19.5)
    return pose(b, f, (2.3, 24.5), (-4.4, 15.8), 12.2, 16.2, -0.22, lid=3, ground=False).a


# --------------------------------------------------------------------- 爬梯子
CLIMB_STEP = 7.2                   # 一帧爬多高（cloud_steam 的 CLIMB_SPEED 72 × 0.1 秒）
RAIL = 8.5                         # 梯子两边离中线多远（图里的梯子 12～27 宽，大多 17）
# (哪一边, 前后排, 从哪么高开始缠, 晚几帧)：两边交替，上面一对拉、下面一对撑
LEGS_L = [(-1, 1, 50, 0.0), (1, 1, 50, 3.0), (-1, 1, 13, 3.75), (1, 1, 13, .75),
          (-1, 0, 44, 2.25), (1, 0, 44, 5.25), (-1, 0, 9, 1.5), (1, 0, 9, 4.5)]
STANCE_L = 3.6


def leg_l(root, side, top, p):
    """缠着梯子边的一条：从外面绕过来，尖勾到里面。缠住时每帧往下 CLIMB_STEP，正好抵掉身子往上爬的"""
    p %= N_RUN
    if p <= STANCE_L:
        h, away = top - CLIMB_STEP * p, 0.0
    else:                          # 松开，往外一甩，够到上面
        q = (p - STANCE_L) / (N_RUN - STANCE_L)
        h = lerp([top - CLIMB_STEP * STANCE_L], [top], smooth(q))[0]
        away = math.sin(q * math.pi)
    r = np.array(root, float)
    up = 1 if h > r[1] + 4 else -1
    grip = np.array([side * (RAIL + 7.0 * away), h])
    pre = np.array([side * (RAIL + 5.0 + 5.0 * away), h - up * 4.0])
    elbow = np.array([side * (13.5 + 3.0 * away), lerp([r[1]], [h], .42)[0]])
    tip = grip + (side * (-4.2 + 7.0 * away), up * (1.2 + 3.0 * away))
    return [tuple(r), tuple(elbow), tuple(pre), tuple(grip), tuple(tip)]


def frame_climb(f, breathe=0.0):
    """往上爬的第 f 帧，往下爬倒着放。身子贴在梯子上，哪边在拉就往哪边歪一点"""
    ph = f / N_RUN * math.tau
    sway, heave, lag = math.sin(ph + .6), -math.cos(2 * ph - .5), -math.cos(2 * ph - 2.4)
    hx, hh = 0.8 * sway, 18.5 + .9 * heave + .4 * breathe
    near, over, far = [], [], []
    for side, front, top, late in LEGS_L:
        a = leg_l((hx + side * 5.0, hh - 5.0 + (0 if front else 1.5)), side, top, f - late)
        (far if not front else over if top > 30 else near).append(a)
    return pose(far, near, (hx, hh), (-1.6 - 1.6 * sway, 11.6 + 1.1 * lag + .6 * breathe), 11.4 - .3 * breathe, 13.2 + .7 * lag + .4 * breathe, -.10 - .08 * sway,
                hr=9.0, look=0, ground=False, front_r=3.4, r1=1.3, suck=False, behind=over).a


# --------------------------------------------------------------------- 被警察攥着头顶拖走（empire_* 的 grab / hold / carry / drop）
# 手离地多高，照警察 json 里的 grip 抄的：一帧对一帧，触手才会一直贴着地。手比章鱼矮，所以它是塌着的
HAND_UP, HAND_HOLD, HAND_CARRY, HAND_DOWN = (32, 35, 38), (38,) * 4 + (37,) * 4, (37, 38, 38, 37) * 2, 32
LIMP = [(0, -7, -25), (0, -3, -11), (0, 3.5, 13), (0, 7.5, 27), (1, -6.5, -18), (1, -2.5, -5), (1, 2, 8), (1, 6.5, 20)]     # (近排?, 根, 尖)


def held(grip, tips, swing=-.3, lag=-.2, stretch=1.0, lid=1, pinch=.75, knees=None, bend=.42):
    """攥着头顶，下面全塌着。grip = 攥住的点；swing / lag = 大脑袋、头各歪多少（弧度，负 = 往前）；tips = 八条触手的尖落在地上哪儿"""
    gx, gh = grip
    ry, rx = 13.0 * stretch, 13.0 / stretch ** .5
    bag = np.array([gx - math.sin(swing) * (ry - 1.5), gh - math.cos(swing) * (ry - 1.5)])
    head = bag + np.array([-math.sin(lag) * 11.0 + 1.2, -math.cos(lag) * 11.0]) * stretch
    back, front = [], []
    for k, ((near, rx0, _), tx) in enumerate(zip(LIMP, tips)):
        root = np.array([head[0] + rx0, max(4.0, head[1] - 7.8 + .085 * rx0 * rx0)])      # 外边的长得高、中间的低，接头那儿是弧的
        way = 1 if tx >= root[0] else -1                   # 拖着走时膝盖留在身子底下，后半截平躺在地上往后
        far = abs(tx - root[0])
        knee = root[0] + (tx - root[0]) * (bend if near else bend + .08) + (knees[k] if knees else 0)
        bow = (1.6, -1.2, 1.0, -1.6)[k % 4]                                   # 软的，每条往不同的边弯一点
        a = [tuple(root), (root[0] + (knee - root[0]) * .3 + bow, root[1] * .55), (knee, 2.6 + .7 * (k % 2)), (tx - way * min(4, far * .3), .7), (tx, 1.3 + .35 * (k % 3))]
        (front if near else back).append(a)
    c = pose(back, front, tuple(head), tuple(bag - head), rx, ry, swing, hr=9.4, lid=lid, look=0, front_r=2.9, r1=.9, suck=False, turn=0.0, pinch=pinch, calm=FY - head[1] + 10)
    top = c.at(grip)
    for dx, n in ((-2, 5), (2, 6)):                # 攥出来的两道褶：从拳头底下顺着身子散开
        for q in range(n):
            u, v = dx * (.6 + q * .22), 3 + q
            x, y = int(round(top[0] + u * math.cos(swing) - v * math.sin(swing))), int(round(top[1] + u * math.sin(swing) + v * math.cos(swing)))
            lv = _LV.get(tuple(int(t) for t in c.a[y, x, :3]))
            if c.a[y, x, 3] and lv:
                c.a[y, x, :3] = RAMP[lv - 1]
    c.grip = [int(round(FX + gx)), int(FY - gh)]
    return c


GRIP_X = (-14, -10, -7, -5, -8)                    # 攥住的点在章鱼脚底锚点的前后：捏住三格、拖着、放下


def held_up(i):
    """一攥住就软了（像被捏住后颈的小猫），再被拽到怀里。手在往回收，触手还赖在前面的地上"""
    return held((GRIP_X[i], HAND_UP[i]), [t * (1.0, .95, .95)[i] + (0, 7, 8)[i] for _, _, t in LIMP], (-.86, -.62, -.42)[i], (-.30, -.30, -.26)[i], (1.02, .98, 1.02)[i],
                lid=(3, 1, 1)[i], pinch=(.35, .6, .8)[i])


def frame_held(i):
    """攥着站，8 帧一圈，和警察的 hold 一格对一格。身子轻轻荡，头晚一点，触手尖再晚一点"""
    ph = i / 8 * math.tau
    w = lambda late: math.sin(ph - late)
    return held((GRIP_X[3], HAND_HOLD[i]), [t + 1.3 * w(1.7 + .35 * k) for k, (_, _, t) in enumerate(LIMP)], -.30 + .035 * w(0), -.20 + .07 * w(.8), 1.0,
                knees=[1.2 * w(1.2 + .3 * k) for k in range(8)])


def frame_held_walk(i):
    """拖着走，8 帧两步，和 carry 一格对一格。触手全拖在警察脚后头：尖先赖在地上不动，绷住了再被一下拽上来"""
    ph = i / 8 * math.tau
    w = lambda late: math.sin(2 * ph - late)
    tips = []
    for k, (near, root, t) in enumerate(LIMP):
        q = (i / 8 + k * .375) % 1
        slide = lerp([5.0], [-6.5], q / .62)[0] if q < .62 else lerp([-6.5], [5.0], smooth((q - .62) / .38))[0]
        tips.append(-19 + t * .72 + slide)
    return held((GRIP_X[3], HAND_CARRY[i]), tips, -.27 + .06 * w(1.6), -.13 + .11 * w(2.5), 1.0 + .025 * w(.6), knees=[1.6 * w(3.2 + .4 * k) for k in range(8)], bend=.22)


def frame_held_down():
    """放下的第一格，拳头还攥着、降到 32：身子坐到地上，触手摊开。下一格接 jump_land"""
    return held((GRIP_X[4], HAND_DOWN), [t * 1.1 for _, _, t in LIMP], -.45, -.10, .88, pinch=.6)


# ===================================================================== 整张图
CURL_T = [(0.16, 1), (0.36, 1), (0.56, 1), (0.74, 1), (0.88, 2), (1.0, 2)]


def build(gait):
    """→ (帧, 动作表)。先是第一版就有的 0~19，新动作往后接"""
    frames, anims = [], {}

    def add(name, fr, loop, note=""):
        anims[name] = {"frames": list(range(len(frames), len(frames) + len(fr))), "loop": loop}
        if note:
            anims[name]["note"] = note
        frames.extend(fr)
    run = GAITS[gait]
    add("idle", [frame_idle(i) for i in range(6)], True, "代码里每帧放两拍（200ms），呼吸不要急")
    add("blink", [frame_idle(0, lid=1), frame_idle(0, lid=2)], False)
    anims["blink"]["frames"] = [6, 7, 6]
    add("run", [run(i).a for i in range(N_RUN)], True, "每帧往前 15 像素")
    add("curl", [frame_curl(t, l) for t, l in CURL_T], False)
    add("run_start", [frame_start(i, gait) for i in range(3)], False, "接 run 的第 0 帧")
    add("run_stop", [frame_stop(i, gait) for i in range(2)], False, "接 idle")
    add("jump_crouch", [frame_crouch()], False, "蓄力，放完才离地")
    add("jump_rise", [frame_air("rise", i) for i in range(2)], False)
    add("jump_apex", [frame_air("apex", i) for i in range(2)], False)
    add("jump_fall", [frame_air("fall", i) for i in range(2)], False, "第二帧停住，直到落地")
    add("jump_land", [frame_land(i) for i in range(2)], False, "跑着落地：放第一帧，再放 run_start 的第二帧，接回 run")
    for lv, deg in SLOPES.items():
        add("idle_" + lv, [frame_idle(i, slope=deg) for i in range(6)], True)
        add("blink_" + lv, [frame_idle(0, lid=1, slope=deg), frame_idle(0, lid=2, slope=deg)], False)
        b = anims["blink_" + lv]["frames"]
        anims["blink_" + lv]["frames"] = [b[0], b[1], b[0]]
        add("run_" + lv, [run(i, deg).a for i in range(N_RUN)], True)
        add("run_start_" + lv, [frame_start(i, gait, deg) for i in range(3)], False)
        add("run_stop_" + lv, [frame_stop(i, gait, deg) for i in range(2)], False)
        add("curl_" + lv, [frame_curl(t, l, deg) for t, l in CURL_T[:3]], False)
        anims["curl_" + lv]["frames"] += anims["curl"]["frames"][3:]
        add("jump_crouch_" + lv, [frame_crouch(deg)], False)
        add("jump_land_" + lv, [frame_land(i, deg) for i in range(2)], False)
    add("climb", [frame_climb(i) for i in range(N_RUN)], True, "往上爬，每帧 7.2 像素；往下爬倒着放。脚底锚点在梯子中线上")
    add("climb_hang", [frame_climb(0, b) for b in (0, .7, 1, .5)], True, "挂着不动，每帧放两拍（200ms）")
    for name, cs, loop, note in [
            ("held_up", [held_up(i) for i in range(3)], False, "被攥住头顶 → 软掉 → 拽到怀里，对警察 grab 的第 3~5 格。放完接 held / held_walk"),
            ("held", [frame_held(i) for i in range(8)], True, "攥着站，和警察 hold 的 8 格一格对一格"),
            ("held_walk", [frame_held_walk(i) for i in range(8)], True, "拖着走，每帧往前 2.6 像素，和警察 carry 一格对一格"),
            ("held_down", [frame_held_down()], False, "对警察 drop / putdown 的第 1 格（手还捏着），下一格接 jump_land")]:
        add(name, [c.a for c in cs], loop, note)
        anims[name]["grip"] = [c.grip for c in cs]
    return [soften_rim(tidy(f)) for f in frames], anims


def tips():
    out = []
    for i in range(4):
        c = Cel(12, 12, ground=False)
        ph = [0, .6, 1.2, .6][i]
        c.arm([(2, 11.5), (2.6, 8), (4 + ph * .6, 5), (7 + ph * .6, 3.4 + ph * .5), (8.4 - ph * .4, 6 - ph * .4)], 2.1, 0.8, side=1, suck=False, world=True)
        for (x, y) in [(4, 9), (5, 7)]:
            if c.a[y, x, 3]:
                c.a[y, x] = (*SUCK, 255)
        out.append(c.a)
    return out


def preview(name, trace, gait):
    """游戏里真实的走位（headless 记的）+ 峡谷各层 → 3 倍 GIF。分层和视差照 scripts/canyon_test.gd"""
    canyon = os.path.join(HERE, "..", "art", "canyon")
    frames, _ = build(gait)
    sprite = [Image.fromarray(f, "RGBA") for f in frames]
    layers = [(Image.open(os.path.join(canyon, n + ".png")).convert("RGBA"), k) for n, k in
              [("sky", 0), ("ridge", .06), ("distant", .11), ("far", .18), ("midfar", .38), ("mid", .62)]]
    layers.append((Image.open(os.path.join(trace, "main.png")).convert("RGBA"), 1.0))
    data = json.load(open(os.path.join(trace, "trace.json")))
    ys = [r[1] for r in data["rows"]]               # 取景框：跳得再高、坡再高都装得下
    vw = 280
    y0 = max(0, int(min(ys)) - 78)
    vh = min(270, int(max(ys)) + 22) - y0
    out = []
    for x, y, k, face, cam, fake in data["rows"]:
        left = int(round(cam)) - vw // 2
        im = Image.new("RGBA", (vw, vh))
        for lay, s in layers:
            ox = int(round(left * s)) % lay.width
            for dx in (-ox, lay.width - ox):
                if dx < vw:
                    im.alpha_composite(lay.crop((max(0, -dx), y0, min(lay.width, vw - dx), y0 + vh)), (max(0, dx), 0))
        if fake:
            sp, ax, ay = Image.open(os.path.join(trace, fake)).convert("RGBA"), 48, 67
        else:
            sp, ax, ay = sprite[k], FX, FY
            if face < 0:
                sp, ax = sp.transpose(Image.FLIP_LEFT_RIGHT), W - 1 - FX
        px, py = int(x) - ax - left, int(y) - ay - 1 - y0
        full = Image.new("RGBA", (vw, vh))
        full.paste(sp, (px, py))
        im.alpha_composite(full)
        out.append(im.convert("RGB").resize((vw * 3, vh * 3), 0))
    save_gif(name, out, int(round(data["dt"] * 1000)))


def save_gif(name, out, ms):
    few = out[::max(1, len(out) // 8)]              # 调色板从头到尾取几帧一起定，变色以后也不丢颜色
    strip = Image.new("RGB", (out[0].width, out[0].height * len(few)))
    for i, f in enumerate(few):
        strip.paste(f, (0, i * f.height))
    pal = strip.quantize(255, dither=Image.Dither.NONE)
    out = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in out]
    d = os.path.join(OUT, "_preview")
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, ".gdignore"), "a").close()
    out[0].save(os.path.join(d, name + ".gif"), save_all=True, append_images=out[1:], duration=ms, loop=0, optimize=False)
    print(name, len(out), "帧")


def preview_climb(name, cx=1500, low=606, high=520):
    """在风梯那张图的真梯子上：挂着 → 往上爬 → 挂着 → 往下爬（倒着放）→ 挂着。cx = 梯子中线，low / high = 脚的高低"""
    scene = Image.open(os.path.join(HERE, "..", "art", "canyon_windstairs", "main.png")).convert("RGBA")
    up, hang = [[Image.fromarray(soften_rim(tidy(f)), "RGBA") for f in fs] for fs in
                ([frame_climb(i) for i in range(N_RUN)], [frame_climb(0, b) for b in (0, .7, 1, .5)])]
    n = int(round((low - high) / CLIMB_STEP / N_RUN)) * N_RUN
    tl = [(hang[i // 2 % 4], low, 0) for i in range(8)] + [(up[i % N_RUN], low - CLIMB_STEP * i, -1) for i in range(n)]
    top = low - CLIMB_STEP * n
    tl += [(hang[i // 2 % 4], top, 0) for i in range(8)] + [(up[-i % N_RUN], top + CLIMB_STEP * i, 1) for i in range(n)]
    out, vw, y0, vh = [], 160, int(top) - 90, int(low - top) + 120
    for sp, y, way in tl:
        for sub in range(5):                        # 20ms 一格：图 100ms 才换，位置一直在走
            im = Image.new("RGBA", (vw, vh), (214, 150, 120, 255))
            im.alpha_composite(scene.crop((cx - vw // 2, y0, cx + vw // 2, y0 + vh)))
            im.alpha_composite(sp, (vw // 2 - FX, int(round(y + way * CLIMB_STEP * sub / 5)) - FY - 1 - y0))
            out.append(im.convert("RGB").resize((vw * 3, vh * 3), 0))
    save_gif(name, out, 20)


def preview_held(name):
    """警察攥住 → 拽到怀里 → 站着 → 拖着走 → 放下，两个人的 grip 重合。警察的图只读"""
    d = os.path.join(HERE, "..", "art", "characters", "empire_xun_nan")
    P = json.load(open(os.path.join(d, "empire_xun_nan.json")))
    ps = Image.open(os.path.join(d, "empire_xun_nan.png")).convert("RGBA")
    pw, ph = P["frame"]
    frames, an = build("c")
    A = P["anims"]
    f = lambda n: an[n]["frames"]
    gp = lambda n, i: an[n]["grip"][i]
    idle = [(f("idle")[0], None)]
    tl = [(k, idle[0], 0) for k in A["idle"]["frames"][:6] + A["grab"]["frames"][:2]]
    tl += [(k, (f("held_up")[i], gp("held_up", i)), 0) for i, k in enumerate(A["grab"]["frames"][2:])]
    hold = [(k, (f("held")[i], gp("held", i)), 0) for i, k in enumerate(A["hold"]["frames"])]
    walk = [(k, (f("held_walk")[i], gp("held_walk", i)), 2.6) for i, k in enumerate(A["carry"]["frames"])]
    tl += hold + walk * 4 + hold
    down = f("jump_land") + f("idle")[:1] * 6
    tl += [(k, (f("held_down")[0], gp("held_down", 0)) if i == 0 else (down[i - 1], None), 0) for i, k in enumerate(A["drop"]["frames"])]
    vw, vh, base = 230, 100, 84
    x, ox, oy, out = 50.0, None, base, []
    for k, (o, g), v in tl:
        im = Image.new("RGBA", (vw, vh), (205, 160, 158, 255))
        im.paste((146, 86, 104, 255), (0, base, vw, vh))
        for gx in range(12, vw, 47):                # 地上几块石头，看得出在往前走
            im.paste((118, 66, 92, 255), (gx, base + 5, gx + 6, base + 7))
        px = int(round(x))
        if g:
            hx, hy = P["grip"][k]
            ox, oy = px - P["anchor"][0] + hx - g[0] + FX, base - P["anchor"][1] + hy - g[1] + FY
        elif ox is None:
            hx, _ = P["grip"][A["grab"]["frames"][2]]
            ox = px - P["anchor"][0] + hx - gp("held_up", 0)[0] + FX
        else:
            oy = base
        im.alpha_composite(Image.fromarray(frames[o], "RGBA"), (ox - FX, oy - FY))
        im.alpha_composite(ps.crop((k % P["cols"] * pw, k // P["cols"] * ph, k % P["cols"] * pw + pw, k // P["cols"] * ph + ph)), (px - P["anchor"][0], base - P["anchor"][1]))
        out.append(im.convert("RGB").resize((vw * 4, vh * 4), 0))
        x += v
    save_gif(name, out, 100)


def main():
    gait = sys.argv[sys.argv.index("--gait") + 1] if "--gait" in sys.argv else "c"
    if "--preview" in sys.argv:
        k = sys.argv.index("--preview")
        return preview(sys.argv[k + 1], sys.argv[k + 2], gait)
    if "--preview-climb" in sys.argv:
        return preview_climb(sys.argv[sys.argv.index("--preview-climb") + 1])
    if "--preview-held" in sys.argv:
        return preview_held(sys.argv[sys.argv.index("--preview-held") + 1])
    frames, anims = build(gait)
    for i, f in enumerate(frames):                  # 碰到画框边 = 被切掉了
        if f[0, :, 3].any() or f[-1, :, 3].any() or f[:, 0, 3].any() or f[:, -1, 3].any():
            print("碰到画框边：第 %d 帧" % i)
    os.makedirs(OUT, exist_ok=True)
    Image.fromarray(np.concatenate(frames, 1), "RGBA").save(os.path.join(OUT, "octo.png"))
    Image.fromarray(np.concatenate(tips(), 1), "RGBA").save(os.path.join(OUT, "octo_tip.png"))
    meta = {"_comment": "tools/octo_art.py 生成，别手改。图里朝右，100ms 一帧。0~19 和第一版意思一样。动作名后面的 up1 / up2 / down1 / down2 = 往前是上坡 / 下坡，按 slopes 里的度数画的。",
            "frame": [W, H], "sheet": "octo.png", "count": len(frames), "anchor": [FX, FY], "faces": "right", "ms": 100, "gait": gait, "slopes": SLOPES, "anims": anims}
    with open(os.path.join(OUT, "octo.json"), "w") as fp:
        fp.write("{\n" + ",\n".join(' %s: %s' % (json.dumps(k), json.dumps(v, ensure_ascii=False)) for k, v in meta.items() if k != "anims"))
        fp.write(',\n "anims": {\n' + ",\n".join('  %s: %s' % (json.dumps(k), json.dumps(v, ensure_ascii=False)) for k, v in anims.items()) + "\n }\n}\n")
    print(len(frames), "帧，走法", gait)


if __name__ == "__main__":
    main()
