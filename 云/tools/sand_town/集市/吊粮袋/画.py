#!/usr/bin/env python3
"""粮行房顶吊粮袋的机器。坐标是镇坐标（房顶 y 170、街面约 309、河床约 957，粮袋一路在 x 9200）。
  python3 -B 画.py [河床|过街|到顶]     出 云/art/sand_town/集市/吊粮袋/静图/，不写就三张都出。不开 Godot
  python3 -B 画.py 袋子               出 袋子.png、袋子.json（空到满 12 格）
机器：房顶边上两根木头扎成人字、斜着探出去，尖上吊一只滑轮。粮袋的绳过了滑轮绕在大轮上；大轮的细轴上反着绕另一根绳，吊一兜土坯，挂在墙前头。
大轮转一圈，袋子走八步，土坯只走一步：袋子漏轻了，土坯往下坠，袋子就上去；换一袋满的，袋子自己下来，把土坯提回去。
人字架往外栽，后头一根绳拽着，绑死在望台右腿的脚上，脚边压一摞土坯。"""
import importlib.util, json, math, os, sys
from pathlib import Path
import numpy as np
from PIL import Image

CLOUD = Path(__file__).resolve().parents[4]; STEAM = CLOUD.parent / "云/planets"; OUT = CLOUD / "art/sand_town/集市/吊粮袋/静图"
spec = importlib.util.spec_from_file_location("lift_art", CLOUD / "tools/sand_town/凉沟/吊篮/画.py"); A = importlib.util.module_from_spec(spec); spec.loader.exec_module(A)
A.SUN = (9232, 110); N, Pad, ramp, sm = A.N, A.Pad, A.ramp, A.sm; WOOD, NEW, ROPE = A.WOOD, A.NEW, A.ROPE
BAG = ramp([(.25, .040, 34), (.35, .056, 44), (.46, .068, 52), (.58, .076, 62), (.72, .080, 72), (.92, .058, 84)], 14)
MUDB = ramp([(.27, .046, 34), (.38, .064, 42), (.50, .078, 48), (.62, .082, 58), (.76, .076, 68), (.93, .052, 80)], 12)
RICE = ramp([(.56, .100, 66), (.68, .118, 76), (.80, .120, 84), (.94, .080, 92)], 8)

X = 9200                                                                      # 粮袋的绳
ROOF, STREET, BED = 170, 309, 957
TIP = (9191, 80); PULL = (9194, 104, 6); WHEEL = (9160, 147, 14); AXLE = 1.75
TOP, LOW = 172, 912                                                           # 袋口（人坐的地方）到顶、到底
NET = -3                                                                      # 土坯绳从轴的左边挂下来：大绳从左上头拽，土坯在左下头坠，两样才较着劲
net_top = lambda y: 181 + (LOW - y) / 8                                       # 土坯兜的顶：袋子走八步它走一步


def rope3(P, x, y0, y1, turn=0.):
    """竖着的粗绳，三格宽，绞着的纹一股一股斜过去。"""
    Y = P.Y; m = (Y >= y0) & (Y <= y1); u = P.X - x
    for k, v in ((0, .30), (1, .56), (2, .80)): z = m & (np.abs(u - k + 1) < .5); f = ((Y + turn + k * 1.4) % 6) / 6; P.tone(z, np.clip(v - .16 * (f < .34), 0, .95), ROPE)


def rope2(P, pts):
    """斜着的绳，两格：上头亮、底下暗。"""
    P.line(pts, tuple(int(v) for v in ROPE[3]), 2); P.line(pts, tuple(int(v) for v in ROPE[8]), 1)


def stay(P, a, b, slack=0.):
    """后拽绳：绷紧是直的，松了中间垂下来。一列一列画，上亮下暗，陡的地方接满，不断。"""
    (xa, ya), (xb, yb) = (a, b) if a[0] < b[0] else (b, a); f = lambda x: ya + (yb - ya) * (x - xa) / (xb - xa) + 4 * slack * (x - xa) * (xb - x) / (xb - xa)**2
    for x in range(int(xa), int(xb) + 1):
        y0, y1 = sorted((round(f(max(x - .5, xa))), round(f(min(x + .5, xb)))))
        for y in range(y0, y1 + 2): P.a[y - P.y0, x - P.x0] = (*ROPE[8 if y == y0 else 6 if y <= y1 and y1 > y0 else 3], 255)


