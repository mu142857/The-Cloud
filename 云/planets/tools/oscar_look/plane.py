"""石面（12-30 第二版，照小奥斯卡：《云》妮芙家外墙、南桥）。替掉一块块码石头的画法。
一面墙先问光从哪来：从朝光那头到背光那头，竖着分成几个大面，一面比一面暗；交界是折着走的线，朝光那侧一道亮唇。面上只有几道雨痕、一两根裂纹。
石块只露在该露的地方：拱圈、墙角、墩子脚。石拱：上沿亮、拱心厚、拱肚子一条黑。
还有用它画的两处：passage 穿堂（大台基打通），gap 典当行和金库之间的楼缝。坐标都是整座城的，画布左上角写在函数开头。"""
import math, numpy as np
from .kit import rng, M, K
from . import parts as PA, rock as R, mason as MA, goods
from .rock import put, step, half, noise
from .fx import note
from oscar_mall import layout as L
SRC = [L.MID]                                                          # 正在画的这张画布上，金楼在哪一列（stage.lay 每画一处就换）。整座城的石头都朝着它亮
AT = {"plaza": 1240, "gold_street": 2980, "viaduct": 2760, "stairs_east": 2960, "gallery": 3240, "offices": 4200, "vault_hall": 1500, "dock": 4200, "service": 2840}
def masonry(c, a, l, kind, seed):
    """mason.ashlar 和 ground.wall 现在都走这里。l 是 dusk 之前的数"""
    v = 5 + (l - 5) * 1.3 - 1.2; xs = np.nonzero(a.any(0))[0]
    if not len(xs): return
    n = max(2, (xs[-1] - xs[0]) / 44); planes(c, a, v + 1, max(.9, v - .9), seed, float(np.clip(SRC[0], xs[0] - 6, xs[-1] + 6)), {"side": 64, "tread": 30, "terr": 64, "pier": 14}.get(kind, 44), max(.5, min(1, 1.9 / n)), cracks=0 if kind in ("side", "terr", "pier") else 1)
def bend(c, x, seed, amp=7):
    """一条从上折到下的线：每隔十来格拐一下，像剪纸，不是波浪"""
    r = rng(seed, 31); y = [-20.]; v = [0.]
    while y[-1] < c.h + 20: y.append(y[-1] + r.uniform(7, 24)); v.append(float(np.clip(v[-1] + r.uniform(-1, 1) * amp * .8, -amp, amp)))
    return np.round(x + np.interp(np.arange(c.h), y, v)).astype(int)[:, None]
def planes(c, a, hi, lo, seed, src, w=34, d=.8, lip=.7, wear=1.0, cracks=1):
    """a 这片石头，光从横坐标 src 那边来：近的 hi 档，一面面暗到 lo 档"""
    if not a.any(): return
    ys, xs = np.nonzero(a); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    if (x1 - x0) * (y1 - y0) < .6 * c.w * c.h:                              # 只算这一小块，不拖着整张画布
        t = K(x1 - x0, y1 - y0); q = slice(y0, y1), slice(x0, x1); t.m, t.l, t.r, t.g = c.m[q].copy(), c.l[q].copy(), c.r[q].copy(), c.g[q].copy(); keep = PA.xx, PA.yy; PA.yy, PA.xx = np.mgrid[:t.h, :t.w].astype(float)
        try: planes(t, a[q], hi, lo, seed, src - x0, w, d, lip, wear, cracks)
        finally: PA.xx, PA.yy = keep
        c.m[q], c.l[q], c.r[q], c.g[q] = t.m, t.l, t.r, t.g; return
    X = PA.xx.astype(int); ys, xs = np.nonzero(a); r = rng(seed, 17); f = np.full((c.h, c.w), float(hi)); o = np.zeros_like(f)
    for s, end in ((1, xs.max()), (-1, xs.min())):
        x = src + s * w * r.uniform(.35, .7); v = hi; i = 0
        while (end - x) * s > -12:
            v = max(lo, v - d * r.uniform(.7, 1.3)) if r.random() > .16 or i == 0 else min(hi, v + d * .6)
            if (x - (xs.min() if s > 0 else xs.max())) * s > -20:
                e = bend(c, x, seed * 13 + i + (s > 0) * 50, min(8, w * .22)); q = (X - e) * s >= 0; on = noise(c, 9, 13, seed + i + 3) > -.45; f[q] = v; o[q] = 0; o += np.where((X == e - s) & on, lip * .8, 0) - np.where((X == e) & (noise(c, 7, 9, seed + i + 9) > .15), .5, 0)
            else: f[(X - x) * s >= 0] = v
            x += s * w * r.uniform(.55, 1.5); i += 1
    h = ys.max() - ys.min() + 1; t = ys.min() + h * .72 + noise(c, 23, 999, seed + 5)[0] * h * .1; f -= (PA.yy >= t[None]) * .35                     # 往下沉一档
    n, v = noise(c, 4.2, 3, seed + 6), noise(c, 2.2, 24, seed + 7); big = noise(c, 38, 30, seed + 8); f += ((n > .74) * .5 - (n < -.78) * .5 - ((v < -.62) & (big > -.1)) * .5) * wear
    put(c, a, np.maximum(half(f + o), .6)); b = [R.crack(c, int(r.choice(xs)), ys.min() + int(r.uniform(2, h * .4)), int(h * r.uniform(.25, .6)) + 6, seed + 60 + i, -1, a) for i in range(cracks if h > 24 else 0)]
