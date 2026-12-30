"""电梯第二版用的料子：砖井壁、木墙板、铜件、压花铁皮、旧镜子、灯。每样都带厚度，明暗交给 light() 按灯算。"""
import math, numpy as np
from .kit import *
from .parts import ring
def rough(c, b, amp, sx, sy, seed, only=None):
    """料子自己的斑驳：只在 ±amp 里慢慢变，切成一档一档"""
    n = noise(c.h, c.w, sx, sy, seed) * .65 + noise(c.h, c.w, sx * .4, sy * .4, seed + 1) * .35; c.shade(b, np.zeros_like(c.l)[b] + np.round(n[b] * 3) / 3 * amp * 1.5, only) if b.any() else None
def bricks(c, x0, y0, x1, y1, m="cloth", l=3.0, bw=22, bh=10, seed=0, seam=.05, wrap=0):
    """错缝砌的旧砖。砖缝成片地露、成片地被灰糊平；每块砖上沿吃光下沿压暗；个别崩角、凸出来。wrap：上下接得上的周期"""
    r = rng(seed, x0, y0); H_ = y1 - y0; n0 = noise(c.h, c.w, 60, 46, seed + 3); show = noise(c.h, c.w, 50, 34, seed + 5); fine = noise(c.h, c.w, 5, 3, seed + 7)
    if wrap: k = np.clip((c.Y - y0) / 60, 0, 1); n0 = n0 * k + np.roll(n0, H_, 0) * 0 + n0[y0 + 1:y0 + 2] * 0; show = show * k
    c.put(c.box(x0, y0, x1, y1), m, l)
    for j in range(-(-H_ // bh)):
        x = x0 - (bw // 2 if j % 2 else 0) - int(r.integers(0, 3)); y = y0 + j * bh
        while x < x1:
            w = bw + int(r.integers(-2, 3)); a, p = max(x0, x), min(x1, x + w); b, q = y, min(y1, y + bh)
            if p - a > 0:
                s = (slice(b, q), slice(a, p)); my, mx = min(c.h - 1, y + bh // 2), min(c.w - 1, max(0, x + w // 2)); v = r.random(); t = l + n0[my, mx] * .7 + r.normal(0, .14) + (.7 if v > .95 else -.7 if v < .05 else 0)
                c.l[s] = t + np.round(fine[s] * 2) / 2 * .5; c.cx[s] = np.floor((c.X[s] - x) / 8) * 8 + x + 4; c.cy[s] = y + bh / 2
                if show[my, mx] > seam:                                    # 这一片缝还深着：四边都有厚度
                    c.ny[b:b + 1, a:p] = -.8; c.l[q - 2:q - 1, a:p] -= .5; c.l[q - 1:q, a:p] -= 1.5; c.k[q - 1:q, a:p] = .5; c.l[b:q, p - 1:p] -= 1.3; c.k[b:q, p - 1:p] = .5
                    if v > .84 and p - a > 10: z = int(r.integers(2, 5)); [c.l.__setitem__((slice(q - 2 - i, q - 1 - i), slice(a, a + z - i)), t - 1.5) for i in range(z)]
                elif show[my, mx] > seam - .35: c.l[q - 1:q, a:p] -= .8
            x += w
def drip(c, x, y, n, w=6, seed=0, kind="水", only=None):
    """往下淌的痕迹。水：湿的发暗，边上一道白碱；锈：铁件底下，上浓下淡；油：导轨边上，又黑又窄"""
    r = rng(seed, x, y); X = float(x)
    for i in range(n):
        t = i / n; k = max(1, round(w * (1 - t) ** .6 * (1 + .25 * math.sin(i * .3 + seed)))); X += r.choice((-.35, 0, 0, 0, .35)); yy = y + i
        if not 0 <= yy < c.h: continue
        a, b = max(0, round(X - k / 2)), min(c.w, round(X - k / 2) + k); g = np.zeros((c.h, c.w), bool); g[yy, a:b] = c.m[yy, a:b] > 0
        if kind == "锈": s = r.random(b - a) < (1 - t) * 1.1; c.m[yy, a:b] = np.where(s & (c.m[yy, a:b] > 0), M["rust"], c.m[yy, a:b]); c.l[yy, a:b] += np.where(s, -.3 - .4 * t, 0)
        elif kind == "油": c.l[yy, a:b] -= 1.3 * (1 - t * .5)
        else:
            c.l[yy, a:b] -= .9
            if k > 2 and r.random() < .8: c.l[yy, min(c.w - 1, b)] += 1.1 * (1 - t)
def wood(c, x0, y0, x1, y1, l=3.4, seed=0, m="leather", up=True, k=1.0):
    """木头：顺纹的深浅、几道深纹、磨亮的地方。光顺着木纹弯着走，不按方块算"""
    b = c.box(x0, y0, x1, y1); c.put(b, m, l, k); a = noise(c.h, c.w, 2.4 if up else 38, 44 if up else 2, seed); d = noise(c.h, c.w, 9 if up else 90, 90 if up else 6, seed + 2); v = np.round((a * .55 + d * .6) * 3) / 3; c.l[b] += v[b]; c.l[b & (a > .72)] -= .7
    c.cx[b] = (c.X + noise(c.h, c.w, 5 if up else 19, 31 if up else 5, seed + 31) * 9)[b]; c.cy[b] = (c.Y + noise(c.h, c.w, 7 if up else 23, 27 if up else 7, seed + 32) * 9)[b]; return b
def bevel(c, x0, y0, x1, y1, n, sink=True, d=.9):
    """斜边：往里凹（sink）上边、左边背光；往外鼓就反过来。四个角按 45 度接"""
    X, Y = c.X - .5, c.Y - .5; e = np.stack([Y - y0, x1 - 1 - X, y1 - 1 - Y, X - x0]); i = e.argmin(0); b = c.box(x0, y0, x1, y1) & (e.min(0) < n); s = -1 if sink else 1
    for j, (nx, ny) in enumerate(((0, -1), (1, 0), (0, 1), (-1, 0))): q = b & (i == j); c.nx[q] = nx * d * s; c.ny[q] = ny * d * s; c.l[q] += (.5, -.3, -.7, .25)[j] * s * d
    return b
def panel(c, x0, y0, x1, y1, l=3.4, seed=0, m="leather", burr=True):
    """一块鼓面门心板：外框、凹槽、斜边、中间一块花木"""
    wood(c, x0, y0, x1, y1, l, seed, m); bevel(c, x0, y0, x1, y1, 1, False); q = 7; wood(c, x0 + q, y0 + q, x1 - q, y1 - q, l - 1.1, seed + 3, m); bevel(c, x0 + q, y0 + q, x1 - q, y1 - q, 2, True, .9); q = 11
    if x1 - x0 < 30 or y1 - y0 < 30: q = 9; wood(c, x0 + q, y0 + q, x1 - q, y1 - q, l, seed + 5, m); bevel(c, x0 + q, y0 + q, x1 - q, y1 - q, 2, False, .8); return
    wood(c, x0 + q, y0 + q, x1 - q, y1 - q, l + .1, seed + 5, m); bevel(c, x0 + q, y0 + q, x1 - q, y1 - q, 4, False, .75)
    if burr:                                                               # 花木：一圈圈绕着几个结走
        q = 15; b = c.box(x0 + q, y0 + q, x1 - q, y1 - q); r = rng(seed, 77); f = np.zeros((c.h, c.w))
        for _ in range(3): u, v = r.uniform(x0 + q, x1 - q), r.uniform(y0 + q, y1 - q); f += np.sin(np.hypot((c.X - u) * 1.5, (c.Y - v) * .7) * .42 + noise(c.h, c.w, 14, 14, seed + 9) * 3)
        c.l[b] += (np.round(np.clip(f, -1.6, 1.6)) * .32)[b]; c.l[b & (f > 2.1)] += .4
def hbar(c, x0, x1, y, h, l=4.4, m="brass"):
    """横着的圆杆"""
    for i in range(h): t = (i + .5) / h * 2 - 1; b = c.rect(x0, y + i, x1, y + i + 1, m, l + (.9 if i == max(0, h // 3 - (h < 4)) else 0) - (1.4 if i == h - 1 else 0)); c.ny[b] = t * .9; c.cx[b] = (np.floor(c.X / 5) * 5 + 2)[b]
def vbar(c, x, y0, y1, w, l=4.2, m="brass"):
    for i in range(w): t = (i + .5) / w * 2 - 1; b = c.rect(x + i, y0, x + i + 1, y1, m, l + (.8 if i == (w - 1) // 2 else 0) - (1.2 if i == w - 1 else 0)); c.nx[b] = t * .85; c.cy[b] = (np.floor(c.Y / 7) * 7 + 3)[b]
def tin(c, x0, y0, x1, y1, s=26, l=5.0, seed=0, m="bone"):
    """压花铁皮：一格格鼓起来，当中一朵四瓣花；漆掉了的地方露铁、生锈"""
    n = noise(c.h, c.w, 30, 12, seed); c.put(c.box(x0, y0, x1, y1), m, l); r = rng(seed)
    for x in range(x0, x1, s):
        p = min(x1, x + s); q = (x + s / 2, (y0 + y1) / 2); bevel(c, x, y0, p, y1, 2, True, .8); b = c.box(x + 4, y0 + 4, p - 4, y1 - 4); c.l[b] += .2; bevel(c, x + 4, y0 + 4, p - 4, y1 - 4, 2, False, .8)
        if y1 - y0 < 18: c.round(c.box(x + 5, y0 + 5, p - 5, y1 - 4), m, l + .5, 2, 1, False); continue
        R = min(s, y1 - y0) * .3; b = c.box(x + 5, y0 + 4, p - 5, y1 - 4); z = c.disc(*q, R, R * .9) & b; c.shade(z, -.9); c.round(c.disc(*q, R - 1.2, R * .9 - 1.2) & b, m, l + .3, 3, 1, False); c.shade(c.disc(*q, R * .42, R * .4) & b, -.9); c.round(c.disc(*q, R * .3, R * .28) & b, m, l + .9, 1, 1, False)
    b = c.box(x0, y0, x1, y1); c.cx[b] = (np.floor((c.X - x0) / 9) * 9 + x0 + 4)[b]; c.l[b] += (np.round(n * 2) / 2 * .8)[b]; g = noise(c.h, c.w, 7, 5, seed + 4); z = b & (n + g * .5 < -1.3); c.m[z] = M["leather"]; c.l[z] = c.l[z] * .4 + .5; c.shade(b & (n + g * .5 < -1.12) & ~z, -.8)
def mirror(c, x0, y0, x1, y1, lamp=None, seed=4):
    """旧镜子：木框，水银从边上往里锈。映着对面的暗墙和一盏灯"""
    wood(c, x0 - 6, y0 - 6, x1 + 6, y1 + 6, 3.8, seed, "leather"); bevel(c, x0 - 6, y0 - 6, x1 + 6, y1 + 6, 3, False); c.rect(x0 - 2, y0 - 2, x1 + 2, y1 + 2, "brass", 3.4); bevel(c, x0 - 2, y0 - 2, x1 + 2, y1 + 2, 1, True)
    b = c.box(x0, y0, x1, y1); X, Y = c.X, c.Y; t = (Y - y0) / (y1 - y0); c.put(b, "glass", 3.0 - np.round(t * 4) / 4 * .9, .12)
    w = (X - x0) + (Y - y0) * .55; [c.shade(b & (w > a) & (w < a + d), v) for a, d, v in (((14, 13, .8), (31, 4, .8), (62, 22, .5)) if x1 - x0 > 40 else ((12, 7, .8), (22, 3, .8)))]                          # 斜着的两片反光
    if lamp:                                                               # 镜子里也有一盏灯，照着对面一截木墙
        u, v = lamp; q = b & (Y > v + 14); d = np.hypot(X - u, (Y - v - 14) * .8) + noise(c.h, c.w, 9, 14, 5) * 5; c.m[q] = M["leather"]; c.k[q] = .2; c.l[q] = 1.5 + np.round(np.clip(1.5 - d / 30, 0, 1.4) * 3)[q] / 3
        for a, e in ((x0, x0 + 21), (x0 + 23, x1 - 8), (x1 - 6, x1)): p = c.box(a + 3, v + 18, e - 3, v + 42) & b; c.shade(p, -.45); c.shade(p & ~c.box(a + 4, v + 18, e - 3, v + 41), .9); c.shade(c.box(e, v + 15, e + 1, y1) & b, -.7)
        c.shade(c.box(x0, v + 14, x1, v + 16) & b, .7); c.rect(x0, v + 46, x1, v + 48, "brass", 3.2, .2); c.shade(c.box(x0, v + 48, x1, v + 50) & b, -.7); c.shade(b & (w > 20) & (w < 32), .5)
        c.rect(u, y0, u + 1, v, "brass", 3, 0); z = c.area([(u - 2, v), (u + 3, v), (u + 7, v + 8), (u - 6, v + 8)]) & b; c.put(z, "lamp", 7, 0); c.rect(u - 2, v + 8, u + 4, v + 10, "lamp", 9.5, 0)
    e = np.minimum.reduce([X - x0, x1 - X, Y - y0, y1 - Y]); n = noise(c.h, c.w, 5, 5, seed) * 4.5 + noise(c.h, c.w, 13, 13, seed + 2) * 5; z = b & (e < 1.5 + np.clip(n, 0, 9)); c.m[z] = M["hide"]; c.l[z] = 2.0 + (n[z] > 3) * .7; c.a[z] = 0
    c.shade(c.box(x0, y0, x1, y0 + 2), -1.2); c.shade(c.box(x0, y0, x0 + 1, y1), -.9)
def shade_lamp(c, x, y, on=True, drop=8, r=11):
    """顶灯：铜管、铜帽、奶白玻璃罩，灯泡从罩底露出来"""
    vbar(c, x - 1, y - drop, y, 3, 4.2); ring(c, x + .5, y - drop, 11, 3, "brass", 4.6); ring(c, x + .5, y - 1, 9, 4, "brass", 5)
    b = c.blob([(x - 3, y + 2), (x + 4, y + 2), (x + r * .75, y + 7), (x + r + 1, y + 15, 1), (x - r, y + 15, 1), (x - r * .7, y + 7)])
    if on: c.put(b, "lamp", 8.2 + np.round(np.clip((c.Y - y) / 6, 0, 2)) * .9, 0); c.shade(b & (np.abs(c.X - x - .5) > r * .72), -1.2); c.put(c.disc(x + .5, y + 16, 5, 3.6) & (c.Y > y + 14), "lamp", 11, 0); hbar(c, x - r, x + r + 1, y + 14, 2, 6.4)
    else: c.round(b, "bone", 3.4, 4, .8); c.line([(x - 4, y + 5), (x - 2, y + 9), (x - 5, y + 13)], "iron", .6); hbar(c, x - r, x + r + 1, y + 14, 2, 3.4)
def lattice(c, x0, y0, y1, n, s, bands, l=4.0):
    """伸缩栅门：立着的铜条，中间两道剪刀撑，交叉的地方一颗铆钉"""
    for a, b in bands:
        for i in range(n):
            X = x0 + i * s
            for u, v in (((X + 1, a), (X + s + 1, b)), ((X + s + 1, a), (X + 1, b))): q = c.path([u, v], 2); c.put(q, "brass", l - .7); c.ny[q] = -.4
        for i in range(n): c.rect(x0 + i * s + s // 2, (a + b) // 2 - 1, x0 + i * s + s // 2 + 3, (a + b) // 2 + 2, "brass", l + 1.6)
    for i in range(n + 1): vbar(c, x0 + i * s, y0, y1, 3, l); [c.rect(x0 + i * s, v - 1, x0 + i * s + 3, v + 2, "brass", l + 1.8) for q in bands for v in q]
def shadow(c, mask, dx, dy, d=-1.1, only=None):
    """人挡住灯，影子落在后墙上"""
    b = np.roll(np.roll(mask, dy, 0), dx, 1); b[:max(0, dy)] = False; b[:, :max(0, dx)] = False
    if dx < 0: b[:, dx:] = False
    c.shade(b & ~mask, d, only)
