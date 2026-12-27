#!/usr/bin/env python3
"""大耳朵的声音，全是合成的。python3 -B tools/ear_sfx.py → audio/sfx/ear_*.wav。scripts/big_ear.gd 用。
它是一根盘起来的铁管顶着一朵喇叭花：吸气就是风穿过管子。花口朝下，声音闷、低；朝上，敞亮、细。转头的时候音跟着滑上去、滑下来，不看也知道它朝哪边。"""
import wave
from pathlib import Path
import numpy as np
SR = 44100; rng = np.random.default_rng(14); TAU = 2 * np.pi
sec = lambda s: np.arange(int(SR * s)) / SR
ease = lambda a, b, t: (lambda k: k * k * (3 - 2 * k))(np.clip((t - a) / (b - a), 0, 1))
def pipe(t, f, q, src):
    """风穿过一根管子：音高 f 可以一路变，q 越大越像吹哨"""
    y = np.zeros(len(t)); f = np.broadcast_to(f, t.shape); w = TAU * f / SR; r = np.exp(-w / (2 * q)); a1, a2 = 2 * r * np.cos(w), -r * r; g = (1 - r); p1 = p2 = 0.
    for i in range(len(t)): v = g[i] * src[i] + a1[i] * p1 + a2[i] * p2; p2, p1 = p1, v; y[i] = v
    return y / (np.sqrt(np.mean(y ** 2)) + 1e-9)
def low(x, fc):      # 一阶，走两遍
    k = 1 - np.exp(-TAU * np.broadcast_to(fc, x.shape) / SR)
    for _ in range(2):
        y = np.zeros_like(x); p = 0.
        for i in range(len(x)): p += k[i] * (x[i] - p); y[i] = p
        x = y
    return x
noise = lambda t: rng.standard_normal(len(t))
def save(n, x, top, a=.004, b=.03):
    x = x * np.minimum(1, np.arange(len(x)) / (SR * a)) * np.minimum(1, np.arange(len(x))[::-1] / (SR * b)); x = np.tanh(x / np.abs(x).max() * 1.4); x *= top / np.abs(x).max()
    with wave.open(str(Path(__file__).resolve().parent.parent / f"audio/sfx/{n}.wav"), "wb") as w: w.setparams((1, 2, SR, 0, "NONE", "")); w.writeframes((x * 32767).astype("<i2").tobytes())
    F = np.abs(np.fft.rfft(x)) ** 2; print(n, round(len(x) / SR, 2), "秒，重心", int((F * np.fft.rfftfreq(len(x), 1 / SR)).sum() / F.sum()), "Hz，响度", round(float(np.sqrt(np.mean(x ** 2))), 3))
def breath(dur, f, bright, hush):
    """长长的一口吸气：慢慢起来，到头轻轻一收，再静一会儿"""
    t = sec(dur); n = noise(t); up = dur * hush; env = ease(0, up * .7, t) * (1 - ease(up * .86, up, t)); fl = f * (1 + .10 * ease(0, up, t) + .012 * np.sin(TAU * 4.3 * t))
    y = pipe(t, fl, 9, n) + .55 * pipe(t, fl * 2.03, 11, n) + .3 * pipe(t, fl * 3.1, 9, n) + bright * .5 * low(n, 3400) / .2; return low(y, bright * 5000 + 700) * env * (1 + .10 * np.sin(TAU * 7 * t + 2 * np.sin(TAU * .9 * t)))
def turn(a, b):
    t = sec(1.0); f = a * (b / a) ** ease(.12, .62, t); n = noise(t); env = ease(0, .2, t) * (1 - ease(.6, 1., t)); y = (pipe(t, f, 12, n) + .5 * pipe(t, f * 2.03, 12, n)) * env
    for k in range(9):      # 铁管一节一节地错开，咔咔咔
        s = .12 + .055 * k + rng.uniform(-.01, .01); u = np.maximum(t - s, 0); y += .8 * (t >= s) * np.exp(-u / .010) * (np.sin(TAU * (820 + 60 * k) * u) + .6 * np.sin(TAU * 1370 * u))
    return y
