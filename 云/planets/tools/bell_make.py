#!/usr/bin/env python3
"""飞碟东边拖着的那只陶铃响一声，替身。合成的：python3 -B tools/bell_make.py → audio/sfx/clay_bell.wav。陶的，闷，不脆；磕两下，第二下轻"""
import wave
from pathlib import Path
import numpy as np
R = Path(__file__).resolve().parents[1]; F = 22050; n = int(1.1 * F); t = np.arange(n) / F
hit = lambda t0, k: k * sum(a * np.sin(2 * np.pi * f * np.maximum(t - t0, 0)) * np.exp(-np.maximum(t - t0, 0) * d) for f, a, d in ((612, 1, 9), (1018, .5, 14), (1687, .28, 24), (2540, .12, 40))) * (t >= t0)
x = hit(0, 1) + hit(.21, .45); x *= np.clip(t / .002, 0, 1) * np.clip((1.1 - t) / .2, 0, 1); x *= .5 / np.abs(x).max()
with wave.open(str(R / "audio/sfx/clay_bell.wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(F); w.writeframes((x * 32767).astype("<i2").tobytes())