def tangent(a, b):
    """两只轮子同一边（左上边）的切线，两头各贴在轮沿上。"""
    (ax, ay, ra), (bx, by, rb) = a, b; d = math.hypot(bx - ax, by - ay); t = math.atan2(by - ay, bx - ax); q = math.acos((ra - rb) / d); w = t - q
    return (ax + ra * math.cos(w), ay + ra * math.sin(w)), (bx + rb * math.cos(w), by + rb * math.sin(w))


def bricks(P, rows, base, seed=0):
    """晒干的土坯，一块一块码。rows：从底下往上，每排 [左边 x…]。大小有出入，角磨圆了，不画深缝。"""
    y = base
    for r, xs in enumerate(rows):
        hh = 6
        for i, x in enumerate(xs):
            w = 9 + (seed + i * 5 + r * 3) % 2; a, b = P.X - x - (w - 1) / 2, P.Y - y + (hh - 1) / 2; m = (np.abs(a) <= (w - 1) / 2) & (np.abs(b) <= (hh - 1) / 2) & ~((np.abs(a) > (w - 1) / 2 - .6) & (np.abs(b) > (hh - 1) / 2 - .6) & ((i + r + seed) % 3 != 1))
            v = .40 + .05 * ((i * 7 + r * 5 + seed) % 3 - 1) + .20 * (N(P.X, P.Y, 4, 3, seed + 4) - .5) - .14 * (b > 1.6) + .30 * (b < -2) + .14 * (a > (w - 1) / 2 - .8); P.tone(m, np.clip(v, .05, .95), MUDB)
        y -= hh


def wheel(P, y, rise=None):
    """大轮：两圈木沿夹着绳槽，六根辐条，边上磨亮。y = 袋口多高，定转到哪儿。"""
    x0, y0, r = WHEEL; dx, dy = P.X - x0, P.Y - y0; d = np.hypot(dx, dy); a = np.arctan2(dy, dx); go = -(LOW - y if rise is None else rise) / r
    P.tone((d <= r - 3) & (d > r - 4.2), .18, WOOD)
    for k in range(6):
        q = go + k * math.pi / 3; u, v = dx * math.cos(q) + dy * math.sin(q), -dx * math.sin(q) + dy * math.cos(q); m = (u > 1) & (d < r - 2) & (np.abs(v) < 1.35 - .3 * u / r); P.tone(m, np.clip(.36 - .16 * v * math.cos(q) + .14 * (N(u, v * 0 + k, 7, 3, 21) - .5), .1, .8), WOOD)
    m = (d <= r + .4) & (d > r - 3); lit = np.cos(a - math.radians(-42)); P.tone(m, np.clip(.36 + .24 * lit + .12 * (N(a * 9 + 40, d, 5, 2, 22) - .5) + .28 * ((d > r - .7) & (lit > .15)), .08, .92), WOOD)
    for k in range(6): q = go + k * math.pi / 3 + .5; P.tone((np.abs(dx - (r - 1.4) * math.cos(q)) < .6) & (np.abs(dy - (r - 1.4) * math.sin(q)) < .6), .14, WOOD)      # 拼沿子的木钉
    far = (LOW - y) / (LOW - TOP)      # 绳子一圈圈绕在槽里：袋子越高绕得越多，鼓出沿子
    P.tone((d <= r - .9 + 1.5 * far) & (d > r - 2.2), np.clip(.46 + .22 * lit - .12 * (((a * r + go * r) % 4) < 1.2), .1, .9), ROPE)


def hub(P):
    x0, y0, _ = WHEEL; d = np.hypot(P.X - x0, P.Y - y0); P.tone(d <= 3.6, np.clip(.34 - .05 * (P.Y - y0) + .05 * (P.X - x0), .1, .8), WOOD); P.tone(d <= 1.3, .78, ROPE)


