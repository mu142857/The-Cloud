#!/usr/bin/env python3
"""警哨 → audio/sfx/whistle.wav。急急的一声，对着警察 whistle 那段动作，0.1 秒开始响。"""
import wave
from pathlib import Path
import numpy as np

SR = 44100
rng = np.random.default_rng(3)
out = np.zeros(int(SR * 0.75))

def blow(at, sec):
    t = np.arange(int(SR * sec)) / SR
    env = np.minimum(1, t / 0.03) * np.minimum(1, (sec - t) / 0.05)
    trill = 0.5 + 0.5 * np.sin(2 * np.pi * 27 * t)                       # 哨子里那颗豆在转
    bend = 1 - 0.05 * np.exp(-t / 0.03)                                  # 刚吹起来音低一点
    ph = 2 * np.pi * np.cumsum(bend * (1 + 0.012 * trill)) / SR
    tone = np.sin(1980 * ph) + 0.8 * np.sin(2130 * ph) + 0.12 * np.sin(3960 * ph)
    air = np.convolve(rng.standard_normal(len(t)), [1, -0.6], "same") * 0.10
    i = int(at * SR)
    out[i:i + len(t)] += (tone * (0.45 + 0.55 * trill) + air) * env

blow(0.0, 0.45)
wet = out.copy()                                                         # 街上两边墙的一点回声
for d, g in ((0.061, .22), (0.097, .15), (0.151, .09)): wet[int(d * SR):] += out[:-int(d * SR)] * g
wet *= 0.5 / np.abs(wet).max()
p = Path(__file__).resolve().parent.parent / "audio/sfx/whistle.wav"
with wave.open(str(p), "wb") as w:
    w.setparams((1, 2, SR, 0, "NONE", ""))
    w.writeframes((wet * 32767).astype("<i2").tobytes())
print(p.name, round(len(wet) / SR, 2), "秒")
