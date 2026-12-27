#!/usr/bin/env python3
"""没人叫你去 用的：鸽子咕咕声、扑翅膀，鹅叫，筐蹭着棚顶。合成的，没有用谁的录音。python3 -B tools/nook_sfx.py → audio/sfx/ 的 pigeon_coo、pigeon_flap、goose_honk、basket_rub。scripts/nook.gd、nook_town.gd 用。"""
import wave
from pathlib import Path
import numpy as np
SR = 22050; OUT = Path(__file__).resolve().parents[1] / "audio/sfx"

def save(name, x):
    x = x / np.abs(x).max() * .7
    with wave.open(str(OUT / f"{name}.wav"), "wb") as w: w.setparams((1, 2, SR, 0, "NONE", "")); w.writeframes((x * 32767).astype("<i2").tobytes())
    print(name, round(len(x) / SR, 2), "秒")

def coo(d, a, top, b):                      # 一声：先爬上去再落下来，喉咙里打颤
    q = np.arange(int(d * SR)) / SR; u = q / d
    f = np.where(u < .35, a + (top - a) * np.sin(u / .35 * np.pi / 2), top + (b - top) * (np.clip(u - .35, 0, 1) / .65) ** 1.4)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return (np.sin(ph) + .22 * np.sin(2 * ph) + .07 * np.sin(3 * ph)) * (1 - .38 * (.5 + .5 * np.sin(2 * np.pi * 26 * q))) * np.sin(np.pi * u) ** .7
x = np.zeros(int(1.15 * SR))
for at, args, k in ((.0, (.17, 290, 330, 300), .55), (.21, (.2, 300, 372, 318), .8), (.46, (.56, 305, 410, 262), 1.0)):
    s = coo(*args) * k; i = int(at * SR); x[i:i + len(s)] += s
save("pigeon_coo", x)

g = np.random.default_rng(7); x = np.zeros(int(.95 * SR)); t = .01; k = 1.0      # 扑翅膀：一下一下的风，越来越轻
while t < .82:
    m = int(.075 * SR); n = np.convolve(g.normal(size=m + 24), np.ones(9) / 9, "same")[:m]; u = np.arange(m) / m
    i = int(t * SR); m2 = min(m, len(x) - i); x[i:i + m2] += (n * np.sin(np.pi * u) ** .5 * (1 - u) * k)[:m2]; t += .083 + .03 * (1 - k); k *= .87
save("pigeon_flap", x)

# 鹅叫一声：鼻子里挤出来的，嘴一张一合两下，沙
q = np.arange(int(.62 * SR)) / SR; x = np.zeros(len(q))
for at, d, a, b in ((.0, .2, 330, 410), (.24, .36, 430, 300)):
    u = np.clip((q - at) / d, 0, 1); on = (q >= at) & (q < at + d); ph = 2 * np.pi * np.cumsum(np.where(on, a + (b - a) * u, 0)) / SR
    s = sum(np.sin(k * ph) * w for k, w in ((1, .5), (2, .9), (3, 1.0), (4, .7), (5, .45), (6, .25))) * (1 + .25 * np.sin(2 * np.pi * 58 * q))
    x += np.where(on, s * np.sin(np.pi * u) ** .45, 0)
save("goose_honk", np.convolve(x, np.ones(3) / 3, "same"))

g = np.random.default_rng(11); x = np.zeros(int(.66 * SR))          # 筐蹭着棚顶挪：草编的，细碎，一紧一松
for i in range(46):
    t = g.uniform(0, .58); m = int(g.uniform(.006, .022) * SR); n = np.convolve(g.normal(size=m + 8), np.ones(5) / 5, "same")[:m] * np.hanning(m); j = int(t * SR)
    x[j:j + m] += n[:len(x) - j] * (.35 + .65 * abs(np.sin(t / .6 * np.pi * 2))) * g.uniform(.4, 1)
save("basket_rub", x)
