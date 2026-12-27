"""合成声音的公共零件：沙沙声、共鸣、绳子一粘一滑、闷响、存盘。lift_sfx.py 和 noodle_sfx.py 用。"""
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
def save(name, x, top, loop=False, pre="lift_"):
    f = np.fft.rfftfreq(len(x), 1 / SR); x = np.fft.irfft(np.fft.rfft(x) * (f / 45) ** 2 / (1 + (f / 45) ** 2) / (1 + (f / 7500) ** 4), len(x))
    if not loop: t = np.arange(len(x)) / SR; x = x * np.minimum(1, t / .002) * np.clip((t[-1] - t) / .08, 0, 1)
    x = x * top / np.abs(x).max()
    with wave.open(str(OUT / f"{pre}{name}.wav"), "wb") as w: w.setparams((1, 2, SR, 0, "NONE", "")); w.writeframes((x * 32767).astype("<i2").tobytes())
    X = np.abs(np.fft.rfft(x)) ** 2; jump = abs(x[0] - x[-1]) / (np.abs(np.diff(x)).max() + 1e-9)
    print(f"{name:6} {len(x) / SR:.2f} 秒  响度 {20 * np.log10(x.std()):.0f}  重心 {(X * f).sum() / X.sum():.0f} 赫兹" + (f"  接头差 {jump:.2f}（1 = 和里头最陡的一步一样）" if loop else ""))
def T(sec): return np.arange(int(sec * SR)) / SR
