#!/usr/bin/env python3
"""偷着偷着飞碟的灯来了：低低的两下「嗡、嗡」，像机身从头顶压过来。python3 -B tools/drone_sfx.py → audio/sfx/lamp_near.wav。scripts/steal_game.gd 用。
别的提醒（nav_alert）是一声高的，这个低一截、连着两下，光听就分得开。"""
import numpy as np
from sfx_kit import T, TAU, SR, band, save
g = np.random.default_rng(25); t = T(1.0); y = np.zeros(len(t))
for s, f0, a in ((0., 196., 1.), (.34, 165., .9)):          # 第二下再低一点
    u = np.maximum(t - s, 0); on = (t >= s) * np.minimum(1, u / .025) * np.exp(-u / .13)
    ph = TAU * np.cumsum(f0 * (1 - .06 * np.minimum(u / .3, 1))) / SR
    hum = np.sin(ph) + .55 * np.sin(2 * ph + .4) + .3 * np.sin(3.01 * ph) + .16 * np.sin(5.02 * ph)      # 小喇叭放不出 196 以下，留几个高一点的
    y += a * on * (hum * (1 + .22 * np.sin(TAU * 27 * t)) + .10 * band(g, len(t), 300, 1200))
save("near", y, .42, pre="lamp_")
