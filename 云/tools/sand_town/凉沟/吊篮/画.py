#!/usr/bin/env python3
"""吊篮的零件。画在沟坐标里，切成 图.png + 件.json（lift.gd 和 lift_sim.py 读同一份）。
  python3 画.py          重出零件
光：太阳在 (2652,2175) 的后面。朝天的边、朝太阳的边亮；肚子暗，底下有一点地上返上来的暖光。不描边。"""
import json, math
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, zoom

ROOT = Path(__file__).resolve().parents[4]
OUT = ROOT / "art/sand_town/凉沟/吊篮"
SUN = (2652, 2175)


def lch(L, C, h):
    a, b = C * math.cos(math.radians(h)), C * math.sin(math.radians(h))
    l, m, s = (L + .3963377774 * a + .2158037573 * b)**3, (L - .1055613458 * a - .0638541728 * b)**3, (L - .0894841775 * a - 1.2914855480 * b)**3
    v = np.array([4.0767416621 * l - 3.3077115913 * m + .2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - .3413193965 * s, -.0041960863 * l - .7034186147 * m + 1.7076147010 * s])
    v = np.clip(v, 0, 1); v = np.where(v <= .0031308, 12.92 * v, 1.055 * v**(1 / 2.4) - .055)
    return tuple(int(round(x * 255)) for x in v)


def ramp(pts, n):
    x = np.linspace(0, len(pts) - 1, n)
    return np.array([lch(*[np.interp(t, range(len(pts)), [p[k] for p in pts]) for k in range(3)]) for t in x], np.uint8)


# 每条色阶 12 档，暗到亮。暗处往红褐走，亮处往米黄走
WOOD = ramp([(.17, .034, 24), (.26, .048, 34), (.36, .060, 44), (.48, .072, 52), (.64, .086, 62), (.90, .070, 80)], 12)
NEW = ramp([(.26, .044, 44), (.38, .060, 54), (.50, .074, 62), (.62, .084, 68), (.76, .084, 76), (.94, .060, 84)], 12)      # 新换的木头、新编的篾
WICK = ramp([(.19, .036, 32), (.29, .052, 42), (.40, .066, 52), (.52, .078, 60), (.68, .088, 70), (.92, .068, 82)], 12)
ROPE = ramp([(.30, .044, 46), (.42, .058, 54), (.55, .070, 62), (.70, .078, 72), (.90, .062, 84)], 12)
CLAY = ramp([(.21, .044, 26), (.31, .066, 34), (.42, .084, 40), (.54, .096, 46), (.68, .094, 56), (.91, .068, 76)], 12)
STRAW = ramp([(.24, .044, 40), (.36, .060, 52), (.50, .076, 62), (.66, .086, 72), (.92, .066, 84)], 12)
LEAF = ramp([(.24, .034, 112), (.34, .050, 112), (.46, .066, 110), (.62, .080, 106), (.88, .076, 98)], 12)
CLOTH = ramp([(.30, .036, 44), (.42, .046, 54), (.55, .052, 64), (.70, .054, 74), (.94, .036, 88)], 12)
STONE = ramp([(.24, .020, 40), (.36, .028, 46), (.48, .036, 54), (.62, .044, 64), (.88, .044, 80)], 12)


class Noise:
    """一块连着的噪声，按沟坐标取，所以零件之间的纹理不会对着重复。"""
    def __init__(s, seed): s.r = np.random.RandomState(seed); s.c = {}
    def __call__(s, X, Y, sx, sy, k=0):
        key = (sx, sy, k)
        if key not in s.c: s.c[key] = np.random.RandomState(int(sx * 91 + sy * 17 + k * 1009) % 99991).rand(97, 101)
        g = s.c[key]; u, v = np.asarray(X) / sx, np.asarray(Y) / sy; i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u - i, v - j; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
        q = lambda di, dj: g[(j + dj) % 97, (i + di) % 101]
        return (q(0, 0) * (1 - a) + q(1, 0) * a) * (1 - b) + (q(0, 1) * (1 - a) + q(1, 1) * a) * b
N = Noise(5)


class Pad:
    """一张画布，左上角是沟坐标 (x0,y0)。"""
    def __init__(s, x0, y0, w, h):
        s.x0, s.y0, s.w, s.h = x0, y0, w, h; s.a = np.zeros((h, w, 4), np.uint8); Y, X = np.mgrid[0:h, 0:w]; s.X, s.Y = X + x0 + 0., Y + y0 + 0.
    def tone(s, m, v, R):
        """v 0～1 → 色阶里的一档。"""
        i = np.clip(np.floor(np.asarray(v) * len(R)), 0, len(R) - 1).astype(int); i = np.broadcast_to(i, m.shape); s.a[m, :3] = R[i[m]]; s.a[m, 3] = 255
    def put(s, m, c): s.a[m, :3] = c; s.a[m, 3] = 255
    def cut(s, m): s.a[m] = 0
    def over(s, o):
        x, y = o.x0 - s.x0, o.y0 - s.y0; h, w = o.a.shape[:2]; a, b, c, d = max(x, 0), max(y, 0), min(x + w, s.w), min(y + h, s.h); g = o.a[b - y:d - y, a - x:c - x]; m = g[..., 3] > 0; s.a[b:d, a:c][m] = g[m]
    def line(s, pts, c, w=1):
        """1、2 像素粗的绳：一格挨一格，拐弯处边挨着边，不断。c 是颜色或者 f(第几格)。"""
        n = 0; last = None
        for (xa, ya), (xb, yb) in zip(pts, pts[1:]):
            k = max(int(abs(xb - xa)), int(abs(yb - ya)), 1)
            for i in range(k + 1):
                x, y = int(math.floor(xa + (xb - xa) * i / k + .5)), int(math.floor(ya + (yb - ya) * i / k + .5))
                if (x, y) == last: continue
                cc = c(n) if callable(c) else c
                cells = [(x, y)]
                if last and x != last[0] and y != last[1]: cells.append((last[0], y))
                for px, py in cells:
                    for d in range(w):
                        qx, qy = (px + d, py) if abs(yb - ya) >= abs(xb - xa) else (px, py + d)
                        if 0 <= qx - s.x0 < s.w and 0 <= qy - s.y0 < s.h: s.a[int(qy - s.y0), int(qx - s.x0)] = (*cc, 255)
                last = (x, y); n += 1


def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def beam(P, a, b, w, base=.30, sd=1, R=WOOD, taper=0., bend=0., rim=.86, knots=(), ends=(0, 0), under=.0):
    """一根木头。a→b，粗 w。不是直的长方形：中间微弯、粗细有变化、边上有磨掉的缺口；朝天或朝太阳的一侧亮，另一侧暗。"""
    (x0, y0), (x1, y1) = a, b; L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L; t = (P.X - x0) * ux + (P.Y - y0) * uy; u = -(P.X - x0) * uy + (P.Y - y0) * ux
    u = u - bend * np.sin(np.clip(t / L, 0, 1) * math.pi); ww = w * (1 - taper * np.clip(t / L, 0, 1)) + (N(t, t * 0 + sd * 13, 17, 5, sd) - .5) * 1.5
    m = (np.abs(u) <= ww / 2) & (t >= -ends[0] * (u / w)) & (t <= L + ends[1] * (u / w))
    flat = abs(ux) > abs(uy)
    if flat: s = 1 if ux > 0 else -1                              # 朝上那边 u 是负的
    else: s = (1 if (x0 + x1) / 2 > SUN[0] else -1) * (1 if uy > 0 else -1) * -1
    if not flat: s = -1 if ((x0 + x1) / 2 < SUN[0]) == (uy < 0) else 1
    e = u * s / ww * 2                                            # -1 = 受光边，1 = 背光边
    if not flat:                                                  # 竖木头：u 往哪边是 +x
        px = -uy; side = 1 if (x0 + x1) / 2 < SUN[0] else -1; e = -u * (1 if px > 0 else -1) * side / ww * 2
    g = N(t, u * 1.0 + sd * 7, 15, 1.6, sd)                       # 顺着木头走的长纹
    v = base + .13 * -e * .6 + (g - .5) * .20 + (N(t, u, 22, 9, sd + 3) - .5) * .12 - .10 * sm(.35, 1., e) + under * sm(.5, 1, e)
    for kt, ku in knots: d = np.hypot((t - kt) / 2.1, (u - ku) / 1.3); v = np.where(d < 1, .12, np.where(d < 1.9, v + .07, v))
    crack = (np.abs(u - ww * .12 - (N(t, t * 0, 9, 3, sd + 8) - .5) * 2) < .5) & (N(t, t * 0 + sd, 26, 3, sd + 9) > .60); v = np.where(crack, v - .13, v)
    r = (e < -1 + 2.2 / w * 1.0)
    glow = N(t, t * 0 + sd, 19, 3, sd + 11)
    v = np.where(r, np.where(glow > .30, rim, rim - .26), v); v = np.where((e < -1 + 4.4 / w) & ~r, v + .12, v)
    P.tone(m, np.clip(v, 0, .999), R); return m, t, u


