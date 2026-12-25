#!/usr/bin/env python3
"""吊篮没水时多画的两样：陶管口的水垢和干掉的水草、罐子上退下去的水印。python3 -B tools/lift_dry.py → 云/art/sand_town/凉沟/吊篮/干.png，再抄一份进 art/newlook/lianggou/吊篮/（lianggou_make.py 重出时也会抄）
上头一排：左边 41×66 罐渍（和 罐 那一格对齐），右边 14×20 管垢。
下头一排：空罐子翘起来 7 格，一格 56×66（一格 8 度，第 0 格就是原来的罐子加罐渍）；最右边 60×84 是陶管上的湿印（叶子挡住的地方没画，所以镇子的图重出以后要再跑一遍）。摆在哪写在 data/lift.json 的 dry。"""
import json
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parents[1]; BOX = ROOT.parent / "云/art/sand_town/凉沟/吊篮"; GAME = ROOT / "art/newlook/lianggou/吊篮"
part = json.loads((BOX / "件.json").read_text())["parts"]["罐"]["cell"]; x, y, w, h = part
jar = np.array(Image.open(BOX / "图.png").convert("RGBA"))[y:y + h, x:x + w].astype(int)
out = np.zeros((h, w + 14, 4), np.uint8); solid = jar[..., 3] > 0
top, end = 26, 57                                                    # 罐身从肩到底
def ring(px, base): return base + round(3 * (1 - ((px - 20) / 17) ** 2))      # 水印跟着罐肚子弯
for px in range(4, w - 3):
    for q, k in ((36, 1.0), (41, .55), (45, .8)):                    # 一次比一次退得低
        py = ring(px, q)
        if (px * 7 + q) % 23 in (0, 1, 2) and q != 36: continue      # 磨掉的缺口，只有一两处
        for d, m in ((0, k), (1, k * .4)):
            if py + d < h and solid[py + d, px] and solid[py + d, max(px - 2, 0)] and solid[py + d, min(px + 2, w - 1)]:
                c = jar[py + d, px, :3]; out[py + d, px] = (*(c + (np.array([226, 190, 150]) - c) * .42 * m).round().astype(int), 255)
crust, pale, weed, dark = (214, 184, 146), (238, 216, 182), (178, 148, 92), (128, 98, 62)
def put(a, b, c): out[b, w + a] = (*c, 255)
for a, b in ((2, 1), (3, 2), (4, 3), (5, 3), (6, 3), (7, 2), (8, 1)): put(a, b, crust)
for a, b in ((3, 1), (4, 2), (5, 2), (6, 2)): put(a, b, pale)
for a, b, n, bend in ((3, 3, 8, 5), (5, 4, 13, 7), (7, 3, 6, 4)):      # 三缕干水草，一格挨一格垂下来，拐弯处补一格
    for i in range(n):
        dx = -(i > bend); put(a + dx, b + i, weed if i < n - 2 else dark)
        if i == bend + 1: put(a, b + i, weed)

