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
Pad, N, ramp, sm = L.Pad, L.N, L.ramp, L.sm
SUN = 235.
# 每一层一条泥墙色阶、一条地面色阶、一条布的、一条树的。远的浅、亮暗差得少；近的深
MUD = {1: ramp([(.70, .052, 46), (.78, .052, 54), (.90, .052, 72)], 7), 2: ramp([(.54, .062, 42), (.65, .064, 48), (.75, .062, 58), (.90, .062, 76)], 9), 3: ramp([(.39, .056, 38), (.50, .066, 44), (.60, .070, 50), (.72, .072, 62), (.90, .070, 78)], 11), 4: ramp([(.29, .048, 34), (.39, .060, 40), (.49, .068, 46), (.62, .076, 58), (.88, .078, 78)], 12)}
LAND = {1: ramp([(.76, .054, 52), (.82, .052, 60), (.88, .046, 70)], 7), 2: ramp([(.68, .062, 48), (.75, .060, 54), (.83, .054, 66)], 8), 3: ramp([(.58, .068, 44), (.66, .068, 50), (.76, .062, 62)], 8), 4: ramp([(.46, .066, 40), (.56, .070, 46), (.68, .068, 58)], 8)}
RED = {1: ramp([(.70, .080, 34), (.80, .070, 50), (.90, .056, 70)], 6), 2: ramp([(.56, .100, 32), (.68, .096, 42), (.88, .070, 68)], 8), 3: ramp([(.44, .104, 30), (.57, .112, 38), (.70, .100, 52), (.90, .072, 74)], 10), 4: ramp([(.36, .094, 28), (.48, .110, 34), (.62, .106, 48), (.88, .080, 74)], 11)}
CREAM = {1: ramp([(.76, .050, 58), (.84, .050, 68), (.93, .044, 80)], 6), 2: ramp([(.64, .058, 54), (.75, .062, 66), (.92, .052, 82)], 8), 3: ramp([(.52, .056, 48), (.65, .066, 60), (.78, .068, 72), (.94, .052, 86)], 10), 4: ramp([(.42, .052, 44), (.56, .066, 56), (.72, .074, 70), (.93, .058, 84)], 11)}
TREE = {1: ramp([(.66, .050, 92), (.76, .054, 90), (.88, .054, 86)], 6), 2: ramp([(.50, .050, 104), (.62, .060, 100), (.84, .064, 92)], 8), 3: ramp([(.36, .044, 112), (.48, .060, 108), (.62, .072, 102), (.86, .074, 94)], 10), 4: ramp([(.28, .038, 116), (.40, .056, 110), (.56, .072, 104), (.84, .078, 94)], 11)}


def ground(P, d, top, bottom, seed):
    """层脚下的地：从 top(x) 往下铺到底，一片一片踩出来的深浅，不是平涂，也不铺满纹路。"""
    X, Y = P.X, P.Y; t = top(X); m = (Y >= t) & (Y < bottom); k = 6 + 5 * d
    v = .62 + .26 * (N(X, Y, 9 * k, 1.6 * k, seed) - .5) + .30 * (N(X + 40, Y, 3.4 * k, .5 * k, seed + 1) - .5) - .22 * sm(0, bottom - 120, Y - 120) + .22 * (Y < t + 1.2)
    P.tone(m, np.clip(v, .04, .97), LAND[d])