def lash(P, cx, cy, w, h, across=True, sd=1):
    """绑绳：一圈一圈紧挨着绕，每圈圆鼓鼓的，最后打个结、留个绳头。"""
    X, Y = P.X - cx, P.Y - cy; k = Y if across else X; z = X if across else Y; hw, hh = (w, h) if across else (h, w)
    slant = k + z * .22; n = np.floor((slant + hh / 2) / 2.2); f = (slant + hh / 2) / 2.2 - n; m = (np.abs(z) <= hw / 2 + (N(n * 7, n * 0, 3, 3, sd) - .5) * 1.6) & (np.abs(slant) <= hh / 2)
    side = -1 if cx > SUN[0] else 1; v = .40 + .22 * (.5 - np.abs(f - .35)) * 2 - .10 * np.abs(z) / hw * 2 + .14 * (z * side / hw * (1 if across else 0)); P.tone(m, np.clip(v, 0, .95), ROPE)


# ---------------------------------------------------------------- 一处一处的位置（lift.json 也写这些）
G = dict(deck=2262, x=2659, post=2600, beam=2142,
         drum=(2558, 2236), big=15, small=3,
         s_drum=(2583, 2157, 6), s_far=(2650, 2158, 7),               # 筐绳（3 像素粗）：梁下两只轮（圆心、半径）
         j_drum=(2561, 2131, 6), j_far=(2701, 2131, 6), jar=2715, j_tie=2722, stay=2732)


def tie(F, x, w=6):
    """绳子拴在梁上：绕梁三圈，底下一个死结，留个绳头。绳从结里往下走。"""
    lash(F, x, 2142, w, 13, False, x); d = np.hypot((F.X - x) / 2.6, (F.Y - 2149.6) / 2.); F.tone(d < 1, .46 - .2 * (F.Y - 2149) / 2, ROPE); F.line([(x + 2, 2150), (x + 4, 2153)], ROPE[5])


def frame():
    """不动的架子。返回后一张（柱、梁、撑）、前一张（轮夹前片、绑绳、绳结）。"""
    B, F = Pad(2520, 2100, 236, 190), Pad(2520, 2100, 236, 190)
    beam(B, (2600, 2266), (2599, 2121), 9, .27, 3, knots=((38, 1), (96, -2)), bend=.8)
    beam(B, (2603, 2198), (2631, 2141), 6, .24, 7, knots=((30, 0),))
    beam(B, (2596, 2184), (2568, 2141), 5, .24, 9)
    beam(B, (2541, 2143), (2741, 2141), 8, .29, 5, bend=-1.0, knots=((22, 1), (98, 0), (151, -1)), under=.05)
    # 柱脚：两只木楔，板上一圈磨亮的印
    for s in (-1, 1): m = (np.abs(B.X - 2600 - s * 8) < 4.6) & (B.Y <= 2262) & (B.Y > 2262 - (5.5 - (s * (B.X - 2600) - 4) * .72)); B.tone(m, .30 + .1 * (N(B.X, B.Y, 5, 2, 3) - .5) + np.where(B.Y < 2262 - (4.4 - (s * (B.X - 2600) - 4) * .72), .38, 0), WOOD)
    lash(F, 2600, 2143, 14, 12, True, 4); lash(F, 2606, 2194, 11, 7, True, 6); lash(F, 2596, 2181, 9, 6, True, 8)
    lash(F, 2570, 2143, 8, 12, False, 11); lash(F, 2629, 2143, 8, 12, False, 12)          # 两根撑顶进梁里，连梁一起绑住
    tie(F, G["j_tie"])
    # 新木头补过的一段：柱子裂了，夹一块板，两道绳箍住
    m = (np.abs(F.X - 2601) < 3.6) & (np.abs(F.Y - 2222 - (F.X - 2600) * .2) < 13 - .4 * (np.floor(F.X) % 3)); F.tone(m, .34 + (N(F.X, F.Y, 1.6, 14, 5) - .5) * .22 + np.where(F.X > 2603, .22, 0), NEW)
    for y in (2212, 2234): lash(F, 2600, y, 12, 4.6, True, y)
    return B, F


def sheave(r, k, K, seed=1):
    """一只木滑轮，转到第 k/K 圈。中间一个轴、三个孔、一处缺口，绳槽磨得发亮。光不跟着转。"""
    n = r + 2; P = Pad(-n, -n, 2 * n + 1, 2 * n + 1); X, Y = P.X, P.Y; d = np.hypot(X, Y); a = np.arctan2(Y, X) - k / K * math.tau; m = d <= r + .3
    lit = (-Y * .8 + X * .0) / r; v = .30 + .13 * lit + (N(np.cos(a) * d + 40, np.sin(a) * d + 40, 4, 2, seed) - .5) * .20
    groove = d > r - 1.4; v = np.where(groove, .56 + .24 * lit, v)
    P.tone(m, np.clip(v, 0, .95), WOOD)
    for i in range(3): q = i * math.tau / 3; hx, hy = (r * .56) * math.cos(q), (r * .56) * math.sin(q); u, w = np.cos(a) * d - hx, np.sin(a) * d - hy; P.put(m & (np.hypot(u, w) < r * .20), WOOD[1])
    P.tone(d < 1.6, np.where(Y < 0, .75, .45), ROPE); return P


def cheeks(P, x, y, r, top, front=True):
    """轮夹：一块上宽下圆的木板从梁上夹下来，轴销露头。top：梁那边的 y。"""
    s = 1 if top < y else -1; w = 2.6 if front else 3.4; lo, hi = sorted((top, y + s * 3)); m = (np.abs(P.X - x) <= w - .5 * np.clip(np.abs(P.Y - top) / 9, 0, 1)) & (P.Y >= lo) & (P.Y <= hi)
    P.tone(m, .34 + np.where(P.X > x + w - 1.6, .26 if x < SUN[0] else -.05, 0) + np.where(P.X < x - w + 1.6, .26 if x > SUN[0] else -.05, 0) + (N(P.X, P.Y, 2, 7, int(x)) - .5) * .16, WOOD); d = np.hypot(P.X - x, P.Y - y); P.put(d < 1.6, WOOD[2]); P.put((d < 1.2) & (P.Y <= y), ROPE[9])


def rim(k, K):
    """鼓后面那圈木箍：刹车的木靴就压它。绳在它前面。"""
    n = 21; P = Pad(-n, -n, 2 * n + 1, 2 * n + 1); X, Y = P.X, P.Y; d = np.hypot(X, Y); a = np.arctan2(Y, X) - k / K * math.tau; lit = (-Y * .75 + X * .45) / 18
    m = d <= 19; P.tone(m, np.clip(.30 + .24 * lit + (N(np.cos(a) * d + 90, np.sin(a) * d + 90, 6, 6, 8) - .5) * .18 + np.where((d > 17.8) & (X * .8 - Y * .5 > 9), .26, 0) - .12 * (d < 17), 0, .95), WOOD)
    for i in range(4): q = (a - i * math.tau / 4 + math.pi) % math.tau - math.pi; P.tone(m & (np.abs(q * 18) < .8), .10, WOOD)      # 四块拼的，缝
    return P


