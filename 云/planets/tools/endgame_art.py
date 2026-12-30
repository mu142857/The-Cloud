#!/usr/bin/env python3
"""豆子的残局：碎罐子磨的棋子、刻在旧瓦上的棋盘。出 art/endgame/{pieces,board}.png。
用「AI Oscar」的 venv 跑：
  "$HOME/Desktop/程序programs/AI Oscar/.venv/bin/python" tools/endgame_art.py

光从左上来。棋子一个个磨出来，圆得不一样，留着原来罐子的釉和崩口；字是刻的，右下的槽沿接光。
"""
import math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path.home() / "Desktop/程序programs/AI Oscar"))
from oscarkit.palette import from_lch
from oscarkit.light import smooth_noise

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "art/endgame"
FONT = ImageFont.truetype(str(ROOT / "fonts/PixelFont_ui.ttf"), 14)
S, SPACE, EDGE = 30, 34, 18          # 棋子格、格距、边到第一条线（endgame.gd 里也有）
KINDS = "兵车炮马象帅"               # 图里的顺序，后面还有两格：影子、圈
# 每种子的陶色（明、彩、色相）和釉色。只有帅是整颗上釉的，因为它不能吃
CLAY = {"兵": (.60, .085, 48), "车": (.55, .095, 36), "炮": (.63, .080, 62), "马": (.57, .075, 50),
        "象": (.64, .062, 72), "帅": (.56, .075, 215)}
GLAZE = {"兵": None, "车": (.50, .055, 200), "炮": (.70, .055, 88), "马": (.47, .050, 20), "象": (.52, .055, 160), "帅": (.66, .060, 205)}


def put(a, y, x, L, C, h):
    a[y, x, :3] = from_lch(L, C, h)[:3]
    a[y, x, 3] = 255


def glyph(ch):
    im = Image.new("1", (20, 20))
    ImageDraw.Draw(im).text((2, 2), ch, fill=1, font=FONT)
    m = np.array(im)
    ys, xs = np.nonzero(m)
    return m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def piece(ch, seed):
    rng = np.random.default_rng(seed)
    a = np.zeros((S, S, 4), np.uint8)
    L0, C0, h0 = CLAY[ch]
    cx, cy, r = 14.5, 13.2, 12.2
    ph = rng.uniform(0, 6.28, 3)

    def radius(t):          # 手磨的圆：几处略扁
        return r + .45 * math.sin(2 * t + ph[0]) + .35 * math.sin(3 * t + ph[1])
    top = np.zeros((S, S), bool)
    for y in range(S):
        for x in range(S):
            d, t = math.hypot(x - cx, y - cy), math.atan2(y - cy, x - cx)
            top[y, x] = d <= radius(t)
    # 崩口：沿边咬掉一小块，露出里头没上釉的生坯
    ct = {"兵": 2.2, "车": -.5, "炮": 3.6, "马": .5, "象": 1.3, "帅": -2.4}[ch]
    bx, by = cx + (r + 1.2) * math.cos(ct), cy + (r + 1.2) * math.sin(ct)
    chip = np.array([[top[y, x] and math.hypot(x - bx, y - by) < 3.6 for x in range(S)] for y in range(S)])
    bite = np.array([[top[y, x] and math.hypot(x - bx, y - by) < 1.9 for x in range(S)] for y in range(S)])
    top &= ~bite
    body = top.copy()       # 厚度 3 格
    for k in (1, 2, 3):
        body[k:] |= top[:-k]
    n = smooth_noise(S, S, 7, 5, seed=seed)
    band = rng.uniform(-.5, .5)
    for y, x in zip(*np.nonzero(body)):
        if not top[y, x]:    # 侧壁：左边接光，往右往下沉
            k = round((x - cx) / r * 1.6 + (0 if top[y - 1, x] else .8))
            put(a, y, x, L0 - .17 - .035 * k, C0 * .85, h0 - 8)
            continue
        u, v = (x - cx) / r, (y - cy) / r
        lit = -(u * .62 + v * .78)                          # 左上亮
        k = round(lit * 1.7 + n[y, x] * .55)
        L, C, h = L0 + .036 * k, C0 * (1 - .04 * k), h0 + 4 * k
        d = math.hypot(x - cx, y - cy)
        g = GLAZE[ch]
        if g and not chip[y, x]:                            # 原来罐子上的釉带：一道弧，边是淌下来的
            s = (u * .5 + v) if ch != "帅" else -9
            if s < -.52 + band * .1 + n[y, x] * .10:
                L, C, h = g[0] + .036 * k, g[1], g[2]
        if chip[y, x]:
            L, C, h = L0 - .10 + .03 * (x + y < bx + by), .06, 46
        elif d > radius(math.atan2(y - cy, x - cx)) - 1.2:  # 磨圆的沿：朝光的亮，背光的暗
            L += .075 if lit > .45 else (-.045 if lit < -.35 else .0)
        put(a, y, x, L, C, h)
    # 刻字：槽里暗，右下的槽沿接光，左上的沿落影
    g = glyph("車" if ch == "车" else ch)
    gy, gx = round(cy - g.shape[0] / 2 + .3), round(cx - g.shape[1] / 2 + .3)
    cut = np.zeros((S, S), bool)
    cut[gy:gy + g.shape[0], gx:gx + g.shape[1]] = g
    for y, x in zip(*np.nonzero(np.roll(np.roll(cut, 1, 0), 1, 1) & ~cut & top)):
        c = a[y, x, :3].astype(float)
        a[y, x, :3] = np.clip(c + (255 - c) * .20, 0, 255)
    for y, x in zip(*np.nonzero(cut)):
        put(a, y, x, .245 + .02 * (n[y, x] > .2), .045, 28 if ch != "帅" else 255)
    return a