PARTS = ("后绳", "架", "轮", "腿", "兜绳", "兜", "坯0", "坯1", "坯2")                   # 从后往前
def machine(y, tug=0, rise=None, net_y=None, nx=0, dip=0, slack=0, hop=None, only=PARTS):
    """整架机器，袋子除外。y = 袋口多高；tug = 吃力，土坯跳起几格。会动的时候（动.py）另给：rise 袋子升了多高，net_y、nx 土坯兜在哪，dip 架子尖低几格，slack 后拽绳垂几格，hop 三层土坯各跳几格。only 只画哪几样（装.py 一样一样出图用）。"""
    P = Pad(9080, 60, 160, 260); x0, y0, r = WHEEL; foot = (9131, 150); hop = hop or (tug, tug, tug); TIP = (globals()["TIP"][0], globals()["TIP"][1] + dip); PULL = (globals()["PULL"][0], globals()["PULL"][1] + dip, 6)
    # 后头拽着的绳：一头在人字架尖上绕两圈，一头在望台右腿脚上绕三圈，绳尾压在土坯底下
    if "后绳" in only: stay(P, (TIP[0] - 2, TIP[1] + 3), (foot[0] + 2, foot[1]), slack)
    # 人字架：远的那根先画。两只脚各卡在一块凿了窝的木墩里，中间一根横档。滑轮吊在尖上，两片木夹板
    if "架" in only:
        A.lash(P, foot[0], foot[1] + 1, 9, 8, True, 3); P.line([(foot[0] - 3, foot[1] + 5), (foot[0] - 5, foot[1] + 9), (foot[0] - 5, foot[1] + 14)], tuple(int(v) for v in ROPE[5]), 1)
        A.beam(P, (9148, 168), (9196, 71 + dip), 5, base=.26, sd=4, taper=.22, bend=-1.2, knots=((38, .6),)); A.beam(P, (9173, 168), (9189, 69 + dip), 5.6, base=.33, sd=9, taper=.25, bend=.9, knots=((30, -.7), (61, .5)))
        A.beam(P, (9160, 143), (9180, 141), 3.2, base=.34, sd=14); [A.lash(P, x, y_, 6, 6, True, s_) for x, y_, s_ in ((9161, 143, 5), (9177, 141, 6))]
        for x, s_ in ((9148, 3), (9172, 5)): Z = (np.abs(P.X - x) <= 6) & (P.Y >= 165 + (np.abs(P.X - x) > 5.2)) & (P.Y <= 170); P.tone(Z, np.clip(.34 + .30 * (P.Y < 166) - .10 * (P.Y > 168) + .16 * (N(P.X, P.Y, 6, 2, s_) - .5) + .12 * (P.X > x + 5), .1, .9), WOOD)
        px, py, pr = PULL; P.line([(TIP[0] + 1, TIP[1]), (px, py - pr - 1)], tuple(int(v) for v in ROPE[6]), 2); a, b = tangent((x0, y0, r), PULL); P.line([(round(a[0]), round(a[1])), (round(b[0]), round(b[1]))], tuple(int(v) for v in ROPE[7]), 2)
        d = np.hypot(P.X - px, P.Y - py); P.tone(d <= pr + .5, np.clip(.50 + .05 * (P.X - px) - .06 * (P.Y - py), .2, .92), ROPE); P.tone(d <= pr - 1.3, np.clip(.30 - .05 * (P.Y - py), .1, .7), WOOD); Z = (np.abs(P.X - px) <= 1.6) & (P.Y > py - pr - 3) & (P.Y < py + 4); P.tone(Z, np.clip(.40 + .16 * (P.X > px + .6), 0, 1), WOOD); P.tone(d < 1, .86, ROPE)
        A.lash(P, TIP[0], TIP[1], 11, 9, True, 2)
    # 大轮、两根撑它的短腿、轴；轴上的绳往下挂着土坯兜，挂在墙前头
    if "轮" in only: wheel(P, y, rise)
    if "腿" in only:
        for x1, s_ in ((9152, 6), (9168, 8)): A.beam(P, (x1, 170), (x0 + (.6 if x1 > x0 else -.6), y0 - 1), 3.4, base=.36, sd=s_)
        A.beam(P, (9149, 169), (9171, 169), 3, base=.36, sd=17); hub(P)
    t = round(net_top(y)) - tug if net_y is None else round(net_y); nx = round(nx); q = x0 + NET
    if "兜绳" in only: P.line([(q, y0), (q + nx, t)], tuple(int(v) for v in ROPE[7]), 1); P.line([(q + 1, y0 + 1), (q + 1 + nx, t)], tuple(int(v) for v in ROPE[2]), 1)
    if "兜" in only: net(P, q + nx, t)
    for i, xs in enumerate(((9113, 9122, 9131), (9117, 9127), (9122,))):
        if f"坯{i}" in only: bricks(P, [()] * i + [xs], 170 - round(hop[i]), 3)
    return P


