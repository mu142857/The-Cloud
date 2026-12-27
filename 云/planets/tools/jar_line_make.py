#!/usr/bin/env python3
"""水铺门口排队的五只罐子，大小高矮都不一样，3 号有道裂、是漏的：从现成的罐子抽掉几行几列，做到阿瓢弯腰看得进罐口的高矮（16～24）。不缩放，不糊。
每只三张：平时、满水、（她变的）口里露一双眼睛。scripts/jar_line.gd 用。"""
from pathlib import Path
from PIL import Image
R = Path(__file__).resolve().parent.parent
SRC = R / "art/newlook/areas"; OUT = R / "art/newlook/jar_line"
WATER, WATER_D, WATER_L, WETTED = (236, 214, 172, 255), (196, 170, 132, 255), (255, 246, 214, 255), (86, 43, 30)
EYE, EYE_D = (246, 227, 199, 255), (54, 13, 10, 255)

def rows(im): return [[im.getpixel((x, y)) for x in range(im.width)] for y in range(im.height)]
def pic(rs):
    im = Image.new("RGBA", (len(rs[0]), len(rs))); im.putdata([c for r in rs for c in r]); return im
def diff(a, b): return sum(260 if (p[3] > 9) != (q[3] > 9) else sum(abs(p[i] - q[i]) for i in range(3)) for p, q in zip(a, b))
def thin(rs, want, keep=0):
    """一回抽掉和邻行最像的一行，抽过的附近记一笔账，不总抽一处"""
    debt = [0.0] * len(rs)
    while len(rs) > want:
        k = min(range(keep, len(rs) - 1), key=lambda i: diff(rs[i], rs[i + 1]) + debt[i])
        rs.pop(k); debt.pop(k)
        for j in (k - 1, k): debt[max(j, 0)] += 700
    return rs
def fit(im, w, h):
    im = im.crop(im.getbbox())
    im = pic(thin(rows(im), h, 4))
    return pic(thin(rows(im.transpose(Image.TRANSPOSE)), w)).transpose(Image.TRANSPOSE)

def mouth(im):
    """罐口里最黑的那一行：第几行、从哪到哪"""
    best = None
    for y in range(1, 5):
        xs = [x for x in range(im.width) if im.getpixel((x, y))[3] > 9]; dark = [x for x in xs if sum(im.getpixel((x, y))[:3]) < 170]
        if dark and (best is None or len(dark) > best[2] - best[1] + 1): best = (y, min(dark), max(dark))
    return best
def mix(a, b, k): return tuple(round(a[i] * (1 - k) + b[i] * k) for i in range(3)) + (255,)

KIN = (("sand_ganji/props/掉在路上的罐", 19, 20), ("sand_ganji/props/瓦罐堆_小", 14, 16), ("sand_ganji/props/瓦罐堆_大", 18, 24), ("sand_ji_x3/props/旧货里的罐", 19, 21), ("sand_ji_s4/props/桥尾的罐", 17, 22))
CUT = {2: (1, 6, 11), 3: (1, 2, 16)}                      # 罐口：第几行、从哪到哪
for i, (n, w, h) in enumerate(KIN):
    im = fit(Image.open(SRC / f"{n}.png").convert("RGBA"), w, h); 
    if i in CUT:                                                                         # 这两只口上没画黑的：在口沿里掏一行
        y, a, b = CUT[i]
        for x in range(a, b + 1): im.putpixel((x, y), (62, 24, 20, 255))
    y, a, b = CUT.get(i) or mouth(im); print(n, im.size, "口", y, a, b)
    im.save(OUT / f"罐_{i}.png")
    full = im.copy()
    for x in range(a, b + 1): full.putpixel((x, y), WATER_L if a + 2 <= x <= a + 4 else WATER)
    m = (a + b) // 2
    for yy, xs in [(q, (m, m + 1, m + 2)) for q in range(y + 3, y + 8)] + [(q, (m + 1, m + 2)) for q in range(y + 8, y + 12)]:      # 罐肩湿了一片
        for x in xs: full.putpixel((x, yy), mix(full.getpixel((x, yy)), WETTED, .5 if yy < y + 8 else .35))
    full.save(OUT / f"罐_{i}_满.png")
    peep = im.copy()
    for x0 in (m - 2, m + 2):
        peep.putpixel((x0, y), EYE); peep.putpixel((x0 + 1, y), EYE_D)
    peep.save(OUT / f"罐_{i}_眼.png")
