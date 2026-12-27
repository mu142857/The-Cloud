#!/usr/bin/env python3
"""盖盖的果壳帽（滚 8 格、落地转两圈 12 格）、糖缸的盖子、包里那块糖，和它们的声音。python3 -B tools/cap_make.py
→ art/newlook/candy/{果壳帽,糖缸盖}.png、art/items/candy.png、audio/sfx/{cap_roll,cap_bump,cap_settle,lid_clink}.wav。scripts/candy_cap.gd 用。
帽子是一只立体的半球壳，转到哪个角度就从那儿画下来，颜色从 sand_crowd_14 头上抠的。光一直从左上来，转的只是壳上的纹。"""
import math, wave
from pathlib import Path
import numpy as np
from PIL import Image

R = Path(__file__).resolve().parents[1]
OUT = R / "art/newlook/candy"; OUT.mkdir(exist_ok=True)
RAMP = [tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) for h in ("462621", "54332b", "614036", "6f4d41", "7d5b4c", "8c6a52", "9d7257")]
DARK = [(0x3a, 0x1e, 0x1c), (0x46, 0x26, 0x21)]
C = 30                                             # 一格多大，脚底在正中最下面一行

# ---- 壳：一堆点，每点 [位置, 朝外的方向, 纹]
pts, nor, tex = [], [], []
RAD, TALL = 11.4, 9.2
def out(a, b): n = np.array([math.sin(a) * math.cos(b) / RAD, math.cos(a) / TALL, math.sin(a) * math.sin(b) / RAD]); return n / np.linalg.norm(n)
RINGS = [(0, .40, 1), (.40, .80, 5), (.80, 1.14, 8), (1.14, math.pi / 2, 9)]      # 从顶到檐，一圈几片鳞。一片鳞一个面，一个颜色
for a in np.linspace(0, math.pi / 2, 90):
    for b in np.linspace(0, 2 * math.pi, 300, endpoint=False):
        pts.append((RAD * math.sin(a) * math.cos(b), TALL * math.cos(a), RAD * math.sin(a) * math.sin(b)))
        r = next(i for i, q in enumerate(RINGS) if a <= q[1] + 1e-9); a0, a1, many = RINGS[r]
        turn = (b / (2 * math.pi) * many + r * .5) % many; k = int(turn)
        nor.append(out((a0 + a1) / 2 if r else 0.05, (k + .5 - r * .5) / many * 2 * math.pi))
        t = (0, .35, -.2, .5, -.35, .1, .3, -.3, 0)[(k * 4 + r) % 9]
        if r in (1, 2) and a - a0 < .07: t -= .9                              # 上一圈压着下一圈，压住的地方暗一档
        if r == 3: t = -2.2                                                    # 帽檐一圈深的，和他头上一样
        if r in (2, 3) and .35 < b < .95: t = 2.0                             # 磕掉皮的一块，滚起来靠它看出在转
        tex.append(t)
for h in np.linspace(0, 4.2, 14):                  # 顶上的把，歪一点
    for b in np.linspace(0, 2 * math.pi, 16, endpoint=False):
        d = np.array([math.cos(b), .2, math.sin(b)]); pts.append((1.2 * d[0] + h * h * .06, TALL - .4 + h, 1.2 * d[2])); nor.append(d / np.linalg.norm(d)); tex.append(.5 if h > 3 else 0)
P, N, T = np.array(pts), np.array(nor), np.array(tex)
SUN = np.array([-.55, .75, .38]); SUN /= np.linalg.norm(SUN)

def shot(M, down=True):
    """M：把壳的 x 右 y 上 z 朝我们 转成现在的样子。返回 C×C 的图，最低的一点踩在最下一行"""
    p, n = P @ M.T, N @ M.T
    low = p[:, 1].min(); im = np.zeros((C, C, 4), np.uint8); far = np.full((C, C), -99.0)
    mid = (p[:, 0].min() + p[:, 0].max()) / 2; xs = np.floor(p[:, 0] - mid + C / 2).astype(int); ys = np.floor(C - .01 - (p[:, 1] - low)).astype(int)
    for i in np.argsort(p[:, 2]):
        x, y = xs[i], ys[i]
        if not (0 <= x < C and 0 <= y < C) or p[i, 2] < far[y, x]: continue
        far[y, x] = p[i, 2]
        if n[i, 2] < -.02: c = DARK[0 if n[i] @ SUN > 0 else 1]           # 看见的是里头
        else: c = RAMP[int(np.clip(round(1.7 + 3.4 * float(n[i] @ SUN) + T[i]), 0, 6))]
        im[y, x] = (*c, 255)
    dark = (im[..., 3] > 0) & ((im[..., :3] == DARK[0]).all(-1) | (im[..., :3] == DARK[1]).all(-1) & (far < 0))
    for y in range(C):
        for x in range(C):
            if dark[y, x] and dark[max(y - 1, 0):y + 2, max(x - 1, 0):x + 2].sum() < 5: im[y, x, :3] = RAMP[1]      # 边上漏出来的一两点黑，填回壳色
    return Image.fromarray(im)