WINDOW = (9127, 9150, 196, 234)                                               # 二楼门洞里头的左右上下
def pole(tip=None):
    """二楼门洞里伸出来的钩竿：袋子漏空了，里头的人拿它把空袋勾进去、把满的递出来。平时（tip 不写）搭在墙上的木橛子上。"""
    P = Pad(9110, 140, 110, 100); rest = tip is None; tip = tip or (9187, 203); hx, hy = 9142, 226; d = max(math.hypot(tip[0] - hx, tip[1] - hy), 1); ux, uy = (tip[0] - hx) / d, (tip[1] - hy) / d
    A.beam(P, (tip[0] - ux * 78, tip[1] - uy * 78), (tip[0] - ux * 3, tip[1] - uy * 3), 2.6, base=.40, sd=23, taper=.25); a, b, c, e = WINDOW; inside = (P.X >= a) & (P.X <= b) & (P.Y >= c) & (P.Y <= e); back = (P.X - hx) * ux + (P.Y - hy) * uy < 6
    P.cut(back & ~inside); Z = back & (P.a[..., 3] > 0); P.a[Z, :3] = P.a[Z, :3] * np.clip(.40 + (P.X[Z] - 9127) / 60, 0, .8)[:, None]
    x, y = round(tip[0]), round(tip[1]); P.line([(x - 4, y + 2), (x, y), (x + 3, y + 2), (x + 2, y + 6), (x - 1, y + 7)], tuple(int(v) for v in WOOD[3]), 2); P.line([(x - 4, y + 2), (x, y), (x + 3, y + 1)], tuple(int(v) for v in WOOD[9]), 1)
    A.beam(P, (9168, 219), (9172, 212), 3, base=.30, sd=24); rest and A.lash(P, 9169, 213, 5, 5, True, 9); return P


def net(P, x, t):
    """吊土坯的兜：一块木托板，两排土坯，四根绳兜上来在顶上打一个结。"""
    b = t + 27; bricks(P, [(x - 9, x), (x - 8, x + 1)], b - 1, 8); P.tone((np.abs(P.X - x) <= 11) & (P.Y >= b) & (P.Y <= b + 2), np.clip(.40 + .34 * (P.Y < b + 1) + .16 * (N(P.X, P.Y, 6, 2, 31) - .5), .1, .9), WOOD)
    for q in (-10, 10): P.line([(x, t + 2), (x + q, b - 9), (x + q, b + 2)], tuple(int(v) for v in ROPE[8 if q > 0 else 4]), 1)
    P.line([(x, t + 2), (x - 1, b - 13), (x - 1, b + 2)], tuple(int(v) for v in ROPE[6]), 1); d = np.hypot(P.X - x, (P.Y - t - 1) * .8); P.tone(d < 2.7, np.clip(.60 + .10 * (P.X - x) - .10 * (P.Y - t), .2, .95), ROPE)


