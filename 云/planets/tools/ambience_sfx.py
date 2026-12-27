#!/usr/bin/env python3
"""砂岩星球的底声，首尾接得上，一直转。python3 -B tools/ambience_sfx.py [只出哪几条] → audio/sfx/amb_*.wav，再 --import。
每条长短不一样，几条一起转不会同时回头。都做成一样响（照人耳听），哪儿多响在 data/ambience.json。放 → scripts/ambience.gd。合出来的，没人听过。"""
import sys, wave
import numpy as np
from sfx_kit import SR, TAU, band, slow, OUT
from step_sfx import 听着
OUTSR = 22050                                                                              # 都没有很尖的东西，减半存，省一半地方
def 时(秒): return np.arange(int(秒 * SR)) / SR
def 贴(y, at, x):                                                                          # 绕圈加进去：尾巴超出去的接到开头
    i = (int(at * SR) + np.arange(len(x))) % len(y); np.add.at(y, i, x)
def 起落(t, a, d): return np.minimum(t / a, 1) * np.exp(-np.maximum(t - a, 0) / d)
# 风、高处的风、树叶都做成平的，只留一点点细碎的抖：一阵一阵是游戏里按 wind.gd 那阵风调出来的（ambience.gd 的「平」），和草、布同一刻起、同一刻落
def 抖(g, n, 多少=.22): return 1 - 多少 * slow(g, n, 2.5)
def 风(g, n):       # 空地上的风：低低的一片
    return band(g, n, 110, 420) * 抖(g, n) + .16 * band(g, n, 420, 1100) * 抖(g, n, .4)
def 高处(g, n):     # 坡顶、楼顶：风从边角上刮过去，带一点呜呜的，音高慢慢滑
    y = np.zeros(n); f = np.fft.rfftfreq(n, 1 / SR); x = np.fft.rfft(g.standard_normal(n)); h0 = [430, 520, 640]
    for k, h in enumerate(h0): u = np.fft.irfft(x / (1 + ((f - h) / 38) ** 2), n); y += u / u.std() * (.35 + .65 * slow(g, n, .25)) * (.5, .4, .25)[k]      # 三个呜声还是各自慢慢换着来，合起来差不多平
    return .75 * band(g, n, 160, 700) * 抖(g, n) + y * .40
def 人声(g, n):     # 集市：二十八个人各说各的，听不出字。一个字一个字地换嘴形，再在街面上糊开
    y = np.zeros(n); 元 = [(320, 900), (560, 1050), (430, 1500), (700, 1180), (300, 1700), (480, 850)]
    for v in range(28):
        f0 = g.uniform(95, 230); t = g.uniform(0, 3); 远 = g.uniform(.25, 1) ** 1.4; 快 = g.uniform(.13, .22)
        while t < n / SR:
            for _ in range(g.integers(3, 10)):
                d = 快 * g.uniform(.6, 1.5); m = np.arange(int(d * SR)) / SR; p = f0 * g.uniform(.86, 1.2) * (1 + g.uniform(-.12, .08) * m / d); ph = TAU * np.cumsum(p * np.ones(len(m))) / SR; a, b = 元[g.integers(6)]; s = np.zeros(len(m))
                for h in range(1, 11):
                    q = f0 * h
                    if q > 2100: break
                    s += np.sin(ph * h + h * h) / h ** .7 * (1 / (1 + ((q - a) / 110) ** 2) + .5 / (1 + ((q - b) / 150) ** 2) + .03)
                贴(y, t, s * np.sin(np.pi * np.minimum(m / d, 1)) ** .7 * 远 * g.uniform(.5, 1)); t += d * g.uniform(.95, 1.3)
            t += g.uniform(.5, 4.5)
    糊 = np.zeros(n); m = int(.5 * SR); 糊[:m] = g.standard_normal(m) * np.exp(-np.arange(m) / SR / .11); 糊[0] += 14
    y = np.fft.irfft(np.fft.rfft(y) * np.fft.rfft(糊), n); y /= y.std(); return y + .22 * band(g, n, 180, 700) * (.6 + .4 * slow(g, n, .5))
def 泡(g, y, 多少, 低, 高, 响):   # 水里的小泡：一个个短短的、往上滑的音
    for _ in range(int(多少 * len(y) / SR)):
        h = g.uniform(低, 高); d = g.uniform(.012, .05); m = np.arange(int(d * 5 * SR)) / SR; 贴(y, g.uniform(0, len(y) / SR), np.sin(TAU * h * (m + 1.8 * m * m)) * 起落(m, .003, d) * g.uniform(.2, 1) ** 2 * 响)
def 渠水(g, n):     # 渠里慢慢流的水
    y = band(g, n, 170, 900) * (.55 + .45 * slow(g, n, 1.2)) * .55; 泡(g, y, 26, 330, 900, 1.5); return y
def 泉水(g, n):     # 细水往下滴往下淌：水帘、泉眼、门口的缸
    y = band(g, n, 500, 2600) * (.6 + .4 * slow(g, n, 2)) * .30; 泡(g, y, 60, 600, 1900, 1.4); return y
