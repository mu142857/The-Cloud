#!/usr/bin/env python3
"""鼓楼的鼓和吊粮袋漏粮的沙沙声，都是合成的。python3 -B tools/drum_sfx.py → audio/sfx/drum_{轻,重}{,_闷}.wav（scripts/drum.gd）、grain_run.wav（scripts/sack.gd，首尾接得上，循环放）。
鼓：大鼓，低，皮松。轻的是头两下，重的是第三下。闷的那份是同一下隔着棚顶听，和敞亮的那份从同一格开始，两份叠着走才不打架。"""
import wave
from pathlib import Path
import numpy as np

SR = 44100
OUT = Path(__file__).resolve().parent.parent / "audio/sfx"
rng = np.random.default_rng(11)

def low(x, hz, k=4): f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(np.fft.rfft(x) / (1 + (f / hz) ** k), len(x))
def save(name, x, sec=None):
    with wave.open(str(OUT / f"{name}.wav"), "wb") as w:
        w.setparams((1, 2, SR, 0, "NONE", "")); w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
    print(name, round(len(x) / SR, 2), "秒  最响", round(float(np.abs(x).max()), 2))

def drum(heavy):
    n = int(SR * 1.9); t = np.arange(n) / SR
    bend = 1 + (.55 if heavy else .35) * np.exp(-t / .035)                       # 槌子压下去，皮绷紧一下又松开
    ph = 2 * np.pi * np.cumsum(bend) / SR
    x = np.sin(66 * ph) * np.exp(-t / (.42 if heavy else .3))
    for f, a, d in ((105, .85, .26), (141, .6, .19), (197, .34, .12), (268, .15, .07)): x += a * np.sin(f * ph + f) * np.exp(-t / d)      # 小喇叭放不出 66，靠上面这几层听见
    x += (.55 if heavy else .3) * low(rng.standard_normal(n), 520) * 6 * np.exp(-t / .012)      # 裹了布的槌子落下来，噗的一下
    dry = x.copy()
    for s, g in ((.13, .22), (.21, .15), (.34, .1), (.52, .06)): k = int(s * SR); x[k:] += low(dry, 260)[:-k] * g      # 街两边墙上回来的
    return x * np.minimum(1, t / .002) * np.minimum(1, (t[-1] - t) / .5) ** 2

for name, heavy, top in (("轻", False, .5), ("重", True, .85)):
    x = drum(heavy); x *= top / np.abs(x).max()
    save("drum_" + name, x); t = np.arange(len(x)) / SR
    save("drum_" + name + "_闷", low(x, 150, 4) * 1.3 * np.minimum(1, t / .004) * np.minimum(1, (t[-1] - t) / .3))      # 滤完首尾会翘起一点，压平，不然咔一声

# 漏粮：很多颗粒细细地擦过去，落到底下那堆上。底下垫一层匀的沙声
n = int(SR * 4.0); t = np.arange(n) / SR
f = np.fft.rfftfreq(n, 1 / SR)
band = lambda lo, hi: np.fft.irfft(np.fft.rfft(rng.standard_normal(n)) * (f / lo) ** 2 / (1 + (f / lo) ** 2) / (1 + (f / hi) ** 4), n)      # 在频率上滤的，首尾天生接得上
bed = band(1500, 5200); bed /= bed.std()
slow = sum(a * np.sin(2 * np.pi * k / 4.0 * t + p) for k, a, p in ((3, .10, .4), (7, .08, 2.0), (17, .06, 1.1)))      # 一阵密一阵稀，整数圈，接得上
grit = np.zeros(n)
for i in range(2600):
    at, m = rng.integers(0, n), int(SR * rng.uniform(.0006, .0025)); q = np.arange(m) / SR
    g = np.sin(2 * np.pi * rng.uniform(1800, 5200) * q) * np.exp(-q / .0006) * rng.uniform(.2, 1) ** 2
    grit[(at + np.arange(m)) % n] += g                                              # 绕回开头
x = bed * .13 * (1 + slow) + grit * .55
save("grain_run", x * .5 / np.abs(x).max())
