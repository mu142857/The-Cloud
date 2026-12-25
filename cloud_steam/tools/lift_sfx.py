#!/usr/bin/env python3
"""吊篮的声音，全是合成的。python3 -B tools/lift_sfx.py → audio/sfx/lift_*.wav（scripts/lift.gd 放，哪一刻放、多响写在 data/lift.json 的 sounds）。
一下子的：creak 粗绳吃上劲，吱一声；bite 木轮子咬住，咔；stop 筐到头，闷闷一顿；brake 刹车杆抬起来；drip 一滴水落进空陶罐。
循环的（首尾接得上）：wheel 木轮子转，咕噜咕噜，转一圈吱一下；pour 罐底放水，哗哗；fill 水灌进罐子，咕嘟咕嘟（罐子越满音越高，lift.gd 调）。"""
import wave
from pathlib import Path
import numpy as np
SR = 44100; OUT = Path(__file__).resolve().parents[1] / "audio/sfx"
TAU = 2 * np.pi

def band(g, n, lo, hi, p=2):
    """一段绕圈的沙沙声，只留 lo～hi"""
    f = np.fft.rfftfreq(n, 1 / SR); x = np.fft.irfft(np.fft.rfft(g.standard_normal(n)) * (f / lo) ** p / (1 + (f / lo) ** p) / (1 + (f / hi) ** (2 * p)), n); return x / x.std()
def ring(x, peaks, dry=.15):
    """过一遍木头、陶罐自己的共鸣：[(赫兹, 多宽, 多响)]。绕圈算的"""
    f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(np.fft.rfft(x) * (dry + sum(a / (1 + ((f - h) / w) ** 2) for h, w, a in peaks)), len(x))
def slow(g, n, hz):
    """慢慢变的一条线，0～1，绕圈"""
    x = band(g, n, .01, hz); x -= x.min(); return x / x.max()
WOOD = [(310, 60, 1.), (640, 90, .7), (1180, 150, .35), (2100, 260, .12)]
def rub(g, f0, rough=.18):
    """绳子蹭木头：一粘一滑，每滑一下是一个小脉冲"""
    ph = np.cumsum(f0 * (1 + rough * band(g, len(f0), 4, 60) * .3)) / SR; hit = np.diff(np.floor(ph), prepend=0) > 0
    return hit * g.uniform(.5, 1, len(f0)) * 14
def thud(t, a, b, fall, d): return np.sin(TAU * np.cumsum(b + (a - b) * np.exp(-t / fall)) / SR) * np.exp(-t / d)
def save(name, x, top, loop=False):
    f = np.fft.rfftfreq(len(x), 1 / SR); x = np.fft.irfft(np.fft.rfft(x) * (f / 45) ** 2 / (1 + (f / 45) ** 2) / (1 + (f / 7500) ** 4), len(x))
    if not loop: t = np.arange(len(x)) / SR; x = x * np.minimum(1, t / .002) * np.clip((t[-1] - t) / .08, 0, 1)
    x = x * top / np.abs(x).max()
    with wave.open(str(OUT / f"lift_{name}.wav"), "wb") as w: w.setparams((1, 2, SR, 0, "NONE", "")); w.writeframes((x * 32767).astype("<i2").tobytes())
    X = np.abs(np.fft.rfft(x)) ** 2; jump = abs(x[0] - x[-1]) / (np.abs(np.diff(x)).max() + 1e-9)
    print(f"{name:6} {len(x) / SR:.2f} 秒  响度 {20 * np.log10(x.std()):.0f}  重心 {(X * f).sum() / X.sum():.0f} 赫兹" + (f"  接头差 {jump:.2f}（1 = 和里头最陡的一步一样）" if loop else ""))
def T(sec): return np.arange(int(sec * SR)) / SR

g = np.random.default_rng(11)
t = T(.72); u = t / .62                                                                       # 吱：音先往上顶，再松下来
x = ring(rub(g, 150 + 190 * np.sin(np.pi * np.clip(u, 0, 1)) ** 1.3), WOOD) * np.sin(np.pi * np.clip(u, 0, 1)) ** .7 * (.75 + .25 * np.sin(TAU * 9 * t))
x = np.tanh(4 * x / np.abs(x).max()); save("creak", x + .02 * band(g, len(t), 300, 1500) * np.exp(-((t - .3) / .14) ** 2) * np.abs(x).max(), .6)

t = T(.45); x = ring(band(g, len(t), 700, 4200) * np.exp(-t / .004), [(520, 60, 1.), (980, 90, .9), (1720, 140, .5)], .4)          # 咔：短、硬、木头的
k = int(.038 * SR); y = np.zeros(len(t)); y[k:] = (ring(band(g, len(t), 600, 3000) * np.exp(-t / .004), WOOD, .3) * .45)[:-k]          # 齿又落实一下
save("bite", x / np.abs(x).max() + y / np.abs(x).max() + .5 * thud(t, 170, 88, .02, .07), .8)