def drum(k, K):
    """绞盘头：从轴头看过去。一圈圈缠着的绳，前面五根把手（一根缠了红布，看得出转了几圈）。"""
    n = 25; P = Pad(-n, -n, 2 * n + 1, 2 * n + 1); X, Y = P.X, P.Y; d = np.hypot(X, Y); th = np.arctan2(Y, X); a = th - k / K * math.tau; big = G["big"]
    ring = np.floor((d + a / math.tau * 2.4) / 2.4); f = (d + a / math.tau * 2.4) / 2.4 - ring; lit = (-Y * .75 + X * .45) / big; m = d <= big + .4            # 绳子一圈圈缠的，是螺旋
    P.tone(m, np.clip(.36 + .20 * lit + .16 * (.5 - np.abs(f - .4)) * 2 - .16, 0, .8), ROPE); P.tone(m & (d < 9.5), np.clip(.20 + .10 * lit + (N(X + 60, Y + 60, 5, 2, 4) - .5) * .1, 0, .6), WOOD)
    for i in range(5):
        q = i * math.tau / 5 + .3; u, w = np.cos(a - q) * d, np.sin(a - q) * d; s = (np.abs(w) < 1.7 - .02 * u) & (u > 0) & (u < 22.5); g = (np.cos(q + k / K * math.tau + math.pi / 2 * np.sign(w)) * .4 - np.sin(q + k / K * math.tau + math.pi / 2 * np.sign(w)) * .9)
        P.tone(s, np.clip(.42 + .22 * g + np.where(u > 18.6, .20, 0) + (N(u + i * 30, w, 7, 1.5, 6) - .5) * .14, 0, .92), WOOD)
        if i == 0: c = s & (u > 15.6) & (u < 21); P.put(c, lch(.40, .115, 30)); P.put(c & (g > 0), lch(.56, .125, 36))
    return P


def spool(k, K):
    """小轴：同一根轴穿过前腿伸出来的那一截，罐绳缠在上面。"""
    P = Pad(-7, -7, 15, 15); X, Y = P.X, P.Y; d = np.hypot(X, Y); a = np.arctan2(Y, X) - k / K * math.tau; m = d <= 5.6; P.tone(m, np.clip(.36 - .05 * Y, .1, .8), WOOD); P.tone(m & (d > 4.6) & (Y < -1), .80, WOOD)
    f = (d + a / math.tau * 1.6) / 1.6 % 1; P.tone(d < 4.2, np.clip(.50 - .05 * Y + .18 * (f < .5), .2, .9), ROPE); P.put(d < 1.5, WOOD[2]); P.put((np.hypot(X - 2.6 * np.cos(k / K * math.tau), Y - 2.6 * np.sin(k / K * math.tau)) < .8), WOOD[3]); return P


def wrap(r, thick, a0, a1, k, K=7):
    """绳子绕过轮子的那一段弧，压在轮槽外沿上。a0→a1 角度（右 0、下 90、左 180、上 270）。k：绳上的纹走到第几格。"""
    n = int(r + thick + 3); P = Pad(-n, -n, 2 * n + 1, 2 * n + 1); X, Y = P.X, P.Y; d = np.hypot(X, Y); a = np.degrees(np.arctan2(Y, X)) % 360
    lo = a0 % 360; m = ((a - lo) % 360 <= a1 - a0 + .01); mid = r + .5 + thick / 2; m &= (d > r - .6) & (d <= r + .45 + thick + (.2 if thick == 1 else 0)); s = (np.radians((a - lo) % 360) * mid + k) % K; out = d - r - .45
    if thick == 1: P.tone(m, np.where(s < 4, .56, .42), ROPE)
    else: P.tone(m, np.where(out < 1, .22, np.where(out < 2, np.where(s < 4, .72, .50), np.where(Y < r * .2, .74 if r < 10 else .62, .38))), ROPE)
    return P


def trestle():
    """绞盘的架子：后面一副腿、前面一副腿，轴搁在叉口里。腿脚踩在一根垫木上，垫木钉死在板上。"""
    B, F = Pad(2526, 2205, 70, 62), Pad(2526, 2205, 70, 62); x, y = G["drum"]
    for P, o, b in ((B, 1.5, .20), (F, 0, .33)): beam(P, (x + o - 1, y - 1), (x - 14 + o, 2261), 5, b, 21 + int(o), rim=.80 if P is F else .5); beam(P, (x + o + 1, y - 1), (x + 14 + o, 2261), 5, b, 23 + int(o), rim=.80 if P is F else .5)
    beam(F, (x - 11, 2252), (x + 11, 2251), 4, .30, 25); lash(F, x - 10, 2252, 7, 5, True, 2); lash(F, x + 10, 2251, 7, 5, True, 3); beam(F, (x - 21, 2260), (x + 20, 2260), 4, .26, 27)
    for s in (-1, 1): d = np.hypot(F.X - x - s * 18, F.Y - 2259); F.put(d < 1.2, WOOD[1]); F.put((d < 1.2) & (F.Y < 2259), ROPE[9])
    return B, F


def shoe(k, K):
    """刹车的木靴：一大块弧形木头，抱着鼓后那圈木箍的右边，压着的那面磨得发亮。吊在弯杆的下头。k=0 压死，k=K-1 离开。"""
    P = Pad(2566, 2200, 64, 66); up = k / (K - 1); cx, cy = G["drum"]; px, py = 2589, 2225; off = up * 3
    beam(P, (px, py - 6), (px, 2263), 5, .27, 31); beam(P, (px, py), (2583 + off, 2237), 5, .34, 32, R=NEW)
    d = np.hypot(P.X - cx - off, P.Y - cy); a = np.degrees(np.arctan2(P.Y - cy, P.X - cx - off)); m = (d > 19) & (d < 26 - np.abs(a) * .03) & (np.abs(a) < 38); face = d < 20.6
    P.tone(m, np.clip(.34 + np.where(face, .40, 0) + np.where(a < -34, .34, 0) + np.where(d > 24.4, .10, 0) + (N(P.X, P.Y, 3, 9, 3) - .5) * .22, 0, .95), NEW); d = np.hypot(P.X - 2583 - off, P.Y - 2237); P.put(d < 1.8, WOOD[1]); P.put((d < 1.3) & (P.Y < 2237), ROPE[9]); return P


def lever(k, K):
    """弯杆：支在一根矮柱顶上，左边往下拐着木靴，右边长长一截，杆头吊一块石头，悬在板上头，全靠它把靴子压住。"""
    P = Pad(2566, 2200, 64, 66); up = k / (K - 1); px, py = 2589, 2225; ang = math.radians(6 - 22 * up); ex, ey = px + 28 * math.cos(ang), py + 28 * math.sin(ang)
    beam(P, (px - 4 * math.cos(ang), py - 4 * math.sin(ang)), (ex, ey), 4.6, .36, 33, R=NEW, rim=.88); q = np.hypot(P.X - px, P.Y - py); P.put(q < 2.4, WOOD[1]); P.put((q < 1.7) & (P.Y < py), ROPE[9])
    hx, hy = ex - 3, ey + 13; lash(P, hx, ey, 4, 6, False, 6); P.line([(hx, ey + 3), (hx, hy - 4)], ROPE[7]); u, w = (P.X - hx) / 6.4, (P.Y - hy) / 5.4; d = np.maximum(np.hypot(u, w), np.abs(u) * .7 + np.abs(w) * .62 + .12) + (N(P.X, P.Y, 3, 3, 9) - .5) * .16
    P.tone(d < 1, np.clip(.40 - .24 * w - .16 * u + .14 * (N(P.X, P.Y, 4, 3, 5) > .55), .06, .9), STONE); z = (d < 1) & (np.abs(P.X - hx - w * 1.2) < 1); P.tone(z, .55, ROPE); z = (d < 1) & (np.abs(P.Y - hy + .5 + u) < .8); P.tone(z, .5, ROPE); return P


# ---------------------------------------------------------------- 筐。中线 cx，里头的底 y0（人站的那一行）
RIM, DEPTH, HW, HB, OPEN = 25, 4, 28, 22, 5                       # 筐口离底多高、底多厚、口半宽、底半宽、口的椭圆半高