def house(P, d, x, y, w, h, seed, more=()):
    """一座土坯房，正面。x 左边、y 地脚、w 宽、h 高。边角磨圆，顶上女儿墙一处高一处低，墙往上收一点。"""
    X, Y = P.X, P.Y; r = np.random.RandomState(seed); R = MUD[d]; cx = x + w / 2; s = {1: .5, 2: 1., 3: 1.7, 4: 2.6}[d]; lean = .035 * w * (y - Y) / h
    step = np.where(X < x + w * r.uniform(.3, .7), 0, r.choice((-1, 1)) * round(r.uniform(.6, 2.) * s)); top = y - h + step + .9 * s * (N(X, X * 0, 5 * s + 2, 3, seed % 40) - .5)
    side = np.minimum(X - x - lean, x + w - lean - X); top = top + np.clip(2.2 * s - side, 0, 9)**2 / (3.2 * s) * (side < 2.2 * s); m = (side >= 0) & (Y >= top) & (Y <= y + .5)
    if d == 1: P.tone(m, np.where(Y < top + 1, .92, .34 + .14 * r.rand() + .12 * (Y - top) / h), R); 
    else:
        sun = 1 if cx < SUN else -1; edge = (x + w - lean - X if sun > 0 else X - x - lean); wide = max(1.2, .10 * w)
        v = .36 + .05 * (seed % 3) + .15 * sm(0, 1, (Y - top) / h) + .22 * (N(X, Y, 7 * s + 3, 5 * s + 2, seed % 37 + 40) - .5) + .10 * (N(X, Y, 2.6 * s, 2 * s, seed % 31 + 80) - .5) + .16 * (edge < wide) - .07 * (edge > w - wide)
        P.tone(m, np.clip(v, .04, .80), R); P.tone(m & (Y < top + max(1, .55 * s)), .94, R); P.tone(m & (edge < 1) & (Y < y - h * .3), .84, R)
        drip = m & (Y > top + 1.5 * s) & (Y < top + (3 + 9 * N(X, X * 0, 2.2 * s, 3, seed % 29)) * s) & (N(X, X * 0, 1.7 * s, 5, seed % 23 + 9) > .66); P.tone(drip, np.clip(v - .11, .03, .8), R)      # 屋檐底下的水渍
        q = m & (Y > y - 3 * s) & (N(X, Y, 3 * s, 2 * s, seed % 19) > .45); P.tone(q, np.clip(v + .10, 0, .8), R)                       # 墙脚扬起来的沙
    def hole(px, py, ww, hh, arch=True, glow=False):
        a = np.abs(X - px); q = (a <= ww / 2) & (Y <= py) & (Y >= py - hh + (np.maximum(a - ww * .18, 0)**1.6 * .5 if arch else 0)); q = q & m
        P.tone(q, .02 if d > 1 else .10, R)
        if d > 2: P.tone(q & (a > ww / 2 - max(1, .4 * s)) & ((X - px) * sun < 0), .22, R); P.tone(m & (a <= ww / 2 + 1) & (Y > py) & (Y <= py + max(1, .4 * s)), .74, R)
        if glow: P.tone(q & (Y > py - hh * .55), .55, CREAM[d])
    if d > 1: sun = 1 if cx < SUN else -1
    for q in more:
        k = q[0]
        if k == "窗": [hole(x + w * u, y - h * t_, 2.0 * s, 3.2 * s) for u, t_ in q[1:]]
        elif k == "门": hole(x + w * q[1], y, 3.4 * s, 6.4 * s)
        elif k == "梁头":
            n = max(2, int(w / (5.5 * s)))
            for i in range(n):
                px = x + w * (i + .6 + .3 * r.rand()) / (n + .2); py = y - h + 4.2 * s + r.uniform(-.3, .3) * s; z = m & (np.abs(X - px) < .55 * s) & (np.abs(Y - py) < .55 * s); P.tone(z, .10, R); P.tone(m & (np.abs(X - px - .4 * s * -sun) < .5 * s) & (Y > py + .5 * s) & (Y < py + 2.2 * s), .24, R)
        elif k == "风塔": tower(P, d, x + w * q[1], y - h + 1, q[2] * s, q[3] * s, seed + 5)
        elif k == "棚": awning(P, d, x + w * q[1], y - h * q[2], q[3] * s, q[4] * s, q[5], seed + 9)
        elif k == "缸": [jar(P, d, x + w * u, y - h + 1, s) for u in q[1:]]
        elif k == "掉皮":
            z = m & (((X - x - w * q[1]) / (3.4 * s))**2 + ((Y - y + h * q[2]) / (2.6 * s))**2 + .9 * (N(X, Y, 2 * s, 2 * s, 33) - .5) < .8); P.tone(z, .60 + .14 * ((np.floor((X + 2.2 * s * (np.floor(Y / (1.3 * s)) % 2)) / (3 * s)) + np.floor(Y / (1.3 * s))) % 3 == 0) - .12 * (N(X, Y, 1.7 * s, 1.1 * s, 35) > .6), RED[d])