def shadow():
    """棋子压在瓦上的影子，往右下偏。单独一格，拿起来的时候影子留在原地。"""
    a = np.zeros((S, S, 4), np.uint8)
    for y in range(S):
        for x in range(S):
            if math.hypot(x - 16.2, (y - 17) * 1.08) < 12.4:
                a[y, x] = (*from_lch(.17, .03, 30)[:3], 120)
    return a


def ring():
    """能吃的那颗外面套一圈亮边，左上亮、右下深。"""
    a = np.zeros((S, S, 4), np.uint8)
    for y in range(S):
        for x in range(S):
            if 12.9 <= math.hypot(x - 14.5, y - 14.7) < 14.5:
                put(a, y, x, .86 if x + y < 30 else .74, .115, 84 if x + y < 30 else 70)
    return a


def board():
    W = EDGE * 2 + SPACE * 4 + 1
    H = W + 5                                               # 底下露 5 格厚度
    a = np.zeros((H, W, 4), np.uint8)
    rng = np.random.default_rng(7)

    def wob(n, amp, seed):
        q = np.random.default_rng(seed)
        t = np.arange(n)
        return sum(amp / (i + 1) * np.sin(t * q.uniform(.02, .055) * (i + 1) + q.uniform(0, 6.3)) for i in range(3))
    l, rr, t, b = (np.round(1.6 + wob(W, 1.0, s)) for s in (1, 2, 3, 4))
    face = np.zeros((H, W), bool)
    for y in range(W):
        for x in range(W):
            face[y, x] = l[y] <= x <= W - 1 - rr[y] and t[x] <= y <= W - 1 - b[x]
    corners = [(0, 0, 5), (W - 1, 0, 9), (0, W - 1, 8), (W - 1, W - 1, 6)]
    for y in range(W):                                      # 四角磕圆，大小不一
        for x in range(W):
            for qx, qy, c in corners:
                if abs(x - qx) + abs(y - qy) < c + 1.4 * math.sin((x - y) * .9 + c):
                    face[y, x] = False
    body = face.copy()
    for k in range(1, 6):
        body[k:] |= face[:-k]
    big = smooth_noise(H, W, 46, 30, seed=5)                # 烧得深浅不匀
    mid = smooth_noise(H, W, 13, 7, seed=6)                 # 泥里的团
    fine = smooth_noise(H, W, 3, 2, seed=8)
    L = np.zeros((H, W)); C = np.full((H, W), .042); h = np.full((H, W), 48.)
    for y in range(H):
        for x in range(W):
            if not body[y, x]:
                continue
            if not face[y, x]:
                up = next(k for k in range(1, 6) if face[y - k, x])
                L[y, x] = .27 - .022 * up + .02 * (mid[y, x] > .35)
                h[y, x] = 34
                continue
            k = round((W - x - y) / W * 1.5 + big[y, x] * 1.1)
            L[y, x] = .405 + .024 * k + .018 * (mid[y, x] > .62) - .018 * (mid[y, x] < -.66) + .02 * (fine[y, x] > 1.25)
            h[y, x] = 46 + 5 * k
            if not face[max(y - 1, 0), x] or y == 0 or not face[y, x - 1]:
                L[y, x] += .075
            elif not face[y + 1, x] or x + 1 >= W or not face[y, x + 1]:
                L[y, x] -= .05
    # 刻线：手画的，整条连续，微微歪；槽里暗，下沿接光
    line = np.zeros((H, W), bool)
    for i in range(5):
        p = EDGE + i * SPACE
        w1, w2 = (np.round(wob(W, .42, 20 + i * 2 + q)).astype(int) for q in (0, 1))
        for s in range(EDGE, W - EDGE):
            for q, w in ((0, w1), (1, w2)):
                c = p + int(np.clip(w[s], -1, 1))
                prev = p + int(np.clip(w[max(s - 1, EDGE)], -1, 1))
                for z in {c, prev}:
                    line[(z, s) if q == 0 else (s, z)] = True
    for y, x in zip(*np.nonzero(line)):
        L[y, x] = .285 + .014 * (big[y, x] > 0)
        C[y, x] = .036; h[y, x] = 30
        if not line[y + 1, x]:
            L[y + 1, x] += .04
    # 一条烧裂的缝，从右上角往里走，末端变细消失；一块熏黑
    x, y = W - 9.0, 5.0
    for s in range(30):
        iy, ix = int(y), int(x)
        if face[iy, ix]:
            L[iy, ix] = .27 + .004 * s
            if not line[iy + 1, ix]:
                L[iy + 1, ix] += .03
        x -= .35 + .5 * math.sin(s * .5) ** 2; y += .8
    for yy in range(W):
        for xx in range(W):
            d = math.hypot((xx - 22) / 30, (yy - W + 14) / 17) + mid[yy, xx] * .16
            if face[yy, xx] and d < 1:
                L[yy, xx] -= .022 * (1 + (d < .6))
    for yy, xx in zip(*np.nonzero(body)):
        put(a, yy, xx, L[yy, xx], C[yy, xx], h[yy, xx])
    return a


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    sheet = np.concatenate([piece(c, 11 + i) for i, c in enumerate(KINDS)] + [shadow(), ring()], 1)
    Image.fromarray(sheet).save(OUT / "pieces.png")
    Image.fromarray(board()).save(OUT / "board.png")
    print("棋子", sheet.shape, "棋盘", board().shape)


if __name__ == "__main__":
    main()
