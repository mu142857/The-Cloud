#!/usr/bin/env python3
"""跟着大缸走的两个声音，全是合成的。python3 -B tools/cart_sfx.py → audio/sfx/cough.wav（滚叔咳两声）、goose_fright.wav（鹅给吓一跳，叫两声）、cart_seam0～2.wav（轮子压过石板缝，木头轻轻一响）。
都是从嗓子里出来的：一串脉冲过一遍喉咙的共鸣，咳前头加一口气。"""
import sys
sys.dont_write_bytecode = True
from sfx_kit import *
g = np.random.default_rng(47)
def voice(f0, tilt=1.2):
    """嗓子：一串谐波，越高越弱"""
    ph = TAU * np.cumsum(f0) / SR; return sum(np.sin(k * ph) / k ** tilt for k in range(1, 26))
def cough(d, f, up):
    """一声：气先冲开（沙的），嗓子跟着往下掉，尾巴漏气"""
    t = T(d); burst = band(g, len(t), 280, 1900) * np.exp(-t / .035); low = voice(f * (1 - .35 * np.clip(t / d, 0, 1)) * (1 + .03 * band(g, len(t), 10, 60)))
    body = low / low.std() * np.clip(t / .012, 0, 1) * np.exp(-t / .07); tail = band(g, len(t), 400, 1500) * np.clip(t / .05, 0, 1) * np.exp(-t / .09) * .35
    return up * (ring(1.1 * burst + body + tail, [(380, 90, 1.), (860, 160, .7), (1900, 300, .15)], .1))
x = np.zeros(int(1. * SR)); k = int(.1 * SR)                              # 人在第 0.1、0.5 秒各撑一次颈圈，第二次更大，声音照着来；头 0.1 秒吸一口气
x[:k] = band(g, k, 300, 1200) * np.linspace(0, 1, k) ** 2 * .05
for at, q in ((.1, cough(.34, 128, .8)), (.5, cough(.42, 112, 1.))): i = int(at * SR); x[i:i + len(q)] += q
save("cough", np.tanh(3.5 * x / np.abs(x).max()), .75, pre="")            # 压一压：两声都要听得清
def honk(d, f):
    """一声：起头往上一挑，中间扁扁的，尾巴掉下去"""
    t = T(d); u = t / d; p = f * (1 + .22 * np.sin(np.pi * np.clip(u * 1.5, 0, 1)) - .25 * np.clip(u - .7, 0, 1)) * (1 + .02 * band(g, len(t), 20, 90))
    return ring(voice(p, .7) + .25 * band(g, len(t), 1200, 4000), [(820, 120, 1.), (1500, 180, .9), (2700, 260, .45)], .05) * np.clip(t / .015, 0, 1) * np.clip((d - t) / .05, 0, 1)
x = np.zeros(int(.62 * SR)); a, b = honk(.2, 330), honk(.3, 370); x[:len(a)] += a; i = int(.27 * SR); x[i:i + len(b)] += b
save("goose_fright", x, .6, pre="")
for i, (f, d) in enumerate(((1., .03), (.86, .036), (1.13, .026))):      # 轮子落进缝里，车架子吱一下，很轻
    t = T(.22); x = thud(t, 150 * f, 88 * f, .02, d) + .5 * ring(band(g, len(t), 200, 1600) * np.exp(-t / .008), [(h * f, w, a) for h, w, a in WOOD], .1); save(f"cart_seam{i}", x, .22, pre="")
