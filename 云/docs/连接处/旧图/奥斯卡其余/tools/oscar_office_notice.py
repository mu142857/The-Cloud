"""事务所窗台底下那张旧招聘启事，写进 art/oscar/office/notice.png。颜色从 law/office_front.png 的窗台和墙板上取，不比窗台亮。

    "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" -B planets/tools/oscar_office_notice.py
"""
from pathlib import Path

import numpy as np
from PIL import Image

P = Path(__file__).resolve().parents[1]; front = np.asarray(Image.open(P / "art/oscar/law/office_front.png").convert("RGB")).astype(float)
W, HH = 24, 31; X0, Y0 = 508 - 12 - 392, 168 - 36                 # 左上角落在原图的哪儿，和 oscar_law.gd 的 NOTICE 一致
sill = front[122, 100:150].mean(0); wall = front[Y0:Y0 + HH, X0:X0 + W]
o = np.zeros((HH, W, 4)); rng = np.random.default_rng(5)
paper = sill * np.array([1.40, 1.38, 1.22])                       # 受潮发黄的纸，还是这条街的灰
for y in range(28):
    a = 3 + (y in (9, 10, 11, 22)); b = 21 - (y in (4, 15, 16))     # 边泡得毛了
    if y > 23: b -= (y - 23) * 1                                   # 右下角翘起来
    if y == 27: a += 2
    for x in range(a, b):
        k = 1.0 + .07 * (x > 14) - .10 * (y > 17) - .07 * (x - a < 5 and y > 9)          # 路灯在右边；下半截洇了水
        if 13 <= y <= 13: k -= .12                                 # 对折过的印子
        o[y + 1, x] = [*(paper * k), 255]
for y in range(24, 28):                                            # 翘起来那角的背面，压着一道影子
    b = 22 - (y - 23)
    for x in range(b, min(b + 2, 23)): o[y + 1, x] = [*(paper * .62), 255]
for x in range(4, 21): o[28, x] = [*(wall[28, x] * .45), 255] if o[28, x, 3] == 0 else o[28, x]
for y in range(4, 28):                                             # 左边、底下投在墙板上的一线影
    a = 3 + (y - 1 in (9, 10, 11, 22))
    if o[y, a - 1, 3] == 0: o[y, a - 1] = [*(wall[y, a - 1] * .5), 255]
ink = paper * .40; pale = paper * .62
for y, a, b, c in ((5, 7, 18, ink), (6, 7, 18, ink), (10, 6, 19, pale), (12, 6, 16, pale), (16, 7, 19, pale), (19, 7, 14, pale), (22, 8, 17, ink)):
    for x in range(a, b): o[y, x, :3] = c
for x in (7, 8, 11, 12, 15): o[4, x, :3] = ink                     # 标题粗，上沿高低不平
for x in range(9, 15): o[1, x] = [*(sill * 1.15), 255]; o[0, x] = [*(sill * .95), 255]  # 顶上一条胶带
Image.fromarray(np.clip(o, 0, 255).astype(np.uint8)).save(P / "art/oscar/office/notice.png")