def corner(c, x0, x1, y0, y1, l, seed, lit=1):
    """墙角、墩子：左右两面。朝光那面亮，背光那面暗两档，转角一道亮棱；隔一段露一块石头"""
    a = c.box(x0, y0, x1, y1); w = x1 - x0; e = bend(c, x0 + w * (.62 if lit < 0 else .38), seed, 2); q = (PA.xx >= e) == (lit > 0); b = np.where(q, l, l - 1.1) + noise(c, 9, 17, seed + 1) * .3; b = np.where((PA.xx == e) & (noise(c, 5, 17, seed + 2) > -.5), l + .9, b); put(c, a, half(b)); ed = c.box(x1 - 1, y0, x1, y1) if lit > 0 else c.box(x0, y0, x0 + 1, y1); put(c, ed & (noise(c, 5, 11, seed + 3) > -.4), l + 1.4)
    r = rng(seed, 8); y = y0 + int(r.integers(9, 18))
    while y < y1 - 8:
        k = int(r.integers(9, 15)); u = int(r.integers(0, w // 3)); p, z = (x0 + u, x1) if lit > 0 else (x0, x1 - u); j = c.box(p, y, z, y + 1); step(c, j & (noise(c, 7, 5, seed + y) > -.55), -.8); step(c, np.roll(j, 1, 0) & (noise(c, 7, 5, seed + y) > -.2), .6)
        if r.random() < .55: m = int(r.integers(p + 3, max(p + 4, z - 3))); step(c, c.box(m, y + 1, m + 1, min(y1, y + k)), -.7); step(c, c.box(m - lit, y + 1, m - lit + 1, min(y1, y + k)), .5)
        y += k + int(r.integers(2, 9))
def arch(c, x0, x1, spring, crown, l, seed, src, foot, t=9, deep=6, jamb=False):
    """一孔石拱，南桥那样：二十来度一块的大楔石，上沿一道亮，拱肚子厚厚一条影。洞口挖空到 foot。返回洞口"""
    if jamb: s = 1 if src > (x0 + x1) / 2 else -1; [(corner(c, p, q, spring, foot, l, seed + 7 + p % 5, s), impost(c, p - 1, q + 1, spring, l - .3)) for p, q in ((x0 - t, x0), (x1, x1 + t))]      # 单开的一孔：两边立着门边石
    cx, hw = (x0 + x1) / 2, (x1 - x0) / 2; h = spring - crown; e = lambda k: ((((PA.xx + .5 - cx) / (hw + k)) ** 2 + ((PA.yy + .5 - spring) / (h + k)) ** 2) < 1) & (PA.yy < spring); hole = e(0) | c.box(x0, spring, x1, foot)
    r = rng(seed, 5); th = np.arctan2((spring - PA.yy) / h, (PA.xx + .5 - cx) / hw); n = max(7, round((hw + h) * 1.5 / 25)); cut = [0.]; [cut.append(cut[-1] + r.uniform(.75, 1.3)) for _ in range(n)]; cut = np.array(cut) / cut[-1] * math.pi; k = np.clip(np.searchsorted(cut, th) - 1, 0, n - 1); s = np.sign(src - cx) or 1
    face = e(t + 1) & ~e(0); v = l + r.uniform(-.35, .35, n)[k] + np.sin(th) * .5 + np.cos(th) * s * .45 + noise(c, 9, 6, seed + 1) * .3; put(c, face, half(v)); d = np.hypot(PA.xx - cx, PA.yy - spring); j = np.zeros_like(face)
    for q in cut[1:-1]: j |= face & (np.abs(th - q) * d < .85)
    put(c, j, half(v - 1.3)); put(c, np.roll(j, 1, 1) & face & ~j & (noise(c, 6, 6, seed + 2) > .1), half(v + .7)); put(c, face & ~e(t - 1) & (noise(c, 15, 11, seed + 3) > -.6), half(l + 1.7 + np.cos(th) * s * .5)); put(c, face & e(1.6), half(l - .9))
    under = (e(0) & ~np.roll(e(0), deep, 0)) | (e(0) & ~e(-2.2)); put(c, under, half(.7 + np.cos(th) * -s * .5)); hole &= ~under; c.m[hole] = 0; c.r[hole] = c.g[hole] = 0; return hole
def arcade(c, spans, top, spring, crown, foot, l, seed, src, lo=1.2, t=9):
    """连着的一排拱：拱上头的石面按光分面，墩子落到 foot"""
    x0, x1 = spans[0][0], spans[-1][1]; a = c.box(x0 - 14, top, x1 + 14, foot); planes(c, a & (PA.yy < spring + 2), l, lo, seed, src, 40, .5); put(c, a & (PA.yy >= spring), l - 1); H = np.zeros_like(a)
    for (p, q), (u, v) in zip(spans, spans[1:]): corner(c, q, u, spring, foot, l + .2, seed + q, 1 if src > q else -1)
    for i, (p, q) in enumerate(spans): H |= arch(c, p, q, spring, crown, l + .7, seed + i, src, foot, t)
    for (p, q), (u, v) in zip(spans, spans[1:]):                             # 拱脚石：一块厚石头托住两边的拱
        impost(c, q - 1, u + 1, spring, l)
        if foot - spring < 150: b = c.box(q - 2, foot - 7, u + 2, foot); put(c, b, half(l + .4 - np.abs(PA.xx - (q + u) / 2) * .06)); put(c, b & (PA.yy < foot - 6), l + 2)
    return H
def edge(c, x0, x1, y, D=12, l=3.4, seed=0, src=0):
    """楼板的前沿：踩亮的石棱，下面整条石头按光分面，一道金线，底下的影子由深到浅，不是黑带"""
    a = c.box(x0, y, x1, y + D); planes(c, a, l, l - 1.3, seed, src, 60, .45, .6, .7, 0); w = noise(c, 34, 9, seed + 1); put(c, c.box(x0, y, x1, y + 1), np.where(w > .1, 7.4, 6.4)); put(c, c.box(x0, y + 1, x1, y + 2), np.where(w > .3, 6, 5)); r = rng(seed, 2); x = x0 + int(r.integers(30, 70))
    while x < x1 - 20: step(c, c.box(x, y + 1, x + 1, y + D - int(r.choice([0, 3, 5]))), -.9); step(c, c.box(x + 1, y + 1, x + 2, y + 4), .6); x += int(r.integers(54, 118))
    g = c.box(x0, y + D, x1, y + D + 1); put(c, g, np.where(noise(c, 44, 9, seed + 3) > 0, 7, 5.6), "gold"); put(c, c.box(x0, y + D + 1, x1, y + D + 3), half(l + .6 + w * .4)); s = c.box(x0, y + D + 3, x1, y + D + 9); put(c, s, half(l - 2 + (PA.yy - y - D - 3) / 6 * .9))
def spill(c, x, y, rx, ry, top=0):
    """窗里的光落到身边的石头上：三圈，一圈比一圈暗，颜色往灯那边靠一点，不发灰"""
    d = np.hypot((PA.xx - x) / rx, (PA.yy - y) / ry) + noise(c, 19, 13, int(x)) * .12; q = np.select([d < .5, d < .76, d < 1], [3, 2, 1], 0); a = (q > 0) & (c.m == M["stone"]) & (PA.yy >= top); c.l[a] += q[a] * .45; c.g[a] = np.maximum(c.g[a], q[a] * .1)
def impost(c, x0, x1, y, l):
    """拱脚石"""
    z = c.box(x0, y - 1, x1, y + 5); put(c, z, half(l + .9 - (PA.yy - y) * .22)); put(c, z & (PA.yy < y), l + 2.2); put(c, z & (PA.yy >= y + 4), l - 1.2)
def foot(c, x0, x1, y, l):
    """墩子脚：两级，下头那级宽两格，都有亮棱"""
    for o, a, b in ((1, y - 15, y - 8), (3, y - 8, y)): z = c.box(x0 - o, a, x1 + o, b); put(c, z, half(l + .5 - (PA.xx - x0) / (x1 - x0) * .6)); put(c, z & (PA.yy < a + 1), l + 2.2); put(c, z & (PA.yy >= b - 1), l - 1)
def lamp(c, x, y0, n):
    """拱顶石上垂下来的吊灯：铜杆、一只白玻璃球"""
    PA.molding(c, x - 4, x + 5, y0 - 1, ((2, 7, 0), (2, 4.6, -1)), "copper", cast=0); c.rect(x, y0 + 2, x + 1, y0 + n, "copper", 5.4); PA.globe(c, x, y0 + n + 5, 5)
def lunette(c, k, base, near=.5, s=1, warm=0.):
    """半圆高窗：石头窗套，里头的灯从铁栅后头透上来。k 正中，base 窗台，near 里头多亮"""
    o = c.disc(k + .5, base, 23, 21) & (PA.yy < base); i_ = c.disc(k + .5, base, 19, 17) & (PA.yy < base); put(c, o, half(3.6 + near * .4 + s * (PA.xx - k) / 40)); put(c, o & ~np.roll(o, 1, 0), 5); put(c, i_, half(1.5 + near * 2 + warm + (PA.yy - base) / 17 * 1.4 - np.abs(PA.xx - k) / 19), "amber"); put(c, i_ & ~np.roll(i_, 3, 0), 1.2)
    for g in (-12, -4, 4, 12): put(c, c.box(k + g, base - 20, k + g + 1, base) & i_, 1.6)
    put(c, c.box(k - 19, base - 8, k + 20, base - 7) & i_, 1.6); z = c.box(k - 25, base, k + 26, base + 3); put(c, z, half(3.8 - (PA.yy - base) * .6)); put(c, z & (PA.yy < base + 1), 5.6)
def tall(c, x0, x1, y0, y1, seed, drape=0, who=()):
    """交易所楼上的高窗：铜框，里头是还没下班的营业厅。drape：拉上几成的厚帘子"""
    from .scenes import crowd
    PA.frame(c, x0 - 4, y0 - 4, x1 + 4, y1, 4, "copper", 5); PA.coffer(c, x0, x1, y0, y1, seed, 4.6); m = (x0 + x1) // 2; g = c.box(x0, y0, x1, y1); PA.chandelier(c, m, y0 + 26, 20, 2)
    k = K(c.w, c.h); crowd(k, [(w, m + d, y1 + 4, 0, f, "l", .5) for w, d, f in who]); k.m[~g] = 0; c.over(k); c.rect(x0, y1 - 22, x1, y1, "wood", 3.4); c.rect(x0, y1 - 22, x1, y1 - 20, "gold", 7)
    for s, p in ((1, x0), (-1, x1)):
        w = 6 + int(drape * (x1 - x0) * .4); q = c.box(min(p, p + s * w), y0, max(p, p + s * w), y1); f = np.floor(((PA.xx - p) * s + (PA.yy - y0) * .04) % 7); put(c, q, np.where(f < 2, 3.8, np.where(f < 5, 2.8, 1.7)) - (PA.yy - y0) / (y1 - y0), "wine")
    c.rect(m, y0, m + 2, y1, "copper", 4); c.rect(m, y0, m + 1, y1, "copper", 7); t = y0 + 44; c.rect(x0, t, x1, t + 2, "copper", 4.6); c.rect(x0, t, x1, t + 1, "copper", 7.6); PA.gleam(c, x0, y0, x1, t, seed, .9); PA.molding(c, x0 - 8, x1 + 8, y1, ((2, 7.4, 1), (3, 4.6, 0)), cast=4); q = c.box(x0 - 8, y0 - 11, x1 + 8, y0 - 4); put(c, q, half(4.2 - (PA.yy - y0 + 11) * .2)); put(c, q & (PA.yy < y0 - 10), 6)
SPANS = [(1796, 1906), (1934, 2125), (2153, 2344), (2456, 2647), (2675, 2866)]
def passage():
    """穿堂：喷泉那块大台基的肚子打通。五孔石拱，拱外就是城；正中托着喷泉的厚墩子上开着银行的夜间存款窗，光从这儿往两边走。东头一座小石桥跨过扶梯的天井，上几级台阶就是金街。
    底下那条是金库的高窗：金库里的灯从铁栅后头透上来"""
    ox, oy = 1700, 1230; c = PA.room(1560, 228); X = lambda v: v - ox; F, T, S = 1380 - oy, 1237 - oy, 1304 - oy; m = X(L.MID); sp = [(X(p), X(q)) for p, q in SPANS]
    arcade(c, sp, T, S, 1253 - oy, F, 3.2, 700, m); step(c, c.box(0, T, X(2880), T + 5) & (PA.yy < T + 3 + noise(c, 15, 99, 701) * 2), -.9)
    planes(c, c.box(X(1782), T, X(1787), F), 2.4, 1.6, 703, m, 30); [PA.balustrade(c, p, q, F, 24, "stone", 4, 8, 97) for p, q in sp]
    # 正中的墩子和存款窗
    a, b = X(2344), X(2456); z = c.box(a, S, b, F); planes(c, z, 3.6, 2, 705, m, 26, .7); corner(c, a, a + 13, S, F, 3, 706, 1); corner(c, b - 13, b, S, F, 3, 707, -1)
    k_ = [v.copy() for v in (c.l, c.g)]; spill(c, m, F - 34, 54, 52, S); side = np.abs(PA.xx + .5 - m) > 36; c.l[side], c.g[side] = k_[0][side], k_[1][side]
    for x in (m - 36, m + 36): MA_col(c, x, S - 26, F)
    y0, y1 = F - 64, F - 26; w = 24; PA.frame(c, m - w - 4, y0 - 4, m + w + 4, y1 + 2, 4, "copper", 5.4); g = c.box(m - w, y0, m + w, y1); d = np.hypot((PA.xx - m) / 30, (PA.yy - y0 - 9) / 34); put(c, g, half(9.4 - np.floor(d * 5) * .9), "amber"); from .scenes import crowd
    k = K(c.w, c.h); crowd(k, [("鸮", m - 2, F - 6, 0, 1, "l", .5)]); k.m[~g] = 0; c.over(k); c.rect(m - w, y1 - 7, m + w, y1, "wood", 4.4); c.rect(m - w, y1 - 7, m + w, y1 - 5, "gold", 7.4); goods.bars(c, m - w, m + w, y0, y1 - 7)
    q = c.box(m - w - 7, y1 + 2, m + w + 7, y1 + 6); put(c, q, half(5.4 - (PA.yy - y1) * .5)); put(c, q & (PA.yy < y1 + 3), 8); st = c.box(m - 27, y1 + 6, m + 27, F - 7); planes(c, st, 3.8, 3, 709, m, 20, .5, .6, .5, 0); step(c, c.box(m - 27, y1 + 6, m + 27, y1 + 9), -1)
    from .ground import fascia; fascia(c, m - 34, m + 35, y0 - 25, 18, "夜间存款", "wood");
    for i, (p, q) in enumerate(sp): lamp(c, (p + q) // 2, 1259 - oy, 13 if i % 2 else 17)
    for x in (2212, 2566): bench_(c, X(x), F)
    # 跨天井的小桥：一孔浅拱，两头咬进墙垛
    # 接头：楼板压在两根大墙垛上，拱圈两脚落在墙垛的拱脚石上；楼板往东接着走，变成金街墙上的一道腰线，到楼角的墙垛为止；石阶站在楼板上，顶上一级和金街的地齐平
    p, q = X(2894), X(3096); a = c.box(p, F + 18, q, F + 66); planes(c, a, 3, 1.6, 711, m, 40, .5, cracks=0); arch(c, p, q, F + 62, F + 31, 3.6, 712, m, c.h, 9, 5); [impost(c, u, v, F + 62, 3.5) for u, v in ((X(2866), p + 1), (q - 1, X(3130)))]
    PA.balustrade(c, X(2894), X(3084), F, 22, "stone", 4, 8, 95); edge(c, X(1764), X(3240), F, 12, 3.5, 713, m); corner(c, X(3240), X(3264), 1374 - oy, F + 24, 3.6, 714, -1)
    # 金库的高窗
    t0, t1 = F + 21, F + 55; a = c.box(X(1866), t0, X(2850), t1); planes(c, a, 2.8, 1.4, 715, X(2330), 44, .5); step(c, a & (PA.yy < t0 + 3 + noise(c, 13, 99, 716) * 2), -.8)
    for i, x in enumerate(range(1916, 2830, 76)):
        if x == 2828: continue
        lunette(c, X(x), t1 - 5, max(0, 1 - abs(x - 2330) / 420), 1 if x < 2330 else -1, (i % 3 == 1) * .7)
    PA.molding(c, X(1866), X(2850), 1432 - oy, ((2, 6, 0), (5, 4.2, 0), (2, 5.4, 0)), cast=0)
    MA.stairs(c, X(3082), F, X(3130), 1350 - oy, 5, F, 4.4, 717, False); return c, ox, oy
def MA_col(c, x, y0, y1): PA.column(c, x, y0, y1, 14, "stone", 4.6, True, "gold", .1)
def bench_(c, x, y):
    from .west import bench; bench(c, x, y)
def gap():
    """楼缝：典当行到头，金库开始，两栋楼中间露出后面的街。梯子靠在典当行的墙头上；一孔拱连着两边，上头托着店街。脚底下是托住老街的石拱"""
    ox, oy = 1690, 1396; c = PA.room(182, 236); X = lambda v: v - ox; Y = lambda v: v - oy; F = Y(1590); G = Y(1630); T = Y(1402); g = X(1790)
    a = c.box(X(1702), T, X(1866), F); planes(c, a, 2.9, 1.3, 731, X(1866), 26, .6, cracks=0); arch(c, X(1744), X(1832), Y(1448), Y(1418), 3.5, 733, X(1866), F + 3); step(c, a & (PA.yy < T + 4 + noise(c, 11, 99, 734) * 2), -.8)
    corner(c, X(1733), X(1744), Y(1448), F, 3.2, 735, 1); corner(c, X(1832), X(1866), Y(1448), G, 3.1, 736, 1); foot(c, X(1832), X(1866), G, 3.4); impost(c, X(1732), X(1745), Y(1448), 3.2); impost(c, X(1831), X(1866), Y(1448), 3.2); R.crack(c, X(1712), T + 26, 70, 737, -.8, a); R.streaks(c, X(1704), X(1736), T + 4, 5, 738, (20, 60), -.5, a)
    PA.balustrade(c, X(1744), X(1832), F, 24, "stone", 4, 8, 94); [put(c, c.box(X(p), F - 7, X(q), F), 3.6) or put(c, c.box(X(p), F - 7, X(q), F - 6), 5.4) for p, q in ((1702, 1742),)]; return c, ox, oy
def under():
    """脚底下：整座城架在石拱上，低处的城从拱里露出来。只画镜头照得到的那一截再往下一点"""
    ox, oy = 0, 1470; c = PA.room(4680, 390); X = lambda v: v - ox; Y = lambda v: v - oy
    arcade(c, [(X(1514), X(1602)), (X(1630), X(1718))], Y(1605), Y(1690), Y(1628), 390, 2.7, 751, X(1660), .9, 8); n = 5; w = (2852 - 1830 - 28 * (n - 1)) / n; arcade(c, [(X(1830 + round(i * (w + 28))), X(1830 + round(i * (w + 28) + w))) for i in range(n)], Y(1650), Y(1746), Y(1668), 390, 2.7, 761, X(2330), .9, 9); corner(c, X(1802), X(1830), Y(1652), 390, 2.8, 771, 1)
    # 楼缝下到金库的五级台阶：西头的墩子托着店街的楼板，东头的墩子托着金库的地，中间一孔小拱托着台阶；石头从踏步一直连到拱圈，不另贴一块
    planes(c, c.box(X(1760), Y(1590), X(1834), Y(1630)), 1.8, 1.1, 773, X(1834), 24, .4, cracks=0); tr = c.area([(X(1732), Y(1606)), (X(1760), Y(1606)), (X(1760), Y(1594)), (X(1802), Y(1628)), (X(1802), Y(1700)), (X(1732), Y(1700))]); planes(c, tr, 2.9, 1.7, 772, X(1812), 30, .5, cracks=0); MA.stairs(c, X(1810), Y(1630), X(1760), Y(1590), 5, Y(1632), 4.4, 10, False); step(c, tr & c.box(X(1732), Y(1604), X(1760), Y(1609)), -.6); from .ground import slab; slab(c, X(1802), X(1836), Y(1630), 75, 4.3, 11)
    arch(c, X(1756), X(1802), Y(1684), Y(1660), 3.3, 774, X(1812), 390, 7, 5); corner(c, X(1732), X(1756), Y(1684), 390, 2.8, 775, 1); corner(c, X(1802), X(1830), Y(1652), 390, 2.8, 771, 1); impost(c, X(1731), X(1757), Y(1684), 2.8); impost(c, X(1801), X(1831), Y(1684), 2.8)
    n = 9; w = (4640 - 2880 - 28 * (n - 1)) / n; arcade(c, [(X(2880 + round(i * (w + 28))), X(2880 + round(i * (w + 28) + w))) for i in range(n)], Y(1606), Y(1706), Y(1626), 390, 2.7, 781, X(2400), .9, 9)
    n = 11; arcade(c, [(X(60 + round(i * 131)), X(60 + round(i * 131) + 103)) for i in range(n)], Y(1778), Y(1856), Y(1797), 390, 2.7, 811, X(2400), .9, 8); return c, ox, oy
def dock():
    """会员街底下的两孔大拱，连着西头那面墙一起画：西头一根墙垛从金街的檐口底下一直落到地，拱脚落在它身上；东头一根靠着黑楼"""
    ox, oy = 4200, 1350; c = PA.room(480, 246); X = lambda v: v - ox; Y = lambda v: v - oy; F, S, m = Y(1590), Y(1536), X(2400)
    a = c.box(X(4216), Y(1366), X(4342), S + 2) | c.box(X(4342), Y(1472), X(4664), S + 2); planes(c, a, 3, 1.3, 795, m, 42, .5, cracks=0); step(c, a & c.box(X(4342), 0, X(4664), Y(1478)), -.9)
    corner(c, X(4424), X(4452), S, F, 3, 798, -1); H = [arch(c, X(p), X(q), S, Y(1494), 3.6, 795 + i, m, F, 8) for i, (p, q) in enumerate(((4246, 4424), (4452, 4630)))]
    for p, q in ((4216, 4246), (4630, 4664)): corner(c, X(p), X(q), Y(1366 if p < 4300 else 1472), F, 3, 797 + p % 3, 1 if p < 4300 else -1)
    for p, q in ((4216, 4246), (4424, 4452), (4630, 4664)): impost(c, X(p) - 1, X(q) + 1, S, 2.9); foot(c, X(p), X(q), F, 3.2)
    [PA.balustrade(c, X(p), X(q), F, 22, "stone", 3.6, 8, 89) for p, q in ((4249, 4421), (4455, 4627))]; return c, ox, oy
