#!/usr/bin/env python3
"""隔着墙听见的水声：闷闷的一股水在里头走，夹几声咕嘟 → audio/sfx/wall_water.wav。scripts/wet_gate.gd 用（敲湿墙第三下，她贴上去听）。"""
import wave
from pathlib import Path
import numpy as np

SR = 44100
rng = np.random.default_rng(11)
t = np.arange(int(SR * 2.3)) / SR
def low(x, n): return np.convolve(np.convolve(x, np.ones(n) / n, "same"), np.ones(n) / n, "same")
def slow(hz): return np.interp(t, np.arange(0, 3, 1 / hz), rng.random(len(np.arange(0, 3, 1 / hz))))
w = low(rng.standard_normal(len(t)), 90); w = w / w.std() * (.35 + .65 * slow(5)) + .5 * (lambda q: q / q.std())(low(rng.standard_normal(len(t)), 260)) * slow(2.2)
for at in np.sort(rng.uniform(.25, 2.0, 11)):                                       # 咕嘟：一个个往上滑的低音
    u = t - at; f = rng.uniform(150, 330); on = u > 0; w += np.where(on, np.sin(2 * np.pi * f * (u + 1.6 * u * u)) * np.exp(-np.clip(u, 0, 9) / .045) * np.minimum(1, np.clip(u, 0, 9) / .006), 0) * rng.uniform(.8, 2.0)
w *= np.minimum(1, t / .45) * np.minimum(1, t[::-1] / .7); w *= .4 / np.abs(w).max()
p = Path(__file__).resolve().parent.parent / "audio/sfx/wall_water.wav"
with wave.open(str(p), "wb") as f: f.setparams((1, 2, SR, 0, "NONE", "")); f.writeframes((w * 32767).astype("<i2").tobytes())
q = np.abs(np.fft.rfft(w)) ** 2; print(p.name, round(len(w) / SR, 2), "秒，八成的力气在", int(np.interp(.8, np.cumsum(q) / q.sum(), np.fft.rfftfreq(len(w), 1 / SR))), "赫兹以下")
