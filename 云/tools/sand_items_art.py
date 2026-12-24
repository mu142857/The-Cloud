#!/usr/bin/env python3
"""砂岩星球能偷能买的 7 样东西 → 每样两张：包里的大图 art/steal/item_<名字>.png，街上的小图 art/items/<名字>.png（宽高都不超过 9，底边贴着图的下沿）。

shard 一串陶片、jar 陶罐、clay_bowl 陶碗、salt 一包盐、cloth 一块布、greens 一把菜、melon_strip 瓜干。
罐子、碗、陶片的颜色就是查人的 rummage 里那只罐子的 rust。大图用角色的画笔（Cel），小图一格一格手写。
用法（在 云/ 下）：
  "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" tools/sand_items_art.py
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sand_market_folk_art as M  # noqa: E402
from sand_market_folk_art import A, MID, Cel, ramp, rot  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "art"
A.MATS.update({
    "melon": ramp(.50, .76, .115, 34, 56),       # 瓜干：晒深了的橙
    "rind":  ramp(.45, .66, .070, 118, 104),     # 瓜皮
    "stem":  ramp(.66, .90, .040, 118, 104),     # 菜梗
    "salt":  ramp(.70, .97, .012, 60, 90),
    "hole":  ramp(.24, .36, .035, 20, 40),       # 罐口、碗里头的暗处
})
A.NAMES[:] = list(A.MATS)
MID.clear()
MID.update({n: i + 1 for i, n in enumerate(A.NAMES)})


def blobs(X, Y, k=.55, s=0.0):
    """材质上零星的深浅：慢慢变，不成格子"""
    return k * np.sin(X * .83 + s) * np.sin(Y * .71 + X * .23 + s * 1.7)


# ===================================================================== 大图
def jar(c):
    pts = [(-4.6, 26), (5.4, 26), (5.4, 23.6), (3.8, 22.8), (4.0, 20.6), (9.6, 17.4), (11.6, 12.6), (10.4, 6.8), (6.4, 1.6), (5.8, 0), (-5.2, 0), (-5.8, 1.6), (-9.8, 6.8), (-11, 12.6), (-9, 17.4), (-3.2, 20.6), (-3, 22.8), (-4.6, 23.6)]

    def f(X, Y):
        v = 3.5 - (X + 5) * .20 + (Y - 10) * .055 + blobs(X, Y, .28)
        v = np.where((np.abs(X + 5.6) < 1.1) & (Y > 9) & (Y < 16.6), 4.6, v)                # 釉没上匀，左边一道亮
        v = np.where(np.abs(Y - 14.4 + .02 * X * X) < .62, v - 1.3, v)                     # 拉坯留下的一道槽
        v = np.where((np.abs(Y - 13.2 + .02 * X * X) < .5) & (X < 6), v + .8, v)
        v = np.where(Y < 1.6, v - 1, v)
        return np.where(Y > 23.6, 4 - (X > 1.6) * 1 - (X > 4), np.where((Y > 20.4) & (Y < 23), v - .9, v))
    c.poly(pts, "rust", f)
    c.poly([(-3.4, 26), (4.2, 26), (3.6, 25.2), (-2.8, 25.2)], "hole", 2)
    c.poly([(3.2, 26.4), (5.8, 26.4), (5.8, 24.8), (4.4, 25.2)], "hole", 0)                # 口沿磕掉一块
    c.poly([(3.0, 25.4), (4.6, 25.4), (4.4, 24.6)], "rust", 1)
    c.ribbon([(6.4, 11.4), (7.4, 8.6), (6.6, 6.4), (7.6, 4.4)], .5, .5, "rust", -.5)       # 一道裂纹


def clay_bowl(c):
    c.ell(0, 14, 14.4, 3.4, "rust", .30)
    c.ell(.4, 13.8, 12.6, 2.4, "hole", .1, 0, lambda u, v: np.where(u > .2, .4, 0))
    c.poly([(-14.4, 14), (-13.4, 9), (-9.4, 4.4), (-5.4, 2.2), (-5.8, 0), (5.8, 0), (5.4, 2.2), (9.4, 4.4), (13.4, 9), (14.4, 14), (11, 12.2), (5, 11.1), (0, 10.8), (-5, 11.1), (-11, 12.2)], "rust",
           lambda X, Y: np.where(Y < 2, 1.4 - (X > 1) * 1, np.where((Y - 7.4 - .012 * X * X > 0) & (Y - 8.8 - .012 * X * X < 0), np.where(X < 4, 3.6, 2.2) - 1.9, 3.7 - (X + 8) * .15 + (Y - 7) * .10 + blobs(X, Y, .3, 1))))
    c.ribbon([(-10.6, 8.8), (-8, 5.9)], .7, .7, "rust", .42)


def salt(c):
    c.poly([(-8.6, 14), (-5, 18.6), (-1.6, 21.6), (1.4, 22), (4.4, 19.6), (8.8, 14), (0, 12)], "salt", lambda X, Y: 4.6 - (X + 2) * .16 - (Y < 16) * .5 + blobs(X, Y, .5, 2))
    for x, h in ((-3.4, 18), (1, 20.2), (4.2, 16.6)):
        c.ribbon([(x, h), (x + 1.4, h - .7)], .55, .55, "salt", -.42)
    # 布口往外翻一圈
    c.poly([(-10.4, 13.6), (-9.4, 15.8), (-6.4, 14.6), (-3, 15.4), (.4, 13.8), (3.6, 15.2), (6.6, 14.2), (10, 15.8), (11, 13.2), (8.6, 11.2), (0, 10.4), (-8.4, 11.2)], "linen",
           lambda X, Y: 4.4 - (X + 6) * .12 - (Y < 12.2) * 1.2 + .7 * np.sin(X * 1.3))
    # 袋身，中间一道绳子勒进去
    c.poly([(-8.4, 11.4), (-7, 9.6), (-10.6, 6), (-11, 2.4), (-9, 0), (9.4, 0), (11.4, 2.4), (11, 6), (7.4, 9.6), (8.8, 11.4)], "linen",
           lambda X, Y: 3.3 - (X + 6) * .15 + (Y - 4) * .04 - 1.1 * (np.abs(X * .8 - (Y - 9) * .5 - 1) < .7) - 1.0 * (np.abs(X * .8 + (Y - 9) * .55 + 3.6) < .7) + .8 * (np.abs(X * .8 + (Y - 9) * .55 + 5) < .6) - (Y < 1.2) * 1)
    c.ribbon([(-7.4, 9.8), (0, 9.0), (7.8, 9.8)], .95, .95, "straw", .12)
    c.ribbon([(2.4, 9.2), (4.6, 6.2), (4.0, 3.8)], .6, .6, "straw", .06)
    c.ribbon([(2.4, 9.2), (1.2, 6.6), (1.8, 4.8)], .6, .6, "straw", -.1)
    c.ell(2.4, 9.2, 1.4, 1.3, "straw", .2)


def cloth(c):
    top = lambda x: 15.6 + .5 * math.sin(x * .33)
    for i, h in enumerate((1.9, 6.0, 10.1)):                # 一层一层叠着，左边是折起来的圆边
        w = 14.6 - (i == 1) * .8 + (i == 2) * .3
        c.poly([(-w + 1.4, h + 2.0), (w, h + 1.9), (w + .5, h), (w, h - 1.9), (-w + 1.4, h - 1.9), (-w - .1, h - 1), (-w - .5, h + .2)], "moss" if i != 1 else "moss",
               lambda X, Y, h=h, i=i: np.where(Y > h + .9, 3.4, np.where(Y > h - .9, 2.4, 1.2)) - (X > 8) * .7 + (X < -12.4) * .8 + blobs(X, Y, .3, i))
        c.poly([(-4, h + 2), (-1, h + 2), (-1.3, h - 1.9), (-4.3, h - 1.9)], "peach", lambda X, Y, h=h: np.where(Y > h + .9, 4, np.where(Y > h - .9, 3, 1.4)))   # 织进去的一道，层层对得上
    # 最上面一层的布角耷拉下来，盖住右边
    c.poly([(-14, 12.4), (-14.4, 14), (-12.6, 16.4), (-6, 17.6), (2, 16.8), (9, 17.6), (15, 15.8), (15.8, 12.4), (14.6, 8), (11.4, 3.6), (8.6, 6.4), (5.4, 10.6), (3, 12.4)], "moss",
           lambda X, Y: 3.7 - (X + 4) * .03 + (Y - 14) * .20 - 1.3 * (np.abs(X - 11.8 + (Y - 9) * .3) < .7) + .7 * (np.abs(X - 13.2 + (Y - 9) * .3) < .6) + .4 * np.sin(X * .7 + Y * .5))
    c.ribbon([(3, 12), (5.4, 10.2), (8.6, 6), (11.4, 3.2)], .6, .6, "moss", -.6)              # 布角压在下面几层上的影子
    c.ribbon([(5.6, 12), (9, 8), (11.6, 5), (14.4, 9.4)], .7, .7, "peach", .1)                 # 布边上的一道
    c.poly([(-3.8, 12.4), (-4, 17.4), (-1, 17.2), (-.8, 12.4)], "peach", lambda X, Y: np.where(Y > 14.6, 4, 3))


def leaf(c, x, h, a, l, w, bias):
    P_ = rot((x, h), a)
    c.ribbon([P_(0, 0), P_(l * .5, .8), P_(l, -.4)], lambda t: .5 + w * math.sin(min(1, t * 1.06) * 3.05) ** .8 + .5 * math.sin(t * 21), lambda t: .5 + w * math.sin(min(1, t * 1.06) * 3.05) ** .8 + .5 * math.cos(t * 19), "leaf", bias)
    c.ribbon([P_(-1, 0), P_(l * .5, .8), P_(l * .86, 0)], lambda t: .75 - .3 * t, lambda t: .75 - .3 * t, "stem", -.05)


def greens(c):
    for x, h, a, l, w, b in ((-1.4, 11, 142, 13, 3.4, -.30), (1.6, 11, 38, 13, 3.4, -.34), (-1, 12, 116, 16, 4.0, -.12), (1.2, 12, 64, 15.4, 4.0, -.18), (0, 11, 92, 16.6, 4.4, .06), (-1.6, 9, 158, 11.4, 3.0, .02), (1.8, 9, 20, 11.4, 3.0, -.12)):
        leaf(c, x, h, a, l, w, b)
    for x, y, b in ((-4.4, .4, -.02), (4.2, .8, -.3), (-2.4, 0, .10), (2.2, 0, -.14), (0, .4, .04)):        # 菜梗
        c.ribbon([(x * .42, 11.4), (x * .62, 6), (x, y)], 1.35, 1.6, "stem", b)
    c.ribbon([(-3.2, 7.2), (0, 6.6), (3.2, 7.3)], 1.0, 1.0, "straw", .16)                       # 草绳
    c.ribbon([(2.2, 6.8), (5, 5.4), (6.2, 3)], .6, .5, "straw", .1)
    c.ribbon([(2.2, 6.8), (4.4, 7.6), (6.6, 6.6)], .6, .5, "straw", .2)


def melon_strip(c):
    def one(a, l, bend, b, seeds):
        P_ = rot((-8, 5), a)
        mid = [P_(l * t, bend * math.sin(t * 3.0)) for t in (0, .25, .5, .75, 1)]
        low = [P_(l * t, bend * math.sin(t * 3.0) - .9 - 2.1 * math.sin(t * 3.1)) for t in (0, .25, .5, .75, 1)]
        c.ribbon(low, 1.15, 1.15, "rind", b * .6)                                       # 一边还带着皮
        c.ribbon(mid, lambda t: 1.1 + 1.5 * math.sin(t * 3.1), lambda t: 1.1 + 1.2 * math.sin(t * 3.1), "melon", b, lambda s, t: .13 * np.sin(t * 14 + a))
        for t in seeds:                                                              # 没抠干净的籽
            x, h = P_(l * t, bend * math.sin(t * 3.0) + .2)
            c.ribbon([(x, h), (x + 1.2, h + .5)], .55, .55, "wood", 0)
    one(74, 21, -2.4, -.22, (.4, .62, .8))
    one(42, 26, -2.6, -.04, (.44, .62, .8))
    one(11, 25, -2.8, .10, (.38, .56, .74))
    c.ribbon([(-10.4, 9.8), (-7, 6.8), (-4.6, 2.4)], 1.0, 1.0, "straw", .14)              # 一头用草扎着
    c.ribbon([(-10.4, 9.8), (-13, 9.6), (-14.6, 7.6)], .6, .5, "straw", .1)
    c.ribbon([(-10.4, 9.8), (-12.6, 12), (-12.4, 14.2)], .6, .5, "straw", .2)


def sherd(c, x, h, a, pts, stripe, bias):
    P_ = rot((x, h), a)
    q = [P_(*p) for p in pts]
    c.poly(q, "rust", lambda X, Y: np.clip(3.2 + bias - (X - x) * .20 + (Y - h) * .16 + blobs(X, Y, .3, x), 0, 4))
    # 断口：下面和右边一道暗的厚度
    for i in range(len(q)):
        (x0, y0), (x1, y1) = q[i], q[(i + 1) % len(q)]
        if x1 < x0 - .8 and (y0 + y1) / 2 < h + 1:
            c.ribbon([(x0, y0 + .3), (x1, y1 + .3)], .7, .7, "rust", -.55)
    if stripe:                                               # 原先画在罐子上的一道彩
        c.ribbon([P_(-3.6, stripe), P_(0, stripe + .7), P_(3.4, stripe)], .75, .75, "apron", .1)
    c.ell(*P_(0, 3.2), 1.15, 1.15, "hole", .1)


def shard(c):
    knot = (0, 21.6)
    c.ribbon([knot, (-3.4, 24.6), (-1.6, 28.2), (1.8, 28.2), (3.4, 24.8), knot], .75, .75, "straw", .2)       # 顶上留个圈，好挂
    tops = ((-10.2, 11.6), (10.2, 13.0), (.4, 9.4))
    for x, h in tops:
        c.ribbon([knot, (x * .62, (h + 21.6) / 2 + 1.4), (x, h + .4)], .7, .7, "straw", .02)
    c.ell(*knot, 1.7, 1.5, "straw", .25)
    A1 = [(-4.6, 4.4), (-.6, 6.0), (4.4, 4.0), (3.6, -1.4), (.6, -6.2), (-3.4, -3.2)]
    A2 = [(-3.4, 5.6), (4.4, 5.2), (5.2, .4), (1.4, -2.4), (.2, -6.0), (-4.8, -1.2)]
    A3 = [(-4.4, 5.0), (3.6, 5.8), (4.6, 1.2), (3.0, -4.6), (-2.2, -6.4), (-4.0, -1.0)]
    sherd(c, -10.4, 8.4, -10, A1, -1.4, .2)
    sherd(c, 10, 9.8, 12, A2, 0, -.5)
    sherd(c, .4, 6.4, 0, A3, -2.2, .1)
    for x, h in tops:
        c.ribbon([(x * .98, h + 2.6), (x, h + .2)], .65, .65, "straw", .25)                 # 绳子从眼里穿过去


BIG = {"shard": shard, "jar": jar, "clay_bowl": clay_bowl, "salt": salt, "cloth": cloth, "greens": greens, "melon_strip": melon_strip}

# ===================================================================== 小图：字母是料子，数字是第几档；两格一个像素
S_ = {"r": "rust", "h": "hole", "s": "salt", "l": "linen", "y": "straw", "m": "moss", "p": "peach", "g": "leaf", "w": "stem", "o": "melon", "i": "rind", "a": "apron"}
SMALL = {
    "jar": """
        . . r4r4r3r2. .
        . . . r2r1. . .
        . r4r4r3r2r1. .
        r3r4r3r3r2r1r0.
        r3r4r3r3r2r1r0.
        r2r2r2r1r1r1r0.
        . r3r3r2r1r0. .
        . . r2r1r0. . .""",
    "clay_bowl": """
        r4r4r4r4r3r3r3r2r2
        r3h1h1h1h1h2h2h2r1
        r3r4r3r3r3r2r2r1r0
        . r3r3r3r2r2r1r0. 
        . . . r1r1r0. . . """,
    "salt": """
        . . s4s4. . .
        . s4s4s3s2. .
        l4l3l4l3l3l2.
        . y3y3y2y2. .
        l4l3l3l2l2l1.
        l4l3l3l2l1l1s4
        l2l2l2l1l1l0s2""",
    "cloth": """
        . m4m4m4a4m4m4m3. 
        m4m4m3m3a4m3m3m3m2
        m1m1m1m1a1m1m1m1m0
        m3m3m3m3a3m3m2m2m1
        m1m1m1m1a1m1m0m0m0""",
    "greens": """
        . . g4. g3g4. . .
        g3g4g3g4g4g3g3g2.
        . g3g4w3g4w2g2. .
        g2g3w4g3w3g2g3g1.
        . . g2w4w2g1. . .
        . . y4y3y3y2. . .
        . . w4w3w3w1. . .
        . w4w3. w2w2w1. .""",
    "melon_strip": """
        . . o3. . . . . .
        . o3o2i2. . o4o4. 
        . o3i2. . o4o4i2. 
        . o3i2. o4o4i2. . 
        . y3y3o4o3i2o4o4o4
        . . y2y2o4o4o4o3i1
        . . . . i2i1i1i1. """,
    "shard": """
        . . . y3y4. . . . 
        . . . y3y2. . . . 
        . y3y2y2. y2y2. . 
        r4y4r3. y2. r3y3r2
        r3a4a3. y3. r2a3r1
        . r2r1r4r3r2. r1. 
        . . . r3a3a2. . . 
        . . . . r1r1. . . """,
}


def small(n):
    rows = [r.strip() for r in SMALL[n].strip().splitlines()]
    out = np.zeros((len(rows), 9, 4), np.uint8)
    for y, r in enumerate(rows):
        i = x = 0
        while i < len(r):
            if r[i] == ".":
                i += 2
            else:
                out[y, x] = (*A.MATS[S_[r[i]]][int(r[i + 1])], 255)
                i += 2
            x += 1
    return crop(out)


def crop(a):
    y, x = np.nonzero(a[..., 3])
    return Image.fromarray(a[y.min():y.max() + 1, x.min():x.max() + 1], "RGBA")


def big(n):
    c = Cel()
    BIG[n](c)
    return crop(c.down())


if __name__ == "__main__":
    (OUT / "items").mkdir(exist_ok=True)
    for n in BIG:
        b, s = big(n), small(n)
        b.save(OUT / "steal" / f"item_{n}.png")
        s.save(OUT / "items" / f"{n}.png")
        print(n, b.size, s.size, "" if b.width <= 34 and 17 <= b.height <= 30 and max(s.size) <= 9 else "超了")
