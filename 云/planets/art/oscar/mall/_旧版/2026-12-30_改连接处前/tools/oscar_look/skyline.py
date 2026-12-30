"""整座商业城的远景四层：天、远、中、后。天和定调三屏是同一片（kit 的 night），楼是同一套剪影（hull）。
速度和尺寸同 oscar_mall/far.py，游戏里 sky.gd 不用改。站在广场上时镜头 y = 987，各层的行数按那时候的屏幕行来排"""
import math, numpy as np
from .kit import K, rng, M
from .city import block
from .parts import text, room
from oscar_mall import far as OLD, layout as L
SPEED = OLD.LAYERS; CAM = 987
def size(n): return OLD.size(n)
def row(n, y): return round(CAM * SPEED[n][1]) + y                   # 站在广场上时屏幕第 y 行 → 图里第几行
def rag(r, W, amp, w):
    o = np.zeros(W)
    for s, k in ((1, 1), (.45, .5), (.2, .3)):
        x = -int(r.integers(0, 9)); v = r.uniform(-1, 1)
        while x < W: q = max(2, int(r.uniform(.4, 1.6) * w * s)); v = .4 * v + r.uniform(-1, 1); o[max(0, x):max(0, x + q)] += v * amp * k; x += q
    return o
def cloud(c, x, y, w, h, seed, lit=1.0, g=0.0, side=0):
    W, H = c.w, c.h; yy, xx = np.mgrid[:H, :W].astype(float); r = rng(seed, x)
    for part in range(3):
        px = x + w * (0, .3, .1)[part] + r.uniform(-4, 4); pw = w * (.8, .7, .5)[part]; py = y + (0, .42, .78)[part] * h; ph = h * (.75, .6, .4)[part]
        q = (xx - px) / pw; k = np.clip(np.sin(np.pi * np.clip(q, 0, 1)), 0, 1) ** .7; bot = py + rag(r, W, 1, 18)[None] * .8; top = bot - ph * k * (.75 + .25 * np.sin(q * 11 + part)) + rag(r, W, 1.2, 10)[None] * .7
        near = np.clip(1.15 - np.abs((x + (w if side > 0 else 0)) - xx) / w, 0, 1) if side else .7; b = (yy > top) & (yy <= bot) & (q > 0) & (q < 1); u = np.clip((bot - yy) / np.maximum(1, bot - top), 0, 1)
        v = 1 + np.floor((1 - u) ** 1.5 * (4.2 * lit * near * k + 1)); c.l[b] = np.maximum(np.minimum(c.l, 2), v)[b] if part else v[b]
        if g: s = b & (v >= 3); c.g[s] = g * (near[s] if side else .7)
