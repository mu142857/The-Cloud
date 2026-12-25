#!/usr/bin/env python3
"""大个数缸的两声：手拍在缸肚上的闷响 → audio/sfx/jar_thump.wav；直起腰，杖头点地 → audio/sfx/staff_tap.wav。scripts/grain_shop.gd 用。"""
import wave
from pathlib import Path
import numpy as np

SR = 44100
rng = np.random.default_rng(7)

def ring(t, f, fall, drop=0.0): return np.sin(2 * np.pi * np.cumsum(f * (1 + drop * np.exp(-t / 0.02))) / SR) * np.exp(-t / fall)
def soft(x, n): return np.convolve(x, np.ones(n) / n, "same")
def save(name, x, top):
    x = x * np.minimum(1, np.arange(len(x)) / (SR * 0.002)) * np.minimum(1, np.arange(len(x))[::-1] / (SR * 0.03))
    x *= top / np.abs(x).max()
    p = Path(__file__).resolve().parent.parent / f"audio/sfx/{name}.wav"
    with wave.open(str(p), "wb") as w:
        w.setparams((1, 2, SR, 0, "NONE", ""))
        w.writeframes((x * 32767).astype("<i2").tobytes())
    print(p.name, round(len(x) / SR, 2), "秒")

t = np.arange(int(SR * 0.7)) / SR
thump = ring(t, 118, .13, .5) + .45 * ring(t, 187, .09) + .16 * ring(t, 402, .05) + .5 * soft(rng.standard_normal(len(t)), 60) * np.exp(-t / .018)      # 陶缸肚子空，低低地嗡一下
thump += .05 * ring(t, 260 + 40 * np.sin(2 * np.pi * 3.1 * t), .25) * np.minimum(1, t / .08)                                                        # 里头的水跟着晃
save("jar_thump", thump, .6)
t = np.arange(int(SR * 0.35)) / SR
tap = ring(t, 520, .022, .25) + .6 * ring(t, 890, .014) + .7 * ring(t, 96, .05, .6) + .6 * soft(rng.standard_normal(len(t)), 9) * np.exp(-t / .008)      # 木头杵在夯土地上：短，脆一点
save("staff_tap", tap, .55)
