#!/usr/bin/env python3
"""大喝水的在远处吼的那一声，替身。合成的，没有用别人的录音：python3 -B tools/roar_make.py → audio/sfx/drinker_roar.wav。长短跟 data/ears.json 的 blow 走，自己带淡入淡出"""
import json, wave
from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parents[1]; sec = json.loads((R / "data/ears.json").read_text())["breath"]["blow"]; F = 22050
n = int(sec * F); t = np.arange(n) / F; g = np.random.default_rng(7)
def low(x, hz):                                        # 滤掉高的，洞里传过来的声音是闷的
    f = np.fft.rfft(x); q = np.fft.rfftfreq(len(x), 1 / F); return np.fft.irfft(f / (1 + (q / hz) ** 4), len(x))
wob = 1 + .06 * np.sin(2 * np.pi * 1.3 * t) + .03 * low(g.standard_normal(n), 6) * 20; ph = 2 * np.pi * np.cumsum((70 - 16 * t / sec) * wob) / F
throat = sum(np.sin(k * ph + k) / k ** 1.2 for k in range(1, 9)) * (.7 + .3 * np.sin(2 * np.pi * 11 * t + 2 * np.sin(5 * t)))
wind = low(g.standard_normal(n), 420); wind /= np.abs(wind).max()
x = low(throat, 520); x = .6 * x / np.abs(x).max() + .5 * wind
x += .35 * np.concatenate([np.zeros(int(.09 * F)), x[:-int(.09 * F)]]) + .2 * np.concatenate([np.zeros(int(.21 * F)), x[:-int(.21 * F)]])      # 洞里的回声
s = lambda a: np.clip(a, 0, 1) ** 2 * (3 - 2 * np.clip(a, 0, 1)); x *= s(t / .3) * s((sec - t) / .9); x *= .7 / np.abs(x).max()
with wave.open(str(R / "audio/sfx/drinker_roar.wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(F); w.writeframes((x * 32767).astype("<i2").tobytes())
print(round(sec, 1), "秒")