def tower(P, d, x, y, w, h, seed):
    """风塔：细高，上头一截开着几道竖口子，风从那儿灌下去。"""
    X, Y = P.X, P.Y; R = MUD[d]; a = np.abs(X - x); hw = w / 2 + .04 * (Y - y + h); m = (a <= hw + .8 * (Y < y - h + 1.6)) & (Y >= y - h) & (Y <= y); sun = 1 if x < SUN else -1; e = hw - (X - x) * sun
    v = .42 + .16 * (N(X, Y, 5, 7, seed % 41) - .5) + .16 * (e < .28 * w) + .10 * (Y - y + h) / h; P.tone(m, np.clip(v, .04, .8), R); P.tone(m & (Y < y - h + 1), .95, R); P.tone(m & (e < 1), .86, R)
    n = 2 if w < 7 else 3
    for i in range(n): px = x + (i - (n - 1) / 2) * w / n; z = m & (np.abs(X - px) < max(.55, .11 * w)) & (Y > y - h + .14 * h + .6) & (Y < y - h * .52); P.tone(z, .04, R)
    P.tone(m & (np.abs(Y - y + h * .46) < .7), .72, R)


def awning(P, d, x, y, w, h, c, seed):
    """斜棚：前头两根细杆，布往外斜下来，边上有穗。"""
    X, Y = P.X, P.Y; R = RED[d] if c == "红" else CREAM[d]; u = (X - x) / w; m0 = (u >= 0) & (u <= 1); sag = .20 * h * np.sin(np.pi * np.clip(u * 3 % 1, 0, 1)); m = m0 & (Y >= y - .3 * np.sin(u * 9)) & (Y <= y + h + sag)
    P.line([(int(x + 1), int(y + h)), (int(x + 1), int(y + h * 2.6))], tuple(MUD[d][1])); P.line([(int(x + w - 1), int(y + h)), (int(x + w - 1), int(y + h * 2.6))], tuple(MUD[d][1]))
    fold = np.sin(u * w * (1.1 if d > 2 else 1.6) + seed); P.tone(m, np.clip(.50 + .12 * fold + .26 * (Y - y) / h + .16 * (N(X, Y, 6, 4, seed % 33) - .5), .04, .9), R); P.tone(m & (Y < y + 1), .95, R); P.tone(m & (Y > y + h + sag - 1.1), .16, R)


def jar(P, d, x, y, s):
    X, Y = P.X, P.Y; h = 3.4 * s; t = np.clip((y - Y) / h, 0, 1); w = 1.5 * s * np.interp(t, [0, .3, .65, .85, 1], [.55, .95, 1., .5, .7]); m = (np.abs(X - x) <= w) & (Y <= y) & (Y > y - h); P.tone(m, np.clip(.30 + .3 * (Y < y - h + 1) + .22 * ((X - x) * (1 if x < SUN else -1) > w * .45), 0, .95), RED[d])


def tree(P, d, x, y, w, h, seed):
    """一棵矮树：几团叶子，朝太阳的那边每团顶上亮一片，底下透一点天。"""
    X, Y = P.X, P.Y; r = np.random.RandomState(seed); s = {1: .5, 2: 1., 3: 1.7, 4: 2.6}[d]; sun = 1 if x < SUN else -1
    P.line([(int(x), int(y)), (int(x + .06 * w), int(y - h * .4)), (int(x - .04 * w), int(y - h * .6))], tuple(MUD[d][0]), 2 if d > 2 else 1)
    for i in range(3 + 2 * d): px, py, q = x + r.uniform(-.36, .36) * w, y - h * r.uniform(.45, .84), w * r.uniform(.17, .27); g = np.hypot((X - px) / q, (Y - py) / (q * .72)) + .55 * (N(X, Y, 1.9 * s, 1.6 * s, seed % 27 + i) - .5); m = g < 1; P.tone(m, np.clip(.34 - .26 * (Y - py) / q + .16 * sun * (X - px) / q + .28 * (N(X, Y, 1.5 * s, 1.2 * s, seed % 21 + 60) - .5), .03, .95), TREE[d])


