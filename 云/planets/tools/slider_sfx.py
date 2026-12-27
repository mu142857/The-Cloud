#!/usr/bin/env python3
"""滑子撞上绳结那一声「咔」，合成的。python3 -B tools/slider_sfx.py → audio/sfx/slider_knock.wav（scripts/slider_knot.gd）。
铁轮子撞在疙瘩上，短、硬；后头跟着铁壳空空地一震，绳子吱一下。"""
import wave
from pathlib import Path
import numpy as np

SR = 44100
OUT = Path(__file__).resolve().parent.parent / "audio/sfx/slider_knock.wav"
rng = np.random.default_rng(5); n = int(SR * .75); t = np.arange(n) / SR; f = np.fft.rfftfreq(n, 1 / SR)
band = lambda lo, hi: (lambda x: x / x.std())(np.fft.irfft(np.fft.rfft(rng.standard_normal(n)) * (f / lo) ** 2 / (1 + (f / lo) ** 2) / (1 + (f / hi) ** 4), n))
x = band(900, 4200) * np.exp(-t / .006) * .5                                              # 撞上的那一下
k = int(.045 * SR); x[k:] += (band(700, 3000) * np.exp(-t / .005) * .22)[:-k]                 # 后一个轮子跟着磕上
for hz, a, d in ((340, .5, .05), (512, .38, .07), (865, .3, .06), (1390, .2, .045), (2130, .1, .03)): x += a * np.sin(2 * np.pi * hz * t + hz) * np.exp(-t / d)      # 铁壳
x += .3 * np.sin(2 * np.pi * np.cumsum(120 + 60 * np.exp(-t / .03)) / SR) * np.exp(-t / .09)
s = np.clip((t - .12) / .05, 0, 1) * np.exp(-np.clip(t - .17, 0, 9) / .11)                 # 绳子绷紧
x += .07 * s * np.sign(np.sin(2 * np.pi * np.cumsum(210 + 70 * np.sin(2 * np.pi * 2.1 * t)) / SR)) * (.6 + .4 * band(300, 900) * .3)
x = np.fft.irfft(np.fft.rfft(x) / (1 + (f / 6500) ** 4), n) * np.minimum(1, t / .0008) * np.minimum(1, (t[-1] - t) / .1); x *= .8 / np.abs(x).max()
with wave.open(str(OUT), "wb") as w: w.setparams((1, 2, SR, 0, "NONE", "")); w.writeframes((x * 32767).astype("<i2").tobytes())
print(round(n / SR, 2), "秒")