def bag(y, full, seed=0, plug=False):
    """粮袋。y = 袋口（扎绳的地方），full = 还剩几成。满的滚圆；漏掉一半，上头瘪下去、粮坠在底下；快空了就是一条软布。"""
    P = Pad(X - 36, y - 14, 72, 74); XX, YY = P.X - X, P.Y - y; T = np.array([0, .10, .24, .42, .62, .80, .92, 1.])
    S = {1.: (46, [4, 11, 17.5, 21.5, 22.5, 20.5, 16, 8]), .5: (47, [4, 7.5, 10, 14, 19, 19.5, 16, 8.5]), .1: (33, [4, 6.5, 7.5, 7, 8, 9.5, 8.5, 4])}; ks = sorted(S); hi = next(k for k in ks if k >= full - 1e-6); lo = max([k for k in ks if k <= full + 1e-6] or [ks[0]])
    q = 0 if hi == lo else (full - lo) / (hi - lo); H = S[lo][0] * (1 - q) + S[hi][0] * q; W = np.array(S[lo][1]) * (1 - q) + np.array(S[hi][1]) * q
    t = YY / H; lean = (1 - full) * 1.8 * np.sin(np.clip(t, 0, 1) * 5.2 + .6); hw = np.interp(t, T, W) + (N(YY, YY * 0, 7, 3, 41) - .5) * 1.8; u = (XX - lean) / np.maximum(hw, 1); m = (t >= 0) & (t <= 1) & (np.abs(u) <= 1)
    limp = 1 - full; v = .38 + .06 * u - .14 * sm(.55, 1, t) * (1 - .3 * limp) + .11 * (N(XX, YY, 12, 9, 42) - .5) + .07 * (N(XX, YY, 5, 1.6, 43) - .5) + .06 * (N(XX, YY, 1.6, 6, 44) - .5)
    for a, c, k in ((-.72, .34, .15), (-.38, .52, .11), (.05, .30, .12), (.34, .58, .14), (.68, .40, .12)):      # 褶子从袋口散开，瘪了就一直拖到底
        end = c + .55 * limp; w = a * np.clip(.25 + t * 1.5, 0, 1) + .05 * np.sin(t * 9 + a * 7); z = np.abs(u - w); v = v - k * np.clip(1 - z / .10, 0, 1) * (t < end) + k * .7 * np.clip(1 - np.abs(u - w - .15) / .09, 0, 1) * (t < end)
    if limp > .25: z = np.abs(t - .50 + .07 * u + .03 * np.sin(u * 5)); v = v - .13 * np.clip(1 - z / .035, 0, 1) + .08 * np.clip(1 - np.abs(z - .06) / .03, 0, 1) * (t < .5)      # 粮面塌下去的那道坎
    edge = lambda dx, dy: ~np.roll(np.roll(m, dy, 0), dx, 1) & m; v = np.where(edge(-1, 0) & (t < .9), .90, np.where(edge(-2, 0) & (t < .9), v + .20, v)); v = np.where(edge(1, 0) & (t < .72), v + .26, v); v = np.where(edge(0, 1) & (np.abs(u) > .3), .86, v); v = np.where(edge(0, -1), v - .12, v)
    P.tone(m, np.clip(v, .04, .97), BAG)
    pat = m & (np.abs(u * hw - 6 - .18 * (YY - H * .56)) < 5.2 * (1 - .35 * limp)) & (np.abs(YY - H * .56 - .22 * XX) < 5); P.tone(pat, np.clip(v + .13, .1, .93), A.CLOTH)                     # 一块补丁，四角各一针
    ys, xs = np.nonzero(pat)
    if len(ys):
        for gy, gx in ((ys.min() + 1, xs[ys == ys.min() + 1].min()), (ys.min() + 1, xs[ys == ys.min() + 1].max()), (ys.max() - 1, xs[ys == ys.max() - 1].min()), (ys.max() - 1, xs[ys == ys.max() - 1].max())): P.a[gy, gx] = (*BAG[3], 255)
    hx, hy = round(X - np.interp(.80, T, W) * .62 + float(lean[int(14 + .8 * H), 36])), round(y + H * .80); z = np.hypot((P.X - hx) / 2.4, (P.Y - hy) / 1.7) < 1; P.tone(z & m, .10, BAG); P.tone(m & (np.hypot((P.X - hx) / 3.9, (P.Y - hy) / 3.) < 1) & ~z, .66, BAG)      # 漏粮的洞，边磨毛了
    if plug: z = np.hypot((P.X - hx) / 2.6, (P.Y - hy) / 2.2) < 1; P.tone(z, np.clip(.62 - .09 * (P.Y - hy) + .05 * (P.X - hx), .3, .95), A.CLOTH); P.line([(hx - 1, hy + 2), (hx - 2, hy + 5)], tuple(int(v) for v in A.CLOTH[6]), 2)      # 满的拿一团布塞着洞，一夹就挤掉
    # 袋口：扎紧的脖子上面张开一圈布边，绳绕三道，结在前面
    m2 = (YY < 0) & (YY > -9) & (np.abs(XX) < 2.6 + .42 * -YY + .8 * np.sin(XX * 1.7)); P.tone(m2, np.clip(.40 + .03 * XX + .18 * (np.abs(np.sin(XX * .9 + 1)) > .8) - .10 * (YY > -3), .1, .92), BAG); P.tone(m2 & ~np.roll(m2, 1, 0), .66, BAG); A.lash(P, X, y, 10, 6, True, 7); return P, (hx, hy), y + round(H)


