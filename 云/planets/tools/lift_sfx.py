#!/usr/bin/env python3
"""吊篮的声音，全是合成的。python3 -B tools/lift_sfx.py → audio/sfx/lift_*.wav（scripts/lift.gd 放，哪一刻放、多响写在 data/lift.json 的 sounds）。
一下子的：creak 粗绳吃上劲，吱一声；bite 木轮子咬住，咔；stop 筐到头，闷闷一顿；brake 刹车杆抬起来；drip 一滴水落进空陶罐；
        in 跳进筐：闷一声，藤条跟着噼啪；side 撞上筐帮，轻一点短一点；mat 拉草帘，唰。
循环的（首尾接得上）：wheel 木轮子转，咕噜咕噜，转一圈吱一下；pour 罐底放水，哗哗；fill 水灌进罐子，咕嘟咕嘟（罐子越满音越高，lift.gd 调）；
        rope 绳子吃着劲晃，一会儿吱一声、一会儿没有。"""
import sys
sys.dont_write_bytecode = True
from sfx_kit import *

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

CANE = [(880, 120, .8), (1500, 200, 1.), (2600, 350, .6)]                                                                             # 藤条自己的响
def cane(g, n, many, first, span):
    """藤条噼啪：一下一下又短又脆，前头密后头稀"""
    x = np.zeros(n)
    for _ in range(many):
        at = int((first + span * g.uniform(0, 1) ** 2.2) * SR); c = np.arange(int(.03 * SR)) / SR; m = min(len(c), n - at)
        if m > 0: e = ring(band(g, len(c), 700, 5000) * np.exp(-c / g.uniform(.0015, .005)), CANE, .2); x[at:at + m] += (e / np.abs(e).max() * g.uniform(.15, 1) * np.exp(-(at / SR - first) / span * 1.4))[:m]
    return x
g = np.random.default_rng(23)
t = T(.62); q = ring(rub(g, 170 - 60 * t / .62), WOOD) * np.sin(np.pi * np.clip((t - .1) / .34, 0, 1)) ** .8                          # 跳进筐：身子落在藤上，筐底往下一兜
save("in", thud(t, 165, 72, .03, .085) + .42 * cane(g, len(t), 46, .004, .34) + .1 * q / np.abs(q).max(), .8)
t = T(.3); save("side", .6 * thud(t, 250, 150, .015, .035) + .6 * cane(g, len(t), 17, .002, .13), .7)
t = T(.5); u = t / .42; x = np.zeros(len(t))                                                                                          # 草帘：一把草秆挨个蹭过去，中间最响
for lo, hi, a in ((1100, 3200, .7), (2600, 6800, 1.)): x += a * band(g, len(t), lo, hi, 1) * (.55 + .45 * np.clip(band(g, len(t), 9, 34), -1, 1))
save("mat", x * np.sin(np.pi * np.clip(u, 0, 1) ** .7) ** 1.3 + .8 * cane(g, len(t), 22, .03, .4), .5)
SEC = 6.4; n = int(SEC * SR); x = .05 * band(g, n, 250, 1400) * (.3 + .7 * slow(g, n, .8))                                            # 绳子：几声吱长短高低都不一样，中间有歇的时候
for at, d, f0, a in ((.35, .62, 118, 1.), (1.55, .34, 164, .55), (2.75, .8, 101, .85), (4.5, .42, 143, .7), (5.35, .55, 125, .45)):
    c = np.linspace(0, 1, int(d * SR)); e = ring(rub(g, f0 * (1 + .45 * np.sin(np.pi * c) ** 1.4)), WOOD) * np.sin(np.pi * c) ** .9; i = int(at * SR); x[np.arange(i, i + len(c)) % n] += e / np.abs(e).max() * a * .8
save("rope", x, .5, True)
