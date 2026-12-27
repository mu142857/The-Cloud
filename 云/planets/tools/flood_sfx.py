#!/usr/bin/env python3
"""渠尾涨水的声音，全是合成的。python3 -B tools/flood_sfx.py → audio/sfx/flood_*.wav。scripts/flood.gd 用。
run、lap、fall 是一直响着的，头尾接得上，远近和淡入淡出归脚本；别的响一下就完。暗渠是一条石头甬道，所以每样都拖一点尾巴。"""
import wave
from pathlib import Path
import numpy as np
from scipy.signal import fftconvolve
SR = 44100; rng = np.random.default_rng(23); TAU = 2 * np.pi; sec = lambda s: np.arange(int(SR * s)) / SR
ease = lambda a, b, t: (lambda k: k * k * (3 - 2 * k))(np.clip((t - a) / (b - a), 0, 1))
def band(n, lo, hi):      # 一圈接得上的杂音：在频率上裁
    F = np.fft.rfft(rng.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR); y = np.fft.irfft(F * ((f / lo) ** 2 / (1 + (f / lo) ** 2)) / (1 + (f / hi) ** 3), n); return y / np.sqrt(np.mean(y ** 2))
def 甬道(y, 湿=.25, 长=.9): n = int(SR * 长); r = rng.standard_normal(n) * np.exp(-np.arange(n) / SR / (长 / 4.5)); r = np.convolve(r, np.ones(9) / 9, 'same'); r /= np.sqrt(np.sum(r ** 2)); return np.concatenate([y, np.zeros(n - 1)]) + 湿 * fftconvolve(y, r)
def save(n, x, top, loop=False):
    if not loop: x = x * np.minimum(1, np.arange(len(x)) / (SR * .003)) * np.minimum(1, np.arange(len(x))[::-1] / (SR * .06))
    x = np.tanh(x / np.abs(x).max() * 1.3); x *= top / np.abs(x).max()
    with wave.open(str(Path(__file__).resolve().parent.parent / f'audio/sfx/{n}.wav'), 'wb') as w: w.setparams((1, 2, SR, 0, 'NONE', '')); w.writeframes((x * 32767).astype('<i2').tobytes())
    F = np.abs(np.fft.rfft(x)) ** 2; print(n, round(len(x) / SR, 2), '秒，重心', int((F * np.fft.rfftfreq(len(x), 1 / SR)).sum() / F.sum()), 'Hz，响度', round(float(np.sqrt(np.mean(x ** 2))), 3), '头尾差', round(float(abs(x[0] - x[-1])), 3))
def 泡(n, 几个, 低, 高, 长, 圈=True):      # 水泡：一声往上滑的短音，一大把就是水声
    y = np.zeros(n)
    for _ in range(几个):
        f = 低 * (高 / 低) ** rng.random(); d = 长 * rng.uniform(.5, 1.5) * (低 / f) ** .4; m = int(SR * d * 5); t = np.arange(m) / SR; q = np.sin(TAU * (f * t + f * .9 * t * t / (d * 5))) * np.exp(-t / d) * np.minimum(1, t / .002) * rng.uniform(.2, 1) ** 2; i = rng.integers(0, n); j = (i + np.arange(m)) % n if 圈 else np.arange(i, min(i + m, n)); np.add.at(y, j, q[:len(j)])
    return y / (np.abs(y).max() + 1e-9)
if __name__ == '__main__':
    n = int(SR * 3.2); t = np.arange(n) / SR; c = lambda k, p=0.: np.sin(TAU * k * t / 3.2 + p)      # 整圈数，接得上
    save('flood_run', band(n, 60, 260) * (1 + .25 * c(5) * c(2, 1)) + .55 * band(n, 700, 3200) * (.7 + .3 * c(7, .5)) + 1.1 * 泡(n, 420, 180, 900, .03), .8, True)      # 一道水贴着石头推过来：底下闷闷地滚，上头碎碎地响
    n = int(SR * 4.); t = np.arange(n) / SR; c = lambda k, p=0.: np.sin(TAU * k * t / 4. + p)
    save('flood_lap', .5 * band(n, 90, 420) * np.clip(c(4), 0, 1) ** 2 + .12 * band(n, 500, 1800) * (.5 + .5 * c(4, -.8)) + 1.2 * 泡(n, 60, 220, 800, .045), .45, True)      # 满着的时候一下一下拍墙
    n = int(SR * 2.8); t = np.arange(n) / SR; c = lambda k, p=0.: np.sin(TAU * k * t / 2.8 + p)
    save('flood_fall', .22 * band(n, 300, 1500) * (.7 + .3 * c(3)) + 1.5 * 泡(n, 150, 140, 520, .05) + .5 * 泡(n, 200, 600, 1800, .015), .55, True)      # 退下去，咕噜咕噜从石头缝里漏走
    for i, f in enumerate((760, 980, 640)): t = sec(.16); save(f'flood_drip{i}', 甬道(np.sin(TAU * (f * t + f * 2.2 * t * t)) * np.exp(-t / .028) + .25 * band(len(t), 1500, 6000) * np.exp(-t / .004), .5, .8), .4)
    t = sec(.22); save('flood_tap', 甬道(sum(a * np.sin(TAU * f * t) * np.exp(-t / d) for f, a, d in ((188, 1, .045), (322, .7, .03), (571, .35, .016))) + .15 * band(len(t), 400, 2000) * np.exp(-t / .006), .15, .4), .3)      # 木盆碰墙根
    y = np.zeros(int(SR * .9))
    for k in range(46): i = int(SR * (.02 + .8 * rng.random() ** 1.1)); m = int(SR * .012); u = np.arange(m) / SR; q = np.sin(TAU * rng.uniform(2100, 3900) * u) * np.exp(-u / .0016) * rng.uniform(.3, 1); y[i:i + m] += q[:len(y) - i]
    save('flood_crab', 甬道(y, .2, .4), .22)      # 小脚敲石头
    t = sec(.95); y = band(len(t), 500, 3800) * sum(np.exp(-((t - s) / .045) ** 2) * a for s, a in ((.10, .7), (.24, 1), (.38, .8), (.52, .45))) + .35 * 泡(len(t), 40, 700, 2400, .012, False) * ease(.05, .2, t) * (1 - ease(.6, .95, t)); save('flood_shake', 甬道(y, .2, .5), .5)      # 甩水，甩四下
