#!/usr/bin/env python3
"""坐吊篮从凉沟码头下到鼓楼顶，一路上身后看见的集市。代替原来四排一样的棚顶（外_集市远、外_集市近）。
  python3 -B 画.py         出 云/art/sand_town/凉沟/半路/ 的图和 层.json，几秒
四层房子，越近越大、越暗、越疏；中间挂几幅大遮阳布，人从布后头落下去的时候，沟里的天换成镇上的天，换的那一下被布挡着。
每层的坐标 = 镜头停在鼓楼顶（左上角在沟坐标 2280, 3154）时的屏幕坐标。镜头在 (cx, cy) 时：屏幕 = 坐标 - 取整((cx-2280)×速x, (cy-3154)×速y)。
太阳在后头、偏左上（屏幕 235, 120 一带）：房子的脸是暗的，顶沿和朝太阳那条边亮。"""
import importlib.util, json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent; OUT = HERE.parents[3] / "art/sand_town/凉沟/半路"
_s = importlib.util.spec_from_file_location("lan", HERE.parent / "吊篮/画.py"); L = importlib.util.module_from_spec(_s); _s.loader.exec_module(L)
N, ramp, sm = L.N, L.ramp, L.sm
class Pad(L.Pad): sh = None                                                     # sh：正在记影子的时候是一张图，平时没有
SUN = 235.
# 每一层一条泥墙色阶、一条地面色阶、一条布的、一条树的。远的浅、亮暗差得少；近的深
MUD = {1: ramp([(.70, .052, 46), (.78, .052, 54), (.90, .052, 72)], 7), 2: ramp([(.54, .062, 42), (.65, .064, 48), (.75, .062, 58), (.90, .062, 76)], 9), 3: ramp([(.39, .056, 38), (.50, .066, 44), (.60, .070, 50), (.72, .072, 62), (.90, .070, 78)], 11), 4: ramp([(.29, .048, 34), (.39, .060, 40), (.49, .068, 46), (.62, .076, 58), (.88, .078, 78)], 12)}
LAND = {1: ramp([(.76, .054, 52), (.82, .052, 60), (.88, .046, 70)], 7), 2: ramp([(.68, .062, 48), (.75, .060, 54), (.83, .054, 66)], 8), 3: ramp([(.58, .068, 44), (.66, .068, 50), (.76, .062, 62)], 8), 4: ramp([(.46, .066, 40), (.56, .070, 46), (.68, .068, 58)], 8)}
RED = {1: ramp([(.70, .080, 34), (.80, .070, 50), (.90, .056, 70)], 6), 2: ramp([(.56, .100, 32), (.68, .096, 42), (.88, .070, 68)], 8), 3: ramp([(.44, .104, 30), (.57, .112, 38), (.70, .100, 52), (.90, .072, 74)], 10), 4: ramp([(.36, .094, 28), (.48, .110, 34), (.62, .106, 48), (.88, .080, 74)], 11)}
CREAM = {1: ramp([(.76, .050, 58), (.84, .050, 68), (.93, .044, 80)], 6), 2: ramp([(.64, .058, 54), (.75, .062, 66), (.92, .052, 82)], 8), 3: ramp([(.52, .056, 48), (.65, .066, 60), (.78, .068, 72), (.94, .052, 86)], 10), 4: ramp([(.50, .060, 40), (.66, .070, 50), (.80, .066, 62), (.94, .052, 78)], 13)}
TREE = {1: ramp([(.66, .050, 92), (.76, .054, 90), (.88, .054, 86)], 6), 2: ramp([(.50, .050, 104), (.62, .060, 100), (.84, .064, 92)], 8), 3: ramp([(.36, .044, 112), (.48, .060, 108), (.62, .072, 102), (.86, .074, 94)], 10), 4: ramp([(.28, .038, 116), (.40, .056, 110), (.56, .072, 104), (.84, .078, 94)], 11)}


SHADE = {1: ramp([(.70, .052, 42), (.75, .054, 48), (.80, .054, 54)], 6), 2: ramp([(.54, .062, 38), (.62, .064, 44), (.71, .062, 50)], 8), 3: ramp([(.42, .058, 34), (.51, .066, 40), (.62, .068, 48)], 9)}      # 影子里的地：暖的，不发蓝
REACH = {1: .55, 2: .85, 3: 1.15}                                              # 影子是东西的几倍高：近长远短


def cast(P, d, x, y, w, h, thin=1.):
    """记一道影子：从脚底下起，朝镜头这边拖出来，离太阳越偏的越往外斜。都记在一张上，叠到的自然并成一片。"""
    if P.sh is None: return False
    X, Y = P.X, P.Y; long = max(2., h * REACH[d]); t = (Y - y + 1) / long; c = x + w / 2; e = X - c - (c - SUN) * .0030 * (Y - y); wob = N(X, X * 0, 5 + 2 * d, 3, 92) - .5
    if thin < 1:                                                               # 树、人、帐子：脚底下一条细的，远处才张开成一团
        half = np.maximum(w * .5 * np.sqrt(np.clip(1 - ((t - .64) / .40)**2, 0, 1)) * (1 + .5 * (N(X, Y, 4, 2.5, 91) - .5)), .7 * (t < .5)); m = (t >= 0) & (np.abs(e) < half)
    else:                                                                      # 房子、摊：顶上女儿墙一高一低，影子的头也一高一低，两角磨圆
        half = w / 2 * (1 + .06 * t); m = (Y > y) & (np.abs(e) < half) & (t < 1 + .34 * wob - .9 * np.clip(np.abs(e) / half - .80, 0, 1))
    P.sh[m] = np.maximum(P.sh[m], (1. - .72 * np.clip(t, 0, 1))[m]); foot = (np.abs(X - c) < (w / 2 - 2 if thin >= 1 else min(w / 2, .8 + .6 * d))) & (Y >= y) & (Y < y + (1.6 if thin >= 1 and d > 1 or d > 2 else .6) + wob); P.sh[foot] = np.maximum(P.sh[foot], 1.08); return True


def shaded(P, d, draw):
    """先把所有东西的影子记下来压到地上，再画东西。"""
    P.sh = np.zeros(P.X.shape); draw(P); k, P.sh = P.sh, None; m = (k > 0) & (P.a[..., 3] > 0); P.tone(m, np.clip(1.04 - .86 * k + .14 * (N(P.X, P.Y, 14, 3, 93) - .5), .02, .97), SHADE[d]); draw(P); return P