def basket():
    cx, y0 = 2650, 2262; B, F = Pad(2616, 2200, 69, 72), Pad(2616, 2200, 69, 72)
    dip = lambda X: 5 * sm(4, 24, cx - X)                          # 朝码头那边低一截，被手和脚磨圆了
    # 里头：后壁，对着我们的是里面，背着太阳，所以暗；太阳从篾缝里漏进来几点
    X, Y = B.X, B.Y; u = np.clip((X - cx) / HW, -1, 1); el = np.sqrt(1 - u * u); top = y0 - RIM + dip(X) - OPEN * el; bot = y0 - RIM + dip(X) + OPEN * el + 3
    m = (np.abs(X - cx) <= HW - .5) & (Y >= top) & (Y <= np.maximum(bot, top + 2)) | (np.abs(X - cx) <= HW - 3) & (Y >= y0 - RIM + 2) & (Y <= y0 - 6); col = np.floor(np.arcsin(u) * 8.2); row = np.floor((Y - top) / 3); v = .17 + .05 * ((col + row) % 2) + .10 * np.abs(u)**3 - .06 * sm(2, 12, Y - top)
    B.tone(m, np.clip(v, 0, .5), WICK); leak = m & ((col * 7 + row * 5) % 11 == 0) & (np.abs(u) < .8) & (Y - top > 2) & (Y - top < 11) & ((Y - top) % 3 < 1.2); B.put(leak, lch(.62, .09, 62))
    e = m & (Y < top + 2.4); B.tone(e, np.where(Y < top + 1.1, .88, .52) - .12 * (np.floor(X / 3 + Y) % 2), WICK)
    # 外头：前帮
    X, Y = F.X, F.Y; u0 = (X - cx); lip = y0 - RIM + dip(X) + OPEN * np.sqrt(np.clip(1 - (u0 / HW)**2, 0, 1)); base = y0 + DEPTH; t = np.clip((Y - lip) / (base - lip), 0, 1); w = HB + (HW - HB) * (1 - t)**.7 + 1.2 * np.sin(t * math.pi); u = np.clip(u0 / w, -1, 1); foot = base - 2.6 * (1 - np.sqrt(1 - u * u * .98))
    m = (np.abs(u0) <= w) & (Y >= lip) & (Y <= foot); ang = np.arcsin(u); col = np.floor(ang * 5.4 + 40); fx = ang * 5.4 + 40 - col; yy = Y - lip * .6 - (base - 22) * .4 + 60 + 1.1 * np.sin(ang * 5.4 * math.pi) * .5; row = np.floor(yy / 3); fy = yy - row * 3
    body = .31 + .26 * sm(.55, 1., np.abs(u)) - .07 * t + (N(X, Y, 19, 11, 41) - .5) * .16 + .08 * sm(.8, 1, t)      # 圆筒：太阳在后头，两边亮、肚子暗，底下返一点地上的光
    tuck = (np.where((col + row) % 2 == 0, fx, 1 - fx) < .22) & (N(col * 3, row * 3, 4, 4, 43) > .38)              # 篾条钻到竖条后面去的那一小截
    strip = (N(row * 5, col * 0, 3, 3, 44) - .5) * .10                                                         # 每一条篾深浅不一样
    v = body + strip + np.where(fy < 1, .075, np.where(fy >= 2, -.075, 0)) - np.where(tuck, .085, 0); F.tone(m, np.clip(v, .02, .8), WICK)
    patch = m & (np.abs(X - cx - 12 + (row % 2) * 2) < 8.5 - 1.2 * np.abs(row - np.floor((y0 - 9 - (lip * .6 + (base - 22) * .4 - 60)) / 3))) & (np.abs(Y - y0 + 6) < 7); F.tone(patch, np.clip(v + .05, 0, .8), NEW)      # 破了重编的一片，颜色新
    band = m & (Y >= lip + 9) & (Y < lip + 13); F.tone(band, np.clip(body - .02 + np.where(Y < lip + 10, .15, np.where(Y >= lip + 12, -.12, 0)) - .10 * ((X + Y) % 7 < 1.5), 0, .9), WICK)      # 中间一道粗篾箍，拧着的
    r = (np.abs(u0) <= HW + .6) & (Y >= lip - 2) & (Y < lip + 3); tw = (X * .5 + (Y - lip) * .9) % 4 / 4; grip = sm(8, 26, cx - X); vr = np.where(Y < lip - .8, .86, np.where(Y < lip + 1, .56, .30)) - .13 * (tw < .3) * (1 - grip) + .06 * grip; F.tone(r, np.clip(vr, 0, .97), WICK)      # 筐沿：拧成麻花的粗篾，左边磨得又圆又亮，看不出麻花了
    g = r & (np.abs(X - cx + 21) < 4.2); F.tone(g, np.where(Y < lip - .8, .86, np.where(Y < lip + 1, .60, .42)) - .10 * (np.floor(X) % 4 == 0), ROPE); g = r & (np.abs(X - cx - 15) < 2.4); F.tone(g, np.where(Y < lip - .8, .84, .5), ROPE)      # 手扶的地方缠了旧布
    for s in (-1, 1): z = (np.abs(X - cx - s * 11) < 8.2 - .9 * np.clip(Y - base, 0, 9)) & (Y >= base - 1.6) & (Y <= base + 2.6); F.tone(z, np.where(Y < base - .6, .52, .34) - .12 * (Y > base + 1.4) + .14 * (N(X, Y, 7, 2, 6) - .5), WOOD); z = z & (np.abs(X - cx - s * 11) < 1.6); F.tone(z, .5, ROPE)                    # 底下两根垫木
    return B, F


def greens(k=0):
    """往下走的货：一筐菜，叶子支出筐沿，中间几头葱，两个瓜。k=1：砸塌了，叶子摊开，瓜烂了。"""
    P = Pad(2622, 2222, 57, 30); X, Y = P.X, P.Y
    for i, (x, y, rx, ry, R, s) in enumerate(((2634, 2243, 10, 9, LEAF, 1), (2666, 2242, 11, 10, LEAF, 2), (2650, 2243, 9, 8, LEAF, 5), (2657, 2247, 6, 6, CLAY, 3), (2642, 2248, 6, 5, STRAW, 4))):
        y += k * 3; rx += 2 * k; ry -= 2 * k; ang = np.arctan2(Y - y, X - x); frill = 1 + (.10 + .06 * k) * np.sin(ang * 7 + s * 2) * (R is LEAF); d = np.hypot((X - x) / rx, (Y - y) / ry) / frill + (N(X, Y, 3, 3, s + 130) - .5) * .16; m = (d < 1) & (Y < 2251)
        v = .34 + .05 * (i % 3) + .26 * (y - Y) / ry + .12 * (X - x) / rx + (N(X, Y, 3.4, 3.4, s + 135) - .5) * .18
        if R is LEAF: v = v + .22 * ((d > .80) & (Y < y)) - .14 * (np.abs(np.sin(ang * 3.5 + s)) < .16) * (d > .25)
        P.tone(m, np.clip(v, .06, .95), R)
        if R is CLAY and k: z = m & (d < .72); P.tone(z, .66, NEW); P.put(z & (N(X, Y, 1.6, 1.6, 6) > .74), CLAY[2])
    if not k:
        for x, l, h in ((2645, -3, 12), (2648, 0, 14), (2652, 2, 12)): P.line([(x, 2242), (x + l * .4, 2242 - h * .5), (x + l, 2242 - h)], lambda n: LEAF[int(np.clip(.45 + .02 * n, 0, .95) * len(LEAF))], 2 if h > 12 else 1)
    return P


def goods(k=0, K=2):
    """筐里的货，往上走的：两袋粮、几个瓜、一棵菜，露在筐沿上头一点。人站在前面。k=1：被人从高处砸进来，瓜烂了，袋子塌了。"""
    P = Pad(2622, 2222, 57, 30); X, Y = P.X, P.Y; low = 3 * k
    for x, y, rx, ry, R, s in ((2635, 2243 + low, 12 + k, 12 - 2 * k, CLOTH, 1), (2663, 2242 + low, 13 + k, 13 - 2 * k, CLOTH, 2), (2649, 2246 + 2 * k, 9 + k, 9 - 3 * k, CLAY, 3), (2670, 2245 + low, 5, 6, LEAF, 4)):
        d = np.hypot((X - x) / rx, (Y - y) / ry) + (N(X, Y, 5, 5, s + 90) - .5) * (.16 + .3 * k); m = (d < 1) & (Y < 2251); v = .40 + .26 * (y - Y) / ry + .10 * (X - x) / rx * (1 if x < 2652 else -1) + (N(X + Y * .3, Y, 3.2, 8, s + 95) - .5) * .20; v = np.where((d > .84) & (Y < y - ry * .2), v + .22, v)
        P.tone(m, np.clip(v, .06, .95), R)
        if R is CLOTH: z = (np.abs(X - x) < 3.4 - .3 * np.abs(Y - y + ry)) & (np.abs(Y - y + ry) < 3); P.tone(z, .62 + .1 * (np.floor(X) % 2), CLOTH); P.tone((np.abs(X - x) < 2.6) & (np.abs(Y - y + ry - 1.4) < .8), .45, ROPE)
        if s == 3 and not k: P.tone((d < .9) & (np.abs(np.sin((X - x) / rx * 4.2)) < .22), .34, CLAY)
        if s == 3 and k: z = m & (d < .72); P.tone(z, .62 + .2 * (N(X, Y, 2, 2, 5) - .5), NEW); P.put(z & (N(X, Y, 1.6, 1.6, 6) > .74), CLAY[2]); P.tone((np.abs(X - 2656) < 1.2) & (Y > 2244) & (Y < 2251), .60, NEW)
    return P