def stream(P, x, y0, y1, k):
    """漏下来的粮：一条连着的细流，越往下越细，到底下散开。k = 漏得多大（0 = 捂住，只剩两三粒）。"""
    if k <= 0: return
    t = (P.Y - y0) / max(y1 - y0, 1); c = x - 2.2 * np.clip((P.Y - y0) / 14, 0, 1)**.5 + .8 * np.sin(P.Y * .035); w = (1.5 - .75 * np.clip(t, 0, 1)) * k; m = (P.Y >= y0) & (P.Y <= y1) & (np.abs(P.X - c) <= w); P.tone(m, np.clip(.62 + .25 * (P.X - c) + .30 * (N(P.X, P.Y, 2, 9, 51) - .5), .05, .97), RICE)


# ---------------------------------------------------------------- 她（先拿现成的上半身顶，触手现画；正式的姿势等 octo-anim）
def tube(P, a, b, c, d, near, r0=3.2, r1=1.0):
    """一条触手，四个点的曲线，根粗梢细。"""
    S = [(60, 27, 40), (92, 40, 48), (124, 55, 50), (158, 78, 54), (228, 164, 112)]
    for u in np.linspace(0, 1, 40):
        x, y = [(1 - u)**3 * a[i] + 3 * (1 - u)**2 * u * b[i] + 3 * (1 - u) * u * u * c[i] + u**3 * d[i] for i in (0, 1)]; r = r0 + (r1 - r0) * u**.9
        g = (P.X - x)**2 + (P.Y - y)**2 <= r * r + .3; v = -(P.Y - y) / max(r, 1) * .8 + (P.X - x) / max(r, 1) * .3
        for k in range(3): P.put(g & (v > (-9, -.2, .55)[k]), S[(1 if near else 0) + k])


SIT = -15                                                                     # 她坐的地方在绳子左边几格：绳从肩膀外头过，不穿过脸
def rider(M, y, bagw, hold=None):
    """返回 (袋子后面的, 袋子前面的)。骑在袋口上，两边各垂两条触手夹着袋子，一条绕着绳；hold = 捂着哪儿。"""
    back, front = Pad(X - 70, y - 90, 140, 140), Pad(X - 70, y - 90, 140, 140); w = bagw
    for s in (-1, 1): tube(back, (X + s * 6, y - 3), (X + s * (w + 5), y - 4), (X + s * (w + 6), y + 12), (X + s * (w - 3), y + 24), False)
    g = M.Coat().body(0); n = 54; x0, y0 = X + SIT - 38, y + 11 - 66; a = g[:n]; z = a[..., 3] > 127; h_, w_ = z.shape; sub = front.a[y0 - front.y0:y0 - front.y0 + h_, x0 - front.x0:x0 - front.x0 + w_]; sub[z] = a[z]
    tube(front, (X - 7, y - 2), (X - w - 3, y - 2), (X - w, y + 10), (X - w * .72, y + 20), True) if not hold else tube(front, (X - 7, y - 2), (X - w - 8, y), (X - w - 7, hold[1] - 6), (hold[0] + 1, hold[1]), True, 3.2, 1.9)
    tube(front, (X + 4, y - 2), (X + w * .8, y - 2), (X + w + 1, y + 8), (X + w * .66, y + 17), True); return back, front


def hug(P, y):
    """绕在绳上的那条，画在绳前面。"""
    tube(P, (X - 14, y - 13), (X - 7, y - 9), (X + 5, y - 11), (X + 3, y - 17), True, 2.6, 2.0); tube(P, (X + 3, y - 17), (X + 1, y - 20), (X - 4, y - 19), (X - 3, y - 23), True, 2.0, 1.0)


