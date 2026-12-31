"""账房里头：到顶的账本架、搭在横杆上的长梯、两张高脚桌各点一盏灯。
账本一本一本画：一套几卷同高同色，抽走一本就空一格，旁边那本歪过去靠着；用旧了的平着摞。书脊是鼓的，皮面有竹节，布面没有。"""
import math, numpy as np
from .kit import K, M, rng
from .parts import *
SH, BAY, UP, BOARD = 21, 42, 5, 4                       # 一层多高、一间多宽、立柱多宽、搁板多厚
LEATHER = {"wine", "copper", "wood"}
def spine(t, x, y, w, h, m, l, style, r):
    """一本立着的：左边让一格暗缝，亮带偏左，右边沉下去；头上两角是圆的"""
    x, y, w, h = int(x), int(y), int(w), int(h); u = (np.arange(w) + .5) / w; hide = m in LEATHER
    v = np.select([u < .14, u < .42, u < .68, u < .88], [.1, 1.0 if hide else .6, .1, -.7 if hide else -.4], -1.5) if w > 3 else np.array([.6, 0, -1.3])[:w]
    q = np.tile(l + v, (h, 1)); mm = np.full((h, w), M[m], np.uint8); q[0] += .5; q[-1] -= .8
    if hide and w > 4:                                                     # 竹节：上沿亮一格、下沿暗一格
        for k in style["bands"]: j = int(h * k); q[j] += .7; q[min(h - 1, j + 1)] -= .7
        j = int(h * style["bands"][0]) + 2; e = max(j + 2, int(h * style["bands"][1]) - 1); mm[j:e, 1:w - 1] = M[style["tag"]]; q[j:e, 1:w - 1] = style["tl"] + v[1:w - 1] * .5
        if r.random() < .5: q[-3:, 1] += .9                                 # 书脚磨白的那一点
        if r.random() < .3: j = r.integers(h // 2, h - 3); q[j:j + 2, w // 2:w - 1] += .6
    elif w > 4: j = int(h * .22); q[j:j + int(h * .42), w // 2] += 1.3        # 布面：一道竖着的书名
    a = np.ones((h, w), bool)
    if w > 4: a[0, 0] = a[0, -1] = False
    s = (slice(y - h, y), slice(x, x + w)); t.m[s][a] = mm[a]; t.l[s][a] = q[a]
def lean(t, x, y, w, h, m, l, dx):
    """歪过去靠着旁边那本：书脚在 x，书头往右偏 dx"""
    for j in range(h):
        o = round(dx * j / h); u = (np.arange(w) + .5) / w; s = (y - 1 - j, slice(x + o, x + o + w)); t.m[s] = M[m]; t.l[s] = l + np.select([u < .2, u < .5, u < .8], [.3, 1.1, -.2], -1.4) - (j == 0) * .8 + (j == h - 1) * .6 + (j == int(h * .75)) * .7 - (j == int(h * .75) - 1) * .6
def flat(t, x, y, n, w, r, l):
    """平着摞的几本，书口和书脊轮着朝外，各自错开一点"""
    for i in range(n):
        h = int(r.integers(3, 5)); o = int(r.integers(0, 3)); k = w - int(r.integers(0, 4)); m = str(r.choice(["wine", "copper", "stone", "wood"])); X = x + o
        if y - h < 1: return
        t.rect(X, y - h, X + k, y, m, l); t.rect(X, y - h, X + k, y - h + 1, m, l + 1.2); t.rect(X, y - 1, X + k, y, m, l - 1.3)
        if i % 2: t.rect(X + 1, y - h + 1, X + k, y - 1, "cloth", l + 1.2); t.rect(X + k * .55, y - h + 1, X + k, y - 1, "cloth", l + .3)
        else: t.rect(X + 2, y - h + 1, X + 3, y - 1, m, l + 1.4); t.rect(X + k - 2, y - h + 1, X + k, y - 1, m, l - 1)
        y -= h
def shelf(t, x0, x1, y, r):
    """一格架子。一格里只有两三套，颜色成片，不花"""
    p = x0; last = None
    while p < x1 - 2:
        k = r.random(); room_ = x1 - p; m = str(r.choice([n for n in ("wine", "copper", "wood", "copper", "stone", "cloth") if n != last])); last = m; l = {"wine": 3.5, "copper": 3.5, "wood": 3.9, "stone": 3.3, "cloth": 3.1}[m] + r.uniform(-.3, .3)
        if k < .2 and room_ > 12: w = min(room_, int(r.integers(12, 16))); flat(t, p, y, int(r.integers(2, 4)), w, r, 3.6); p += w + 1; continue
        w = int(r.integers(4, 8)); h = int(r.integers(10, 16)); n = int(r.integers(2, 5)); gap = int(r.integers(1, n)) if n > 2 and r.random() < .5 else -1
        st = {"bands": [(.16, .44, .68, .86), (.2, .5, .82), (.12, .36, .6, .84)][int(r.integers(3))], "tag": "copper" if m == "wine" else "wine" if m == "copper" else "wood", "tl": 4.4 if m == "wine" else 2.9}
        for i in range(n):
            if p + w > x1: break
            if i == gap:
                if p + w * 2 + 4 <= x1: lean(t, p, y, min(w, 5), h - 1, m, l, 4); p += min(w, 5) + 4                                   # 抽走一本，这本倒过去
                else: p += w
                continue
            spine(t, p, y, w, h - (i == n - 1 and r.random() < .3), m, l + r.uniform(-.22, .22), st, r); p += w
        if r.random() < .35: p += int(r.integers(2, 5))
def desk(t, q, y1, d):
    """高脚账桌：桌沿一道厚木、两只抽屉、一块镶板，桌脚收进去"""
    y = y1 - 37; a = t.box(q - 14, y + 5, q + 14, y1 - 2); r = rng(q, 7)
    t.put(a, "wood", 3.4); t.shade(a & (xx < q - 12), 1.6); t.shade(a & (xx >= q + 11), -1.3)
    for k in range(5): X = q - 11 + k * 5 + int(r.integers(0, 2)); t.shade(a & (np.abs(xx - X - np.round(np.sin(yy * .16 + k))) < .5), -.5)
    for x0, x1 in ((q - 11, q - 1), (q + 1, q + 11)): t.rect(x0, y + 7, x1, y + 14, "wood", 4.1); t.rect(x0, y + 7, x1, y + 8, "wood", 5.4); t.rect(x0, y + 13, x1, y + 14, "wood", 1.6); t.rect(x1 - 1, y + 8, x1, y + 14, "wood", 2.2); t.rect((x0 + x1) / 2 - 1, y + 10, (x0 + x1) / 2 + 1, y + 11, "gold", 6)
    t.rect(q - 11, y + 17, q + 11, y1 - 6, "wood", 2.5); t.rect(q - 11, y + 17, q + 11, y + 18, "wood", 1.2); t.rect(q - 11, y + 17, q - 10, y1 - 6, "wood", 1.4); t.rect(q - 11, y1 - 7, q + 11, y1 - 6, "wood", 4.6); t.rect(q + 10, y + 18, q + 11, y1 - 6, "wood", 4.2); t.shade(t.area([(q - 9, y1 - 8), (q - 4, y1 - 8), (q + 4, y + 18), (q - 1, y + 18)]), .7)
    t.rect(q - 15, y1 - 3, q + 15, y1, "wood", 3); t.rect(q - 15, y1 - 3, q + 15, y1 - 2, "wood", 5)
    t.rect(q - 17, y, q + 17, y + 4, "wood", 5); t.rect(q - 17, y, q + 17, y + 1, "wood", 8); t.rect(q - 17, y + 3, q + 17, y + 4, "wood", 3.2); t.rect(q - 14, y + 4, q + 14, y + 6, "wood", 1.4); t.shade(t.box(q + d * 7 - 11, y, q + d * 7 + 12, y + 3), 1)
    # 摊开的一本：两页中间凹下去，书皮露一条边；另一头摞着两本
    b = q - d * 5; t.rect(b - 7, y - 1, b + 8, y, "wine", 4); t.rect(b - 6, y - 3, b, y - 1, "cloth", 8.4); t.rect(b + 1, y - 3, b + 7, y - 1, "cloth", 7.4); t.rect(b - 5, y - 4, b - 1, y - 3, "cloth", 9); t.rect(b + 2, y - 4, b + 6, y - 3, "cloth", 8)
    x = q + d * 7; t.rect(x - 3, y - 2, x + 4, y, "gold", 5); t.rect(x - 3, y - 2, x + 4, y - 1, "gold", 7.4); t.rect(x, y - 12, x + 1, y - 2, "gold", 7)
    t.poly([(x - 8, y - 12), (x + 8, y - 12), (x + 4, y - 18), (x - 4, y - 18)], "stone", 5.4); t.poly([(x - 8, y - 12), (x - 3, y - 12), (x - 2, y - 18), (x - 4, y - 18)], "stone", 7); t.rect(x - 7, y - 12, x + 8, y - 10, "amber", 11)
def ladder_(t, x, y0, y1):
    """长梯：两根梃每六行往左一格，整架梯子都在同一格窗里，不从窗棂后面穿，从地上一直到横杆，不断；横档接在两根梃之间"""
    at = lambda y: x - (y1 - 1 - y) // 6
    for y in range(y0, y1):
        a = at(y)
        for o, l in ((0, 6.4), (1, 4.2), (10, 5.2), (11, 3)): t.m[y, a + o] = M["gold"]; t.l[y, a + o] = l
    for y in range(y1 - 8, y0 + 4, -9): a = at(y); t.rect(a + 2, y, a + 10, y + 1, "gold", 6); t.rect(a + 2, y + 1, a + 10, y + 2, "gold", 3)
def ledgers(c, a, x0, x1, y0, y1, seed=5):
    from .scenes import crowd
    r = rng(seed, 3); t = K(c.w, c.h); base = y1 - 34; t.rect(x0, y0, x1, y1, "wood", 1.3); n = -(-(x1 - x0) // BAY); o = x0 - (n * BAY + UP - (x1 - x0)) // 2
    for i in range(n):
        x = o + i * BAY + UP; e = x + BAY - UP
        for y in range(base, y0 - SH, -SH):
            shelf(t, x + 1, e, y, r)
            b = t.box(x, y - SH + BOARD, e, y); t.shade(b & (yy < y - SH + BOARD + 2), -1.2); t.shade(b & (yy < y - SH + BOARD + 4), -.6); t.shade(b & (xx < x + 2), -.8)       # 上头那块板、左边那根立柱落下来的影子
            t.rect(x, y, e, y + BOARD, "wood", 4.3); t.rect(x, y, e, y + 1, "wood", 5.8); t.rect(x, y + BOARD - 1, e, y + BOARD, "wood", 2)
        # 底下一排矮柜门
        t.rect(x, base + BOARD, e, y1, "wood", 2.9); t.rect(x, base + BOARD, e, base + BOARD + 2, "wood", 1.2); m = (x + e) // 2
        for p, q in ((x + 2, m - 1), (m + 1, e - 2)): t.rect(p, base + 8, q, y1 - 5, "wood", 3.5); t.rect(p, base + 8, q, base + 9, "wood", 4.6); t.rect(p, base + 8, p + 1, y1 - 5, "wood", 4.4); t.rect(q - 1, base + 9, q, y1 - 5, "wood", 2); t.rect(p + 3, base + 11, q - 3, y1 - 8, "wood", 2.8); t.rect(p + 3, y1 - 9, q - 3, y1 - 8, "wood", 4.2)
        t.rect(m - 3, base + 18, m - 2, base + 20, "gold", 6); t.rect(m + 2, base + 18, m + 3, base + 20, "gold", 6)
    for i in range(n + 1): x = o + i * BAY; t.rect(x, y0, x + UP, y1, "wood", 4.2); t.rect(x, y0, x + 1, y1, "wood", 6); t.rect(x + 2, y0, x + 3, y1, "wood", 3.2); t.rect(x + UP - 1, y0, x + UP, y1, "wood", 2)
    A = t.box(x0, y0, x1, y1)
    for x in (x0 + 58, x0 + 142):                                            # 桌上的灯把它周围的书脊照亮
        for R, d in ((62, .8), (44, .9), (27, 1.0)): t.shade(A & (np.hypot((cells(xx, x0, 17) - x) / R, (cells(np.minimum(yy, base - 1), y1 - 34, SH) - (y1 - 44)) / (R * 1.05)) < 1), d, 0, .12)
    t.shade(A & (yy >= base + BOARD), -.9)
    k = np.clip((y1 - 50 - yy) / (y1 - y0), 0, 1); t.l -= np.floor(k * 5) / 5 * 2.0
    y = base - SH * 4 + 1; t.rect(x0, y, x1, y + 2, "gold", 3.8); t.rect(x0, y, x1, y + 1, "gold", 5.4); ladder_(t, int(x0) + 91, y - 5, int(y1))
    cx = (x0 + x1) / 2
    for x, who in ((x0 + 48, None), (x0 + 152, "鹭")): d = 1 if x < cx else -1; who and crowd(t, [(who, x, y1 - 4, 0, d, "r" if d > 0 else "l", .7)]); desk(t, int(x + d * 20), int(y1), d)
    t.m[~a] = 0; c.over(t)