def ground(P, d, top, bottom, seed):
    """层脚下的地：从 top(x) 往下铺到底，一片一片踩出来的深浅，不是平涂，也不铺满纹路。"""
    X, Y = P.X, P.Y; t = top(X); m = (Y >= t) & (Y < bottom); k = 6 + 5 * d
    v = .62 + .26 * (N(X, Y, 9 * k, 1.6 * k, seed) - .5) + .30 * (N(X + 40, Y, 3.4 * k, .5 * k, seed + 1) - .5) - .22 * sm(0, bottom - 120, Y - 120) + .22 * (Y < t + 1.2)
    P.tone(m, np.clip(v, .04, .97), LAND[d])


def house(P, d, x, y, w, h, seed, more=()):
    """一座土坯房，正面。x 左边、y 地脚、w 宽、h 高。边角磨圆，顶上女儿墙一处高一处低，墙往上收一点。
    浅边：只有最近那层、三栋里一栋（more 里写了「亮」），只在朝太阳那一侧顶上一段。"""
    if cast(P, d, x, y, w, h):
        for q in more:
            if q[0] == "风塔": cast(P, d, x + w * q[1] - 2, y, 4, h + q[3], .8)
        return
    X, Y = P.X, P.Y; lit = ("亮",) in more; r = np.random.RandomState(seed); R = MUD[d]; cx = x + w / 2; s = {1: .5, 2: 1., 3: 1.7, 4: 2.6}[d]; lean = .035 * w * (y - Y) / h
    step = np.where(X < x + w * r.uniform(.3, .7), 0, r.choice((-1, 1)) * round(r.uniform(.6, 2.) * s)); top = y - h + step + .9 * s * (N(X, X * 0, 5 * s + 2, 3, seed % 40) - .5)
    side = np.minimum(X - x - lean, x + w - lean - X); top = top + np.clip(2.2 * s - side, 0, 9)**2 / (3.2 * s) * (side < 2.2 * s); m = (side >= 0) & (Y >= top) & (Y <= y + .5)
    if d == 1: P.tone(m, np.where(Y < top + 1, .10, 0) + .26 + .20 * r.rand() + .16 * (Y - top) / h, R)
    else:
        sun = 1 if cx < SUN else -1; edge = (x + w - lean - X if sun > 0 else X - x - lean); wide = max(1.2, .10 * w)
        v = .36 + .05 * (seed % 3) + .15 * sm(0, 1, (Y - top) / h) + .22 * (N(X, Y, 7 * s + 3, 5 * s + 2, seed % 37 + 40) - .5) + .10 * (N(X, Y, 2.6 * s, 2 * s, seed % 31 + 80) - .5) + .16 * (edge < wide) - .07 * (edge > w - wide)
        P.tone(m, np.clip(v, .04, .80), R); P.tone(m & (Y < top + 1), np.clip(v + .12, .04, .8), R)
        if lit: P.tone(m & (Y < top + max(1, .55 * s)) & (edge < w * .46), .94, R); P.tone(m & (edge < 1) & (Y < top + h * .22), .84, R)
        drip = m & (Y > top + 1.5 * s) & (Y < top + (3 + 9 * N(X, X * 0, 2.2 * s, 3, seed % 29)) * s) & (N(X, X * 0, 1.7 * s, 5, seed % 23 + 9) > .66); P.tone(drip, np.clip(v - .11, .03, .8), R)      # 屋檐底下的水渍
        q = m & (Y > y - 3 * s) & (N(X, Y, 3 * s, 2 * s, seed % 19) > .45); P.tone(q, np.clip(v + .10, 0, .8), R)                       # 墙脚扬起来的沙
    def hole(px, py, ww, hh, arch=True, glow=False):
        a = np.abs(X - px); q = (a <= ww / 2) & (Y <= py) & (Y >= py - hh + (np.maximum(a - ww * .18, 0)**1.6 * .5 if arch else 0)); q = q & m
        P.tone(q, .02 if d > 1 else .10, R)
        if d > 2: P.tone(q & (a > ww / 2 - max(1, .4 * s)) & ((X - px) * sun < 0), .22, R); P.tone(m & (a <= ww / 2 + 1) & (Y > py) & (Y <= py + max(1, .4 * s)), .74, R)
        if glow: P.tone(q & (Y > py - hh * .55), .55, CREAM[d])
    if d > 1: sun = 1 if cx < SUN else -1
    roof = lambda px, half: float(top[(np.abs(X - px) <= half) & (np.abs(Y - y + h) < 1)].max())      # 屋顶在这几列实际多高：女儿墙一边高一边低，搁在上面的照它放，不然离着一格
    for q in more:
        k = q[0]
        if k == "窗": [hole(x + w * u, y - h * t_, 2.0 * s, 3.2 * s) for u, t_ in q[1:]]
        elif k == "门": hole(x + w * q[1], y, 3.4 * s, 6.4 * s)
        elif k == "梁头":
            n = max(2, int(w / (5.5 * s)))
            for i in range(n):
                px = x + w * (i + .6 + .3 * r.rand()) / (n + .2); py = y - h + 4.2 * s + r.uniform(-.3, .3) * s; z = m & (np.abs(X - px) < .55 * s) & (np.abs(Y - py) < .55 * s); P.tone(z, .10, R); P.tone(m & (np.abs(X - px - .4 * s * -sun) < .5 * s) & (Y > py + .5 * s) & (Y < py + 2.2 * s), .24, R)
        elif k == "风塔": tower(P, d, x + w * q[1], round(roof(x + w * q[1], q[2] * s / 2)) + 1, q[2] * s, q[3] * s, seed + 5)
        elif k == "棚": awning(P, d, x + w * q[1], y - h * q[2], q[3] * s, q[4] * s, q[5], seed + 9)
        elif k == "缸": [jar(P, d, x + w * u, round(roof(x + w * u, s)) + 1, s) for u in q[1:]]
        elif k == "掉皮":
            z = m & (((X - x - w * q[1]) / (3.4 * s))**2 + ((Y - y + h * q[2]) / (2.6 * s))**2 + .9 * (N(X, Y, 2 * s, 2 * s, 33) - .5) < .8); P.tone(z, .62 + .13 * ((np.floor((X + 2.2 * s * (np.floor(Y / (1.3 * s)) % 2)) / (3 * s)) + np.floor(Y / (1.3 * s))) % 3 == 0) - .12 * (N(X, Y, 1.7 * s, 1.1 * s, 35) > .6), R)


