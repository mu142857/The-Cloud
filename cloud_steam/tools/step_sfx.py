#!/usr/bin/env python3
"""她走路的声音：软触手拍地，要轻、要闷，不是鞋跟。五种料子各五个。python3 -B tools/step_sfx.py → audio/sfx/step_<沙|土|石|湿|木>0～4.wav，再 --import。
每一下都是三样叠起来：肉垫落下去的闷响（低，起得慢，没有「嗒」的尖头）、料子自己的声音、触手揭起来的一点尾巴。scripts/footstep.gd 放，多响、隔多远在 data/footstep.json。
加「试听」：照 footstep.gd 的规矩把五组排成一段（慢走五下、平常走十下、轻落、重落），出 云/art/sand_town/小游戏/脚步声/试听_沙土石湿木.wav，整体抬高 10 分贝好听清。
五组照人耳听的响度拉平：哪组要轻一点在 data 里改，这儿不分轻重。合出来的，没人听过。"""
import sys, json, random, wave
import numpy as np
from sfx_kit import SR, TAU, T, band, ring, thud, save, OUT
def 起(t, a): return np.clip(t / a, 0, 1) ** 1.5                                    # 软的东西落地，头几毫秒是慢慢上来的
def 包(t, at, a, d): u = t - at; return (u > 0) * 起(np.maximum(u, 0), a) * np.exp(-np.maximum(u, 0) / d)
def 闷(t, g, hz, d): k = g.uniform(.92, 1.1); return 起(t, .007) * thud(t, hz * 1.45 * k, hz * k, .018, d)
def 粒(t, g, n, 末, lo, hi):
    """一把细粒错开着落下：每粒几毫秒的一点沙沙，越往后越稀、越小"""
    y = np.zeros(len(t)); at = np.sort(g.beta(1.1, 2.6, n)) * 末
    for q in at: y += g.uniform(.3, 1) * 包(t, q, .0015, g.uniform(.003, .010))
    return y * band(g, len(t), lo, hi)
def 沙(g):      # 陷进去：一口气似的「噗沙」，粒子往坑里淌
    t = T(.34); return .50 * 闷(t, g, 84, .045) + .26 * 包(t, .004, .022, .055) * band(g, len(t), 220, 900) + .10 * 粒(t, g, 46, .22, 500, 2000)
def 土(g):      # 踩实的街：短短一拍，带一点浮土
    t = T(.26); return .42 * 闷(t, g, 104, .036) + .30 * 包(t, .002, .008, .030) * band(g, len(t), 220, 760) + .05 * 粒(t, g, 14, .11, 700, 2300)
def 石(g):      # 石板：地不出声，出声的是肉垫。平平一拍，揭起来轻轻「啵」一下
    t = T(.28); k = g.uniform(.93, 1.08); u = g.uniform(.085, .12); 啵 = 包(t, u, .004, .014) * np.sin(TAU * np.cumsum(300 * k + 260 * np.clip((t - u) / .03, 0, 1)) / SR)
    return .34 * 闷(t, g, 132, .028) + .34 * 包(t, .001, .005, .020) * ring(band(g, len(t), 240, 1300), [(410 * k, 120, 1.), (820 * k, 200, .4)], .3) + .10 * 啵
def 湿(g):      # 湿土和苔：压出一点水，「咕叽」一下，亮的地方从低往高滑，再有一两个小泡
    t = T(.38); n = len(t); 出 = np.zeros(n); f0, f1 = g.uniform(230, 290), g.uniform(620, 820); x = band(g, n, 160, 2200); y1 = y2 = 0.
    f = f0 + (f1 - f0) * np.clip((t - .015) / .13, 0, 1) ** .8; r = np.exp(-np.pi * 110 / SR); c = 2 * r * np.cos(TAU * f / SR)
    for i in range(n): y = x[i] + c[i] * y1 - r * r * y2; y2, y1 = y1, y; 出[i] = y
    出 /= np.abs(出).max(); s = .26 * 闷(t, g, 92, .045) + 1.1 * 包(t, .006, .02, .060) * 出
    for q in g.uniform(.10, .24, g.integers(1, 3)): h = g.uniform(420, 640); s += .10 * 包(t, q, .003, .012) * np.sin(TAU * np.cumsum(h * (1 + 5 * np.clip(t - q, 0, .05))) / SR)
    return s
