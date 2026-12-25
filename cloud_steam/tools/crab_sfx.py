#!/usr/bin/env python3
"""罐蟹走路的碎脚步，合成的。python3 -B tools/crab_sfx.py → audio/sfx/crab_walk.wav（0.8 秒一圈，头尾接得上，正好是它走路的八格）。scripts/jar_show.gd 用。"""
import sys
sys.dont_write_bytecode = True
from sfx_kit import *
g = np.random.default_rng(61); n = int(.8 * SR); x = np.zeros(n); m = int(.09 * SR); t = np.arange(m) / SR
for i in range(8):                                       # 一格落两三只小脚，尖脚戳在土上
    for k in range(3 if i % 2 == 0 else 2):
        f = g.uniform(1300, 2300); q = np.sin(TAU * f * t) * np.exp(-t / .004) + .8 * band(g, m, 900, 4200) * np.exp(-t / .009) + .5 * thud(t, 420, 260, .01, .012)
        at = int((i * .1 + .004 + k * .027 + g.uniform(0, .008)) * SR); np.add.at(x, (at + np.arange(m)) % n, q * g.uniform(.45, 1.) * (1. if k == 0 else .6))
save("crab_walk", ring(x, [(480, 90, .5), (960, 160, .3)], .8), .28, True, pre="")      # 背着空陶罐，带一点罐子的嗡