def tower(P, d, x, y, w, h, seed):
    """风塔：细高，上头一截开着几道竖口子，风从那儿灌下去。"""
    X, Y = P.X, P.Y; R = MUD[d]; a = np.abs(X - x); hw = w / 2 + .04 * (Y - y + h); m = (a <= hw + .8 * (Y < y - h + 1.6)) & (Y >= y - h) & (Y <= y); sun = 1 if x < SUN else -1; e = hw - (X - x) * sun
    v = .42 + .16 * (N(X, Y, 5, 7, seed % 41) - .5) + .16 * (e < .28 * w) + .10 * (Y - y + h) / h; P.tone(m, np.clip(v, .04, .8), R); P.tone(m & (Y < y - h + 1), .66, R)
    n = 2 if w < 7 else 3
    for i in range(n): px = x + (i - (n - 1) / 2) * w / n; z = m & (np.abs(X - px) < max(.55, .11 * w)) & (Y > y - h + .14 * h + .6) & (Y < y - h * .52); P.tone(z, .04, R)
    P.tone(m & (np.abs(Y - y + h * .46) < .7), .60, R)


def awning(P, d, x, y, w, h, c, seed):
    """斜棚：前头两根细杆，布往外斜下来，边上有穗。"""
    if P.sh is not None: return
    X, Y = P.X, P.Y; R = RED[d] if c == "红" else CREAM[d]; u = (X - x) / w; m0 = (u >= 0) & (u <= 1); sag = .20 * h * np.sin(np.pi * np.clip(u * 3 % 1, 0, 1)); m = m0 & (Y >= y - .3 * np.sin(u * 9)) & (Y <= y + h + sag)
    P.line([(int(x + 1), int(y + h)), (int(x + 1), int(y + h * 2.6))], tuple(MUD[d][1])); P.line([(int(x + w - 1), int(y + h)), (int(x + w - 1), int(y + h * 2.6))], tuple(MUD[d][1]))
    fold = np.sin(u * w * (1.1 if d > 2 else 1.6) + seed); P.tone(m, np.clip(.50 + .12 * fold + .26 * (Y - y) / h + .16 * (N(X, Y, 6, 4, seed % 33) - .5), .04, .9), R); P.tone(m & (Y < y + 1), .74, R); P.tone(m & (Y > y + h + sag - 1.1), .16, R)


def jar(P, d, x, y, s):
    if P.sh is not None: return
    X, Y = P.X, P.Y; h = 3.4 * s; t = np.clip((y - Y) / h, 0, 1); w = 1.5 * s * np.interp(t, [0, .3, .65, .85, 1], [.55, .95, 1., .5, .7]); m = (np.abs(X - x) <= w) & (Y <= y) & (Y > y - h); P.tone(m, np.clip(.30 + .3 * (Y < y - h + 1) + .22 * ((X - x) * (1 if x < SUN else -1) > w * .45), 0, .95), RED[d])


def tree(P, d, x, y, w, h, seed):
    """一棵矮树：几团叶子，朝太阳的那边每团顶上亮一片，底下透一点天。"""
    if cast(P, d, x - w * .36, y + 1, w * .72, h * .95, .6): return
    X, Y = P.X, P.Y; r = np.random.RandomState(seed); s = {1: .5, 2: 1., 3: 1.7, 4: 2.6}[d]; sun = 1 if x < SUN else -1
    P.line([(int(x), int(y)), (int(x + .06 * w), int(y - h * .4)), (int(x - .04 * w), int(y - h * .6))], tuple(MUD[d][0]), 2 if d > 2 else 1)
    for i in range(3 + 2 * d): px, py, q = x + r.uniform(-.36, .36) * w, y - h * r.uniform(.45, .84), w * r.uniform(.17, .27); g = np.hypot((X - px) / q, (Y - py) / (q * .72)) + .55 * (N(X, Y, 1.9 * s, 1.6 * s, seed % 27 + i) - .5); m = g < 1; P.tone(m, np.clip(.34 - .26 * (Y - py) / q + .16 * sun * (X - px) / q + .28 * (N(X, Y, 1.5 * s, 1.2 * s, seed % 21 + 60) - .5), .03, .95), TREE[d])


def wash(P, d, a, b, sag, cloths, pole=0):
    """晾布的绳。a、b 两头都拴在实物上（没有就自己立一根杆，pole = 杆高）。布挂在绳上，长短、颜色不一样，一条被风掀着。"""
    if P.sh is not None: return
    X, Y = P.X, P.Y; at = lambda u: (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + 4 * sag * u * (1 - u)); ink = tuple(MUD[d][0] * .82)
    if pole: [P.line([(int(x), int(y)), (int(x), int(y + pole))], tuple(MUD[d][1]), 1 if d < 4 else 2) for x, y in (a, b)]
    for u, w, h, c, blow in cloths:
        x, y = at(u); R = RED[d] if c == "红" else CREAM[d]; q = X - x - blow * (Y - y) / h; m = (q >= 0) & (q < w) & (Y >= y + (b[1] - a[1]) / max(b[0] - a[0], 1) * q) & (Y < y + h + .8 * np.sin(q * .9)); P.tone(m, np.clip(.62 + .16 * np.sin(q * 1.2 + blow) - .10 * (Y - y) / h + .14 * (N(X, Y, 5, 7, int(u * 30)) - .5), .1, .95), R); P.tone(m & (q < 1), .92, R)
    old = None                                                                 # 一列一格往前走，陡的地方竖着补满：转角不多垫一格，不然远看一节一节像虚线
    for x in range(int(a[0]), int(b[0]) + 1):
        y = round(float(at((x - a[0]) / max(b[0] - a[0], 1))[1])); lo = y if old is None or abs(y - old) < 2 else min(y, old + 1) if y > old else y; hi = y if old is None or y >= old or abs(y - old) < 2 else old - 1
        P.put((X == x) & (Y >= lo) & (Y <= hi), ink); old = y


