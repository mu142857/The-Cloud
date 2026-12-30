#!/usr/bin/env python3
"""晒场西头那台旧折跃机（奥斯卡穿越机 ZPB-r9015，加盟店，折跃商人自己修）。
python3 -B tools/warp/make.py          出图到 art/newlook/warp/，尺寸和位置写进 data/warp.json 的「图」
python3 -B tools/warp/make.py --看 目录  另出 4 倍、8 倍、早午晚整屏（town_map.py 拼的底）
画布 92×112，左上角在镇坐标 (947, -94)，第 104 行是晒场的地面。漆、铜、青绿和折跃站接收机、出发口是一家的；亮边和台面、木杆同一个太阳（右上）。
接头：机头坐在两根柱子上，柱子站在底座上，底座埋进地里两行、沙堆压着它的边；管子上头插在机头左边的红阀里，下头进底座上的铜箍；绳子从机头右边的吊环绕到染布架伸出来的那截横杆上。"""
import json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image
R = Path(__file__).resolve().parents[2]; OUT = R / "art/newlook/warp"; W, H, AX, AY, G = 92, 112, 947, -94, 104
C = 38                                                         # 门洞正中，镇坐标 985
hx = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
P = {k: [hx(c) for c in v.split()] for k, v in dict(
    漆="2b2d28 384037 455146 566452 6c7a60 8a8f70 ada583 dcc79d", 铜="4a2f22 654029 845733 a67440 c5934f dfb56c f5d99a fff0c8",
    锈="4a2a22 63382a 7d4a34 985f42 b57a55 d09a70 e8bd90 f8dcb0", 胶="241f22 2f292b 3d3636 4e4543 645853 82715f b0987c d8bd96",
    木="35231d 4a3026 5f3e2f 78503b 91664a ad825f cda67c f3d6a6", 沙="6f3f30 85503a 9c6546 b27c57 c6946b d9ae80 efcf9f fdeac6",麻="6e523c 866649 a07e5a b9976e cfb085 e2c89d f0dcb4 fff0ce",
    暗="1c2524 222e2c 293733 32423b 3e4e44 54594a 756a52 99835f", 光="0d3b3c 125553 1c7a72 2fa392 62cdb2 a5ecd0 dcfdec ffffff").items()}