def sky():
    """天顶是黑的；光晕贴着楼顶，楼密的地方高而亮。再往下一档档收回去，所以爬到桥上往下看，城是沉在暗里的"""
    W, H = size("天"); c = K(W, H); R = row("天", 122); r = rng(41); X = np.arange(float(W)); yy = np.mgrid[:H, :W][0]; d = np.full(W, .2)
    for x, w, k in ((30, 30, .35), (128, 40, .55), (188, 22, .45), (300, 52, .6), (352, 24, .4), (470, 30, .4), (530, 50, .5)): d += k * .82 * np.exp(-((X - x) / (w * 1.5)) ** 2)
    d = np.clip(d, 0, 1); h = 16 + 38 * d; lv = np.zeros((H, W)); top = 3.2 + 5.0 * d; r0 = R + 6 - 10 * d + rag(r, W, 3, 70)
    for k in range(1, 9): u = 1 - (k / top) ** .95; e = r0 - h * 1.25 * u + rag(r, W, 2.2 + 3.4 * (1 - k / 9), 54 - k * 3); lv[yy >= e[None]] = k
    for k in range(1, 7): lv -= yy >= (r0 + 2 + k * (9 + 5 * d) + rag(r, W, 4, 34))[None]
    for i in range(22):
        x = int(r.uniform(0, W - 10)); y = int(r0[x] - h[x] * r.uniform(.15, 1.15)); w = int(r.uniform(12, 46))
        if d[x] > .25 and 1 < y < H - 2: lv[y, x:x + w] += 1; lv[y + 1, x + w // 5:x + w * 7 // 10] += 1
    c.rect(0, 0, W, H, "night", 0); c.l[:] = np.clip(lv, 0, 8)
    for q in ((40, R - 74, 92, 12, 3, .8), (196, R - 62, 120, 16, 5, 1), (452, R - 66, 104, 14, 4, .9)): cloud(c, *q)
    return c

# ---------------------------------------------------------------- 几样认得出的楼。都是正面剪影，朝光的棱亮一道
def dome(c, x, y, w, y1, l, rim, seed):
    """圆顶的老银行：鼓座一圈小窗，顶上一根旗杆"""
    cx = x + w // 2; R = w * .36; c.oval(cx, y + R, R, R, "hull", l); a = c.disc(cx, y + R, R, R) & ~c.disc(cx + 2, y + R + 2, R, R); c.l[a] += rim; c.rect(cx, y - 18, cx + 1, y + 2, "hull", l + rim); c.rect(cx - 3, y - 3, cx + 4, y + 2, "hull", l + rim * .6)
    t = round(y + R); c.rect(cx - R - 3, t, cx + R + 3, t + 12, "hull", l); c.rect(cx - R - 3, t, cx + R + 3, t + 1, "hull", l + rim)
    for q in range(int(cx - R) + 2, int(cx + R) - 2, 6): c.rect(q, t + 4, q + 2, t + 10, "amber", 5.6)
    block(c, x, t + 12, w, y1, l, seed, (2, 4, 3, 5), 3, 6, rim)
def clocktower(c, x, y, w, y1, l, rim, seed):
    """钟楼：四方的身子、一只亮的钟面、尖顶"""
    cx = x + w // 2; c.poly([(x - 2, y + 26), (cx, y), (x + w + 2, y + 26)], "hull", l); c.line([(x - 2, y + 26), (cx, y)], "hull", l + rim); c.rect(cx, y - 9, cx + 1, y + 1, "hull", l + rim)
    c.rect(x, y + 26, x + w, y1, "hull", l); c.rect(x, y + 26, x + 2, y1, "hull", l + rim * .7); c.rect(x + w - 4, y + 26, x + w, y1, "hull", l - .7); c.rect(x - 3, y + 26, x + w + 3, y + 28, "hull", l + rim)
    R = w * .3; c.oval(cx + .5, y + 42, R + 2, R + 2, "hull", l + 1.4); c.oval(cx + .5, y + 42, R, R, "amber", 7.6); c.line([(cx, y + 42), (cx, y + 42 - R * .7)], "hull", 0); c.line([(cx, y + 42), (cx + R * .5, y + 44)], "hull", 0); c.rect(x - 2, y + 56, x + w + 2, y + 57, "hull", l + rim)
    for q in range(x + 5, x + w - 5, 6): c.rect(q, y + 62, q + 2, y1, "hull", l - .8)
def twins(c, x, y, w, y1, l, rim, seed):
    """一对楼，半腰一座亮着灯的过桥"""
    a = int(w * .4); block(c, x, y, a, y1, l, seed, (2, 3, 2, 3), 6, 6.6, rim); block(c, x + w - a, y + 16, a, y1, l, seed + 1, (2, 3, 2, 3), 5, 6.6, rim); b = y + 46; c.rect(x + a, b, x + w - a, b + 9, "hull", l); c.rect(x + a, b, x + w - a, b + 1, "hull", l + rim); c.rect(x + a, b + 3, x + w - a, b + 7, "amber", 6.6)
    for q in range(x + a + 3, x + w - a, 5): c.rect(q, b + 3, q + 1, b + 7, "hull", l)
def signboard(c, x, y, w, y1, l, rim, seed, word="卡卡币", m="night", v=6):
    """屋顶上一块亮字牌，架在细铁架上"""
    H = 20; W = len(word) * 15 + 8; cx = x + w // 2; a = cx - W // 2; c.rect(a + 5, y + H, a + 6, y + H + 12, "hull", l + rim * .5); c.rect(a + W - 6, y + H, a + W - 5, y + H + 12, "hull", l + rim * .5); c.line([(a + 5, y + H + 11), (a + W - 6, y + H)], "hull", l + rim * .3)
    c.rect(a, y, a + W, y + H, "hull", .6); c.rect(a, y, a + W, y + 1, m, v - 1); c.rect(a, y + H - 1, a + W, y + H, m, v - 2); text(c, word, cx, y + 3, m, v, 12, 3); block(c, x, y + H + 12, w, y1, l, seed, (3, 4, 3, 4), 4, 6.4, rim)

def haze(c, y, h, d, seed):
    g = rng(seed, 3); yy = np.arange(c.h)[:, None]
    for i in range(4):
        x = 0; e = np.zeros(c.w)
        while x < c.w: w = int(g.integers(14, 70)); e[x:x + w] = y + h * i / 4 + g.uniform(-4, 4); x += w
        c.l += (yy >= e[None]) * (c.m == M["hull"]) * d / 4
def strip(n, l, widths, win, glow, gap, base, span, haze_d, rim, groups, seed, special=()):
    """一整层楼。base：站在广场上时楼顶平均在屏幕第几行；span：高低差。楼群有疏有密：密处高，疏处矮下去还留出天"""
    W, H = size(n); c = K(W, H); r = rng(seed, 9); x = -int(r.integers(0, 20)); i = 0; used = sorted(special, key=lambda q: q[1])
    wave = lambda x: .5 + .5 * math.sin(x / (W / 480 * 74) + seed) * math.cos(x / (W / 480 * 171) + seed * 2)
    while x < W:
        q = int(r.uniform(*widths)); y = row(n, base) + span * (.62 - wave(x + q / 2)) + r.uniform(-.28, .28) * span; hit = [s for s in used if x + q > s[1] - 4 and x < s[1] + s[3] + 4]
        if hit: y = max(y, row(n, base) + span * .45)
        w0 = min(H, int(H - y) + 90); t = K(q + 12, w0); block(t, 6, 80, q, w0, l + r.uniform(-.2, .2) + (i % 3 - 1) * (.6 if n == "远" else .2), seed * 7 + i * 3, win, groups, glow, rim, r.random() < .2); c.over(t, x - 6, round(y) - 80); x += q + int(r.uniform(*gap)); i += 1
    for f, sx, y, w, *more in used: t = K(w + 40, H - row(n, y) + 40); f(t, 20, 30, w, t.h, l, rim, seed + sx, *more); c.over(t, sx - 20, row(n, y) - 30)
    haze(c, row(n, base) + span * .5, 120, haze_d, seed)
    [haze(c, row(n, q), 26, -d, seed + q) for q, d in ((212, 1.1), (250, 1.1), (300, .8))] if n != "后" else None; return c      # 街面以下的楼身沉进暗里：从楼缝往下看，不是一幅幅红帘子
def far():
    return strip("远", 2.9, (20, 44), (1, 2, 2, 2), 5.6, (-3, 9), 116, 44, 1.2, 1.2, 5, 11, ((dome, 150, 92, 46), (twins, 366, 74, 44), (twins, 556, 74, 58), (dome, 800, 84, 40)))
def middle():
    return strip("中", 1.8, (34, 62), (2, 3, 2, 3), 6.4, (2, 40), 134, 60, 1.4, 1.6, 6, 23, ((signboard, 206, 92, 60), (twins, 520, 80, 82), (clocktower, 770, 78, 34), (dome, 1060, 92, 66), (signboard, 1330, 100, 60, "奥斯卡", "amber", 7.6), (twins, 1560, 84, 80)))
def back():
    """街背后那一排：近黑的，大块，只留几扇大窗；楼和楼之间留大缺口"""
    return strip("后", 1, (64, 112), (4, 6, 4, 6), 6.6, (30, 150), 168, 46, .8, 1.6, 3, 31, ())
def draw(): return {"天": sky(), "远": far(), "中": middle(), "后": back()}