def layer1():
    """最远：一条矮矮的房顶边，三处聚得密，两处断开露地。风塔两座。房子只有三四像素高。"""
    P = Pad(-96, 116, 724, 190); X = P.X; base = lambda x: 146 + 2.5 * np.sin(np.asarray(x) * .013 + 1) + 1.5 * np.sin(np.asarray(x) * .041); ground(P, 1, lambda X: base(X) - 2, 306, 1)
    def draw(P):
        r = np.random.RandomState(4)
        clump = lambda x: .15 + .95 * np.exp(-((x + 20) / 46)**2) + 1. * np.exp(-((x - 118) / 40)**2) + .95 * np.exp(-((x - 330) / 58)**2) + .5 * np.exp(-((x - 455) / 26)**2) + .9 * np.exp(-((x - 556) / 44)**2)
        for row in range(5):
            x = -96.
            while x < 628:
                c = clump(x + row * 9); w = r.uniform(5, 13) * (1 + .12 * row)
                if r.rand() < c * (.95 - .10 * row): house(P, 1, round(x), round(float(base(x)) + row * (4.5 + row)), round(w), round((3.2 + 4.2 * c * r.rand()) * (1 + .16 * row)), r.randint(999)); 
                elif r.rand() < .10: tree(P, 1, round(x + 3), round(float(base(x)) + row * (4.5 + row)), 10, 6, r.randint(999))
                x += w * r.uniform(.72, 1.5) + (0 if c > .5 else r.uniform(3, 16))
        for x, h in ((-34, 15), (104, 19), (347, 16), (566, 17)): tower(P, 1, x, float(base(x)) + 1, 4.4, h, x % 7)
    return shaded(P, 1, draw)


def road(P, d, pts, w0, w1, rut=True):
    """踩出来的路：从远处拐着弯过来（拐弯是圆的），越近越宽。中间踩得发白，两边各压着一道车辙。"""
    X, Y = P.X, P.Y; ys = [p[1] for p in pts]; xs = [p[0] for p in pts]; g = np.arange(ys[0] - 40, ys[-1] + 41); f = np.interp(g, ys, xs); q = np.exp(-(np.arange(-18, 19) / 8)**2); f = np.convolve(np.pad(f, 18, 'edge'), q / q.sum(), 'valid'); c = np.interp(Y, g, f) + 1.2 * np.sin(Y * .13); w = np.interp(Y, [ys[0], ys[-1]], [w0, w1]) * (.86 + .3 * N(X * 0, Y, 3, 7, 77)); a = np.abs(X - c); m = (a < w) & (Y >= ys[0]) & (Y <= ys[-1]) & (P.a[..., 3] > 0)
    P.tone(m, np.clip(.78 + .20 * (N(X, Y, 14, 3, 78) - .5) - .12 * (a > w * .72), 0, .97), LAND[d])
    if rut: g = m & (np.abs(a - w * .46) < np.maximum(1.05, .08 * w)) & (w > 6); P.tone(g, np.clip(.46 + .10 * (N(X, Y, 9, 14, 79) - .5), 0, 1), LAND[d])


def trail(P, d, a, b, w, bow):
    """横着的一条小岔路，从 a 到 b，中间拱 bow。"""
    X, Y = P.X, P.Y; u = (X - a[0]) / (b[0] - a[0]); y = a[1] + (b[1] - a[1]) * u + bow * 4 * u * (1 - u); m = (u >= 0) & (u <= 1) & (np.abs(Y - y) < np.maximum(w * (.7 + .6 * N(X, X * 0, 11, 3, 74)), 1.2)) & (P.a[..., 3] > 0); P.tone(m, np.clip(np.full(X.shape, .70), 0, 1), LAND[d])