def cover(k, K):
    """草帘：平时卷着搭在筐背后的沿上；缩下去就拉过头顶盖住筐口。k=0 卷着，k=K-1 盖严。画在人前面、前帮后面。"""
    P = Pad(2618, 2216, 65, 34); X, Y = P.X, P.Y; u = k / (K - 1); cx, y0 = 2650, 2262; el = np.sqrt(np.clip(1 - ((X - cx) / 28)**2, 0, 1)); dip = 5 * sm(4, 24, cx - X); back = y0 - RIM + dip - OPEN * el; front = y0 - RIM + dip + OPEN * el
    top = back - 1.5; bot = back + 1 + (front + 2.5 - back) * u; right = cx + 15.5 + 2.2 * np.sin(Y * .7) + .35 * (Y - y0 + 24)          # 右边盖不到头：压着半只口袋。人顶起来的包是另一件（帽包）
    m = (X >= cx - 27.5) & (X <= right) & (Y >= top) & (Y <= bot + .8 * np.sin(X * .9)) & (u > 0)
    reed = np.floor((X - cx) / 2.6 + (Y - top) * .06); v = .46 + (N(reed * 3, Y * .15, 3, 3, 33) - .5) * .30 + .22 * (Y < top + 1.6) - .22 * sm(.2, 1, (Y - top) / np.maximum(bot - top, 1)); P.tone(m, np.clip(v, .05, .95), STRAW)
    for f in (.36, .74): z = m & (np.abs((Y - top) / np.maximum(bot - top, 1) - f) < .06 + .02 * (bot - top < 9)); P.tone(z, .50, ROPE)
    r = 3.2 * (1 - u) + 1.2; ry = np.where(u > 0, bot, back - 1); z = (X >= cx - 24 + 2 * (1 - u)) & (X <= right + 1) & (np.abs(Y - ry) < r); P.tone(z, np.clip(.48 - .26 * (Y - ry) / r + (N(X, Y, 2.2, 6, 34) - .5) * .22, .05, .92), STRAW)
    for s in (-12, 11): q = z & (np.abs(X - cx - s) < 1.4); P.tone(q, np.clip(.60 - .2 * (Y - ry) / r, 0, .95), ROPE)
    return P


def hump(k):
    """草帘底下的帽子：顶起一个包。k：0 刚拉过来，1 盖严，2 掀开一条缝，3 眼睛看左，4 眼睛看右。原点 = 人站的那一列、筐底。"""
    P = Pad(-18, -50, 37, 30); X, Y = P.X, P.Y; a = np.abs(X + .5 + .8 * np.sin(Y * .4)); h = (7.6 * (1 - sm(5.8, 9.6, a)) + 4.6 * (1 - sm(12.5, 16.5, a))) * (.86 if k == 0 else 1) - 1.0 * np.exp(-((X + 1) / 2)**2) ; top = -31.5 - h; m = (Y >= top) & (Y <= -24 + 1.5 * np.sin(X * .8)) & (a < 16.5)
    reed = np.floor(X / 2.6 + (Y - top) * .06); v = .47 + (N(reed * 3 + 40, Y * .15, 2, 3, 33) - .5) * .26 - .035 * (np.abs((X / 2.6 + (Y - top) * .06) % 1) < .3) + .30 * (Y < top + 1.6) + .10 * sm(2, 9, X) * (Y < -33) - .24 * np.exp(-((Y + 33.6 - .012 * X * X) / 1.2)**2) * (a < 13) + .20 * np.exp(-((Y + 35.6 - .012 * X * X) / .9)**2) * (a > 6) * (a < 14) - .10 * sm(-34, -28, Y) * (a < 9)          # 帽檐把帘子撑开，檐底下陷进去一道
    P.tone(m, np.clip(v, .06, .97), STRAW)
    if k < 2: return P
    o = 1. if k == 2 else 2.4; d = ((X + .5) / 7.6)**2 + ((Y + 29) / o)**2; P.put(d < 1, WOOD[0]); P.tone((d >= 1) & (((X + .5) / 8.6)**2 + ((Y + 29.6) / (o + 1.2))**2 < 1) & (Y < -29), .66 + .16 * (np.floor(X / 2.6) % 2), STRAW)
    if k > 2:
        for s in (-1, 1): x = s * 3.4 + (-1.4 if k == 3 else 1.4); q = (np.abs(X - x) < 1.1) & (np.abs(Y + 29) < 1.1); P.put(q, (240, 196, 92)); P.put(q & (Y > -29) & (X > x), (196, 132, 58))
    return P


def coat_tail():
    """盖严了还夹在外头的一角大衣，搭在筐沿上。画在前帮前面。原点同上。"""
    P = Pad(-14, -25, 14, 16); X, Y = P.X, P.Y; c = -7.5 + (Y + 21) * -.14; w = 4.2 - .22 * (Y + 21) + .7 * np.sin(Y * .9); m = (np.abs(X - c) < w) & (Y >= -21.5) & (Y < -11.5 + .5 * X * .4); G4 = [(12, 34, 38), (18, 48, 48), (28, 66, 58), (46, 92, 74), (104, 138, 98)]
    f = np.sin((X - c) * 1.25 + Y * .16); i = np.where(f > .5, 3, np.where(f > -.35, 2, 1)); i = np.where(Y < -20, 4, i); i = np.where(np.roll(m, -1, 0) & m, i, 0)
    for n, g in enumerate(G4): P.put(m & (i == n), g)
    return P


def yoke():
    """横担：挑开两边的绳，给人留出地方。圆木，两头刻了槽。"""
    P = Pad(2618, 2176, 65, 14); beam(P, (2623, 2184), (2677, 2184), 5, .32, 51, bend=-1.2, knots=((17, 0),))
    for s in (-1, 1): lash(P, 2650 + s * 25, 2184, 5, 6, False, 5 + s)
    lash(P, 2650, 2183, 8, 7, False, 3); m = P.a[..., 3] > 0; near = sum(np.roll(m, o, ax) for o, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1))); P.cut(m & (near < 2)); return P


def ring(k=3):
    """筐绳和横担的绳碰头的地方：一个铁环，粗绳穿过去打了结。中心就是绳圈。k：绳斜着，结顶上往旁边偏 k-3 像素。"""
    P = Pad(-7, -7, 15, 13); lean = np.round((k - 3) * np.clip(-P.Y - 1, 0, 7) / 6); d = np.hypot(P.X, P.Y); P.tone((d < 3.6) & (d > 1.7), np.where(P.Y < -1, .30, np.where(P.X > 1, .62, .16)), STONE); P.tone((np.abs(P.X - lean) <= 2) & (P.Y >= -7) & (P.Y <= -2), .50 + .2 * (P.Y % 2), ROPE); P.line([(2, -5), (4, -2)], ROPE[6]); return P