def wash(P, d, a, b, sag, cloths, pole=0):
    """晾布的绳。a、b 两头都拴在实物上（没有就自己立一根杆，pole = 杆高）。布挂在绳上，长短、颜色不一样，一条被风掀着。"""
    X, Y = P.X, P.Y; at = lambda u: (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + 4 * sag * u * (1 - u)); ink = tuple(MUD[d][0])
    if pole: [P.line([(int(x), int(y)), (int(x), int(y + pole))], tuple(MUD[d][1]), 1 if d < 4 else 2) for x, y in (a, b)]
    for u, w, h, c, blow in cloths:
        x, y = at(u); R = RED[d] if c == "红" else CREAM[d]; q = X - x - blow * (Y - y) / h; m = (q >= 0) & (q < w) & (Y >= y + (b[1] - a[1]) / max(b[0] - a[0], 1) * q) & (Y < y + h + .8 * np.sin(q * .9)); P.tone(m, np.clip(.62 + .16 * np.sin(q * 1.2 + blow) - .10 * (Y - y) / h + .14 * (N(X, Y, 5, 7, int(u * 30)) - .5), .1, .95), R); P.tone(m & (q < 1), .92, R)
    P.line([at(i / 16) for i in range(17)], ink)


def layer1():
    """最远：一条矮矮的房顶边，三处聚得密，两处断开露地。风塔两座。房子只有三四像素高。"""
    P = Pad(-96, 116, 584, 112); X = P.X; r = np.random.RandomState(4); base = lambda x: 146 + 2.5 * np.sin(np.asarray(x) * .013 + 1) + 1.5 * np.sin(np.asarray(x) * .041); ground(P, 1, lambda X: base(X) - 2, 228, 1)
    clump = lambda x: .15 + .95 * np.exp(-((x + 20) / 46)**2) + 1. * np.exp(-((x - 118) / 40)**2) + .95 * np.exp(-((x - 330) / 58)**2) + .5 * np.exp(-((x - 455) / 26)**2)
    for row in range(5):
        x = -96.
        while x < 488:
            c = clump(x + row * 9); w = r.uniform(5, 13) * (1 + .12 * row)
            if r.rand() < c * (.95 - .10 * row): house(P, 1, round(x), round(float(base(x)) + row * (4.5 + row)), round(w), round((3.2 + 4.2 * c * r.rand()) * (1 + .16 * row)), r.randint(999)); 
            elif r.rand() < .10: tree(P, 1, round(x + 3), round(float(base(x)) + row * (4.5 + row)), 10, 6, r.randint(999))
            x += w * r.uniform(.72, 1.5) + (0 if c > .5 else r.uniform(3, 16))
    for x, h in ((-34, 15), (104, 19), (347, 16)): tower(P, 1, x, float(base(x)) + 1, 4.4, h, x % 7)
    return P


def road(P, d, pts, w0, w1):
    """来路：从远处拐着弯过来，越近越宽，踩得发白，两边有车辙。"""
    X, Y = P.X, P.Y; ys = [p[1] for p in pts]; xs = [p[0] for p in pts]; c = np.interp(Y, ys, xs); w = np.interp(Y, [ys[0], ys[-1]], [w0, w1]) + 1.4 * (N(X * 0, Y, 3, 4, 77) - .5) * d; a = np.abs(X - c); m = (a < w) & (Y >= ys[0]) & (Y <= ys[-1]) & (P.a[..., 3] > 0)
    P.tone(m, np.clip(.80 + .14 * (N(X, Y, 14, 3, 78) - .5) - .16 * (np.abs(a - w * .45) < .10 * w) - .10 * (a > w - 1), 0, .97), LAND[d])