rng = np.random.default_rng(9015)
N = rng.random((H, W))
def smooth(sx, sy, seed):
    r = np.random.default_rng(seed); g = r.random((H // sy + 3, W // sx + 3)); y, x = np.mgrid[0:H, 0:W]; u, v = x / sx, y / sy; i, j = u.astype(int), v.astype(int); f, e = u - i, v - j; f, e = f * f * (3 - 2 * f), e * e * (3 - 2 * e)
    return (g[j, i] * (1 - f) + g[j, i + 1] * f) * (1 - e) + (g[j + 1, i] * (1 - f) + g[j + 1, i + 1] * f) * e
class B:
    def __init__(s): s.a = np.zeros((H, W, 4), np.uint8); s.m = np.full((H, W), "", object); s.l = np.zeros((H, W), int)
    def px(s, x, y, m, l):
        if 0 <= x < W and 0 <= y < H: l = int(np.clip(l, 0, 7)); s.a[y, x] = (*P[m][l], 255); s.m[y, x] = m; s.l[y, x] = l
    def up(s, x, y, d):
        if 0 <= x < W and 0 <= y < H and s.a[y, x, 3]: s.px(x, y, s.m[y, x], s.l[y, x] + d)
    def bar(s, x0, x1, y, rows, m, wear=None):
        """横着的一条：每行一个档，右头最后一格吃到太阳"""
        for j, l in enumerate(rows):
            for x in range(x0, x1): s.px(x, y + j, m, l + (1 if x == x1 - 1 and l < 6 else 0) - (1 if x < x0 + 2 else 0) + (wear[y + j, x] if wear is not None else 0))
def opening(x, y):                                             # 门洞：圆拱，宽 31，顶在第 37 行
    dx = abs(x - C)
    return dx <= 15 and y + .5 >= 37 + 14 * (1 - math.sqrt(max(0, 1 - (dx / 15.7) ** 2)))
def body():
    b = B(); slow = smooth(9, 13, 3); flake = smooth(6, 8, 8); smooth_f = smooth(3, 3, 5); pat = np.round((smooth(13, 9, 21) - .5) * 2.6).astype(int)
    # 洞里：背板，三道竖筋，光一层层暗上去；地上反上来一点暖
    for y in range(36, G):
        for x in range(C - 15, C + 16):
            if not opening(x, y): continue
            d = abs(x - C); q = math.hypot((x - C - 3) * 1.25, (104 - y) * .62) + 5 * (slow[y, x] - .5) + (d > 11) * 7; l = 6 - (q > 5) - (q > 10) - (q > 17) - (q > 27) - (q > 40)
            if d in (5, 11): l -= 1
            if x - C in (6, -10): l += 1
            b.px(x, y, "暗", l)
    # 底座：一整块，踩得发亮，前沿缺一角
    b.bar(12, 62, 99, [6, 4], "铜"); b.bar(13, 61, 101, [3, 2, 2, 1, 1], "漆", np.minimum(pat, 0) * 0)
    for x in range(C - 15, C + 16): b.px(x, 99, "铜", 5 + (abs(x - C - 3) < 8)); b.px(x, 100, "铜", 3 + (abs(x - C) < 9))
    # 两根柱子：圆的，太阳在右上
    for x0, shade in ((16, [1, 2, 2, 3, 3, 4, 5]), (54, [2, 2, 3, 3, 4, 5, 7])):
        for y in range(33, 99):
            for i, l in enumerate(shade):
                b.px(x0 + i, y, "漆", l + (1 if slow[y, x0 + i] > .66 else -1 if slow[y, x0 + i] < .3 else 0) * (i not in (0, 6)))
    # 拱肩：柱子和拱之间补满，拱边包一道铜
    for y in range(33, 62):
        for x in range(C - 16, C + 17):
            if opening(x, y): continue
            b.px(x, y, "漆", 3 + (x > C + 6) + (y < 36) * -1 + (pat[y, x] > 0))
    for y in range(34, 99):
        for x in range(C - 16, C + 17):
            if not opening(x, y) and any(opening(x + i, y + j) for i, j in ((1, 0), (-1, 0), (0, 1))):
                b.px(x, y, "铜", 5 if x < C - 9 and y < 60 else 4 if x < C else 2 if y > 44 else 3)
    # 柱上的铜箍：绕过去，两头暗，右边亮
    for x0 in (15, 53):
        for y0 in (57, 94):
            for i in range(9):
                k = [0, 1, 1, 2, 2, 3, 3, 4, 5][i]; b.px(x0 + i, y0, "铜", k + 2); b.px(x0 + i, y0 + 1, "铜", k + 1); b.px(x0 + i, y0 + 2, "铜", max(k - 1, 0))
    # 掉漆：柱脚和箍边上成片，露出锈，上沿留一道漆的厚边
    def peel(x, y, k):
        if b.m[y, x] == "漆" and flake[y, x] * .75 + smooth_f[y, x] * .25 > k: b.px(x, y, "锈", b.l[y, x] - (b.m[y - 1, x] == "漆") + 0)
    for x0 in (16, 54):
        for y in range(48, 99):
            for i in range(0, 7): peel(x0 + i, y, .74 - max(y - 60, 0) / 210)
    # 机头：铜檐、两级收上去、铜檐、牌子、线圈
    b.bar(10, 67, 28, [6, 4, 4, 3, 1], "铜", np.where(pat < 0, -1, 0))
    for x in range(12, 65): b.up(x, 33, -2); b.up(x, 34, -1)     # 檐底下的影子
    def tier(y0, n, x0, x1, dx, l):
        for j in range(n):
            y = y0 + j; k = round(dx * (n - 1 - j) / max(n - 1, 1)); 
            for x in range(x0 + k, x1 - k): b.px(x, y, "漆", l + (j == 0) + (x > C + 10) + (1 if x == x1 - k - 1 else 0) - (x < x0 + k + 3) + (pat[y, x] > 0) - (pat[y, x] < 0))
    tier(23, 5, 13, 64, 4, 3); tier(17, 5, 18, 59, 3, 3)
    for x in range(18, 60): b.px(x, 22, "光", 1 + (x % 13 > 5))           # 两道灯缝，平时快灭了
    for x in range(22, 56): b.px(x, 16, "光", 1 + (x % 11 > 6))
    for y in range(17, 28):
        for x in range(13, 64): peel(x, y, .70)
    b.bar(19, 58, 12, [6, 4, 3, 1], "铜", np.where(pat < 0, -1, 0))
    b.bar(23, 54, 5, [5, 3, 3, 3, 3, 2, 2], "漆")
    for y in range(5, 12):
        for x in range(26, 51): b.px(x, y, "胶", 1 if y > 5 else 3)
    FONT = {"r": "000 000 110 100 100", "9": "111 101 111 001 111", "0": "111 101 101 101 111", "1": "010 110 010 010 111", "5": "111 100 111 001 111"}
    x = 29
    for ch in "r9015":
        for j, row in enumerate(FONT[ch].split()):
            for i, c in enumerate(row):
                if c == "1": b.px(x + i, 6 + j, "铜", 5)
        x += 4
    for j, (x0, x1) in enumerate(((27, 50), (29, 48), (27, 50), (29, 48))): b.bar(x0, x1, 1 + j, [[5, 1, 4, 1][j]], "铜" if j % 2 == 0 else "胶")
    for x in (14, 27, 49, 61): b.px(x, 30, "铜", 6); b.px(x + 1, 30, "铜", 5); b.px(x, 31, "铜", 2); b.px(x + 1, 31, "铜", 1)
    # 她修的：右边铜檐断过，夹一块木头，麻绳缠三道；机头左下贴一块铁皮；右柱裂了，绑两片木夹板
    for y in range(27, 34):
        for x in range(34 + (y == 27), 50 - (y == 33)): b.px(x, y, "木", [6, 4, 3, 3, 3, 2, 1][y - 27] + (x == 49) - (y in (30,) and 38 < x < 46))
    for x0 in (36, 45):
        for x in (x0, x0 + 1, x0 + 2):
            for y in range(27, 35): b.px(x, y, "麻", [6, 5, 4, 3, 3, 2, 1, 1][y - 27] - (x == x0 + 1) * 2)
    for y in range(18, 26):
        for x in range(20 + (y > 21) * -1, 29 - (y < 19)): b.px(x, y, "锈", 3 + (y == 18) * 3 + (x > 25) - (y == 25) * 2)
    for x, y in ((21, 19), (26, 20), (20, 24), (27, 24)): b.px(x, y, "锈", 6)
    for y in range(64, 88):
        for i in range(4): b.px(56 + i, y, "木", [1, 3, 3, 4][i] + (y == 64) * 3 - (y == 87) - (i == 2 and 70 < y < 77))
    for y0 in (67, 81):
        for j in (0, 1, 2):
            for i in range(9): b.px(53 + i, y0 + j, "麻", [1, 2, 3, 4, 4, 5, 5, 6, 6][i] - (j == 1) * 2 - (j == 2))
    # 沙：檐上、箍上落的一层；底座两边堆起来，压住底座的边
    for x in range(W):
        for y0, th in ((28, .52), (12, .5), (23, .62), (5, .6)):
            if b.a[y0, x, 3] and b.m[y0, x] in ("铜", "漆") and slow[(y0 * 3) % H, x] > th: b.px(x, y0, "沙", 6)
    return b
def hose(b):
    pts = [(19, 15), (14, 15), (10, 19), (8, 27), (8, 38), (9, 52), (10, 66), (10, 80), (11, 90), (13, 97)]; q = []
    for i in range(len(pts) - 1):
        p = [np.array(pts[min(max(i + k, 0), len(pts) - 1)], float) for k in (-1, 0, 1, 2)]
        for t in np.linspace(0, 1, 24, endpoint=False): q.append(.5 * (2 * p[1] + (p[2] - p[0]) * t + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * t * t + (3 * p[1] - p[0] - 3 * p[2] + p[3]) * t ** 3))
    q = np.array(q); s = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; r = 2.6
    for y in range(8, 97):
        for x in range(2, 24):
            d = np.hypot(q[:, 0] - x, q[:, 1] - y); i = int(d.argmin())
            if d[i] > r: continue
            j = min(i + 2, len(q) - 1); k = max(i - 2, 0); t = q[j] - q[k]; t /= np.hypot(*t); v = (x - q[i][0]) * -t[1] + (y - q[i][1]) * t[0]           # 往左为正
            lit = ((x - q[i][0]) * .8 - (y - q[i][1]) * .6) / r
            b.px(x, y, "胶", round(2.4 + 2.2 * lit) - (1 if s[i] % 4 < 1.4 else 0))
    # 缠过一圈布的地方
    for y in range(44, 51):
        for x in range(4, 14):
            if b.m[y, x] == "胶": b.px(x, y, "麻", b.l[y, x] + 1 - (y in (46, 49)) - (y == 50))
    # 红阀：管子上头插进来的口
    for y in range(11, 20):
        for x in range(15, 21):
            if (x - 17.5) ** 2 / 7.5 + (y - 15) ** 2 / 17 <= 1: b.a[y, x] = (*hx("8f3a2c" if x < 17 else "b8553a" if y > 13 else "dd8658"), 255); b.m[y, x] = "红"
    for i in range(7): b.px(10 + i, 97, "铜", [2, 3, 3, 4, 5, 5, 6][i]); b.px(10 + i, 98, "铜", [1, 1, 2, 2, 3, 3, 4][i])          # 下头的铜箍，坐在底座上
def lamp(b):
    """铜檐右头挑出来的一盏壁灯。返回灯罩里那几格"""
    for x, y in ((62, 33), (62, 34), (63, 35), (64, 35), (65, 35), (65, 36)): b.px(x, y, "铜", 3)
    for y, (x0, x1) in enumerate(((64, 67), (63, 68), (62, 69))): b.bar(x0, x1, 37 + y, [[6, 4, 2][y]], "铜")
    g = [(x, y) for y in range(40, 45) for x in range(63 + (y == 44), 68 - (y == 44))]
    for x, y in g: b.a[y, x] = (*hx("8b8468" if x < 65 else "b9a87f" if x < 67 else "e6cf9c"), 255); b.m[y, x] = "玻"
    b.bar(64, 67, 45, [3], "铜"); return g
def rope(b):
    """拴在染布架横杆头上：从机头右边的吊环垂过去。整根是连着的一条"""
    for x, y in ((57, 11), (58, 10), (59, 10), (60, 11), (60, 12), (59, 13), (58, 13)): b.px(x, y, "铜", 5 if y < 12 else 3)
    a, z = (60, 12), (87, 2); last = None
    for i in range(200):
        t = i / 199; x = a[0] + (z[0] - a[0]) * t; y = a[1] + (z[1] - a[1]) * t + 7 * 4 * t * (1 - t) * .5; p = (round(x), round(y))
        if last and p[0] != last[0] and p[1] != last[1]: b.px(last[0], p[1], "木", 2)
        b.px(*p, "木", 2); last = p
def drift(b):
    """两边堆的沙，上沿和台面同一道亮边；左边高，风从右边来"""
    for x0, x1, h, pk in ((11, 35, 4.6, .16), (43, 62, 3.4, .74)):
        for x in range(x0, x1):
            u = (x - x0 + .5) / (x1 - x0); k = (u / pk if u < pk else (1 - u) / (1 - pk)); t = h * math.sin(k * math.pi / 2) ** 1.3; top = round(G - t)
            for y in range(top, G): b.px(x, y, "沙", 6 if y == top else 3 + (u > pk) - (y > top + 2))
def sheet(fs, n): Image.fromarray(np.hstack(fs)).save(OUT / f"{n}.png"); return dict(pic=f"res://planets/art/newlook/warp/{n}.png", cells=len(fs), size=[fs[0].shape[1], fs[0].shape[0]])
blank = lambda: np.zeros((H, W, 4), np.uint8)
def curtain():
    """光幕：从地上一列列升起来，盖满门洞，晃四拍，再散成往上飘的光点。只在门洞里"""
    r = np.random.default_rng(6); xs = range(C - 15, C + 16); hgt = {x: r.uniform(-9, 9) for x in xs}; spd = {x: r.uniform(.7, 1.4) for x in xs}; pts = [(r.uniform(C - 14, C + 15), r.uniform(44, 102), r.uniform(3.5, 8), r.uniform(-.5, .5), r.integers(0, 6)) for _ in range(84)]; F = []
    wide = {x: (x - C + 40) // 3 for x in xs}
    for f in range(20):
        a = blank()
        for x in xs:
            q = wide[x]; w = math.sin(q * 1.7 + f * .9) + .6 * math.sin(q * 3.1 - f * 1.3)
            for y in range(37, G):
                if not opening(x, y): continue
                if f < 8: on = y > 104 - (f + 1) * 9.2 - hgt[x] * .8
                elif f < 12: on = True
                else: on = y > 40 + (f - 11) * 8 + 5 * w and f < 19 and False
                if not on: continue
                d = abs(x - C) / 15; l = 5.6 - 3.2 * d + .7 * w + 1.3 * (y - 60) / 40 - (1.4 if f < 4 else 0) + (.9 if 8 <= f else 0)
                if f < 8 and not (y - 2 > 104 - (f + 1) * 9.2 - hgt[x] * .8): l = 6
                a[y, x] = (*P["光"][int(np.clip(l, 1, 7))], 255)
        if f >= 12:
            k = f - 11
            for x in xs:                                       # 光幕从下往上收走
                q = wide[x]; edge = 99 - k * 9.5 + 4 * math.sin(q * 2.3)
                for y in range(37, G):
                    if opening(x, y) and y < edge: a[y, x] = (*P["光"][int(np.clip(6.4 - 3.4 * abs(x - C) / 15 + .6 * math.sin(q * 1.7 + f), 1, 7))], 255)
            for px, py, v, dx, late in pts:
                y = py - v * max(k - late * .4, 0); x = px + dx * k
                if y < 8 or k < 1 or y < 99 - k * 9.5 - 6: continue
                for i, j in (((0, 0), (0, 1)) if v > 5.5 else ((0, 0),)):
                    X, Y = int(x) + i, int(y) + j
                    if 0 <= X < W and 0 <= Y < H and opening(X, Y): a[Y, X] = (*P["光"][7 if v > 6 else 5], 255)
        F.append(a)
    return F
def idle():
    """平时：两道灯缝里一小段青绿慢慢爬过去，洞底里头亮一线，再暗下去。八格，格子长短在 warp.json"""
    F = []
    for f in range(8):
        a = blank(); k = [0, 1, 2, 3, 3, 2, 1, 0][f]
        for x0, x1, y in ((18, 60, 22), (22, 56, 16)):
            c = x0 + (x1 - x0) * (f + .5) / 8
            for x in range(x0, x1):
                d = abs(x - c)
                if d < 7: a[y, x] = (*P["光"][5 if d < 2 else 4 if d < 4.5 else 3], 255)
        for i, h in enumerate((2, 5, 9, 6, 12, 8, 4, 7, 3)):       # 洞底里头几缕，高低不齐，没有一整块
            x = C - 4 + i; t = round(h * k / 3 + .8 * math.sin(i * 2.1 + f))
            for y in range(99 - max(t, 0), 99): a[y, x] = (*P["光"][2 if y > 99 - t * .4 and 2 < i < 7 and k > 1 else 1], 255)
        F.append(a)
    return F
def awake():
    """起动：两道灯缝全亮、拱边吃到青绿的光。两格轮着闪"""
    F = []
    for f in range(2):
        a = blank()
        for x0, x1, y in ((18, 60, 22), (22, 56, 16)):
            for x in range(x0, x1): a[y, x] = (*P["光"][5 + (f == 0) - (x % 13 < 2)], 255)
        for y in range(36, 99):
            for x in range(C - 16, C + 17):
                if not opening(x, y) and any(opening(x + i, y + j) for i, j in ((1, 0), (-1, 0), (0, 1))): a[y, x] = (*P["光"][5 if (y + f * 3) % 40 > 9 else 4], 255)
        F.append(a)
    return F
def main():
    OUT.mkdir(parents=True, exist_ok=True); b = body(); hose(b); glass = lamp(b); rope(b); full = B(); full.a, full.m, full.l = b.a.copy(), b.m.copy(), b.l.copy(); drift(full); full.a[G:] = 0
    front = full.a.copy()
    for y in range(H):
        for x in range(W):
            if opening(x, y) and y < 99 or y >= 99 and abs(x - C) <= 15: front[y, x] = 0
    lit = blank()
    for x, y in glass: lit[y, x] = (*hx("ffe9b0" if x > 63 else "f7c273"), 255)
    for x in range(62, 69): lit[39, x] = (*hx("e0a55a"), 255)
    halo = blank(); yy, xx = np.mgrid[0:H, 0:W]; d = np.hypot(xx - 65, (yy - 43) * .9)
    for rad, v in ((22, 14), (15, 16), (9, 24), (5, 30)): m = d < rad; halo[m, :3] = np.minimum(halo[m, :3].astype(int) + np.array((v, v * .62, v * .26)).astype(int), 255); halo[m, 3] = 255
    J = {"机身": sheet([full.a], "机身"), "前框": sheet([front], "前框"), "闲": sheet(idle(), "闲"), "起动": sheet(awake(), "起动"), "光幕": sheet(curtain(), "光幕"), "灯": sheet([lit], "灯"), "灯晕": sheet([halo], "灯晕")}
    # 脚下的影子：从地面原图取色压暗，往左下斜，绕开梯子头
    sys.path.insert(0, str(R / "tools")); sh = blank(); src = Image.open(ground()).convert("RGB"); g = np.array(src).astype(float)
    for y in range(G, G + 4):
        for x in range(max(9 - (y - G) * 2, 12 + (y - G > 2)), 61 - (y - G) * 3):
            X, Y = x + AX, y + AY; c = g[Y + 193, X - 880]
            sh[y, x] = (*((122, 74, 56) if y == G else np.round(c * np.array((.74, .68, .70))).astype(int)), 255)
    J["影"] = sheet([sh], "影"); f = R / "data/warp.json"; D = json.loads(f.read_text()) if f.exists() else {}; D["_说明"] = "晒场西头的旧折跃机。词依次中、英、法（英法是 Claude 12-30 拟的，等 Codex 看）；at 图的左上角、门 门洞正中的脚底，都是镇坐标；图是 tools/warp/make.py 写的"; D.setdefault("词", ["E 折跃去奥斯卡星", "E Warp to Planet Oscar", "E Se téléporter vers la planète Oscar"]); D["at"] = [AX, AY]; D["门"] = [AX + C, AY + G]; D["图"] = J; f.write_text(json.dumps(D, ensure_ascii=False, indent=1) + "\n"); print("好了", {k: v["cells"] for k, v in J.items()})
def ground():
    p = Path("/tmp/warp_ground.png")
    if not p.exists():
        import subprocess; subprocess.run([sys.executable, "-B", "tools/town_map.py", "屏", "880", "-193", str(p), "--newlook", "--时段", "noon"], cwd=R, check=True, stdout=subprocess.DEVNULL)
    return p
if __name__ == "__main__": main()