# ---------------------------------------------------------------- 一屏
GONE = ("吊粮的梁", "吊着的粮袋", "漏下来的粮")                               # 换掉的旧三样
def town(cx, cy, part):
    """借 town_map.py 拼一屏真画面。返回 (世界, 最前面那层)"""
    os.chdir(STEAM); sys.path.insert(0, str(STEAM / "tools")); sys.argv = ["t", "屏", str(cx), str(cy), "x", "--newlook", "--时段", part]
    src = (STEAM / "tools/town_map.py").read_text().replace('if SHOT: wides(im, [["最前"', 'if False: wides(im, [["最前"'); G = {"__name__": "m", "__file__": str(STEAM / "tools/town_map.py")}; exec(compile(src, "town_map", "exec"), G)
    G["J"]["wide"] = [w for w in G["J"]["wide"] if w["layer"] not in GONE]; box = (cx - G["X0"], cy - G["Y0"], cx - G["X0"] + 480, cy - G["Y0"] + 270); back = G["whole"](False).crop(box); im = Image.new("RGBA", (G["W"], G["H"])); [G["wides"](im, [["最前", k]], False) for k in (0, 1)]; return back, im.crop(box)


def paste(im, P, cx, cy): t = Image.new("RGBA", im.size); t.paste(Image.fromarray(P.a), (P.x0 - cx, P.y0 - cy)); im.alpha_composite(t)


_drone = None
def drone(im, cx, cy, dx, way, t, speed=1., her=None):
    """街上那只飞碟，和游戏里一样算（tools/drone_look.py）。speed 几成快、朝哪边；her 她在哪，离得近机身就沉下来。"""
    global _drone
    if _drone is None:
        sys.argv = ["x", "--集市"]; B = next(b for b in json.loads((STEAM / "data/maps/sand.json").read_text())["blocks"] if b["id"] == "sand_ji_s4")
        src = (STEAM / "tools/drone_look.py").read_text().replace('p["kind"] == "platform" and D["lens_y"]', 'p["kind"] == "platform" and not p.get("house") and 200').replace('AT = {"sand_ji_s1": (5240, -292), "sand_ji_s2": (6670, -292)}', f'AT = {{"sand_ji_s4": {tuple(B["at"])}}}'); _drone = {"__name__": "d", "__file__": str(STEAM / "tools/drone_look.py")}; exec(compile(src, "drone_look", "exec"), _drone)
    L = _drone; lean = way * 3 if her is None else speed * 3; off = way * 5 if her is None else speed * 5; a = np.array(im.convert("RGB")).astype(float); y = 166 + L["sunk"](60 if her is None else dx - her); L["lamp"](a, cx, cy, dx, t, dx - off, y); L["body"](a, cx, cy, dx - off, y, dict(lean=lean, lag=-lean, aim=dx + way * 60, pin=0, lid=1), t); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert("RGBA")


def pigeons(P, x0, y0, cells):
    T = json.loads((STEAM / "data/maps/touch_lianggou.json").read_text()); S = np.array(Image.open(STEAM / T["pic"].removeprefix('res://planets/')).convert("RGBA")); Q = [v for k, v in sorted(T["pics"].items()) if k.startswith("鸽")]
    for i, (dx, k, flip) in enumerate(cells):
        x, y, w, h, ax, ay = Q[i % len(Q)]["cells"][k]; g = S[y:y + h, x:x + w]; g = g[:, ::-1] if flip else g; X0, Y0 = x0 + dx - ax - P.x0, y0 - ay - P.y0; z = g[..., 3] > 0; P.a[Y0:Y0 + h, X0:X0 + w][z] = g[z]