def jar():
    """配重：水罐。粗陶，绳络兜着，肩上一圈水印，底下一个木塞。顶上是动滑轮。中线 2706，罐口 y 0。"""
    P = Pad(-20, -24, 41, 66); X, Y = P.X, P.Y; t = Y / 32; w = np.interp(t, [0, .06, .14, .22, .42, .62, .85, 1.], [7, 7.5, 6.2, 9.5, 14.2, 14, 9.6, 6.5]); m = (np.abs(X) <= w) & (Y >= 0) & (Y <= 32); u = np.clip(X / w, -1, 1)
    v = .34 - .20 * u + .22 * sm(.55, 1, -u) + (N(X + 50, Y + 50, 9, 6, 61) - .5) * .16 + .10 * sm(6, 9, 13 - Y) - .08 * sm(.7, 1, t); wet = Y > 13 + (N(X + 9, Y * 0, 4, 3, 2) - .5) * 5; v = np.where(wet, v - .09, v); P.tone(m, np.clip(v, 0, .9), CLAY)
    mark = m & (np.abs(Y - 13 - (N(X + 9, Y * 0, 4, 3, 2) - .5) * 5) < 1); P.tone(mark, np.clip(v + .15, 0, .9), CLAY); lip = (np.abs(X) <= 8) & (Y >= -1) & (Y < 2); P.tone(lip, np.where(Y < 0, .88, .48) - .12 * u, CLAY); P.put((np.abs(X) < 5.6) & (np.abs(Y) < .6), CLAY[1])
    for s in (-1, 1):                                              # 绳络：两边各两股，从肩上斜着兜到肚子底下，绞在一起
        for a, b in ((9, -3), (3.4, 5)): P.line([(s * a * (1 - q) + s * b * q + s * 5.2 * math.sin(q * math.pi) * (1 if a > 5 else .2), 7 + 22 * q) for q in np.linspace(0, 1, 12)], ROPE[6 if s < 0 else 4])
    P.line([(-9.4, 6), (9.4, 6)], lambda n: ROPE[7 if n < 8 else 4], 2)
    P.line([(-5, 29), (5, 29)], ROPE[4])
    for s in (-1, 1): P.line([(s * 9, 6), (s * 8, -4), (s * 2, -11), (0, -13)], ROPE[7 if s < 0 else 4])
    h = (np.abs(X) < 2.2) & (Y >= -21) & (Y < -10); P.tone(h, .30 + .22 * (X < -1), WOOD); P.put((np.hypot(X, Y + 19) < 1.3), ROPE[9])                # 动滑轮的夹板，下头一个铁环扣着绳络
    d = np.hypot(X, Y + 11); P.tone((d < 3) & (d > 1.5), np.where(Y < -11, .8, .4), ROPE)
    z = (np.abs(X) < 2.6) & (Y > 31) & (Y < 36); P.tone(z, np.where(X < -1, .6, .34), NEW); return P


def mat():
    """右边那只小兜：一领厚草席，前沿串一根粗绳，两头收成一束拴住，肚子里积了一层碎草，几棵掉下来的菜半埋着。跑过了头的人落在这里。
    按一条直线画（草席面在第 20 行），坠多深由程序一列一列放。"""
    x0, w = 2701, 50; P = Pad(x0, 0, w, 42); X, Y = P.X, P.Y; g = lambda k, s=9.: N(X, X * 0 + k * 9, s, 3, k); q = np.clip(np.minimum(X - x0, x0 + w - 1 - X) / 15, 0, 1); q = q * (2 - q); F_ = 20
    heap = np.exp(-((X - 2716) / 11)**2) * 4.4 + np.exp(-((X - 2736) / 7)**2) * 2.4; hay = F_ - 1 - (1.4 + heap + 2.6 * g(1, 8.) + 1.6 * g(2, 2.4)) * q
    for x, r, R, s in ((2711, 4.8, LEAF, .10), (2731, 4.2, CLAY, .16), (2738, 4., LEAF, .06)):      # 菜：先放，草再盖住下半截
        cy = F_ - 4 - r * .35; d = np.hypot(X - x, (Y - cy) * 1.12) + (N(X, Y, 2.4, 2.4, int(x)) - .5) * 1.4; z = d < r; vein = np.abs((X - x) - (Y - cy) * .25 * np.sign(X - x)) % 3.2 < .8
        P.tone(z, np.clip(.36 + s + .30 * (cy - Y) / r + .10 * (vein & (R is LEAF)) + .22 * (d > r - 1.2) * (Y < cy), .1, .95), R)
    m = (Y >= hay) & (Y < F_ + 3); lean = N(X, X * 0, 11, 3, 72) * 3 - 1.5; blade = N(X + (Y - F_) * lean, X * 0, 1.5, 3, 71); depth = np.clip((Y - hay) / 7, 0, 1)
    P.tone(m, np.clip(.56 + (blade - .5) * .42 - .34 * depth + .22 * (Y < hay + 1.3), .06, .97), STRAW)
    th = 1.5 + 9.5 * q**.8 + 1.6 * (g(3, 13.) - .5); lo = F_ + th; b = (Y >= F_) & (Y < lo); k = (Y - F_) / np.maximum(th, 1); pleat = np.sin((X - x0) / 4.4 + 2.2 * g(6, 21.) * 3 + k * .5); weft = (Y + np.floor(X / 5 + g(4, 7.))) % 3 < 1
    P.tone(b, np.clip(.46 - .30 * k + .07 * pleat * k + .05 * weft + .16 * sm(.78, 1, k) * (pleat > .2) + (N(X, Y, 17, 6, 9) - .5) * .16, .03, .8), STRAW)      # 兜肚子：越往下越暗，几道往两头收的褶
    fr = (Y >= lo) & (Y < lo + 5 * sm(.45, .9, N(X, X * 0, 1.7, 3, 13)) * sm(.42, .62, N(X, X * 0, 13, 3, 14))); P.tone(fr, .22, STRAW)
    e = (Y >= F_ - 1) & (Y < F_ + 2); P.tone(e, np.where(Y < F_, .86, np.where(Y < F_ + 1, .56, .26)) - .14 * ((X * .5 + Y) % 4 < 1), ROPE)      # 前沿的粗绳
    for x in (2703, 2724, 2747): z = (np.abs(X - x) < 2) & (Y >= F_ - 2) & (Y < F_ + 4); P.tone(z, np.where(Y < F_ - 1, .8, .45) - .1 * (X > x), ROPE)      # 绑住的几处
    return P