def layer2():
    """中间：一二十像素高的房子，三堆，中间让出一条来路，岔出去几条小路。三簇摊子，一簇一个样。"""
    P = Pad(-136, 128, 786, 230); ground(P, 2, lambda X: 171 + 3 * np.sin(X * .017 + 2) + 2 * np.sin(X * .05), 358, 11)
    for x, y, w, h in ((176, 200, 34, 6), (330, 236, 46, 7), (96, 222, 40, 7), (204, 262, 44, 9), (440, 232, 40, 7), (-60, 236, 50, 8), (300, 190, 26, 4), (560, 236, 50, 8), (330, 292, 60, 10)): hollow(P, 2, x, y, w, h)
    trail(P, 2, (24, 186), (232, 187), 1.6, 5); trail(P, 2, (238, 186), (430, 189), 1.6, 6); trail(P, 2, (-90, 216), (258, 210), 2.4, 9); trail(P, 2, (252, 219), (640, 214), 2.4, 12)
    road(P, 2, [(206, 169), (212, 176), (236, 186), (264, 198), (264, 212), (238, 228), (220, 262), (250, 300), (262, 358)], 2.2, 22)
    H = [(-130, 178, 26, 17, [("窗", (.3, .5), (.68, .5))]), (-108, 180, 20, 25, [("梁头",), ("窗", (.5, .55))]), (-84, 177, 30, 14, [("棚", .15, .8, 18, 4, "红")]), (-46, 179, 18, 20, [("窗", (.5, .6))]), (-24, 180, 28, 15, [("缸", .2, .4)]),
         (6, 176, 22, 20, [("窗", (.35, .55), (.7, .55)), ("风塔", .8, 7, 17)]), (30, 178, 30, 27, [("梁头",), ("窗", (.25, .55), (.55, .55), (.8, .3)), ("门", .55)]), (58, 180, 24, 17, [("棚", .1, .85, 20, 4.5, "白")]), (84, 177, 16, 23, [("窗", (.5, .66))]), (100, 181, 28, 15, [("缸", .7), ("门", .3)]), (148, 178, 20, 13, [("窗", (.5, .5))]),
         (296, 180, 24, 16, [("门", .4)]), (318, 178, 20, 28, [("梁头",), ("窗", (.5, .62), (.5, .3))]), (338, 181, 32, 19, [("棚", .3, .8, 20, 4.5, "红"), ("缸", .15)]), (372, 178, 24, 24, [("窗", (.3, .55), (.7, .55)), ("风塔", .25, 7.5, 20)]), (398, 181, 30, 16, [("窗", (.7, .5))]), (440, 179, 22, 21, [("窗", (.5, .6)), ("梁头",)]), (466, 181, 24, 15, []), (512, 178, 26, 22, [("窗", (.3, .55), (.7, .55)), ("梁头",)]), (540, 181, 30, 15, [("棚", .2, .8, 18, 4, "红")]), (590, 179, 20, 26, [("窗", (.5, .6), (.5, .3))]), (614, 181, 28, 16, [("门", .4), ("缸", .7)])]
    K = [(-120, 204, 36, 25, [("窗", (.3, .55), (.7, .5)), ("缸", .5)]), (-70, 207, 26, 19, [("门", .5)]), (14, 206, 34, 22, [("窗", (.25, .5)), ("门", .65)]), (52, 208, 24, 32, [("梁头",), ("窗", (.5, .66), (.5, .36))]), (116, 206, 32, 18, [("棚", .1, .85, 26, 5.5, "白")]), (330, 207, 30, 21, [("窗", (.3, .5), (.7, .5))]), (398, 209, 38, 29, [("窗", (.22, .6), (.5, .6), (.78, .6)), ("门", .4), ("缸", .8, .68)]), (452, 207, 26, 20, []), (500, 210, 34, 24, [("窗", (.3, .55), (.7, .55))]), (560, 207, 30, 18, [("棚", .1, .85, 24, 5, "白")]), (606, 210, 30, 28, [("窗", (.5, .6))])]
    def draw(P):
        for i, (x, y, w, h, m) in enumerate(H): house(P, 2, x, y - 4 + (i * 5) % 7, w, h, 40 + i * 7, m)
        tree(P, 2, 138, 188, 26, 20, 3); tree(P, 2, 428, 183, 24, 17, 8)
        for i, (x, y, w, h, m) in enumerate(K): house(P, 2, x, y, w, h, 300 + i * 13, m)
        wash(P, 2, (76, 178), (118, 189), 3, [(.2, 5, 8, "白", 1), (.42, 4, 6, "红", 1.5), (.6, 6, 9, "白", 2)]); wash(P, 2, (360, 188), (399, 183), 3, [(.18, 5, 8, "红", 1), (.5, 6, 7, "白", 1.4)])
        for x, y, w, h in ((-30, 214, 40, 12), (428, 216, 24, 11)): wall(P, 2, x, y, w, h, x % 50)
        for i, (x, y, w, c, k) in enumerate(((284, 199, 26, "白", "棚"), (274, 203, 11, "红", "敞"), (308, 204, 15, "红", "尖"), (290, 209, 17, "白", "敞"), (316, 212, 12, "白", "伞"),      # 路右边一簇：一座双棚打头，帐子、伞和地摊挤在旁边
                                                     (176, 231, 34, "红", "棚"), (160, 234, 14, "白", "伞"), (190, 239, 20, "白", "敞"), (140, 240, 17, "白", "尖"), (164, 243, 15, "红", "背"), (182, 247, 11, "红", "敞"),      # 路左边一大簇
                                                     (196, 184, 13, "白", "背"), (212, 187, 9, "红", "敞"))): stall(P, 2, x, y, w, c, k, i + 3)      # 远处路口两个
        for x, y, c, l in ((222, 180, "白", 0), (229, 184, "红", 0), (243, 190, "白", 1), (256, 200, "红", 0), (268, 206, "白", 0), (262, 216, "红", 1), (247, 222, "白", 0), (228, 233, "红", 0), (236, 236, "白", 0), (218, 251, "白", 1), (282, 212, "白", 0), (303, 213, "红", 0), (214, 236, "白", 0), (156, 246, "白", 0)): folk(P, 2, x, y, c, l)
        tree(P, 2, 92, 210, 22, 15, 14); tree(P, 2, 378, 228, 28, 20, 21)
    return shaded(P, 2, draw)


def layer3():
    """近处：三四十像素高的几座房顶，左边一丛、右边一丛，中间留给鼓楼和来路。"""
    P = Pad(-190, 176, 780, 224); ground(P, 3, lambda X: 252 + 4 * np.sin(X * .015 + 1) + 2 * np.sin(X * .06), 400, 21)
    for x, y, w, h in ((150, 296, 60, 9), (330, 330, 70, 12), (-40, 300, 60, 9), (240, 350, 80, 12), (520, 300, 60, 10)): hollow(P, 3, x, y, w, h)
    road(P, 3, [(232, 250), (226, 280), (240, 320), (262, 400)], 12, 26)
    A = [(-176, 262, 52, 34, [("窗", (.3, .55), (.7, .55)), ("梁头",)]), (-112, 266, 40, 48, [("梁头",), ("窗", (.5, .62), (.5, .34)), ("风塔", .75, 7, 15)]), (-62, 262, 50, 30, [("棚", .1, .85, 24, 5, "红"), ("缸", .7, .82)]), (2, 268, 44, 38, [("窗", (.28, .6), (.68, .6)), ("掉皮", .7, .3), ("缸", .2)]), (54, 264, 34, 52, [("梁头",), ("窗", (.5, .66), (.5, .4))]), (96, 270, 56, 30, [("棚", .2, .85, 26, 5, "白"), ("门", .12)]),
                                         (420, 268, 46, 40, [("窗", (.3, .6), (.7, .6)), ("缸", .75)]), (474, 264, 38, 50, [("梁头",), ("窗", (.5, .6)), ("风塔", .3, 7, 14)]), (520, 268, 52, 32, [("棚", .15, .85, 26, 5, "红")])]
    B = [(-150, 316, 66, 40, [("窗", (.25, .55), (.6, .55)), ("掉皮", .8, .5)]), (-58, 322, 54, 54, [("梁头",), ("窗", (.3, .6), (.7, .6)), ("缸", .2, .35)]), (30, 318, 70, 38, [("棚", .1, .85, 32, 6, "红"), ("门", .75)]), (380, 320, 64, 48, [("梁头",), ("窗", (.3, .6), (.7, .6))]), (470, 316, 72, 40, [("棚", .4, .85, 30, 6, "白"), ("窗", (.18, .5))])]
    def draw(P):
        for i, (x, y, w, h, m) in enumerate(A): house(P, 3, x, y, w, h, 500 + i * 17, m + ([("亮",)] if i % 3 == 1 else []))
        for x, y, w, h in ((156, 292, 40, 13), (-20, 292, 50, 12)): wall(P, 3, x, y, w, h, x % 50 + 3)
        for i, (x, y, w, c, k) in enumerate(((292, 306, 46, "白", "棚"), (274, 312, 20, "红", "敞"), (340, 312, 24, "红", "尖"), (128, 304, 28, "红", "伞"), (158, 312, 24, "白", "敞"))): stall(P, 3, x, y, w, c, k, i + 6)
        for i, (x, y, w, h, m) in enumerate(B): house(P, 3, x, y, w, h, 700 + i * 11, m + ([("亮",)] if i % 3 == 1 else []))
        tree(P, 3, 168, 272, 40, 30, 5); tree(P, 3, -8, 270, 26, 34, 12); tree(P, 3, 398, 276, 34, 30, 31)
        wash(P, 3, (14, 231), (57, 214), 4, [(.16, 7, 11, "白", 1.5), (.40, 6, 8, "红", 1), (.62, 8, 12, "白", 2.4)]); wash(P, 3, (463, 229), (477, 216), 1, [(.3, 6, 9, "红", 1)])
    return shaded(P, 3, draw)


