"""喷泉的水，12 帧一圈。照定调一：顶上几股细水翻下来，两只盘子边上一条条细流，池面薄薄一层亮。每一股都连着，亮段顺着往下跑"""
import math, numpy as np
from PIL import Image
from .kit import K, rng
from .parts import room
from . import ground as GR
FR, W, H = 12, 144, 124; X0, Y0 = GR.G_ - 72, 1040 - 118; CX, G = 72, 118; Y = lambda v: v + G - 222
def lum(q): q %= 1; return 11 if q < .14 else 9.8 if q < .4 else 8.4 if q < .72 else 7
def sheet_of(c, x0, x1, top, y1, t, seed, l=0.0):
    """一片往下落的水：一条条一两格宽的细流，疏密不匀，有的亮有的几乎透过去"""
    r = rng(seed); x = x0
    while x < x1:
        w = int(r.choice([1, 1, 2, 3])); ph = r.random(); d = float(r.choice([-3, -1.8, -.4, 1.2])); sp = int(r.choice([1, 2])); e = y1 - int(r.integers(0, 3))
        for y in range(round(top(x)), round(e)): c.rect(CX + x, y, CX + x + w, y + 1, "glass", lum((y - y1) / 30 - t * sp + ph) + d + l, 0, .06)
        x += w + int(r.choice([1, 2, 3, 5, 6]))
def frame(f):
    c = K(W, H); t = f / FR
    for s in (-1, 1):                                                   # 顶上：冲起来、翻过去、落进小盘
        for k, (o, h, ph) in enumerate(((3, 16, .1), (8, 14, .45), (14, 10, .8))):
            P = [(CX + s * o * u ** .8 * 1.1, Y(119) - h * math.sin(math.pi * min(1, u * .86)) + 11 * u * u) for u in np.linspace(0, 1, 22)]
            for i in range(21): c.line([P[i], P[i + 1]], "glass", lum(i / 21 * 1.2 - t + ph) - k * .5, 2 if i < 8 and k < 2 else 1)
    for y in range(Y(106), Y(124)): c.rect(CX - 1, y, CX + 1, y + 1, "glass", lum((y - Y(124)) / -16 - t) , 0, .05); c.rect(CX - 1, y, CX, y + 1, "glass", 11)
    up = lambda x: Y(136) + (8 * math.sqrt(max(0, 1 - (x / 21) ** 2)) if abs(x) < 20 else 1); lo = lambda x: Y(163) + (11 * math.sqrt(max(0, 1 - (x / 38) ** 2)) if abs(x) < 36 else 1)
    for a, b, sd in ((-21, -8, 7), (8, 22, 8)): sheet_of(c, a, b, up, Y(159), t, sd)
    for a, b, sd in ((-38, -10, 3), (11, 39, 9)): sheet_of(c, a, b, lo, Y(205), t, sd, -.3 if a > 0 else .2)
    r = rng(5)
    for i in range(20):                                                 # 池面：一条条长短不一的水光，慢慢挪；水落下去的地方碎白
        x = r.uniform(-54, 42); w = r.uniform(5, 15); q = (t + r.random()) % 1; c.rect(CX + x + q * 4 - 2, Y(202) + i % 4, CX + x + q * 4 - 2 + w * (1 - abs(q - .5)), Y(203) + i % 4, "glass", 9.6 - abs(q - .5) * 6)
    for i in range(12): x = float(r.choice([-1, 1])) * r.uniform(9, 40); q = (t * (1 + i % 2) + r.random()) % 1; q < .6 and c.rect(CX + x, Y(202) - 5 * q * (1 - q) * 3, CX + x + 2, Y(203) - 5 * q * (1 - q) * 3, "glass", 11 - q * 3)
    return c
def sheet():
    room(W, H); im = [frame(f).image() for f in range(FR)]; o = Image.new("RGBA", (W * 3, H * 4)); [o.paste(m, (k % 3 * W, k // 3 * H)) for k, m in enumerate(im)]; return o