if __name__ == "__main__":
    save("ear_low", breath(3.3, 168, .05, .82), .5); save("ear_high", breath(3.4, 420, .5, .84), .42)
    save("ear_up", turn(168, 420), .5); save("ear_down", turn(420, 168), .5)
    t = sec(.55); n = noise(t); save("ear_sniff", low(pipe(t, 190 + 260 * ease(0, .16, t), 7, n) + .5 * pipe(t, 700., 5, n), 2600) * (ease(0, .03, t) * np.exp(-t / .11) + .6 * ease(.2, .23, t) * np.exp(-np.maximum(t - .2, 0) / .10)), .6)      # 听见了：短短地抽两下
    # 吼。0 秒开始吸，0.5 秒张开，1.6 秒停。跟 吼_ 那几段第 6、11、22 格对着
    t = sec(2.5); n = noise(t); suck = pipe(t, 150 * (2.6 ** ease(0, .5, t)), 8, n) * ease(0, .42, t) ** 2 * (1 - ease(.46, .52, t)); env = ease(.5, .58, t) * (1 - ease(1.45, 2.3, t)) ** 1.6; f = 74 * (1 + .16 * np.exp(-np.maximum(t - .5, 0) / .09) - .10 * ease(1.3, 2.2, t)) * (1 + .006 * np.sin(TAU * 5.5 * t)); ph = TAU * np.cumsum(f) / SR
    horn = sum(np.sin(k * ph + .3 * k) / k ** (1.15 + .5 * ease(1.2, 2.1, t)) for k in range(1, 15)); horn = low(horn, 260 + 620 * ease(.5, .75, t) * (1 - ease(1.2, 2.1, t))); wind = low(n, 900.) * 5 + .5 * pipe(t, 310 + 60 * np.sin(TAU * 1.7 * t), 3, n); save("ear_roar", .75 * suck + env * (2.2 * horn + .9 * wind * (1 + .25 * np.sin(TAU * 9 * t))), .85)
    t = sec(.9); n = noise(t); save("ear_puff", low(pipe(t, 230 - 110 * ease(0, .5, t), 4, n) + n * .6, 520.) * ease(0, .02, t) * np.exp(-t / .16) + .5 * np.sin(TAU * np.cumsum(96 - 30 * ease(0, .4, t)) / SR) * np.exp(-t / .2), .55)      # 花口底下闷闷地噗一声
    t = sec(.8); n = noise(t); save("ear_tug", low(pipe(t, 120 + 60 * ease(0, .5, t), 14, n) * (.55 + .45 * np.sign(np.sin(TAU * 13 * t))), 900.) * ease(0, .1, t) * (1 - ease(.55, .8, t)), .5)      # 花口堵着，使劲吸又吸不动
    t = sec(.6); y = .25 * low(noise(t), 300.) * ease(0, .1, t) * (1 - ease(.3, .6, t))
    for k in range(6): s = .04 + .07 * k; u = np.maximum(t - s, 0); y += (t >= s) * np.exp(-u / .012) * (np.sin(TAU * (560 + 45 * k) * u) + .6 * np.sin(TAU * 990 * u)) * .5
    save("ear_crawl", y, .35)      # 往下挪一步，铁管一节节地响
    t = sec(1.1); bell = sum(a * np.sin(TAU * f * t) * np.exp(-t / d) for f, a, d in ((1180, 1, .55), (2390, .55, .32), (3260, .35, .22), (4870, .2, .12), (1192, .5, .5))); save("ear_bell", bell, .5, .001); save("ear_bell_in", low(bell + .3 * low(noise(t), 400) * np.exp(-t / .03), 620.) + .5 * np.sin(TAU * 236 * t) * np.exp(-t / .16), .45, .001)      # 水滴在铜铃上；铃含在它嘴里
    t = sec(1.0); y = np.zeros(len(t))
    for k in range(14): s = .02 + k * .06 + rng.uniform(0, .03); u = np.maximum(t - s, 0); y += (t >= s) * rng.uniform(.4, 1) * (np.sin(TAU * 1180 * rng.uniform(.99, 1.01) * u) + .5 * np.sin(TAU * 2390 * u)) * np.exp(-u / .09)
    save("ear_jingle", y, .5)      # 挂的时候铃乱响