t = T(.8); x = .8 * thud(t, 210, 98, .03, .12) + ring(band(g, len(t), 200, 1800) * np.exp(-t / .02), WOOD) * .3                       # 到头：闷的一顿，绳子跟着吱半声
v = np.clip((t - .12) / .3, 0, 1); q = ring(rub(g, 210 - 70 * v), WOOD) * np.sin(np.pi * v) ** .8; save("stop", x + .16 * q / np.abs(q).max(), .8)

t = T(.4); x = ring(band(g, len(t), 400, 2600) * np.exp(-t / .012), WOOD); x /= np.abs(x).max()                                        # 刹车杆离开鼓：木头蹭一下，磕一下
s = band(g, len(t), 500, 1800) * np.sin(np.pi * np.clip(t / .12, 0, 1)); y = np.roll(x, int(.11 * SR)); y[:int(.11 * SR)] = 0; save("brake", .12 * s + y * .8 + .25 * np.roll(thud(t, 140, 95, .02, .05), int(.11 * SR)) * (t > .11), .6)

t = T(.6); f0 = 620 + 520 * np.clip(t / .05, 0, 1) ** 1.5                                                                             # 滴：嗒一下，罐子空空地跟着响
x = np.sin(TAU * np.cumsum(f0) / SR) * np.exp(-t / .028) + .12 * band(g, len(t), 1500, 5000) * np.exp(-t / .003) + sum(a * np.sin(TAU * h * t) * np.exp(-t / d) for h, a, d in ((236, .34, .16), (471, .2, .1), (742, .1, .06)))
save("drip", x, .5)

SEC, LAPS = 4.8, 4; t = T(SEC); n = len(t); lap = (t * LAPS / SEC) % 1                                                                 # 木轮子：四圈一循环，每圈吱得不一样
x = ring(band(g, n, 60, 420), [(120, 40, 1.), (240, 50, .6), (410, 70, .3)]) * .35 * (.7 + .3 * np.cos(TAU * lap)); x /= np.abs(x).max() * 1.6
for i in range(LAPS * 7):                                                                                                              # 轮齿一格一格过，轻轻磕
    at = int((i + g.uniform(-.12, .12)) / (LAPS * 7) * n); c = np.arange(int(.07 * SR)) / SR; e = ring(band(g, len(c), 300, 1700) * np.exp(-c / .006), WOOD); x[np.arange(at, at + len(c)) % n] += e / np.abs(e).max() * g.uniform(.12, .26)
for i in range(LAPS):
    d = g.uniform(.24, .36); c = np.arange(int(d * SR)) / SR / d; a = g.uniform(165, 230); e = ring(rub(g, a + g.uniform(40, 90) * np.sin(np.pi * c)), WOOD) * np.sin(np.pi * c) ** 1.2; at = int((i + .35 + g.uniform(-.08, .08)) / LAPS * n)
    x[np.arange(at, at + len(c)) % n] += e / np.abs(e).max() * g.uniform(.1, .2)
save("wheel", x, .6, True)

def drops(g, n, many, lo, hi, d):
    """水里冒的小泡：每个是一声往上翘的短音"""
    x = np.zeros(n)
    for _ in range(many):
        h = np.exp(g.uniform(np.log(lo), np.log(hi))); m = int(g.uniform(.6, 1.6) * d * SR * 4); c = np.arange(m) / SR; at = int(g.uniform(0, n))
        x[np.arange(at, at + m) % n] += np.sin(TAU * h * (c + .9 * c * c / (d * 4))) * np.exp(-c / d) * np.minimum(1, c / .002) * g.uniform(.2, 1) * (lo / h) ** .4
    return x
SEC = 5.; n = int(SEC * SR); w = slow(g, n, 1.6)                                                                                       # 放水：打在木杆上散开，哗哗
save("pour", ring(band(g, n, 350, 3600, 1), [(700, 300, .8), (1900, 700, .5)], .4) * (.55 + .45 * w) + .8 * drops(g, n, 420, 500, 2400, .012), .6, True)
SEC = 4.; n = int(SEC * SR); w = slow(g, n, 3)                                                                                         # 灌罐子：细细一股，咕嘟咕嘟，带罐子的嗡嗡声
x = band(g, n, 400, 2200, 1) * .1 * (.6 + .4 * w) + drops(g, n, 130, 260, 900, .03); save("fill", ring(x, [(236, 30, 1.4), (471, 45, 1.), (742, 70, .5)], .25), .6, True)
