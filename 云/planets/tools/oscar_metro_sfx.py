"""奥斯卡星地铁的声音，全是合成的：车轮、隧道、开关门、报站铃，售票机的按键、投币、齿轮、打印、收票，读卡器打孔。

    "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" -B planets/tools/oscar_metro_sfx.py
写到 planets/art/oscar/metro/sfx/。零件用 sfx_kit.py 的。
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sfx_kit as kit  # noqa: E402
from sfx_kit import SR, T, TAU, band, ring, save, slow, thud  # noqa: E402

kit.OUT = Path(__file__).resolve().parents[1] / "art/oscar/metro/sfx"
kit.OUT.mkdir(parents=True, exist_ok=True)
g = np.random.default_rng(29)


def at(n, *parts):
    """[(第几秒, 声音)] 叠进 n 秒里。"""
    x = np.zeros(int(n * SR))
    for s, y in parts:
        i = int(s * SR); y = y[:len(x) - i]; x[i:i + len(y)] += y
    return x


def tick(f, d, a=1.0, n=.12):
    t = T(n); return a * (np.sin(TAU * f * t) + .5 * np.sin(TAU * f * 2.76 * t) * np.exp(-t / (d * .5)) + .25 * np.sin(TAU * f * 5.4 * t) * np.exp(-t / (d * .3))) * np.exp(-t / d)


def puff(lo, hi, n, rise, fall, a=1.0):
    t = T(n); return a * band(g, len(t), lo, hi) * np.minimum(1, t / rise) * np.exp(-np.maximum(0, t - rise) / fall)


def bell(f, d, n):
    t = T(n); return sum(a * np.sin(TAU * f * r * t) * np.exp(-t / (d * k)) for r, a, k in ((1, 1, 1), (2.0, .45, .6), (3.01, .18, .4), (4.2, .10, .25))) * np.minimum(1, t / .004)


# 循环：长度取轨缝间隔的整数倍，两头接得上
gap = 214 / 320
n = gap * 6; t = T(n)
bed = ring(band(g, len(t), 60, 420), [(95, 30, 1.0), (190, 50, .5), (330, 60, .25)]) * (.8 + .2 * slow(g, len(t), 2))
x = bed / bed.std() * .16
for i in range(6):
    for d, a in ((.04, 1), (.15, .72)):
        k = at(n, ((i * gap + d) % n, a * (thud(T(.16), 150, 72, .02, .05) + .28 * ring(puff(400, 2600, .16, .001, .02), [(720, 160, 1), (1500, 300, .5)]))))
        x += k * .8
save("rail", x, .55, True, "")
n = gap * 6; t = T(n)
y = ring(band(g, len(t), 90, 1100), [(128, 24, 1.2), (256, 40, .8), (384, 50, .45), (610, 90, .3)]); y = y / y.std() * .2 * (.75 + .25 * slow(g, len(t), 3))
for i in range(12):
    y += at(n, ((i * gap / 2 + .05) % n, .3 * puff(300, 1500, .22, .05, .05)))       # 每过一盏灯、一根钢肋，风声顶一下
save("tube", y, .5, True, "")
save("doors", at(1.0, (0, puff(900, 5200, .6, .03, .16, .5)), (.05, ring(puff(120, 900, .5, .12, .16, .7), [(210, 60, 1), (430, 90, .5)])), (.52, thud(T(.3), 130, 60, .03, .07) * 1.6), (.52, tick(640, .03, .25))), .5, pre="")
save("chime", at(2.4, (0, bell(659.3, .5, 2.2)), (.34, .9 * bell(523.3, .6, 2.0)), (.68, .8 * bell(784, .75, 1.7))), .34, pre="")
# 售票机
save("open", at(.5, (0, puff(200, 1600, .3, .08, .07, .4)), (.24, thud(T(.2), 210, 120, .02, .05)), (.26, tick(1480, .05, .3, .2))), .4, pre="")
save("shut", at(.35, (0, puff(200, 1400, .25, .03, .06, .4)), (.16, thud(T(.18), 180, 90, .02, .05))), .38, pre="")
save("pick", at(.42, *[(i * .045, tick(1250 + i * 95, .035, .5 + .06 * i)) for i in range(6)]), .26, pre="")
save("no", at(.36, (0, tick(196, .09, 1, .16)), (.13, tick(174, .11, 1, .2))), .36, pre="")
save("key", at(.3, (0, thud(T(.2), 260, 110, .015, .05) * 1.3), (.0, tick(900, .02, .5)), (.12, tick(1300, .02, .3))), .5, pre="")
save("coin", at(.8, (0, bell(2093, .14, .4)), (.09, .7 * bell(2637, .12, .4)), (.22, .5 * tick(820, .05)), (.30, .4 * tick(690, .05)), (.42, .8 * thud(T(.2), 300, 160, .02, .05))), .36, pre="")
save("gears", at(1.0, (0, ring(puff(150, 1400, 1.0, .25, .3, .35), [(300, 70, 1), (620, 100, .6)])), *[(i * .052 + .01 * (i % 3), tick(520 + 130 * (i % 4), .018, .35 + .25 * np.sin(np.pi * i / 18), .08)) for i in range(18)]), .38, pre="")
save("print", at(.65, *[(i * .142, ring(puff(700, 4200, .11, .012, .035, .8), [(1500, 350, 1), (2800, 500, .5)])) for i in range(4)], *[(i * .142 + .1, tick(980, .02, .5)) for i in range(4)]), .34, pre="")
save("take", at(.3, (0, puff(1500, 6500, .22, .05, .05, .7)), (.05, puff(600, 2200, .2, .04, .05, .4))), .3, pre="")
save("punch", at(.35, (0, tick(700, .02, .5)), (.05, thud(T(.2), 340, 130, .012, .045) * 1.4), (.05, tick(1900, .03, .5)), (.2, .5 * bell(1760, .1, .15))), .46, pre="")