SHOTS = {"河床": dict(y=886, full=.92, cam=(8976, 716)), "过街": dict(y=364, full=.5, cam=(8976, 146), hold=True), "到顶": dict(y=TOP, full=.1, cam=(8976, 26), tug=1)}
def shot(n, part="afternoon"):
    q = SHOTS[n]; y, (cx, cy) = q["y"], q["cam"]; back, front = town(cx, cy, part); im = back
    sys.argv = ["x"]; import lift_sim as M
    if cy < 330: paste(im, pole(), cx, cy); paste(im, machine(y, q.get("tug", 0)), cx, cy)
    if n == "过街": im = drone(im, cx, cy, 9112, 1, 2.3)
    B, hole, low = bag(y, q["full"]); W = float(np.abs(np.nonzero(B.a[14 + 12, :, 3])[0] - 36).max()); b, f = rider(M, y, W, hole if q.get("hold") else None); paste(im, b, cx, cy); paste(im, B, cx, cy)
    R = Pad(X - 40, min(cy, y - 20) - 4, 80, 1100); top = PULL[1]; rope3(R, X, max(top, R.y0), y - 3, y); G = Pad(X - 100, y, 200, 620)
    if n == "河床":
        a = np.array(im.convert("RGB")).astype(float); YY, XX = np.mgrid[cy:cy + 270, cx:cx + 480]; e = ((XX - X - 5 - (YY - BED - 5) * .8) / 19)**2 + ((YY - BED - 5) / 4.2)**2; a[e < 1] *= (.80, .74, .74); a[e < .45] *= (.92, .90, .90); im = Image.fromarray(a.astype(np.uint8)).convert("RGBA")      # 袋子落在地上的影子
        [G.put((G.X == hole[0] + i) & (G.Y == BED + j), RICE[k]) for i, j, k in ((-19, 1, 3), (-22, 2, 5), (17, 3, 4), (21, 1, 5), (12, 4, 3))]
        d = (G.X - hole[0] + 3) / 17; m = (np.abs(d) < 1) & (G.Y >= BED + 1 - 8 * np.clip(1 - np.abs(d), 0, 1)**.8) & (G.Y <= BED + 1); v = .50 + .20 * (N(G.X, G.Y, 3, 2, 61) - .5) - .18 * d; G.tone(m, np.clip(v + .3 * (m & ~np.roll(m, 1, 0)), .05, .95), RICE); stream(G, hole[0], hole[1] + 1, BED - 6, 1); pigeons(G, hole[0], BED + 2, [(-27, 2, 0), (24, 3, 1), (-45, 0, 0)])
    elif n == "到顶": stream(G, hole[0], hole[1] + 1, STREET - 1, .75)
    else: P_ = [(1, 7), (-1, 21)]; [G.put((G.X == hole[0] + a) & (G.Y >= hole[1] + b_) & (G.Y <= hole[1] + b_ + 1), RICE[5]) for a, b_ in P_]
    paste(im, G, cx, cy); paste(im, f, cx, cy); paste(im, R, cx, cy); H = Pad(X - 30, y - 40, 60, 40); hug(H, y); paste(im, H, cx, cy); im.alpha_composite(front); return im.convert("RGB")


def bags(n=12):
    """粮袋从空到满 n 格横排，袋子.png + 袋子.json。骑袋子的姿势（章鱼动作那边）和以后游戏里都读这一份。"""
    W, H, KX, KY = 72, 74, 36, 14; im = Image.new("RGBA", (W * n, H)); cells = []
    for k in range(n):
        P, hole, _ = bag(0, k / (n - 1)); im.paste(Image.fromarray(P.a), (W * k, 0)); m = P.a[KY:, :, 3] > 0; rows = [[int(np.nonzero(r)[0].min()) - KX, int(np.nonzero(r)[0].max()) - KX] for r in m if r.any()]
        cells.append(dict(left=round(k / (n - 1), 3), tall=len(rows), wide=max(b - a + 1 for a, b in rows), hole=[int(hole[0]) - X, int(hole[1])], sides=rows))
    im.save(OUT.parent / "袋子.png"); (OUT.parent / "袋子.json").write_text(json.dumps(dict(_说明="画.py 出的，别手改。knot = 绳结在一格里的位置；hole、sides 都从绳结算，往右往下为正。sides 第几行就是绳结下几像素，两个数是左沿、右沿。left 剩几成", size=[W, H], cells=n, knot=[KX, KY], bags=cells), ensure_ascii=False)); return cells


if __name__ == "__main__":
    if sys.argv[1:] == ["袋子"]: sys.exit(print("\n".join(str({k: v for k, v in c.items() if k != "sides"}) for c in bags())))
    want = [a for a in sys.argv[1:] if a in SHOTS] or list(SHOTS); OUT.mkdir(parents=True, exist_ok=True)
    for n in want: im = shot(n); im.save(OUT / f"{n}.png"); im.resize((1920, 1080), 0).save(OUT / f"{n}_4倍.png")