def 木(g):      # 木板、吊桥：底下是空的，闷闷「咚」一声，偶尔带一丝木头吃劲
    t = T(.40); k = g.uniform(.9, 1.12); s = .20 * 闷(t, g, 92, .05)
    for h, a, d in ((172, .34, .075), (268, .34, .055), (430, .17, .035), (660, .07, .02)): s += a * 起(t, .006) * np.exp(-t / d) * np.sin(TAU * h * k * t + g.uniform(0, 1))
    s += .10 * 包(t, .002, .006, .022) * band(g, len(t), 200, 1100)
    if g.random() < .5: u = g.uniform(.07, .12); s += .035 * 包(t, u, .02, .05) * ring(band(g, len(t), 300, 1600), [(520 * k, 40, 1.), (930 * k, 60, .5)], .02)
    return s
def 听着(x, 小=False):
    """人耳听着多响（A 计权，最响的 100 毫秒）。小 = 笔记本的小喇叭，250 赫兹以下放不出来"""
    f = np.maximum(np.fft.rfftfreq(len(x), 1 / SR), 1); a = 12194 ** 2 * f ** 4 / ((f * f + 20.6 ** 2) * np.sqrt((f * f + 107.7 ** 2) * (f * f + 737.9 ** 2)) * (f * f + 12194 ** 2)) * 1.2589
    if 小: a = a * (f / 250) ** 4 / (1 + (f / 250) ** 4)
    y = np.fft.irfft(np.fft.rfft(x) * a, len(x)) ** 2; n = SR // 10; c = np.cumsum(np.r_[0., y]); return 10 * np.log10((c[n:] - c[:-n]).max() / n + 1e-12)
def 试听():
    r = json.loads((OUT.parents[1] / "data/footstep.json").read_text()); g = random.Random(5); 全 = []
    for k in "沙土石湿木":
        y = np.zeros(SR * 11); 上 = -1; t = .3
        for db, p, 隔 in [(r["慢走"] * .6, 1, .7)] * 5 + [(0, 1, .32)] * 10 + [(r["落地"][0] + 1, .97, .9), (r["落地"][1], r["低"], .8)]:
            i = g.randrange(5); i = (i + 1) % 5 if i == 上 else i; 上 = i; f = wave.open(str(OUT / f"step_{k}{i}.wav")); x = np.frombuffer(f.readframes(f.getnframes()), "<i2") / 32768; p *= g.uniform(.94, 1.06)
            x = np.interp(np.arange(0, len(x) - 1, p), np.arange(len(x)), x) * 10 ** ((r["大小"] + r["各种"][k] + db + g.uniform(-1.5, .5) + 10) / 20); n = int(t * SR); y[n:n + len(x)] += x; t += 隔
        全.append(y[:int(t * SR)])
    y = np.concatenate(全); print("峰", round(np.abs(y).max(), 2), "每组从第几秒起", [round(sum(map(len, 全[:i])) / SR, 1) for i in range(5)]); assert np.abs(y).max() < 1
    f = OUT.parents[2] / "云/art/sand_town/小游戏/脚步声/试听_沙土石湿木.wav"; w = wave.open(str(f), "wb"); w.setparams((1, 2, SR, 0, "NONE", "")); w.writeframes((y * 32767).astype("<i2").tobytes()); w.close()
if __name__ == "__main__":
    if "试听" in sys.argv: 试听(); sys.exit()
    要 = -27.
    for k, (名, 做) in enumerate((("沙", 沙), ("土", 土), ("石", 石), ("湿", 湿), ("木", 木))):
        for i in range(5):
            x = 做(np.random.default_rng(1000 * k + i * 7 + 3)); f = np.fft.rfftfreq(len(x), 1 / SR); x = np.fft.irfft(np.fft.rfft(x) / (1 + (f / 3400) ** 4), len(x))      # 3400 以上收掉：没有尖的
            x /= np.abs(x).max(); 顶 = min(10 ** ((要 - (听着(x) + 听着(x, True)) / 2) / 20), .85); save(f"{名}{i}", x, 顶, pre="step_"); print("        峰", round(顶, 2), "听着", round(听着(x * 顶), 1), '小喇叭', round(听着(x * 顶, True), 1))
