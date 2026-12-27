#!/usr/bin/env python3
"""岔渠底罐口里的人声：隔着一根长管子，听得出在说话，听不清字。合成的，没有用谁的录音。
python3 -B tools/pipe_talk.py → audio/sfx/pipe_talk.wav（一直在说）、pipe_murmur.wav（说几句停一停，站在旁边听的），首尾接得上，循环放。scripts/pipe_ear.gd 用。"""
import wave
from pathlib import Path
import numpy as np
SR = 22050; OUT = Path(__file__).resolve().parents[1] / "audio/sfx"
VOWEL = [(730, 1090), (530, 1500), (320, 1900), (450, 850), (340, 760), (600, 1250)]      # 嘴张多大：头两个共鸣

def talk(sec, rest, seed):
    g = np.random.default_rng(seed); n = int(sec * SR); x = np.zeros(n); t = 0.0
    while t < sec - .75:
        low = g.uniform(118, 150); many = int(g.integers(4, 9))                                 # 一小句几个字
        for i in range(many):
            d = g.uniform(.13, .22) * (1.5 if i == many - 1 else 1); m = int(d * SR); q = np.arange(m) / SR
            a, b = low * g.uniform(.92, 1.25) * (1 - .18 * i / many), low * g.uniform(.85, 1.1) * (1 - .22 * i / many)      # 一个字一个调，句子越说越低
            f0 = np.linspace(a, b, m) * (1 + .012 * np.sin(2 * np.pi * 5.5 * q)); ph = 2 * np.pi * np.cumsum(f0) / SR
            (f1, f2), (h1, h2) = VOWEL[g.integers(6)], VOWEL[g.integers(6)]; u = q / d; A = f1 + (h1 - f1) * u; B = f2 + (h2 - f2) * u
            s = sum(np.sin(k * ph) / k * (np.exp(-((k * f0 - A) / 110) ** 2) + .5 * np.exp(-((k * f0 - B) / 160) ** 2) + .12) for k in range(1, 15))
            s = s * np.sin(np.pi * np.clip(u, 0, 1)) ** .6 * g.uniform(.6, 1); j = int(t * SR)
            if j + m < n: x[j:j + m] += s
            t += d * g.uniform(.85, 1.02)
        t += g.uniform(*rest)
    f = np.fft.rfftfreq(n, 1 / SR); X = np.fft.rfft(x)
    X *= 1 / (1 + (f / 620) ** 6) * (f / 90) ** 2 / (1 + (f / 90) ** 2)                      # 闷：高的都吃掉了
    pipe = 1 + 1.3 * sum(np.exp(-((f - r) / 14) ** 2) for r in (172, 344, 516))               # 空罐子自己的嗡嗡声
    back = 1 + .5 * np.exp(-2j * np.pi * f * .041) + .3 * np.exp(-2j * np.pi * f * .087) + .18 * np.exp(-2j * np.pi * f * .16)      # 管子里来回弹。绕圈算的，首尾接得上
    x = np.fft.irfft(X * pipe * back, n); return x / np.abs(x).max()

for name, sec, rest, seed, top in (("pipe_talk", 7.0, (.1, .22), 4, .7), ("pipe_murmur", 11.0, (.6, 1.7), 9, .7)):
    x = talk(sec, rest, seed) * top
    with wave.open(str(OUT / f"{name}.wav"), "wb") as w: w.setparams((1, 2, SR, 0, "NONE", "")); w.writeframes((x * 32767).astype("<i2").tobytes())
    print(name, sec, "秒  响度", round(20 * np.log10(x.std()), 1), "接头差", round(abs(x[0] - x[-1]), 3))