# ================================================================ 空罐子翘起来（7 格，一格 8 度）+ 管子上的湿印
import math, sys
from scipy.ndimage import binary_opening
sys.path.insert(0, str(ROOT.parent / "云/tools/sand_town/凉沟/吊篮"))
import 画 as H
TW, TH, TN = 56, 66, 7                                               # 左上角对着罐口中点 (-28,-24)
PIV, LONG = 7., 32.                                                  # 提梁挂在脖子两边，罐子绕这儿翻
KT, KW = [0, .06, .14, .22, .42, .62, .85, 1.], [7, 7.5, 6.2, 9.5, 14.2, 14, 9.6, 6.5]
wide = lambda t: np.interp(t, KT, KW)
def tipped(i):
    """第 i 格。罐口往左倒 th，又朝镜头翻过来 ph：一圈一圈从罐底画到罐口，近的盖住远的。"""
    P = H.Pad(-28, -24, TW, TH); th, ph = math.radians(8 * i), math.radians([0, 13, 26, 37, 47, 55, 60][i]); c, s, cp, sp = math.cos(th), math.sin(th), math.cos(ph), math.sin(ph)
    X, Y = P.X, P.Y - PIV; lx, ly = X * c - Y * s, X * s + Y * c
    base = lambda t: (t * LONG - PIV) * cp                              # 这一圈的圆心在罐轴上哪儿
    T = np.full(X.shape, -1.); CA = np.zeros(X.shape); SA = np.zeros(X.shape)
    for t in np.linspace(1, 0, 129):
        w = wide(t); e = max(w * sp, .5); q = (lx / w) ** 2 + ((ly - base(t)) / e) ** 2; m = q <= 1
        T[m] = t; CA[m] = (lx / w)[m]; SA[m] = np.clip((ly - base(t)) / e, -1, 1)[m]
    body = binary_opening(T >= 0, np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])); body = binary_opening(body, np.ones((2, 2)))      # 边上单个的碎格去掉
    dw = (wide(np.clip(T + .03, 0, 1)) - wide(np.clip(T - .03, 0, 1))) / (.06 * LONG); n = np.sqrt(1 + dw * dw)
    sa = np.sqrt(np.clip(1 - CA ** 2, 0, 1)); nx, na, nz = CA / n, -dw / n, sa / n      # 横、顺着罐轴、朝镜头
    na, nz = na * cp + nz * sp, nz * cp - na * sp
    wx, wy = nx * c + na * s, -nx * s + na * c                          # 转回画面里：右、下
    mx, my = lx + 50, T * LONG + 50
    v = .35 - .19 * wx - .13 * wy + .17 * H.sm(.55, 1, -wx) * (np.abs(CA) > .7) + (H.N(mx, my, 9, 6, 61) - .5) * .16 - .07 * H.sm(.8, 1, T)
    P.tone(body, np.clip(v, .03, .86), H.CLAY)
    for q, k in ((12, 1.), (17, .55), (21, .8)):                       # 退下去的水印，和不翘的时候同一圈
        m = body & (np.abs(T * LONG - q) < .62 + .12 * sp) & (H.N(mx, my * 0 + q, 5, 3, 7) > .2)
        P.a[m, :3] = (P.a[m, :3] + (np.array([226, 190, 150]) - P.a[m, :3]) * (.42 - .16 * sp) * k).round().astype(np.uint8)
    def out(t, a):                                                    # 罐面上一点 → 画面
        w = wide(t); u, z = w * math.cos(a), base(t) + w * math.sin(a) * sp; return (u * c + z * s, PIV - u * s + z * c)
    tt = np.clip(T, 0, 1) * LONG
    def cord(F, c_, fat=.62):                                          # 罐面上 F = 0 的那条线，粗一像素，不断
        g = np.hypot(*np.gradient(np.where(body, F, 0.))); P.put(body & (np.abs(F) < fat * np.clip(g, .55, 2.2)), c_)
    for sd in (1, -1):                                                # 绳络：两边各两股，从肩上斜着兜到底
        for a, b in ((9, -3), (3.4, 5)):
            q = np.clip((tt - 6) / 22, 0, 1); F = lx - sd * (a * (1 - q) + b * q + 5.2 * np.sin(q * math.pi) * (1 if a > 5 else .2)); F = np.where((tt > 5) & (tt < 30), F, 9.); cord(F, H.ROPE[6 if sd < 0 else 4])
    cord(tt - 6, H.ROPE[5], .9)
    P.a[body & (np.abs(tt - 6) < 1.2) & (wx < -.1) & (P.a[..., :3] == H.ROPE[5]).all(2), :3] = H.ROPE[7]
    for sd in (-1, 1):                                                # 提梁不跟着翻：挂在脖子两边，翻过来的罐口挡在它前头
        ax, ay = out(6 / LONG, math.pi if sd < 0 else 0); P.line([(ax, ay), (sd * 8, -4), (sd * 2, -11), (0, -13)], H.ROPE[7 if sd < 0 else 4])
    r1, r0 = 8., 6.; e1, e0 = r1 * sp, r0 * sp; o = base(0)              # 罐口
    lip = (lx / r1) ** 2 + ((ly - o) / max(e1, 1.2)) ** 2 <= 1; hole = (lx / r0) ** 2 + ((ly - o) / max(e0, .6)) ** 2 <= 1
    P.tone(lip, np.clip(.66 - .20 * wx - .22 * (ly - o) / max(e1, 1.2), .3, .92), H.CLAY)
    hx, hy = lx / r0, (ly - o) / max(e0, .6)                             # 罐里：朝光的那面里壁亮一点，越深越暗
    P.tone(hole, np.clip(.17 + .13 * hx + .10 * hy, .03, .34), H.CLAY)
    if sp > .55:                                                      # 干的罐底：一摊发白的水垢，裂了一道
        mid = o + 7.4 * (1.9 - sp) * .55 - 1.2; fx, fy = lx / 4.6, (ly - mid) / (3.6 * sp); f = hole & (fx ** 2 + fy ** 2 <= 1); P.tone(f, np.clip(.60 - .16 * fx - .16 * fy, .36, .78), H.CLOTH)
        if i > 3: cord(np.where(f, ly - mid - .35 * lx, 9.), H.CLAY[3], .5)
    if sp < .75:                                                      # 塞子：罐底转到后头去就看不见了
        q = (np.abs(lx) < 2.6) & (ly > base(1) - 1) & (ly < base(1) + 4 * cp) & ~body; P.tone(q, np.where(lx < -1, .6, .34), H.NEW)
    g = (np.abs(P.X) < 2.2) & (P.Y >= -21) & (P.Y < -10); P.tone(g, .30 + .22 * (P.X < -1), H.WOOD); P.put(np.hypot(P.X, P.Y + 19) < 1.3, H.ROPE[9]); d = np.hypot(P.X, P.Y + 11); P.tone((d < 3) & (d > 1.5), np.where(P.Y < -11, .8, .4), H.ROPE)
    return P.a