CLAY = ramp([(.44, .070, 32), (.58, .084, 40), (.72, .080, 54), (.90, .062, 74)], 13)
CLOTH = (-240, 960)                                                            # 大遮阳布在第四层坐标里从哪到哪
def hem(x, low):
    """布的上沿（low=0）、下沿（low=1）。吊在几根杆子上，两根之间垂下去。"""
    x = np.asarray(x, float); q = np.interp(x, [-240, -96, 18, 462, 590, 720], [0, 1, 2, 3, 4, 5]); u = q % 1; sag = 4 * u * (1 - u) * np.where((x > 18) & (x < 462), 1.5, .8)
    return (-196 + 17 * sag) if not low else (-116 + 19 * sag + 3 * np.sin(x * .021 + 2) + 1.3 * np.sin(x * .13))


def layer4():
    """最近：立在街上的高杆，横着绷一幅拼起来的大遮阳布。太阳从布后头透过来，补丁和缝处暗。"""
    P = Pad(CLOTH[0], -210, CLOTH[1], 640); X, Y = P.X, P.Y
    for x in (-96, 18, 462, 590):                                              # 杆：上头挑出布一截，下头一直插到街上，看不见地脚
        a = X - x - 1.2 * np.sin(Y * .012 + x); m = (np.abs(a) <= 2 + .5 * (Y > 60)) & (Y > -206); P.tone(m, np.clip(.30 + .22 * (a * (1 if x < SUN else -1) > .9) + .16 * (N(X, Y, 2, 17, 61) - .5) - .10 * (N(X, Y, 3, 6, 62) > .78), .03, .85), MUD[4])
        for y in (-104, -20, 74, 168): z = m & (np.abs(Y - y - .3 * a) < 2.2); P.tone(z, .62 - .2 * ((Y - y).astype(int) % 2), CREAM[4])
    t, b = hem(X, 0), hem(X, 1); m = (Y >= t) & (Y <= b); v = (Y - t) / (b - t); E = [-240, -168, -92, -20, 48, 132, 206, 262, 350, 418, 498, 560, 640, 721]; C = "白红白白红白红白白红白红白"
    for i, (xa, xb) in enumerate(zip(E, E[1:])):
        z = m & (X >= xa + 3 * np.sin(Y * .05 + i)) & (X < xb + 3 * np.sin(Y * .05 + i + 1)); R = CLAY if C[i] == "红" else CREAM[4]
        glow = np.exp(-(((X - SUN) / 230)**2)); f = X + 5 * (v - .5) * np.sin(i * 2.1 + 1) + 2 * np.sin(v * 2.6 + i)          # 褶子顺着布往下走，上头密、下头松开
        wide = N(f, Y * 0, 15, 9, 63 + i); thin = N(f, Y * 0, 5.5, 9, 80 + i); ridge = np.abs(N(f, Y * 0, 11, 9, 95 + i) - .5)
        q = .56 + .15 * glow + .34 * (wide - .5) + .16 * (thin - .5) * (1 - .5 * v) - .12 * (ridge < .05) + .05 * (N(X, Y, 60, 26, 64) - .5) - .16 * sm(.72, 1, v) - .10 * (1 - sm(0, .13, v)); P.tone(z, np.clip(q, .06, .92), R)
        seam = z & (X - xa - 3 * np.sin(Y * .05 + i) < 2); P.tone(seam, np.clip(q - .20, .04, .9), R)
    for x, y, w, h in ((322, -140, 25, 14),):      # 补丁：缝在布上，跟着底下那几道褶一起亮一起暗；中间压着一道暗褶，边跟着褶错开一点；四边的针脚一针长一针短，跨在边上
        i = max(k for k in range(len(E)) if E[k] <= x); f = X + 5 * (v - .5) * np.sin(i * 2.1 + 1) + 2 * np.sin(v * 2.6 + i); wide = N(f, Y * 0, 15, 9, 63 + i); thin = N(f, Y * 0, 5.5, 9, 80 + i)
        fold = f - (x + 3); dip = 1.6 * np.exp(-((fold / 3.2)**2)) + 1.5 * (wide - .5); u = (X - x) * .93 + (Y - y - dip) * .36; w2 = (Y - y - dip) * .93 - (X - x) * .36
        ax, ay = np.abs(u) - w / 2 - .7 * (N(Y, X * 0, 4, 4, 71) - .5), np.abs(w2) - h / 2 - .9 * (N(X, Y * 0, 5, 4, 72) - .5); z = m & (ax < 0) & (ay < 0); lit = np.where(fold < 0, .10, 0) * (fold > -5)
        q = .50 + .55 * (wide - .5) + .30 * (thin - .5) + lit - .20 * (np.abs(fold) < 1.1) - .09 * ((fold >= 1.3) & (fold < 4)) + .10 * (N(X, Y, 5, 4, 67) - .5) - .10 * sm(0, h / 2, w2); P.tone(z, np.clip(q, .05, .92), RED[4])
        P.tone(m & ~z & (ax < 1.4) & (ay < 1.4) & (w2 > -h / 2), .26, CLAY if C[i] == "红" else CREAM[4])                      # 压在布上的一道影，朝下、朝边
        ys, xs = np.nonzero(z); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max(); pin = np.zeros_like(z); knot = np.zeros_like(z)      # 针脚：按格点放，从边上往里压两三格，外头露一格深线头；边还是一整条
        for k, c in enumerate((3, 7, 17, 21, 24)):
            r = np.nonzero(z[:, x0 + c])[0]; n = 2 + (k % 2)
            if len(r) > 5: pin[r[0]:r[0] + n, x0 + c] = 1; knot[r[0] - 1, x0 + c] = 1
        for k, c in enumerate((5, 10, 19, 23)):
            r = np.nonzero(z[:, x0 + c])[0]; n = 3 - (k % 2)
            if len(r) > 5: pin[r[-1] - n + 1:r[-1] + 1, x0 + c] = 1; knot[r[-1] + 1, x0 + c] = 1
        for r, left in ((7, 1), (11, 1), (9, 0), (13, 0)):
            c = np.nonzero(z[y0 + r])[0]
            if left: pin[y0 + r, c[0]:c[0] + 2] = 1; knot[y0 + r, c[0] - 1] = 1
            else: pin[y0 + r, c[-1] - 1:c[-1] + 1] = 1; knot[y0 + r, c[-1] + 1] = 1
        P.tone(pin, .56, CREAM[4]); P.tone(knot & m, .16, CREAM[4])
    P.tone(m & (Y < t + 1.3), .95, CREAM[4]); P.tone(m & (Y > b - 2), .18, RED[4])
    for i in range(46):                                                        # 下沿的穗，长短不齐、疏密不匀
        x = -236 + i * 20.6 + 7 * math.sin(i * 2.3); y = float(hem(x, 1)); h = 5 + 4 * math.sin(i * 1.7)**2; w = 1.3 + .8 * math.sin(i * 3.1)**2; z = (np.abs(X - x) < w * (.6 + .5 * (Y - y) / h)) & (Y >= y - 1) & (Y < y + h); P.tone(z, np.clip(.40 + .22 * (X > x) - .2 * (Y < y + 1.5), 0, 1), RED[4] if i % 3 else CREAM[4])
    return P


