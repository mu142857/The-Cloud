#!/usr/bin/env python3
"""一碗热面的声音，全是合成的。python3 -B tools/noodle_sfx.py → audio/sfx/bowl_set.wav（陶碗搁在木板上）、slurp.wav（一大口吸溜进去，咽一下）。
咚伯敲的三下用鼓楼现成的 drum_轻、drum_轻、drum_重；给干粮只敲一下，用 drum_轻。"""
import sys
sys.dont_write_bytecode = True
from sfx_kit import *
g = np.random.default_rng(31)
t = T(.42); x = .7 * thud(t, 205, 140, .02, .045) + .25 * band(g, len(t), 900, 4500) * np.exp(-t / .003) + sum(a * np.sin(TAU * h * t + p) * np.exp(-t / d) for h, a, d, p in ((790, .34, .06, 0), (1630, .2, .04, 1), (2710, .1, .025, 2)))
k = int(.075 * SR); y = np.zeros(len(t)); y[k:] = x[:-k] * .3; save("bowl_set", x + y, .6, pre="")                                      # 碗底先着一边，再落实
t = T(1.55); u = np.clip(t / 1.02, 0, 1); flap = .5 + .5 * np.sin(TAU * np.cumsum(17 + 13 * u + 2.5 * band(g, len(t), .5, 6)) / SR)         # 吸溜：面条在嘴边抖，越吸越快、越细
x = (band(g, len(t), 700, 2600) * (1 - u) + band(g, len(t), 1700, 5200) * u) * (.25 + .75 * flap ** 1.5) * np.sin(np.pi * u ** 1.35) ** .6 * (u < 1)
b = np.clip((t - 1.2) / .16, 0, 1); f0 = 300 - 150 * b; x = x / np.abs(x).max() + .75 * np.sin(TAU * np.cumsum(f0) / SR) * np.sin(np.pi * b) ** 1.2      # 咽下去，咕
c = np.clip(t - 1.03, 0, None); save("slurp", x + .35 * np.sin(TAU * (620 * c + 900 * c * c)) * np.exp(-c / .018) * (t > 1.03), .6, pre="")                  # 最后那根弹进嘴里
