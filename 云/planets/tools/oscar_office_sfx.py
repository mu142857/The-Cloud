"""见习律师事务所的声音，全是合成的：撕小票、贴上、纸卷滚、椅子腿刮地、灯绳、坏灯管、喉囊、倒吸一口气……

    "/Users/jiamulin/Desktop/程序programs/AI Oscar/.venv/bin/python" -B planets/tools/oscar_office_sfx.py
写到 planets/art/oscar/office/sfx/。零件用 sfx_kit.py 的。敲门、滴水、铅笔、翻纸这些用全游戏共用的 audio/sfx/。
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sfx_kit as kit  # noqa: E402
from sfx_kit import SR, T, TAU, band, ring, rub, save, slow, thud  # noqa: E402

kit.OUT = Path(__file__).resolve().parents[1] / "art/oscar/office/sfx"
kit.OUT.mkdir(parents=True, exist_ok=True)
g = np.random.default_rng(198)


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


def scrape(n, f0, f1, peaks, grit=.35):
    """一粘一滑的刮擦：音高从 f0 走到 f1，过一遍铁管和木地板的共鸣。"""
    t = T(n); k = t / n; pull = f0 + (f1 - f0) * k; body = ring(rub(g, pull, .5), peaks, .1); body = 1.3 * np.tanh(body / body.std() * .8) + grit * band(g, len(t), 700, 3800)
    return body * np.minimum(1, t / .03) * np.clip((n - t) / .10, 0, 1) * (.65 + .35 * slow(g, len(t), 14))


# ---- 纸
rip = at(.34, *[(.02 + .16 * (i / 26) ** .8 + g.uniform(0, .004), puff(1400, 6800, .03, .001, .006, g.uniform(.5, 1.1))) for i in range(26)], (.0, puff(900, 5200, .26, .10, .05, .5)), (.185, puff(1800, 7000, .06, .001, .016, 1.5)))
save("rip", rip, .52, pre="")
save("stick", at(.2, (0, thud(T(.12), 240, 120, .012, .03) * 1.1), (0, puff(700, 4200, .1, .001, .014, .75)), (.03, puff(1500, 5000, .08, .01, .02, .22))), .46, pre="")
save("paper_slap", at(.4, (0, puff(500, 3600, .2, .002, .03, 1.0)), (0, thud(T(.2), 170, 80, .015, .05)), (.06, puff(900, 5000, .3, .05, .07, .28))), .5, pre="")
save("card_set", at(.3, (0, tick(1150, .018, .6)), (.0, thud(T(.15), 320, 170, .01, .03)), (.07, tick(1320, .014, .28))), .4, pre="")
save("card_flip", at(.55, (0, puff(1100, 5200, .3, .10, .07, .35)), (.30, tick(1080, .02, .7)), (.30, thud(T(.15), 300, 150, .01, .035)), (.37, tick(1260, .014, .3))), .42, pre="")
save("roll_set", at(.4, (0, thud(T(.25), 190, 95, .02, .06)), (0, puff(500, 2600, .2, .004, .04, .5)), (.09, .4 * thud(T(.2), 210, 110, .02, .04))), .44, pre="")
save("roll_tick", at(.12, (0, puff(900, 3600, .1, .008, .022, .8)), (.0, thud(T(.08), 260, 150, .01, .02) * .5)), .3, pre="")
n = 2.2; t = T(n); spin = 7 + 26 * np.minimum(1, t / .5) * np.exp(-np.maximum(0, t - .5) / .8)          # 纸卷滚远：一圈一声，越滚越快又慢下来
hit = np.where(np.diff(np.floor(np.cumsum(spin) / SR), prepend=0) > 0)[0]
save("roll_run", at(n, (0, band(g, len(t), 600, 4200) * .5 * np.minimum(1, t / .25) * np.exp(-np.maximum(0, t - .6) / .7)), *[(i / SR, puff(380, 2400, .08, .002, .018, .9 * np.exp(-i / SR / 1.3))) for i in hit if i / SR < n - .1]), .5, pre="")
save("print", at(.5, *[(i * .085, ring(puff(700, 4200, .07, .008, .022, .8), [(1500, 350, 1), (2800, 500, .5)])) for i in range(4)], (.36, puff(1600, 6200, .1, .02, .03, .5))), .34, pre="")
save("glow", at(1.3, (0, .7 * bell(784, .5, 1.2)), (.09, .8 * bell(1174.7, .55, 1.2))) , .2, pre="")

# ---- 屋里的东西
FE = [(420, 60, 1.0), (910, 110, .8), (1630, 170, .5), (2700, 300, .25)]
save("chair_scrape", at(.62, (0, scrape(.5, 58, 104, FE)), (.0, 1.6 * thud(T(.2), 120, 62, .03, .05)), (.47, 1.3 * thud(T(.14), 150, 76, .02, .04)), (.50, .3 * tick(610, .03))), .62, pre="")
save("chair_creak", at(.5, (0, .8 * scrape(.34, 34, 22, [(330, 50, 1), (760, 90, .7), (1400, 150, .3)], .1)), (.05, .9 * thud(T(.25), 105, 58, .03, .07))), .46, pre="")
save("seat", at(.45, (0, 1.3 * thud(T(.3), 118, 55, .03, .08)), (.01, puff(250, 1500, .3, .02, .06, .5)), (.12, .4 * scrape(.16, 30, 44, FE, .1))), .5, pre="")
save("cord", at(.5, *[(i * .017, tick(2100 + 160 * (i % 3), .006, .22, .03)) for i in range(7)], (.125, tick(1500, .012, 1.0)), (.128, thud(T(.1), 420, 210, .008, .02)), (.21, tick(2300, .02, .25)), (.27, tick(2150, .02, .14))), .46, pre="")
save("tube_tick", at(.28, (0, tick(3100, .008, .7, .05)), (.0, bell(1240, .06, .25) * .35), (.05, tick(3400, .006, .3, .05))), .3, pre="")
n = 2.0; t = T(n); save("tube_buzz", (sum(a * np.sign(np.sin(TAU * f * t)) * .4 + a * np.sin(TAU * f * t) for f, a in ((100, .8), (200, .5), (400, .22), (700, .10))) + .25 * band(g, len(t), 1800, 5200)) * (.85 + .15 * slow(g, len(t), 5)), .3, True, "")
save("door_open", at(.95, (0, tick(520, .02, .6)), (.0, thud(T(.15), 300, 150, .01, .03)), (.10, .55 * scrape(.62, 26, 40, [(520, 60, 1), (1180, 110, .6), (2050, 180, .3)], .06)), (.12, puff(250, 1600, .7, .2, .2, .22))), .42, pre="")
save("door_shut", at(.8, (0, puff(160, 900, .3, .06, .08, .5)), (.05, 1.7 * thud(T(.35), 105, 46, .03, .10)), (.06, tick(560, .03, .5)), *[(.09 + i * .045, tick(1900 + 90 * i, .03, .16 * .7 ** i)) for i in range(6)]), .58, pre="")
save("drawer", at(.6, (0, puff(260, 1900, .34, .12, .06, .6)), (.0, .4 * scrape(.3, 40, 62, [(260, 50, 1), (640, 90, .6)], .15)), (.30, thud(T(.2), 170, 85, .02, .05) * 1.2)), .44, pre="")
save("till", at(1.3, (0, puff(260, 2100, .22, .04, .05, .6)), (.14, thud(T(.2), 180, 90, .02, .05) * 1.2), (.15, bell(1568, .42, 1.1)), (.16, .45 * bell(2349, .3, 1.0)), *[(.24 + i * .05, tick(2300 + 180 * (i % 3), .03, .2 * .8 ** i)) for i in range(5)]), .42, pre="")
save("phone_up", at(2.0, (0, tick(780, .02, .8)), (.0, thud(T(.12), 340, 180, .01, .03)), (.12, .09 * np.sin(TAU * 440 * T(1.5)) * np.clip(np.minimum(T(1.5) / .02, (1.5 - T(1.5)) / .02), 0, 1)), (1.76, tick(700, .02, .8)), (1.77, thud(T(.15), 260, 130, .015, .04))), .38, pre="")
save("blinds", at(.7, *[(i * .036 + g.uniform(0, .008), tick(1500 + g.uniform(-300, 500), .010, .5 + .3 * np.sin(i), .05)) for i in range(14)], (0, puff(900, 4200, .55, .08, .16, .3)), (.54, thud(T(.12), 240, 130, .01, .03))), .36, pre="")

# ---- 客户
save("flap_step", at(.3, (0, 1.2 * thud(T(.2), 130, 66, .02, .045)), (.01, ring(puff(300, 1900, .14, .002, .03, .7), [(420, 90, 1), (900, 160, .5)])), (.06, puff(500, 2200, .1, .01, .02, .3))), .44, pre="")
save("pouch", at(1.0, *[(.05 + i * .17, ring(puff(160, 1300, .2, .03, .05, .9), [(230 + 30 * i, 50, 1), (610, 90, .6)])) for i in range(4)], *[(.16 + i * .17, puff(1200, 5600, .12, .02, .03, .4)) for i in range(4)]), .46, pre="")
n = .62; t = T(n); w = np.fft.irfft(np.fft.rfft(g.standard_normal(len(t))), len(t)); v = np.sin(TAU * np.cumsum(260 + 330 * (t / n) ** 1.6) / SR)
save("gasp", ring(band(g, len(t), 500, 3800) * .9 + .22 * v, [(620, 120, 1.), (1350, 220, .8), (2500, 420, .4)]) * np.minimum(1, t / .05) * (t / n) ** .5 * np.clip((n - t) / .05, 0, 1), .6, pre="")
n = 1.75; t = T(n); f = 190 + 240 * (t / n) ** 1.3                                                    # 吸面条似的，一颤一颤
save("slurp", (ring(band(g, len(t), 300, 3400), [(700, 140, 1.), (1500, 260, .7)]) * 1.0 + .5 * np.sin(TAU * np.cumsum(f * (1 + .05 * np.sin(TAU * 27 * t))) / SR)) * (.6 + .4 * np.sin(TAU * (17 + 9 * t) * t)) * np.minimum(1, t / .08) * np.clip((n - t) / .06, 0, 1) + at(n, *[(i * .05, puff(1500, 5600, .05, .004, .012, .5)) for i in range(33)]), .56, pre="")
save("beak_shut", at(.35, (0, thud(T(.2), 330, 170, .012, .04) * 1.4), (0, tick(610, .02, .6)), (.02, puff(200, 1200, .2, .01, .05, .5))), .52, pre="")
n = .5; t = T(n); save("gulp", at(.6, (0, np.sin(TAU * np.cumsum(210 - 130 * np.minimum(1, t / .13) + 170 * np.clip((t - .17) / .1, 0, 1)) / SR) * np.exp(-((t - .09) / .06) ** 2) * 1.2 + .8 * np.sin(TAU * np.cumsum(130 + 260 * np.clip((t - .19) / .08, 0, 1)) / SR) * np.exp(-((t - .24) / .035) ** 2)), (.05, puff(200, 1100, .2, .02, .04, .3))), .6, pre="")

# ---- 第二单：伞、计价器、雨靴
def splat(n, drops, spread, a=1.0):
    """水泼出去：先一大片，再零零碎碎的滴。"""
    y = at(n, (0, puff(420, 5200, n * .7, .012, .07, a)), *[(.03 + spread * g.random() ** 1.6, a * g.uniform(.15, .5) * np.sin(TAU * np.cumsum(g.uniform(700, 1500) + 5200 * T(.045)) / SR) * np.exp(-T(.045) / .011)) for _ in range(drops)]); return a * np.tanh(y / (y.std() + 1e-9) * .5)


save("ding", at(1.6, (0, tick(3900, .004, .35, .03)), (.004, bell(2093, .55, 1.5)), (.004, .35 * bell(2093 * 1.007, .5, 1.4)), (.0, .12 * thud(T(.1), 300, 180, .01, .02))), .34, pre="")
save("rib", at(.16, (0, tick(1350, .009, .6, .06)), (.012, tick(1980, .006, .3, .05)), (0, puff(500, 2600, .12, .004, .02, .35))), .26, pre="")
save("cloth", at(.34, (0, puff(260, 2400, .3, .05, .07, .8)), (.05, puff(1400, 5200, .2, .04, .05, .28))), .3, pre="")
save("brolly_swing", at(.5, (0, puff(160, 1300, .46, .16, .10, .9)), (.05, puff(900, 3800, .3, .1, .07, .25))), .36, pre="")
save("brolly_open", at(.7, (0, puff(300, 3200, .1, .03, .02, .4)), (.05, 1.7 * thud(T(.3), 165, 62, .03, .075)), (.05, puff(260, 3600, .3, .003, .05, 1.1)), (.055, tick(1500, .012, .7)), *[(.10 + i * .028, tick(1700 + 190 * (i % 3), .008, .28 * .75 ** i, .05)) for i in range(6)], (.09, splat(.4, 9, .25, .25))), .62, pre="")
save("brolly_close", at(.85, *[(i * .036, tick(1250 + 130 * (i % 4), .008, .3 + .04 * i, .05)) for i in range(8)], (0, puff(260, 2800, .4, .22, .05, .9)), (.30, 1.3 * thud(T(.25), 200, 88, .02, .05)), (.30, puff(400, 3400, .3, .004, .05, .8)), (.31, tick(1150, .015, .8))), .56, pre="")
save("brolly_set", at(.6, (0, 1.4 * thud(T(.3), 150, 70, .02, .06)), (0, puff(260, 2200, .3, .004, .05, .7)), (.05, tick(1600, .01, .4)), (.08, .6 * thud(T(.2), 190, 95, .02, .04)), (.03, splat(.45, 12, .3, .35))), .5, pre="")
save("brolly_lay", at(.7, (0, 1.2 * thud(T(.25), 170, 82, .02, .05)), (0, puff(240, 2000, .3, .006, .06, .8)), (.10, thud(T(.2), 260, 130, .015, .04)), (.10, tick(980, .02, .6)), (.17, tick(1120, .015, .25)), (.22, tick(1060, .012, .12))), .48, pre="")
save("splash", splat(1.0, 34, .7), .48, pre="")
save("boots", at(.3, (0, 1.1 * thud(T(.18), 150, 78, .014, .035)), (.012, ring(puff(400, 2600, .14, .004, .028, .8), [(560, 120, 1), (1250, 240, .5)])), (.09, puff(900, 3200, .08, .02, .02, .22))), .4, pre="")
save("bucket", at(1.0, (0, tick(430, .09, .9, .5)), (.0, tick(1010, .06, .5, .4)), (.0, thud(T(.2), 210, 110, .015, .04)), (.09, tick(445, .05, .35, .3)), (.05, splat(.5, 12, .3, .4))), .46, pre="")