def smoke(k, d, seed):
    """炊烟：八格一圈。一条连着的烟，边上的鼓包往上走，越高越宽越淡，顶上散开。底下那头在图的正中间、最底一行。"""
    P = Pad(0, 0, 44, 74); X, Y = P.X, P.Y; up = 73 - Y; t = up / 73; ph = k / 8
    c = 22 + 9 * t**1.4 + 2.6 * t * np.sin(2 * np.pi * (up / 34 - ph) + seed); w = .9 + 5.4 * t**.8
    left = w * (1 + .38 * np.sin(2 * np.pi * (up / 18.25 - 2 * ph) + seed)); right = w * (1 + .38 * np.sin(2 * np.pi * (up / 18.25 - 2 * ph) + seed + 2.4)); e = X - c
    m = (e > -left) & (e < right); P.tone(m, np.clip(.80 - .16 * e / w + .08 * np.sin(2 * np.pi * (up / 18.25 - 2 * ph) + seed + 1), .2, .97), LAND[d])
    P.a[..., 3] = np.where(m, np.round(np.clip(.82 * (1 - t)**.9 - .10 * np.abs(e) / w * t, 0, 1) * 12) / 12 * 255, 0).astype(np.uint8); return P


def folk(P, d, x, y, c, load=0):
    """路上的人和牲口，只有几个像素：一件罩到脚的袍子，或者一头驮东西的牲口。"""
    if cast(P, d, x - (3.4 if load else 1.2) * d, y, (6.8 if load else 2.4) * d, 6 * d, .7): return
    X, Y = P.X, P.Y; s = {2: 1., 3: 1.7}[d]; R = RED[d] if c == "红" else CREAM[d]
    if load:
        m = (np.abs(X - x) < 3.4 * s) & (Y > y - 4.2 * s) & (Y <= y - 1.7 * s); P.tone(m, .16, MUD[d]); [P.tone((np.abs(X - x - q * s) < .5) & (Y > y - 2 * s) & (Y <= y), .10, MUD[d]) for q in (-2.6, -1.4, 1.5, 2.7)]; P.tone((np.abs(X - x - 3.8 * s) < 1. * s) & (np.abs(Y - y + 4.6 * s) < .9 * s), .16, MUD[d]); P.tone((np.abs(X - x + .4 * s) < 2 * s) & (np.abs(Y - y + 5 * s) < 1.2 * s), .60, R)
    else: t = (y - Y) / (5.2 * s); m = (t >= 0) & (t < 1) & (np.abs(X - x) < s * np.interp(t, [0, .6, .75, 1], [1.5, .9, .8, .5])); P.tone(m, np.clip(.30 + .35 * (t > .78) + .2 * ((X - x) * (1 if x < SUN else -1) > .4), 0, 1), R)


def stall(P, d, x, y, w, c, kind, seed):
    """路边的摊，五种，大小都不同：棚 = 斜布棚，两半一高一低；尖 = 尖顶帐子；伞 = 一把大伞；敞 = 没顶，一张席上摆着东西；背 = 背对着，只看见布后身。"""
    s = {2: 1., 3: 1.7}[d]; h = {"棚": 11, "尖": 15, "伞": 10, "敞": 3, "背": 9}[kind] * s
    if cast(P, d, x, y, w, h, .75 if kind in "尖伞" else 1.): return
    X, Y = P.X, P.Y; R = RED[d] if c == "红" else CREAM[d]; u = (X - x) / w; ink = tuple(MUD[d][0]); sun = 1 if x < SUN else -1; r = np.random.RandomState(seed); grain = .16 * (N(X, Y, 5 * s, 3 * s, seed) - .5)
    def goods(a, b):
        q = a
        while q < b: z = s * r.uniform(.45, 1.15); (jar(P, d, q, y + r.randint(-1, 2), z) if r.rand() < .6 else P.tone((np.abs(X - q) < 1.7 * z) & (Y > y - 1.8 * z) & (Y <= y), np.clip(.45 + grain, 0, 1), CREAM[d])); q += z * r.uniform(2.6, 5.4)
    if kind == "棚":
        cut = r.uniform(.42, .62); P.tone((u > .04) & (u < .96) & (Y > y - h * .66) & (Y < y - 1.5 * s + .8 * np.sin(X * .7)), np.clip(.10 + .10 * N(X, Y, 4, 3, seed), 0, 1), MUD[d]); goods(x + 2 * s, x + w - 2 * s)
        for q, t in ((x + 1, h * .8), (x + w * cut, h), (x + w - 1, h * .72)): P.line([(int(q), int(y - t)), (int(q), int(y))], ink)
        for a, b, t, k in ((-.05, cut, h, 0), (cut - .03, 1.05, h * .86, 1)):
            v = (u - a) / (b - a); top = y - t + (1.6 * s * v if k else 1.8 * s * (1 - v)); m = (v >= 0) & (v <= 1) & (Y >= top) & (Y < top + (3.4 if k else 4.2) * s + .7 * s * np.sin(X * 1.0 / s)); Q = R if k == seed % 2 else CREAM[d]; P.tone(m, np.clip(.52 + grain + .14 * np.sin(v * 9 + seed) - .16 * (Y - top) / (4 * s), .06, .86), Q)
    elif kind == "尖":
        v = np.clip((Y - y + h) / h, 0, 1); half = w / 2 * (.06 + .94 * v**1.35); e = (X - x - w / 2) * sun; m = (np.abs(e) < half) & (Y > y - h) & (Y <= y); P.tone(m, np.clip(.44 + grain - .22 * e / np.maximum(half, 1) + .10 * np.sin(e / np.maximum(half, 1) * 5), .06, .88), R); P.tone(m & (np.abs(e) < w * .13 * v) & (v > .42), .05, MUD[d]); P.line([(int(x + w / 2), int(y - h - 2 * s)), (int(x + w / 2), int(y - h + 1))], ink)
    elif kind == "伞":
        goods(x, x + w); P.line([(int(x + w / 2), int(y - h)), (int(x + w / 2), int(y))], ink); k = np.abs(u - .5) * 2; m = (k < 1) & (Y >= y - h - 3.4 * s * np.sqrt(np.clip(1 - k * k, 0, 1))) & (Y < y - h + .8 * s * np.cos(u * 6 * np.pi)); P.tone(m, np.clip(.50 + grain + .20 * (.5 - u) * sun * -1 - .10 * (np.floor(u * 6) % 2), .06, .88), R)
    elif kind == "敞":
        m = (u > 0) & (u < 1) & (Y > y - 1.6 * s + .5 * np.sin(X * .4)) & (Y < y + 1.4 * s + .5 * np.sin(X * .5)); P.tone(m, np.clip(.46 + grain, 0, 1), R); goods(x + 2 * s, x + w - s)
    else:
        top = y - h + 1.4 * s * np.sin(u * np.pi) + 1.2 * s * u; m = (u > 0) & (u < 1) & (Y >= top) & (Y <= y - .8 * s + .8 * np.sin(X * .6)); P.tone(m, np.clip(.34 + grain + .15 * np.sin(u * w / s * .9 + seed) + .10 * (Y - top) / h, .05, .8), R); [P.line([(int(q), int(y - h)), (int(q), int(y))], ink) for q in (x, x + w - 1)]


