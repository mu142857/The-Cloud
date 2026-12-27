#!/usr/bin/env python3
"""拉坯的三声：转盘吱扭吱扭地转（循环）→ clay_spin.wav；泥塌下来啪的一声 → clay_flop.wav；手贴着湿泥抹过去 → clay_rub.wav。都在 audio/sfx/，scripts/pot_wheel.gd 用。"""
import wave
from pathlib import Path
import numpy as np

SR = 44100
rng = np.random.default_rng(23)
def low(x, n): return np.convolve(np.convolve(x, np.ones(n) / n, "same"), np.ones(n) / n, "same")
def one(x): return x / np.abs(x).max()
def save(name, x, top):
    p = Path(__file__).resolve().parent.parent / f"audio/sfx/{name}.wav"; x = one(x) * top
    with wave.open(str(p), "wb") as f: f.setparams((1, 2, SR, 0, "NONE", "")); f.writeframes((x * 32767).astype("<i2").tobytes())
    print(p.name, round(len(x) / SR, 2), "秒")

n = int(SR * 4 / 1.7); t = np.arange(n) / SR; u = t * 1.7                              # 正好四圈，头尾接得上
wrap = lambda x, k: low(np.tile(x, 3), k)[n:2 * n]
rumble = wrap(rng.standard_normal(n), 120); w = one(rumble) * (.55 + .25 * np.sin(2 * np.pi * u))
for k in range(4):                                                                       # 每转一圈木轴吱一下，四圈各不一样
    s = (t - (k + .3 + .06 * rng.random()) / 1.7); on = (s > 0) & (s < .16); f = rng.uniform(300, 360); w += np.where(on, np.sin(2 * np.pi * (f * s + 260 * s * s)) * np.sin(np.pi * np.clip(s, 0, .16) / .16) ** 2, 0) * rng.uniform(.10, .2)
save("clay_spin", w, .35)
t = np.arange(int(SR * .55)) / SR; e = lambda a, b: np.minimum(1, t / a) * np.exp(-t / b)
flop = one(low(rng.standard_normal(len(t)), 14)) * e(.002, .035) + .9 * np.sin(2 * np.pi * (95 * t - 60 * t * t)) * e(.003, .09) + .5 * one(low(rng.standard_normal(len(t)), 40)) * np.minimum(1, np.clip(t - .09, 0, 9) / .01) * np.exp(-np.clip(t - .09, 0, 9) / .07)
save("clay_flop", flop * np.minimum(1, t[::-1] / .05), .6)
t = np.arange(int(SR * .32)) / SR
save("clay_rub", one(low(rng.standard_normal(len(t)), 22)) * np.sin(np.pi * t / t[-1]) ** 1.5, .3)