def layer2():
    """中间：一二十像素高的房子，三堆，中间让出一条来路。晾布、棚子、两棵树。"""
    P = Pad(-136, 128, 626, 134); r = np.random.RandomState(9); ground(P, 2, lambda X: 171 + 3 * np.sin(X * .017 + 2) + 2 * np.sin(X * .05), 262, 11)
    road(P, 2, [(208, 169), (214, 176), (236, 186), (262, 198), (262, 212), (238, 228), (222, 262)], 2.2, 13)
    H = [(-130, 178, 26, 17, [("窗", (.3, .5), (.68, .5))]), (-108, 180, 20, 25, [("梁头",), ("窗", (.5, .55))]), (-84, 177, 30, 14, [("棚", .15, .8, 18, 4, "红")]), (-46, 179, 18, 20, [("窗", (.5, .6))]), (-24, 180, 28, 15, [("缸", .2, .4)]),
         (6, 176, 22, 20, [("窗", (.35, .55), (.7, .55)), ("风塔", .8, 7, 17)]), (30, 178, 30, 27, [("梁头",), ("窗", (.25, .55), (.55, .55), (.8, .3)), ("门", .55)]), (58, 180, 24, 17, [("棚", .1, .85, 20, 4.5, "白")]), (84, 177, 16, 23, [("窗", (.5, .66))]), (100, 181, 28, 15, [("缸", .7), ("门", .3)]), (148, 178, 20, 13, [("窗", (.5, .5))]),
         (296, 180, 24, 16, [("门", .4)]), (318, 178, 20, 28, [("梁头",), ("窗", (.5, .62), (.5, .3))]), (338, 181, 32, 19, [("棚", .3, .8, 20, 4.5, "红"), ("缸", .15)]), (372, 178, 24, 24, [("窗", (.3, .55), (.7, .55)), ("风塔", .25, 7.5, 20)]), (398, 181, 30, 16, [("窗", (.7, .5))]), (440, 179, 22, 21, [("窗", (.5, .6)), ("梁头",)]), (466, 181, 24, 15, [])]
    for i, (x, y, w, h, m) in enumerate(H): house(P, 2, x, y - 4 + (i * 5) % 7, w, h, 40 + i * 7, m)
    tree(P, 2, 136, 180, 26, 20, 3); tree(P, 2, 428, 183, 24, 17, 8)
    for i, (x, y, w, h, m) in enumerate([(-120, 204, 36, 25, [("窗", (.3, .55), (.7, .5)), ("缸", .5)]), (-70, 207, 26, 19, [("门", .5)]), (14, 206, 34, 22, [("窗", (.25, .5)), ("门", .65)]), (52, 208, 24, 32, [("梁头",), ("窗", (.5, .66), (.5, .36))]), (116, 206, 32, 18, [("棚", .1, .85, 26, 5.5, "白")]), (330, 207, 30, 21, [("窗", (.3, .5), (.7, .5))]), (398, 209, 38, 29, [("窗", (.22, .6), (.5, .6), (.78, .6)), ("门", .4), ("缸", .8, .68)]), (452, 207, 26, 20, [])]): house(P, 2, x, y, w, h, 300 + i * 13, m)
    wash(P, 2, (76, 176), (117, 190), 3, [(.2, 5, 8, "白", 1), (.42, 4, 6, "红", 1.5), (.6, 6, 9, "白", 2)]); wash(P, 2, (360, 188), (399, 183), 3, [(.18, 5, 8, "红", 1), (.5, 6, 7, "白", 1.4)])
    tree(P, 2, 92, 210, 22, 15, 14); tree(P, 2, 372, 212, 30, 22, 21)
    return P


SPEED = {"望远": (.10, .14), "望中": (.17, .22), "望近": (.32, .36), "望檐": (.60, .62)}
def save():
    OUT.mkdir(parents=True, exist_ok=True); J = {}
    for n, f in (("望远", layer1), ("望中", layer2)):
        P = f(); Image.fromarray(P.a).save(OUT / f"{n}.png"); J[n] = dict(at=[P.x0, P.y0], size=[P.w, P.h], speed=SPEED[n]); print(n, P.a.shape)
    (OUT / "层.json").write_text(json.dumps(dict(_comment="画.py 出的，别手改。at = 镜头左上角在沟坐标 ref 时图的左上角在屏幕哪里", ref=[2280, 3154], layers=J), ensure_ascii=False, indent=1))
if __name__ == "__main__": save()