def hollow(P, d, x, y, w, h):
    """洼下去的一块地：踩得深、有潮气，边不齐。"""
    X, Y = P.X, P.Y; k = ((X - x) / w)**2 + ((Y - y) / h)**2 + .9 * (N(X, Y, w * .35, h * .7, 71) - .5); P.tone((k < 1) & (P.a[..., 3] > 0), np.clip(.24 + .30 * k + .16 * (N(X, Y, 9, 2.2, 72) - .5), .02, .9), LAND[d])


def wall(P, d, x, y, w, h, seed):
    """塌了半截的院墙。"""
    if cast(P, d, x, y, w, h * .7): return
    X, Y = P.X, P.Y; t = y - h * np.clip(.55 + .9 * (N(X, X * 0, 9, 3, seed) - .3), .25, 1); m = (X >= x) & (X <= x + w) & (Y >= t) & (Y <= y); P.tone(m, np.clip(.36 + .22 * (N(X, Y, 6, 4, seed + 1) - .5) + .12 * (Y > y - 1.5), .05, .8), MUD[d]); P.tone(m & (Y < t + 1), .58, MUD[d])


SPEED = {"望远": (.10, .14), "望中": (.17, .22), "望近": (.32, .36), "望檐": (.70, .75)}
SMOKE = [("望远", 116, 143, 1, 3), ("望中", 40, 152, 2, 5), ("望中", 408, 162, 2, 8), ("望近", 118, 240, 3, 6)]          # 哪一层、烟底下那头在哪（都在房顶上）、第几档颜色、种子
def save():
    OUT.mkdir(parents=True, exist_ok=True); J = {}
    for n, f in (("望远", layer1), ("望中", layer2), ("望近", layer3), ("望檐", layer4)):
        P = f(); Image.fromarray(P.a).save(OUT / f"{n}.png"); J[n] = dict(at=[P.x0, P.y0], size=[P.w, P.h], speed=SPEED[n]); print(n, P.a.shape)
    K = []
    for i, (n, x, y, d, s) in enumerate(SMOKE): Image.fromarray(np.vstack([smoke(k, d, s).a for k in range(8)])).save(OUT / f"烟{i + 1}.png"); K.append(dict(layer=n, pic=f"烟{i + 1}.png", at=[x - 22, y - 73], size=[44, 74], cells=8, ms=[130, 150, 140, 170][i]))
    line = [[x, round(float((hem(x, 0) + hem(x, 1)) / 2))] for x in range(CLOTH[0], CLOTH[0] + CLOTH[1] + 1, 12)]
    # 风：布分几段一列一列往下错，hold 是杆子的 x，靠近杆子的不动。
    cloth = dict(row=[12, 130], hold=[-96, 18, 462, 590], ms=100, beats=16)
    # 太阳：布过的那一刻镜头 y 在 2834 上下。town = 镇上的天往右挪几格（横着走远 far 这么多才松完，直着往下不松）；沟里的天在镜头 y 从 from[0] 到 from[1] 之间挪 day（天黑了挪 eve）
    sun = dict(town=94, far=2600, during=[2150, 2800], day=[-44, 16], eve=[-44, 50])
    # 怎么收：镜头离开正中左右多远、低过鼓楼顶多少开始淡、淡完。近的先走，一层走完露出后头一层，同一时间只有一两层是半透明的
    leave = {"望檐": dict(x=[205, 245], y=[3176, 3222]), "望近": dict(x=[230, 270], y=[3206, 3252]), "望中": dict(x=[255, 297], y=[3236, 3288]), "望远": dict(x=[280, 320], y=[3272, 3326], low=2750)}      # low：镜头比这高，往左不淡（站在沟底往外看）
    (OUT / "层.json").write_text(json.dumps(dict(_comment="画.py 出的，别手改。at = 镜头左上角在沟坐标 ref 时图的左上角在屏幕哪里；swap = 大布的中线（望檐 的坐标）：线上头还是沟里的天，线下头是镇上的天。cloth 风、sun 太阳怎么对齐、leave 走远了怎么收：见 画.py 的 save()", ref=[2280, 3154], layers=J, smoke=K, swap=line, cloth=cloth, sun=sun, leave=leave), ensure_ascii=False, indent=1))
if __name__ == "__main__": save()
