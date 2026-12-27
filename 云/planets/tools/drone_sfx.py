#!/usr/bin/env python3
"""偷着偷着飞碟的灯来了：低低的两下「嗡、嗡」，像机身从头顶压过来。python3 -B tools/drone_sfx.py → audio/sfx/lamp_near.wav。scripts/steal_game.gd 用。
别的提醒（nav_alert）是一声高的，这个低一截、连着两下，光听就分得开。
→ audio/sfx/drone_hum.wav：飞碟飞着的低嗡声，4 秒一圈，首尾接得上。scripts/drone.gd 的 _sing()，越近越响。"""
import numpy as np
from sfx_kit import T, TAU, SR, band, save
g = np.random.default_rng(25); t = T(1.0); y = np.zeros(len(t))
for s, f0, a in ((0., 196., 1.), (.34, 165., .9)):          # 第二下再低一点
    u = np.maximum(t - s, 0); on = (t >= s) * np.minimum(1, u / .025) * np.exp(-u / .13)
    ph = TAU * np.cumsum(f0 * (1 - .06 * np.minimum(u / .3, 1))) / SR
    hum = np.sin(ph) + .55 * np.sin(2 * ph + .4) + .3 * np.sin(3.01 * ph) + .16 * np.sin(5.02 * ph)      # 小喇叭放不出 196 以下，留几个高一点的
    y += a * on * (hum * (1 + .22 * np.sin(TAU * 27 * t)) + .10 * band(g, len(t), 300, 1200))
save("near", y, .42, pre="lamp_")
# 嗡声：每一层都是 4 秒里整数圈，杂声也绕着圈抹，接头听不出
n = 4 * SR; t = np.arange(n) / SR; hum = np.zeros(n)
for f, a in ((82., .5), (82.5, .4), (164., .8), (165., .6), (246.5, .45), (329., .28), (411.25, .14)): hum += a * np.sin(TAU * f * t + f)
q = np.fft.rfftfreq(n, 1 / SR); air = np.fft.irfft(np.fft.rfft(g.normal(size=n)) * np.exp(-((q - 420) / 260) ** 2), n); air /= np.abs(air).max()
hum = hum * (1 + .12 * np.sin(TAU * 1.75 * t)) + .5 * air; hum *= .3 / np.abs(hum).max()
import wave; from pathlib import Path
with wave.open(str(Path(__file__).resolve().parents[1] / 'audio/sfx/drone_hum.wav'), 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((hum * 32767).astype('<i2').tobytes())
print('drone_hum 接头差', round(float(abs(hum[0] - hum[-1])), 4), '相邻两点平常最多差', round(float(np.abs(np.diff(hum)).max()), 4))