def 远瀑(g, n): return band(g, n, 180, 1500) * (.8 + .2 * slow(g, n, .5))                # 远处的瀑布：平平一片，几乎不动
def 窑火(g, n):     # 封在砖里的火：低低地轰，偶尔噼啪
    y = band(g, n, 55, 260) * (.55 + .45 * slow(g, n, 3))
    for _ in range(int(3.2 * n / SR)): m = np.arange(int(.05 * SR)) / SR; 贴(y, g.uniform(0, n / SR), band(g, len(m), 500, 2600) * 起落(m, .0008, g.uniform(.003, .012)) * g.uniform(.2, 1) ** 2 * 1.8)
    return y
def 地底(g, n):     # 地道：空空的一片低气，隔好几秒一滴水，回响长
    y = band(g, n, 70, 240) * (.6 + .4 * slow(g, n, .15)) + .10 * band(g, n, 240, 800); 滴 = np.zeros(n)
    for k in range(int(n / SR / 4)): h = g.uniform(700, 1150); m = np.arange(int(.12 * SR)) / SR; 贴(滴, k * 4 + g.uniform(.3, 3.2), np.sin(TAU * h * (m + m * m)) * 起落(m, .002, .022) * g.uniform(.4, 1))
    糊 = np.zeros(n); m = int(1.4 * SR); 糊[:m] = g.standard_normal(m) * np.exp(-np.arange(m) / SR / .34) * .05; 糊[0] = 1; return y + 1.1 * np.fft.irfft(np.fft.rfft(滴) * np.fft.rfft(糊), n)
def 叫(g, n, 只, 低, 高, 颤, 几颤, 隔):
    y = np.zeros(n)
    for _ in range(只):
        h = g.uniform(低, 高); c = g.uniform(*颤); k = int(g.integers(*几颤)); 每 = g.uniform(*隔); 次 = max(1, round(n / SR / 每)); 每 = n / SR / 次; 从 = g.uniform(0, 每); 远 = g.uniform(.2, 1) ** 1.6
        m = np.arange(int(k / c * SR)) / SR; s = np.sin(TAU * h * m) * np.maximum(np.sin(TAU * c * m), 0) ** 1.6 * np.sin(np.pi * m * c / k) ** .6
        for j in range(次):
            if g.random() < .85: 贴(y, 从 + j * 每 + g.uniform(-.05, .05), s * 远)
    return y / y.std()
def 夜虫(g, n): return 叫(g, n, 9, 2300, 3300, (24, 34), (4, 9), (.8, 1.7)) + .10 * band(g, n, 1500, 3000)      # 傍晚的虫子：一声一声，短
def 沟虫(g, n):     # 凉沟里白天的虫子：一长声一长声，软的，压得低
    return .8 * 叫(g, n, 16, 1700, 2500, (52, 70), (80, 170), (3.5, 7)) + .35 * band(g, n, 1300, 2600) * slow(g, n, .4)
def 树叶(g, n): return band(g, n, 900, 3200) * 抖(g, n, .35) + .2 * band(g, n, 300, 900) * 抖(g, n)
做 = {"wind": (风, 19), "high": (高处, 17), "crowd": (人声, 23), "water": (渠水, 13), "spring": (泉水, 11), "fall": (远瀑, 9), "kiln": (窑火, 12), "cave": (地底, 24), "cricket": (夜虫, 14), "cicada": (沟虫, 21), "leaf": (树叶, 16)}
def 存(名, x):
    n = len(x); f = np.fft.rfftfreq(n, 1 / SR); X = np.fft.rfft(x) * (f / 60) ** 2 / (1 + (f / 60) ** 2) / (1 + (f / 5200) ** 6); m = n * OUTSR // SR; y = np.fft.irfft(X[:m // 2 + 1], m) * m / n      # 绕圈地收高音、减半，接头不会断
    大 = np.fft.irfft(X, n); c = np.cumsum(np.r_[0., np.r_[大, 大[:SR]] ** 2]); 长 = (c[SR:] - c[:-SR]) / SR; k = 10 ** ((-30 - 听着(大)) / 20); k = min(k, .9 / np.abs(y).max()); y *= k
    with wave.open(str(OUT / f"amb_{名}.wav"), "wb") as w: w.setparams((1, 2, OUTSR, 0, "NONE", "")); w.writeframes((y * 32767).astype("<i2").tobytes())
    接 = abs(y[0] - y[-1]) / (np.abs(np.diff(y)).max() + 1e-9); print(f"{名:8} {m / OUTSR:.0f} 秒  峰 {np.abs(y).max():.2f}  最响那会儿 {听着(大 * k):.1f}  一秒里最响比最轻差 {10 * np.log10(长.max() / 长.min()):.0f} 分贝  重心 {(np.abs(X) ** 2 * f).sum() / (np.abs(X) ** 2).sum():.0f} 赫兹  接头 {接:.2f}")
if __name__ == "__main__":
    for i, (名, (法, 秒)) in enumerate(做.items()):
        if len(sys.argv) < 2 or 名 in sys.argv[1:]: n = 秒 * SR; 存(名, 法(np.random.default_rng(700 + i), n))
