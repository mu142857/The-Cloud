#!/usr/bin/env python3
"""音乐盒的声音，全是合成的，调子是自己编的。python3 -B tools/box_sfx.py → audio/sfx/box_*.wav。scripts/music_box.gd 用。
box_tune 八秒一圈，头尾接得上：前半段转着转着没劲了，停一下（STOP），再接着转。最高那根齿松了，每回都慢半拍，还有点沙。
box_far 是同一段闷着的：隔着墙、隔着石头、卡在水草里都放它。两份长短一样，一起放、按几成混。box_shut 合上盖，box_pop 从水底下冒出来，box_knock 碰石头。
滚筒什么时候转、什么时候停，画面照 STOP 来，改了要改 music_box.gd 的 STOP。"""
import numpy as np
from scipy.signal import butter, sosfiltfilt
from flood_sfx import SR, TAU, sec, band, 甬道, 泡, save
LONG, STOP = 8.0, (3.75, 4.65); N = int(SR * LONG)
A = lambda n: 440 * 2 ** (n / 12)          # 离 A4 几个半音
E5, G5, A5, B5, C6, D6, Fs5 = 7, 10, 12, 14, 15, 17, 9
D4, A3, G4, C4, E4 = -7, -12, -2, -9, -5
# [第几秒, 哪根齿, 多重]。前半段越来越慢，像发条松了
高 = [(.05, A5, .9), (.53, C6, .8), (.79, B5, .7), (1.05, G5, .8), (1.57, E5, .9), (2.09, G5, .7), (2.36, A5, .8), (2.65, C6, .7), (3.02, B5, .55), (3.45, G5, .45),
     (4.72, C6, .85), (4.98, B5, .7), (5.24, A5, .8), (5.76, E5, .8), (6.28, Fs5, .7), (6.54, G5, .75), (6.82, C6, .7), (7.32, D6, .55)]
低 = [(.05, D4, .7), (1.05, G4, .55), (1.57, C4, .65), (2.65, A3, .6), (4.72, A3, .65), (5.76, C4, .6), (6.54, G4, .5), (7.32, D4, .5)]
LATE = .13                                  # 那根松齿慢多少


def 齿(f, 重, 沙=False):
    t = sec(2.6); y = sum(a * np.sin(TAU * f * k * t + p) * np.exp(-t / d) for k, a, d, p in ((1, 1, .62, 0), (2.004, .22, .30, 1), (5.41, .16, .07, 2), (8.9, .07, .03, .5)))
    y += .18 * np.sin(TAU * f * 1.0035 * t) * np.exp(-t / .5) + .05 * band(len(t), 2500, 7000) * np.exp(-t / .006)      # 两根弦差一点点，拨那一下
    if 沙: y = y * (1 - .35 * (np.sin(TAU * 31 * t) > .2) * np.exp(-t / .25)) + .10 * band(len(t), 1800, 5200) * np.exp(-t / .05)
    return 重 * y * np.minimum(1, t / .0012)


def 圈(件):
    o = np.zeros(N)
    for at, y in 件: i = (int(SR * at) + np.arange(len(y))) % N; np.add.at(o, i, y)
    return o


if __name__ == "__main__":
    rng = np.random.default_rng(12); 音 = []
    for at, n, k in 高: 松 = n == C6; 音.append((at + (LATE if 松 else rng.uniform(-.012, .012)), 齿(A(n) * (2 ** (-.22 / 12) if 松 else 2 ** (rng.uniform(-.05, .05) / 12)), k, 松)))
    for at, n, k in 低: 音.append((at + rng.uniform(0, .02), .8 * 齿(A(n), k)))
    y = 圈(音); t = np.arange(N) / SR
    转 = np.where((t > STOP[0]) & (t < STOP[1]), 0., 1.); 转 = np.convolve(np.r_[转[-2000:], 转, 转[:2000]], np.ones(2001) / 2001, "same")[2000:-2000]      # 小齿轮的细响，停的时候没有
    格 = [(s, .05 * band(int(SR * .012), 1500, 5000) * np.exp(-np.arange(int(SR * .012)) / SR / .003)) for s in np.arange(.02, LONG, .115) if not STOP[0] - .05 < s < STOP[1]]
    y = y + 圈(格) * 1.0 + .012 * band(N, 300, 1200) * 转 + 圈([(STOP[1] - .06, .25 * 齿(1900, .5)[:int(SR * .05)])])      # 接着转的那一下，咔
    r = 甬道(np.tile(y, 3), .22, .8)[N:2 * N]                     # 暗渠里拖一点尾巴；放三遍取中间，头尾才接得上
    远 = 甬道(np.tile(y, 3), .75, 1.4)[N:2 * N]; f = np.fft.rfft(远); q = np.fft.rfftfreq(N, 1 / SR); 远 = np.fft.irfft(f / (1 + (q / 620) ** 4) ** .5, N)
    save("box_tune", r, .6, True); save("box_far", 远, .6, True)
    t = sec(.35); save("box_shut", 甬道(sum(a * np.sin(TAU * f * t) * np.exp(-t / d) for f, a, d in ((210, 1, .035), (455, .6, .02), (1240, .25, .015))) + .3 * band(len(t), 600, 3000) * np.exp(-t / .008) + np.roll(.25 * 齿(A(E5), .5)[:len(t)], 900), .15), .6)
    t = sec(.9); save("box_pop", 甬道(1.2 * 泡(len(t), 34, 240, 900, .04, False) * np.exp(-((t - .3) / .22) ** 2) + .3 * band(len(t), 500, 2600) * np.exp(-((t - .42) / .08) ** 2), .3), .5)
    t = sec(.22); save("box_knock", 甬道(sum(a * np.sin(TAU * f * t) * np.exp(-t / d) for f, a, d in ((340, 1, .03), (712, .5, .018), (1330, .2, .01))) + .12 * band(len(t), 500, 2500) * np.exp(-t / .006), .25), .4)