def wing(side, k, K):
    """接人的草席帘子，一扇。一头用绳铰在木头上，几根竹梢托着一领草席，另一头空着，够不到筐绳。筐从上头来把它压下去，从底下来把它顶起来，筐过去它自己弹平。
    side：1 往右伸（铰在左边柱上），-1 往左伸。k：角度，正中那格是平的，0 朝天，最后一格垂到底。中心是铰的那一点。"""
    n = 47; P = Pad(-n, -n, 2 * n + 1, 2 * n + 1); th = math.radians((k - K // 2) * 80 / (K // 2)); c, s = math.cos(th), math.sin(th); X, Y = P.X * side, P.Y; u = X * c + Y * s; v = -X * s + Y * c; L = 39
    up = c * .8 + s * side * .5                                       # 草席面朝不朝太阳
    tip = L - 1.5 - 5 * N(v * 1.3, v * 0, 1.2, 3, 61 + side)
    m = (v >= 1) & (v < 3.6 - .6 * u / L) & (u > 1) & (u < tip - 1 - 5 * N(v, v * 0, 1.2, 3, 66)); P.tone(m, .13 + .10 * (N(u, v, 5, 2, 67 + side) > .55), STRAW)      # 草席背面，背着光，竹梢只露一点
    for q in (13.5, 30.5): m = (np.abs(u - q) < 3.5 + (q > 20)) & (np.abs(v - 3 + .02 * u) < .8); P.tone(m, .46, NEW)
    top = -2.2 - 1.6 * N(u, u * 0, 6, 3, 62 + side) * np.clip(u / 6, 0, 1); m = (v >= top) & (v < 1.7) & (u > 1) & (u < tip); reed = N(u + v * .8, v * 0, 1.7, 3, 63 + side)
    P.tone(m, np.clip(.50 + .16 * up - .18 * (v + 1) / 2 + (reed - .5) * .30 + .34 * (v < top + 1.1) * (up > .2), .06, .97), STRAW)
    low = 1.7 + 9 * sm(.48, .95, N(u, u * 0, 1.6, 3, 64 + side)) * sm(.35, .6, N(u, u * 0, 9, 3, 65)); m = (v >= 1.7) & (v < low) & (u > 5) & (u < tip) & (P.a[..., 3] == 0); P.tone(m, .24, STRAW)      # 漏下来的草
    for q in (9, 23): m = (np.abs(u - q) < 1.1) & (v > top - .3) & (v < 4.6); P.tone(m, np.where(v < 0, .74, .40), ROPE)      # 草席绑在竹梢上
    d = np.hypot(X, Y - 1); P.tone(d < 3.2, np.clip(.62 - .13 * (Y - 1) + .10 * (Y % 2), .15, .9), ROPE); P.tone((d < 3.2) & (d > 2.3) & (Y > 1), .22, ROPE); return P


def bracket():
    """挂铃的短木：从柱子上斜出来，绑两道绳，头上刻个槽。"""
    P = Pad(2590, 2192, 44, 30); beam(P, (2598, 2209), (2624, 2202), 3.6, .36, 71, R=NEW, taper=.2); lash(P, 2601, 2208, 10, 7, True, 72); lash(P, 2622, 2203, 3, 6, False, 73); return P


def bell(k, K):
    """陶铃：红陶的小钟，肚子上一圈绳纹，底下露出铃舌。中心是挂它的那一点。K 的后一半是有人走近时朝太阳那边亮起来的样子。"""
    half = K // 2; lit = k >= half; q = math.radians((k % half - half // 2) * 9); P = Pad(-11, -2, 23, 19); X, Y = P.X * math.cos(q) + P.Y * math.sin(q), -P.X * math.sin(q) + P.Y * math.cos(q)
    P.tone((np.abs(X) < .8) & (Y > -1) & (Y < 3.5), .5, ROPE); w = 1.8 + 3.4 * np.clip((Y - 3) / 8, 0, 1)**.7 + .9 * (Y > 10.2); m = (np.abs(X) <= w) & (Y >= 3) & (Y < 12); P.tone((np.abs(X) < 1.2) & (Y >= 12) & (Y < 14), .3, WOOD)
    P.tone(m, np.clip(.46 + .10 * X / 4 - .02 * (Y - 7) + np.where(X > w - 1.5, .30 + .1 * lit, 0) + (N(X, Y, 3, 3, 74) - .5) * .12 + .10 * lit, .06, .97), CLAY); P.tone(m & (np.abs(Y - 8) < .7), .34 + .2 * lit, CLAY)
    if lit: P.put(m & (X > w - 1.2) & (Y < 11), ROPE[11])
    return P


def grip(k, K):
    """拉手：一截磨亮的短木，缠着红布，和绞盘上那根红把手一样，看得出是同一套。中心是绳子系它的地方。k=1 是有人走近时的样子。"""
    P = Pad(-6, -1, 13, 15); X, Y = P.X, P.Y; m = (np.abs(X) <= 2.4 - .5 * (np.abs(Y - 6) > 4)) & (Y >= 1) & (Y < 12); P.tone(m, np.clip(.40 + .16 * X / 2 + .1 * k, 0, .95), NEW); c = m & (Y > 3) & (Y < 9); P.put(c, lch(.40 + .06 * k, .115, 30)); P.put(c & (X > 0), lch(.56 + .08 * k, .125, 36)); P.put(c & (np.abs(Y - 6) < .6) & (X < 1), lch(.33, .10, 28))
    P.tone((np.abs(X) < 1.2) & (Y < 2), .55, ROPE); z = (np.abs(X + 3 - (Y - 8) * .3) < 1) & (Y >= 8) & (Y < 12); P.put(z, lch(.44 + .06 * k, .115, 32))
    if k: P.put(m & (X > 1.4) & (Y > 1), ROPE[11])
    return P


def spout():
    """崖里伸出来的陶管，两节套着。下面这节搭在梁头底下绑住，口子斜着伸到罐口上头。画在叶子前面。上面那节从石头里出来，在叶子后面。"""
    P = Pad(2700, 2092, 60, 84); beam(P, (2755, 2140), (2729, 2163), 7.6, .40, 81, R=CLAY, rim=.90); lash(P, 2739, 2149, 5, 12, False, 7); lash(P, 2751, 2142, 10, 5, True, 9); u, w = (P.X - 2728.5) * .75 - (P.Y - 2163.5) * .66, (P.X - 2728.5) * .66 + (P.Y - 2163.5) * .75; d = np.hypot(u / 2.6, w / 4.6); P.tone(d < 1.25, np.where(P.Y < 2162, .84, .52), CLAY); P.put(d < .75, CLAY[1]); P.tone((np.abs(P.X - 2726) < 1.6) & (np.abs(P.Y - 2167) < 1), .62, CLAY); return P


def spout_up():
    """上面那节：从崖里凿的洞出来，洞口糊了一圈泥，下头套进下面那节。"""
    P = Pad(2700, 2092, 60, 84); X, Y = P.X, P.Y; d = np.hypot((X - 2752) / 7.4, (Y - 2106) / 5.6) + (N(X, Y, 4, 4, 21) - .5) * .34; P.tone(d < 1.15, np.clip(.30 - .22 * (Y - 2106) / 6 + .24 * (N(X, Y, 3, 3, 22) - .5), .05, .7), STONE); P.tone(d < .72, .02, WOOD)
    B = Pad(2700, 2092, 60, 84); beam(B, (2752, 2107), (2753, 2143), 8, .32, 83, R=CLAY, rim=.86); B.cut((B.Y < 2107 + 1.6 * np.sqrt(np.clip(1 - ((B.X - 2752) / 4.5)**2, 0, 1)) - 1.6)); lash(B, 2751, 2122, 9, 4, True, 31); P.over(B); return P


def pole():
    """兜的木杆：从码头斜撑上伸出去，右头用绳拉到梁头。画在兜后面。罐里放的水打在上面，湿了一截，长了青苔。"""
    P = Pad(2536, 2268, 224, 100); beam(P, (2542, 2296), (2758, 2337), 6, .26, 91, taper=.3, bend=1.5, knots=((60, 1), (140, -1))); wet = (P.a[..., 3] > 0) & (np.abs(P.X - 2715) < 11 + 5 * (N(P.X, P.Y, 3, 2, 8) - .5)) & (P.X > 2620); P.tone(wet, .16 + .12 * (P.Y < 2328), WOOD); P.tone(wet & (N(P.X, P.Y, 3, 2, 12) > .62) & (P.Y < 2329), .46, LEAF)
    beam(P, (2609, 2270), (2608, 2345), 6, .26, 93); [beam(P, (2602.5, y), (2615.5, y + s), 2.6, .34, int(y), R=NEW) for y, s in ((2277, 1), (2286, 0), (2296, 1), (2318, 1), (2327, 0))]; lash(P, 2609, 2309, 11, 8, True, 9); lash(P, 2548, 2298, 10, 8, True, 4); beam(P, (2606, 2338), (2621, 2337), 4, .34, 96, R=NEW); lash(P, 2609, 2337, 10, 6, True, 5); lash(P, 2752, 2336, 7, 9, False, 6)
    beam(P, (2702, 2324), (2701, 2342), 4.4, .30, 97); lash(P, 2702, 2327, 8, 6, True, 98); return P                    # 两扇帘子各铰在一截短木上


def left_post():
    """码头板下左边那根柱：本来下头是空的，接长一截，落在斜撑上，两道绳绑住。"""
    P = Pad(2434, 2306, 24, 48); beam(P, (2446, 2308), (2446, 2347), 6, .26, 95); lash(P, 2446, 2314, 9, 5, True, 21); return P


def stay_tie():
    """斜绳拴在梁上的那个结。只有码头这处有斜绳，所以单独一件。"""
    P = Pad(2722, 2132, 22, 26); tie(P, G["stay"], 5); return P


def under_ties():
    """板底下那两处绑绳，要压在码头自己的斜撑前面。"""
    P = Pad(2434, 2284, 126, 72); lash(P, 2446, 2343, 10, 11, True, 22); lash(P, 2548, 2297, 12, 10, True, 4); return P


def fender():
    """板头的护木：筐天天在这儿蹭，磨得发亮。"""
    P = Pad(2620, 2254, 10, 34); m = (np.abs(P.X - 2625) < 2.2 - .5 * (np.abs(P.Y - 2270) > 13)) & (np.abs(P.Y - 2270) < 14.5); P.tone(m, .34 + np.where(P.X > 2625, .22 + .3 * (np.abs(P.Y - 2266) < 7), 0) + (N(P.X, P.Y, 1.5, 9, 41) - .5) * .2, NEW); [P.tone(m & (np.abs(P.Y - y) < 1.2), .5, ROPE) for y in (2261, 2279)]; return P


def coil():
    """盘着的绳：一圈摞一圈，中间空着，最上面一圈看得见里头。绳头从上面搭下来，拖在板上。"""
    P = Pad(2490, 2240, 44, 24); X, Y = np.floor(P.X), np.floor(P.Y); cx = 2510
    def strand(a, b, y0, ph):
        for j, v in enumerate((.74, .55, .36)):
            y = y0 + j + np.where(np.abs(X - (a + b) / 2) > (b - a) * .32, -1, 0); m = (Y == y) & (X >= a + (j != 1)) & (X <= b - (j != 1)); P.tone(m, np.clip(v + .10 * (X - cx) / 16 - .20 * ((X + j * 2 + ph) % 6 == 0) - .10 * (X < a + 2) + (N(X, Y, 7, 3, ph) - .5) * .10, .06, .95), ROPE)
    for i, (a, b) in enumerate(((2495, 2526), (2494, 2525), (2496, 2526))): strand(a, b, 2259 - i * 3, i * 2 + 1)
    d = np.hypot((X - cx) / 13.5, (Y - 2250) / 3.6); m = (d <= 1.06); P.tone(m, np.clip(.60 + .22 * (Y < 2249) + .10 * (X - cx) / 13 - .20 * ((X + Y * 2) % 6 == 0), .1, .95), ROPE); P.tone(d < .62, .10, ROPE); P.tone((d < .62) & (Y > 2250), .26, ROPE)
    pts = [(2516, 2247), (2520, 2248), (2523, 2250), (2525, 2253), (2526, 2257), (2528, 2260), (2532, 2260.6)]
    for o, v in ((2, .14), (1, .46), (0, .80)): P.line([(x, y + o) for x, y in pts if y + o < 2262.4], lambda n, v=v: ROPE[int(np.clip(v - .2 * (n % 6 == 0), 0, .99) * 12)], 1)
    P.put((np.abs(X - 2532) < 1.5) & (np.abs(Y - 2261) < 1.5), ROPE[3]); return P


def planter():
    """码头上种菜的筐：和吊的那只同一个人编的，矮一点、旧一点，沿上缺了一口。一丛阔叶，朝太阳那边的叶尖透亮。"""
    P = Pad(2452, 2218, 40, 45); X, Y = P.X, P.Y; cx, y0, y1 = 2471, 2262, 2240
    for i, (deg, ln, wd, lt) in enumerate(((158, 14, 3.2, .20), (24, 15, 3.4, .30), (128, 15, 3.6, .26), (52, 16, 3.8, .38), (104, 17, 3.8, .30), (76, 15, 3.6, .44), (143, 9, 3.6, .36), (35, 10, 3.8, .50), (92, 9, 4.2, .42))):      # 叶子：后面的暗，前面的亮
        an = math.radians(deg); bx, by = cx + 5 * math.cos(an), y1 + 1; ux, uy = math.cos(an), -math.sin(an); s = ((X - bx) * ux + (Y - by) * uy) / ln; c = -(X - bx) * uy + (Y - by) * ux - 2.2 * np.clip(s, 0, 1)**2 * (1 if ux > 0 else -1); hw = wd * np.sin(np.clip(s, 0, 1) * math.pi)**.7 * (1.15 - .4 * s); m = (s > 0) & (s < 1) & (np.abs(c) <= hw)
        P.tone(m, np.clip(lt + .14 * s - .10 * (np.abs(c) < .6) + .12 * (c * (1 if ux > 0 else -1) < 0) + .22 * ((s > .72) & (X > cx - 2)), .05, .95), LEAF)
    t = np.clip((Y - y1) / (y0 - y1), 0, 1); w = 10.5 + 3.4 * (1 - t)**.8 + .8 * np.sin(t * math.pi); u = np.clip((X - cx) / w, -1, 1); m = (np.abs(X - cx) <= w) & (Y >= y1) & (Y <= y0 - 1.6 * (1 - np.sqrt(1 - u * u * .98))); ang = np.arcsin(u); f = ang * 4.2 + 40; col = np.floor(f); fx = f - col; yy = Y + 1.0 * np.sin(ang * 4.2 * math.pi) * .5; row = np.floor(yy / 3); fy = yy - row * 3
    body = .27 + .24 * sm(.5, 1, u) - .06 * t + (N(X, Y, 15, 9, 47) - .5) * .16; tuck = (np.where((col + row) % 2 == 0, fx, 1 - fx) < .22) & (N(col * 3, row * 3, 4, 4, 48) > .38); P.tone(m, np.clip(body + (N(row * 5, col * 0, 3, 3, 49) - .5) * .12 + np.where(fy < 1, .07, np.where(fy >= 2, -.07, 0)) - np.where(tuck, .08, 0), .03, .8), WICK)
    lip = y1 + 1.2 * np.sin((X - cx) * .5) * .4 + 2.4 * np.exp(-((X - 2463) / 2.4)**2); rr = (np.abs(X - cx) <= 14.6) & (Y >= lip - 1.6) & (Y < lip + 1.8); P.tone(rr, np.where(Y < lip - .5, .84, np.where(Y < lip + .8, .54, .26)) - .12 * ((X * .5 + (Y - lip) * .9) % 4 < 1.1), WICK); P.tone(m & (np.abs(Y - 2254) < 1.4), np.clip(body + .06, 0, .9), WICK); return P


def sheet(fs):
    h, w = fs[0].a.shape[:2]; a = np.zeros((h, w * len(fs), 4), np.uint8)
    for i, f in enumerate(fs): a[:, i * w:i * w + w] = f.a
    return a


KS, KD, KL = 24, 40, 5
def parts():
    B, F = frame(); T, U = trestle(); b, f = basket()
    for x, y, r in (G["s_drum"], G["s_far"]): cheeks(B, x, y, r, 2146, False); cheeks(F, x, y, r, 2146)
    for x, y, r in (G["j_drum"], G["j_far"]): cheeks(B, x, y, r, 2138, False); cheeks(F, x, y, r, 2138)
    one = {"架后": B, "架前": F, "腿后": T, "腿前": U, "筐后": b, "筐前": f, "横担": yoke(), "罐": jar(), "兜": mat(), "陶管": spout(), "陶管上": spout_up(), "杆": pole(), "左柱": left_post(), "铃架": bracket(), "斜绳结": stay_tie(), "板下绑绳": under_ties(), "护木": fender(), "绳盘": coil(), "花筐": planter()}; q = {}
    for k, p in one.items(): q[k] = dict(img=p.a, at=[p.x0, p.y0], size=[p.w, p.h], cells=1)
    for k, fs in {"轮6": [sheave(6, i, KS, 3) for i in range(KS)], "轮7": [sheave(7, i, KS, 4) for i in range(KS)], "鼓": [drum(i, KD) for i in range(KD)], "鼓后": [rim(i, KD) for i in range(KD)], "小轴": [spool(i, KD) for i in range(KD)], "靴": [shoe(i, KL) for i in range(KL)], "货": [goods(0), goods(1), greens(0), greens(1)], "席左": [wing(1, i, 21) for i in range(21)], "席右": [wing(-1, i, 21) for i in range(21)], "铃": [bell(i, 18) for i in range(18)], "拉手": [grip(i, 2) for i in range(2)],
                 **{n: [wrap(*w, i) for i in range(7)] for n, w in {"绕上左": (6, 1, 180, 270), "绕上右": (6, 1, 270, 360), "绕下左": (6, 3, 180, 270), "绕下右": (7, 3, 270, 360), "绕罐": (6, 1, 0, 180), "绕鼓": (15, 3, 0, 215)}.items()}, "刹车": [lever(i, KL) for i in range(KL)], "草帘": [cover(i, KL) for i in range(KL)], "帽包": [hump(i) for i in range(5)], "衣角": [coat_tail()], "铁环": [ring(i) for i in range(7)]}.items(): q[k] = dict(img=sheet(fs), at=[fs[0].x0, fs[0].y0], size=[fs[0].w, fs[0].h], cells=len(fs))
    return q


def save():
    q = parts(); W = max(v["img"].shape[1] for v in q.values()); rows, y = [], 0; x = h = 0; J = {}
    W = min(W, 2048) if W <= 2048 else W
    for k, v in sorted(q.items(), key=lambda t: -t[1]["img"].shape[0]):
        ih, iw = v["img"].shape[:2]
        if x + iw > W: y += h + 1; x = h = 0
        J[k] = dict(cell=[x, y, v["size"][0], v["size"][1]], cells=v["cells"], at=v["at"]); rows.append((x, y, v["img"])); x += iw + 1; h = max(h, ih)
    A = np.zeros((y + h, W, 4), np.uint8)
    for x, y, g in rows: A[y:y + g.shape[0], x:x + g.shape[1]] = g
    OUT.mkdir(parents=True, exist_ok=True); Image.fromarray(A).save(OUT / "图.png"); (OUT / "件.json").write_text(json.dumps(dict(_comment="吊篮的零件：cell = 图.png 里的一格，cells = 往右几格，at = 左上角（沟坐标；轮子、鼓、罐是相对自己的中心）。画.py 出的，别手改。", parts=J), ensure_ascii=False, indent=1)); print("图", A.shape, len(J), "件")


if __name__ == "__main__": save()