def about(ax, a):
    ax = np.array(ax, float); ax /= np.linalg.norm(ax); x, y, z = ax; c, s = math.cos(a), math.sin(a)
    return np.array([[c + x*x*(1-c), x*y*(1-c) - z*s, x*z*(1-c) + y*s], [y*x*(1-c) + z*s, c + y*y*(1-c), y*z*(1-c) - x*s], [z*x*(1-c) - y*s, z*y*(1-c) + x*s, c + z*z*(1-c)]])

cells = []
face = about((1, 0, 0), math.radians(82))                                  # 帽顶朝着我们，略微仰一点，看得见檐
for k in range(8): cells.append(shot(about((0, 0, 1), math.tau * k / 8) @ face))      # 往左滚：逆时针
for k in range(12):                                                        # 倒下来，像铜钱一样转两圈，越来越平
    u = k / 11; lean = math.radians(82) * (1 - u) ** 1.35; turn = math.tau * 2 * u
    ax = (math.cos(turn), 0, math.sin(turn))
    cells.append(shot(about(ax, lean)))
im = Image.new("RGBA", (C * 10, C * 2))
for i, c in enumerate(cells): im.paste(c, (i % 10 * C, i // 10 * C))
im.save(OUT / "果壳帽.png")

def art(rows, pal, path):
    q = Image.new("RGBA", (len(rows[0]), len(rows)))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != ".": q.putpixel((x, y), (*bytes.fromhex(pal[c]), 255))
    q.save(path)
art(["........ab.........",
     ".......aabc........",
     "...bbaaabbbbbcc....",
     ".abaabbbbbbcbbccdd.",
     "bbbbbcbbbbccccddddd",
     ".cccccccdddddddddd."], {"a": "c99a68", "b": "a67448", "c": "855636", "d": "633c2a"}, OUT / "糖缸盖.png")
art(["...bb...", "..abbc..", ".aabbbc.", ".abbbbcd", "abbbbccd", ".bbbccd.", "..bccd..", "...dd..."], {"a": "f6c66a", "b": "dc8a34", "c": "b9562f", "d": "86332c"}, R / "art/items/candy.png")

# ---- 声音
SR = 44100; g = np.random.default_rng(5)
def low(x, hz): f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(np.fft.rfft(x) / (1 + (f / hz) ** 4), len(x))
def save(n, x, top):
    x = x * top / np.abs(x).max()
    with wave.open(str(R / f"audio/sfx/{n}.wav"), "wb") as w: w.setparams((1, 2, SR, 0, "NONE", "")); w.writeframes((x * 32767).astype("<i2").tobytes())
    print(n, round(len(x) / SR, 2), "秒")
def tok(hz, sec, hard=1.0):                         # 空壳磕在石头上
    t = np.arange(int(sec * SR)) / SR
    x = sum(a * np.sin(2 * np.pi * hz * m * t) * np.exp(-t / (d * sec)) for m, a, d in ((1, 1, .2), (2.31, .5, .11), (3.87, .22 * hard, .06)))
    x[:200] += g.standard_normal(200) * np.linspace(.35, 0, 200) * hard
    return x * np.minimum(1, t / .001) * np.minimum(1, (t[-1] - t) / .01)
TURN = 71.6 / 190.0                                 # 一圈几秒，照每秒 190 像素。慢了就放慢着放
n = int(TURN * 4 * SR); x = np.zeros(n)
for r in range(4):
    for at, a, hz in ((0, 1, 330), (.21, .45, 410), (.47, .7, 365), (.78, .5, 440)):      # 壳不圆，一圈四下，轻重不一样
        q = tok(hz * g.uniform(.96, 1.04), .13) * a * g.uniform(.8, 1.1); i = (int((r + at) * TURN * SR) + np.arange(len(q))) % n; x[i] += q      # 绕回开头，接得上
hum = low(g.standard_normal(n), 380); x += hum / hum.std() * .1
save("cap_roll", x, .6)
save("cap_bump", np.concatenate([tok(300, .22), np.zeros(1000)]) + np.concatenate([np.zeros(1000), tok(455, .22) * .4]), .75)
n = int(1.35 * SR); x = np.zeros(n); t, gap, a = 0.0, .17, 1.0      # 转着倒下去：磕得越来越密，越来越轻
while t < 1.12:
    q = tok(350 + 120 * t, .1, .7) * a; i = int(t * SR); x[i:i + len(q)] += q[:n - i]; t += gap; gap = max(gap * .86, .035); a *= .87
save("cap_settle", x, .55)
save("lid_clink", tok(1180, .3) + np.concatenate([np.zeros(3000), tok(1490, .3)[:-3000] * .5]), .5)