first = np.zeros((TH, TW, 4), np.uint8); first[:, 8:8 + w] = jar.astype(np.uint8); m = out[:, :w, 3] > 0; first[:, 8:8 + w][m] = out[:, :w][m]
tips = np.concatenate([first] + [tipped(i) for i in range(1, TN)], 1)

# 湿印：从崖上的洞口顺着管子往下，越往口子越细，水是从上头来的。叶子挡住的地方不画
di_ = np.array(Image.open(ROOT / "art/newlook/areas/sand_lg_di/main.png").convert("RGBA")).astype(int)
WX, WY, WW, WH = 2700, 2092, 60, 84
up, low = H.spout_up(), H.spout(); seen_up = np.zeros((WH, WW), bool)
bg = di_[WY - 2080:WY - 2080 + WH, WX - 1000:WX - 1000 + WW]; bg = np.pad(bg, ((0, WH - bg.shape[0]), (0, WW - bg.shape[1]), (0, 0)))
seen_up = (up.a[..., 3] > 0) & (np.abs(bg[..., :3] - up.a[..., :3].astype(int)).max(2) < 14); seen_up |= (up.a[..., 3] > 0) & (np.arange(WX, WX + WW)[None] >= 2760)
base = np.where((low.a[..., 3] > 0)[..., None], low.a, up.a).astype(int); vis = (low.a[..., 3] > 0) | seen_up
P = H.Pad(WX, WY, WW, WH); path = [(2753, 2108), (2753, 2122), (2753.6, 2136), (2753.4, 2142), (2742, 2152.6), (2730.4, 2163)]
dist = np.full((WH, WW), 99.); along = np.zeros((WH, WW)); run = 0.; whole = sum(math.dist(a, b) for a, b in zip(path, path[1:]))
for (xa, ya), (xb, yb) in zip(path, path[1:]):
    l = math.dist((xa, ya), (xb, yb)); u = np.clip(((P.X - xa) * (xb - xa) + (P.Y - ya) * (yb - ya)) / l ** 2, 0, 1); d = np.hypot(P.X - xa - u * (xb - xa), P.Y - ya - u * (yb - ya)); m = d < dist; dist[m] = d[m]; along[m] = (run + u * l)[m] / whole; run += l
fat = 2.9 - 1.3 * along + (H.N(P.X, P.Y, 4, 5, 33) - .5) * 1.2
wet = vis & (dist < fat); ring_ = vis & (P.Y < 2114) & (np.hypot((P.X - 2752) / 9, (P.Y - 2107) / 7.5) < 1.1 + .3 * (H.N(P.X, P.Y, 3, 4, 35) - .5)) & (P.Y > 2106)
sheet = np.zeros((WH, WW, 4), np.uint8)
def soak(m, k, tint): sheet[m, :3] = np.clip(base[m, :3] * k + np.array(tint), 0, 255).round().astype(np.uint8); sheet[m, 3] = 255
soak(ring_ & ~wet, .74, (0, 5, 5)); soak(wet, .60, (0, 9, 10))
shine = wet & (dist < .75) & (H.N(P.X, P.Y, 3, 9, 36) > .2); soak(shine, .72, (14, 26, 28))      # 湿的地方反一点天光
algae = wet & (np.abs(dist - fat + .5) < .6) & (H.N(P.X, P.Y, 4, 5, 37) > .66 - .1 * (P.Y < 2122)); sheet[algae, :3] = H.LEAF[4]

all_ = np.zeros((h + max(TH, WH), max(w + 14, TW * TN + WW), 4), np.uint8); all_[:h, :w + 14] = out; all_[h:h + TH, :TW * TN] = tips; all_[h:h + WH, TW * TN:TW * TN + WW] = sheet; out = all_

for d in (BOX, GAME): Image.fromarray(out).save(d / "干.png")
print("干.png", out.shape[1], out.shape[0])
