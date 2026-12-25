"""赶集路、河床三屏最弱的，各添一个大形，画在后一排（主层和崖的后面，横着比路慢）。写 云/art/sand_town/赶集路整段/待审/，不进 cloud_steam。
  python3 -B 画.py [柱] [拱] [船]        镇坐标 = 件里的 at；ref = 镜头在哪儿时正好在 at
  柱：脚 4980。细脖子大帽子的风蚀石柱，帽子在飞碟飞的高度上头，跟飞碟同高的只有脖子
  拱：脚 7440。更老的一座桥，只剩半截拱从墩子上伸出来，断口朝着太阳
  船：脚 7940。河干了搁在滩上的船，斜帆还挂着，当凉棚"""
import sys, json; from pathlib import Path; import numpy as np; from PIL import Image, ImageDraw
OUT = Path(__file__).resolve().parents[3] / 'art/sand_town/赶集路整段/待审'
M1 = np.array([[.4122214708, .5363325363, .0514459929], [.2119034982, .6806995451, .1073969566], [.0883024619, .2817188376, .6299787005]]); M2 = np.array([[.2104542553, .7936177850, -.0040720468], [1.9779984951, -2.4285922050, .4505937099], [.0259040371, .7827717662, -.8086757660]])
def 出rgb(L): l = (np.asarray(L, float) @ np.linalg.inv(M2).T) ** 3 @ np.linalg.inv(M1).T; l = np.clip(l, 0, 1); return np.clip(np.round(255 * np.where(l <= .0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - .055)), 0, 255).astype(np.uint8)
def lch(l, c, h): return np.array([l, c * np.cos(np.radians(h)), c * np.sin(np.radians(h))])
def 气(p, k, 雾=(.86, .055, 58)): return p + (lch(*雾) - p) * k
def rnd(i, j, s): v = np.sin(np.asarray(i, float) * 127.1 + np.asarray(j, float) * 311.7 + s * 74.7) * 43758.5453; return v - np.floor(v)
def nz(x, y, wx, wy, s):                                 # 圆滑的块状花，0..1
    x, y = np.asarray(x, float) / wx, np.asarray(y, float) / wy; i, j = np.floor(x), np.floor(y); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    return (rnd(i, j, s) * (1 - u) + rnd(i + 1, j, s) * u) * (1 - v) + (rnd(i, j + 1, s) * (1 - u) + rnd(i + 1, j + 1, s) * u) * v
def 移(m, dx, dy): o = np.zeros_like(m); h, w = m.shape; o[max(dy, 0):h + min(dy, 0), max(dx, 0):w + min(dx, 0)] = m[max(-dy, 0):h - max(dy, 0), max(-dx, 0):w - max(dx, 0)]; return o
def 形(w, h, P): im = Image.new('L', (w, h)); ImageDraw.Draw(im).polygon([tuple(p) for p in P], fill=255); return np.array(im) > 0
def 去散(k, m, n=2):                                      # 一粒一粒的花并进旁边
    for _ in range(n):
        for dx, dy in ((1, 0), (0, 1)):
            a, b = np.roll(k, dx, (1, 0)[dy]), np.roll(k, -dx if dx else -dy, 1 if dx else 0); z = (a == b) & (k != a) & m; k = np.where(z, a, k)
    return k
def 长段(e, least=6):                                     # 亮边只留连着的，断成点的不要
    e = e.copy(); h, w = e.shape; seen = np.zeros_like(e)
    for y, x in zip(*np.nonzero(e)):
        if seen[y, x]: continue
        S, Q = [(y, x)], [(y, x)]; seen[y, x] = True
        while Q:
            a, b = Q.pop()
            for i in range(max(a - 1, 0), min(a + 2, h)):
                for j in range(max(b - 1, 0), min(b + 2, w)):
                    if e[i, j] and not seen[i, j]: seen[i, j] = True; S.append((i, j)); Q.append((i, j))
        if len(S) < least: e[tuple(zip(*S))] = False
    return e
class 图:
    def __init__(s, w, h): s.w, s.h = w, h; s.L = np.zeros((h, w, 3)); s.m = np.zeros((h, w), bool); s.X, s.Y = np.meshgrid(np.arange(w) + .5, np.arange(h) + .5)
    def 上(s, m, 色, l):                                   # 色：每格第几种料；l：每格多亮。亮度并成档
        k = np.round(np.asarray(l) * 26).astype(int); k = 去散(np.broadcast_to(k, m.shape).copy(), m); l = k / 26.; o = np.zeros((s.h, s.w, 3))
        for i, (c, h) in enumerate(料): z = m & (色 == i); o[z] = np.stack([l[z], (c * np.clip(1.12 - np.abs(l[z] - .5) * .9, .5, 1.1)) * np.cos(np.radians(h + 26 * (l[z] - .5))), (c * np.clip(1.12 - np.abs(l[z] - .5) * .9, .5, 1.1)) * np.sin(np.radians(h + 26 * (l[z] - .5)))], -1)
        s.L[m] = o[m]; s.m |= m
    def 点(s, m, c): s.L[m] = lch(*c); s.m |= m
    def 存(s, 名, 雾): L = s.L.copy(); L[s.m] = 气(L[s.m], 雾 if np.isscalar(雾) else 雾[s.m][:, None]); a = np.zeros((s.h, s.w, 4), np.uint8); a[..., :3] = 出rgb(L); a[..., 3] = 255 * s.m; a[~s.m] = 0; Image.fromarray(a).save(OUT / f'{名}.png'); return a
料 = [(.092, 38), (.066, 24), (.052, 58), (.086, 48), (.076, 32), (.048, 42), (.098, 54), (.080, 40)]      # 铁锈、暗玫瑰、奶油、土黄、红褐、灰木头、浅帆布、岸沙
# ---------------------------------------------------------------- 柱
def 柱():
    w, h = 270, 330; g = 图(w, h); X, Y = g.X, g.Y; r = np.random.default_rng(41)
    v = Y + .075 * (X - 130) + 3.2 * (nz(X, 0 * X, 70, 9, 3) - .5) + 1.6 * (nz(X, Y, 19, 40, 4) - .5)      # 岩层：往右微微沉
    e = [0.]; 
    while e[-1] < h + 40: e.append(e[-1] + r.choice([5, 7, 9, 13, 18, 24], p=[.15, .2, .2, .2, .15, .1]))
    e = np.array(e); 层 = np.clip(np.searchsorted(e, v.ravel()) - 1, 0, len(e) - 2).reshape(v.shape); 硬 = r.uniform(-1, 1, len(e)); 种 = r.choice([0, 0, 1, 2, 3, 3, 4], len(e))
    ys = [0, 9, 10, 19, 20, 37, 38, 47, 54, 62, 76, 98, 122, 150, 178, 204, 226, 250, 330]
    左 = [96, 92, 66, 62, 46, 50, 63, 76, 97, 108, 112, 110, 107, 98, 86, 70, 52, 20, 6]; 右 = [160, 164, 186, 190, 213, 209, 214, 203, 181, 167, 160, 157, 163, 170, 177, 184, 190, 200, 210]
    ys = ys[:len(左)]
    k = np.interp(Y, [0, 60, 100, 200, 330], [3.2, 2.6, 3.4, 5.5, 6]); 毛 = 硬[层] * k
    a = np.interp(Y, ys, 左) - 毛 + 3 * (nz(0 * X, Y, 9, 13, 7) - .5); b = np.interp(Y, ys, 右) + 毛 + 3 * (nz(0 * X + 40, Y, 9, 11, 8) - .5)
    top = np.interp(X, [40, 64, 66, 92, 95, 118, 121, 150, 153, 186, 190, 216], [22, 21, 13, 12, 5, 2, 0, 3, 7, 9, 15, 19]) + 2.4 * nz(X, 0 * X, 9, 9, 9); m = (X > a) & (X < b) & (Y > top)
    u = (X - a) / np.maximum(b - a, 1); 弯 = .10 * (nz(X * 0, Y, 9, 46, 11) - .5) + .05 * (nz(X * 0, Y, 9, 15, 12) - .5); 分 = [.13, .30, .47, .66, .84]; 面 = sum((u + 弯 * (1 + .5 * i) > q) for i, q in enumerate(分)); 面亮 = np.array([.085, .01, .05, -.035, -.005, -.075])[面]
    l = .50 + 面亮 + np.array([.0, -.03, .10, .04, -.045, 0])[种[层]] + .022 * 硬[层] + .05 * (nz(X, Y, 34, 26, 13) - .5)
    缝 = (v - e[层] < 1.1) & (硬[层] < .1); l = l - .06 * 缝 + .035 * ((v - e[层] < 2.2) & (硬[层] > .35))                      # 软层缩进去，上头压一道影；硬层肩上接一点光
    台 = ((np.abs(Y - 20 - .06 * (X - 130)) < 1.0) | (np.abs(Y - 38 - .05 * (X - 130)) < 1.1)) & (nz(X, 0 * X, 30, 9, 23) > .22); l = np.where(台 & m, l - .09, np.where(m & ((np.abs(Y - 22.4 - .06 * (X - 130)) < 1.3) | (np.abs(Y - 40.4 - .05 * (X - 130)) < 1.2)), l + .045, l)); 底 = np.interp(X, [40, 76, 97, 108, 160, 181, 203, 220], [38, 47, 56, 63, 65, 57, 48, 38]); l = np.where((Y < 62) & (Y > 底 - 13 + 3 * nz(X, Y, 14, 9, 14)), l - .075, l); 影长 = 88 - .20 * (X - 108) + 5 * nz(X, 0 * X, 11, 9, 15); l = np.where((Y >= 底) & (Y < 影长), l - .10, l)      # 帽子底下和脖子上头的影
    流 = (nz(X, Y * .06, 5.5, 9, 16) > .70) & (Y > 95) & (Y < 215) & (nz(X, Y, 30, 60, 17) > .45); l = l - .035 * 流      # 雨水挂下来的深色
    裂 = np.abs(X - np.interp(Y, [0, 14, 20, 21, 30, 52], [176, 172, 173, 158, 162, 157]) - 1.5 * (nz(Y, 0 * Y, 5, 5, 18) - .5)) < np.interp(Y, [0, 52], [1.7, .5]); l = np.where(裂 & (Y < 50), .30, l)      # 帽子裂过一道
    g.上(m, 种[层], np.clip(l, .24, .74))
    # 掉下来的两大块，靠在脚上
    for P, 亮 in (([(34, 236), (58, 219), (86, 224), (92, 252), (84, 330), (18, 330), (22, 262)], .05), ([(176, 250), (194, 233), (222, 238), (240, 262), (252, 330), (170, 330)], -.05)):
        z = 形(w, h, P) ; cx = np.mean([p[0] for p in P[:4]]); f = (X - cx) + .55 * (Y - 240) + 7 * (nz(X, Y, 16, 16, 19) - .5); 肩 = z & (Y < np.interp(X, [p[0] for p in P[:4]], [p[1] for p in P[:4]]) + 7 + 3 * nz(X, Y, 9, 9, 20)); q = .47 + 亮 + np.where(f < 2, .045, -.055) + .085 * 肩 + .04 * (nz(X, Y, 21, 9, 21) - .5); g.上(z, np.where(v % 31 < 9, 3, 0), q); g.点(移(z, 1, 0) & ~z & g.m, (.33, .06, 34))
    for P, 亮 in (([(173, 182), (180, 176), (193, 179), (199, 190), (197, 204), (174, 204)], .02), ([(188, 205), (195, 197), (211, 196), (219, 204), (221, 224), (188, 224)], -.02), ([(213, 214), (218, 208), (228, 209), (233, 216), (232, 230), (212, 230)], .03), ([(236, 219), (240, 215), (247, 217), (249, 224), (236, 226)], -.02), ([(255, 221), (258, 219), (263, 221), (264, 226), (255, 226)], .02)):      # 右脚塌下来的，越滚越小
        z = 形(w, h, P); 肩 = z & (Y < np.interp(X, [p[0] for p in P[:4]], [p[1] for p in P[:4]]) + 3 + 2.5 * nz(X, Y, 7, 7, 26)); 中 = np.mean([p[0] for p in P]) + 1.5 * (nz(Y, 0 * Y, 5, 5, 27) - .5); g.上(z, np.where(v % 23 < 6, 1, 0), .46 + 亮 + .09 * 肩 - .06 * (X > 中) + .04 * (nz(X, Y, 9, 5, 28) - .5)); g.点(移(z, 1, 0) & ~z & g.m, (.33, .06, 34))
    沙堆(g, [(120, 232), (150, 224), (178, 218), (200, 216), (216, 217.5), (232, 221), (250, 224), (269, 227)], 29, 226, .60)
    m = g.m; 边 = m & ~移(m, 1, 0) & (Y < 215) | m & ~移(m, 0, 1) & (X < 170) & (Y < 40); g.点(长段(边 & (nz(X, Y, 30, 30, 22) > .30), 7), (.88, .075, 74))
    return g.存('石柱', np.interp(Y, [0, 230, 330], [.25, .20, .16]))
# ---------------------------------------------------------------- 砌石
class 砌:
    """s 横着量，t 竖着量（都能是弯的）。一层层排石头，大小、深浅、歪各不相同"""
    def __init__(o, s, t, hs, wd, sd, x0=-50, x1=900, 大=()):
        r = np.random.default_rng(sd); e = np.cumsum(np.r_[t.min() - r.uniform(0, 8), r.choice(hs, 90) + r.uniform(-1.2, 1.2, 90)]); i = np.clip(np.searchsorted(e, t.ravel()) - 1, 0, 89).reshape(t.shape); o.i = i; o.l = np.zeros(t.shape); o.r = o.l.copy(); o.j = np.zeros(t.shape, int)
        for k in np.unique(i): J = np.cumsum(np.r_[x0 - r.uniform(0, 30), (e[k + 1] - e[k]) * r.uniform(*wd, 200)]); z = i == k; q = s[z] + (t[z] - e[k]) * .05 * r.uniform(-1, 1); j = np.clip(np.searchsorted(J, q) - 1, 0, len(J) - 2); o.j[z] = j; o.l[z] = q - J[j]; o.r[z] = J[j + 1] - q
        o.t = t - e[i]; o.b = e[i + 1] - t; o.sd = sd
        for n, (x_, y_, x2, y2) in enumerate(大): z = (s >= x_) & (s < x2) & (t >= y_) & (t < y2); o.l[z], o.r[z], o.t[z], o.b[z], o.i[z], o.j[z] = (s - x_)[z], (x2 - s)[z], (t - y_)[z], (y2 - t)[z], 200 + n, 7 * n
    def 缺(o, 几成=.3):                                     # 磕掉的角：一块石头最多缺一个，大小不一
        c = np.where(o.R(21) < 几成, 2.5 + 5 * o.R(22), 0); k = np.floor(o.R(23) * 4); u = np.where(k % 2 == 0, o.l, o.r); v = np.where(k < 2, o.t, o.b); return u * (.6 + .8 * o.R(24)) + v < c
    def R(o, n): return rnd(o.j, o.i, o.sd + n)
    def 亮(o, s, t, a=1.):                                  # 一块石头：上沿左沿接光，底下右边背光，石缝有深有浅
        缝 = np.minimum(np.minimum(o.l, o.r), np.minimum(o.t, o.b)) < .55 + .5 * o.R(3); q = (o.R(1) - .5) * .10 * a; q = q + .045 * a * ((o.t < 2.2) | (o.l < 1.8)) - .045 * a * ((o.b < 2.4) | (o.r < 1.9)) + .026 * a * (nz(s + 97 * o.R(5), t + 61 * o.R(6), 13, 8, o.sd + 9) > .56); return q - np.where(缝, .05 + .07 * o.R(4), 0)
def 草(g, 丛, sd):                                         # 石缝里长的干草：根挤在一起，叶子往两边倒。(x, 根y, 多高, 几根)
    r = np.random.default_rng(sd)
    for x, y, h, n in 丛:
        for i in range(n):
            a = (i / max(n - 1, 1) - .5) * 1.7 + r.uniform(-.2, .2); q = h * r.uniform(.6, 1.05); P = [(x + (i / n - .5) * 3 + q * np.sin(a) * t ** 1.6, y + 1 - q * t * (1 - .30 * abs(a) * t)) for t in np.linspace(0, 1, 7)]; 线(g, P, 1.0, [(.44, .070, 72), (.52, .078, 78), (.38, .060, 60)][i % 3])
def 拱():
    """圆心在 (250, 196)，墩子在右，拱往左伸到头顶断掉"""
    w, h = 330, 290; g = 图(w, h); X, Y = g.X, g.Y; cx, cy = 132., 214.; d = np.hypot(X - cx, (Y - cy) * 1.0); 角 = np.degrees(np.arctan2(cy - Y, X - cx)); 里 = 106.; 圈 = 24.
    背 = np.interp(X, [0, 60, 150, 232, 330], [66, 58, 56, 62, 66]) + 1.5 * nz(X, 0 * X, 23, 9, 30)      # 桥面
    # 断口顺着石缝走：一整块石头要么在、要么掉了
    A = 砌(X, Y + 1.5 * nz(X, Y, 60, 60, 33), [8, 11, 14, 19], (.7, 2.9), 34, 大=((174, 66, 203, 85), (238, 85, 270, 104), (262, 118, 296, 141), (236, 150, 262, 176))); 中x = X - A.l + (A.l + A.r) / 2; 行 = rnd(A.i, 0 * A.i, 40)
    s = 角 * np.pi / 180 * 118; B = 砌(d - 里, s, [10, 13, 16, 21], (9, 9), 36, x0=-1); 中角 = (s - B.t + (B.t + B.b) / 2) / 118 * 180 / np.pi
    环 = (d >= 里) & (d < 里 + 圈) & (中角 < 106) & (角 > -5); 左断 = np.interp(Y, [50, 70, 86, 110], [130, 120, 112, 100]) + 8 * 行; 右断 = np.interp(Y, [50, 90, 150, 290], [276, 288, 296, 304]) + 9 * (行 - .5)
    墙 = (d >= 里 + 圈) & (Y > 背) & (中x > 左断) & (中x < 右断) & (Y < cy + 6) & (Y + A.b - 背 > 6); 墩 = (X > cx + 里 - 2) & (中x < 右断 + 4) & (Y >= cy - 30) & (d >= 里)
    缺 = A.缺(.42); m2 = (墙 | 墩) & ~环; 边上 = ~(移(m2, 0, 5) & 移(m2, 5, 0) & 移(m2, -5, 0) & 移(m2, 0, -5)) & ~移(环, 0, -6) & ~移(环, 5, 0); m2 &= ~(缺 & 边上)
    l = .47 + A.亮(X, Y) + .05 * (nz(X, Y, 60, 40, 35) - .5) - .07 * np.clip((X - 262) / 40, 0, 1) - .05 * (Y > cy + 18) - .11 * 缺
    种 = np.where(A.R(8) < .55, 4, np.where(A.R(8) < .8, 0, 1)); g.上(m2, 种, np.clip(l, .24, .66))
    缺2 = B.缺(.4); 拱亮 = .54 - .10 * 缺2 + B.亮(d - 里, s) - .07 * np.clip((60 - 角) / 60, 0, 1); g.上(环, np.where(B.R(8) < .5, 0, 4), np.clip(拱亮, .28, .70))
    底影 = 环 & (d < 里 + 1.2 + 1.3 * B.R(41)); g.点(底影 & (B.R(42) < .5), (.38, .066, 34)); g.点(底影 & (B.R(42) >= .5), (.345, .062, 32))      # 拱底背光，一块石头一个深浅、厚薄
    压 = 环 & (d >= 里 + 圈 - 1.1) & (移(m2, 0, 3) | 移(m2, -3, 2)); g.点(压, (.36, .058, 34))      # 只有上头压着墙的地方才有缝
    墩帽 = (np.abs(Y - (cy + 13)) < 5) & (X > cx + 里 - 6) & (X < 308); g.上(墩帽, np.full(X.shape, 0), .55 + .04 * (np.floor(X / 27) % 2) - .11 * (Y > cy + 15.5) - .05 * (X > 292))      # 拱脚一道挑出来的石头
    for P, dl in (([(206, 201), (211, 192), (231, 189), (236, 197), (234, 216), (208, 216)], .03), ([(316, 206), (321, 199), (329, 198), (330, 214), (316, 214)], -.04)):
        z = 形(w, h, P); g.上(z, np.full(X.shape, 4), .50 + dl + .06 * (Y < np.interp(X, [206, 211, 231, 236, 316, 321, 330], [205, 197, 194, 200, 210, 203, 202])) - .05 * (nz(X, Y, 9, 6, 43) > .6))
    沙堆(g, [(150, 216), (176, 209), (200, 204), (226, 200), (244, 196), (262, 199), (290, 198), (308, 202), (329, 209)], 44, 209)
    m = g.m; g.点(长段(m & ~移(m, 0, 1) & (Y < 150) & (nz(X, 0 * X, 26, 9, 39) > .28), 7) | 长段(环 & ~移(环, 1, 0) & (Y < 150) & (角 > 80), 5), (.88, .075, 74))
    草(g, [(152, 57, 11, 9), (159, 57, 7, 5), (221, 71, 8, 7), (262, 118, 7, 6), (240, 194, 9, 7)], 45); return g.存('断拱', np.interp(Y, [40, 230, 290], [.20, .16, .12]))
# ---------------------------------------------------------------- 船
def 线(g, P, 粗, c, 亮=None):
    im = Image.new('L', (g.w * 4, g.h * 4)); ImageDraw.Draw(im).line([(x * 4, y * 4) for x, y in P], fill=255, width=int(粗 * 4), joint='curve'); z = np.array(im.resize((g.w, g.h), Image.BOX)) > 110; g.点(z, c)
    if 亮: g.点(长段(z & ~移(z, 0, 1), 6), 亮)
    return z
def 沙堆(g, P, sd, 底, 亮=.70):                                    # 风吹上来的沙，堆在脚下；往下越来越像后面那道岸。P：顶上的线，底：岸顶在第几行
    X, Y = g.X, g.Y; x, y = zip(*P); 顶 = np.interp(X, x, y) + 1.6 * (nz(X, 0 * X, 17, 9, sd) - .5) + .8 * (nz(X, 0 * X, 5, 9, sd + 1) - .5); m = (Y > 顶) & (X > x[0]) & (X < x[-1]); 坡 = np.interp(X + 4, x, y) - np.interp(X - 4, x, y); d = Y - 顶
    l = 亮 - .010 * np.clip(坡, -4, 5) - .0035 * np.clip(d, 0, 30) + .035 * (nz(X + 2.2 * Y, Y, 26, 4.5, sd + 2) - .5); g.上(m, np.full(X.shape, 7), np.clip(l, .45, .8)); g.点(长段(m & ~移(m, 0, 1) & (nz(X, 0 * X, 21, 9, sd + 3) > .33), 7), (亮 + .14, .07, 66))
桁 = ((86, 14), (384, 152)); 帆角 = (150, 152)
def 帆(相=0.):
    """一面三角帆，上边绑在斜桁上，左下角拴在船尾。相 -1..1：风大风小，只有肚子和下边动"""
    g = 图(400, 300); X, Y = g.X, g.Y; (ax, ay), (bx, by) = 桁; cx, cy = 帆角; n = 160; T, S = np.meshgrid(np.linspace(0, 1, 420), np.linspace(0, 1, 420))
    # S 沿着桁，T 从桁往下；下边是桁尾到帆角、帆角到桁头两段弧
    底x = np.where(S < .30, ax + (cx - ax) * S / .30, cx + (bx - cx) * (S - .30) / .70); 底y = np.where(S < .30, ay + (cy - ay) * S / .30, cy + (by - cy) * (S - .30) / .70)
    q = np.clip((S - .30) / .70, 0, 1); 底y = 底y - (15 + 3.5 * 相) * np.sin(np.pi * q) + 1.8 * np.sin(q * np.pi * 5 + 相 * 1.6) * np.sin(np.pi * q); q0 = np.clip(S / .30, 0, 1); 底x = 底x + (9 + 3 * 相) * np.sin(np.pi * q0)
    sx = ax + (bx - ax) * S; sy = ay + (by - ay) * S + 2.; 鼓 = np.sin(np.pi * T) * np.sin(np.pi * S); px = sx + (底x - sx) * T + (5 + 3 * 相) * 鼓; py = sy + (底y - sy) * T + (4 + 3 * 相) * 鼓
    S_, T_ = np.full((300, 400), -1.), np.zeros((300, 400)); ix, iy = np.floor(px).astype(int), np.floor(py).astype(int); ok = (ix >= 0) & (ix < 400) & (iy >= 0) & (iy < 300); S_[iy[ok], ix[ok]] = S[ok]; T_[iy[ok], ix[ok]] = T[ok]; m = S_ >= 0
    幅 = S_ * 9 + .25 * T_; k = np.floor(幅); f = 幅 - k; 褶 = np.sin(2 * np.pi * (S_ * 4.2 - .55 * T_ + .06 * 相)) * (1 - .35 * T_)
    l = .725 + .045 * 褶 + (rnd(k, 0 * k, 5) - .5) * .055 - .05 * T_ - .035 * (T_ < .07) + .03 * (nz(X, Y, 40, 26, 51) - .5); 种 = np.where(np.isin(k, (2, 6)), 0, 6)
    l = np.where((f < .055) & (T_ > .02), l - .055, l); l = np.where((T_ > .955), l - .07, l)
    for s0, s1, t0, t1, c, dl in ((.33, .44, .42, .66, 4, -.06), (.585, .665, .20, .46, 2, .055), (.10, .165, .34, .62, 4, -.04)):      # 三块补丁，跟着布走
        z = m & (S_ > s0 + .004 * np.sin(T_ * 17)) & (S_ < s1) & (T_ > t0) & (T_ < t1 + .1 * (S_ - s0)); 种 = np.where(z, c, 种); l = np.where(z, l + dl, l); 边 = z & ~(移(z, 1, 0) & 移(z, -1, 0) & 移(z, 0, 1) & 移(z, 0, -1)); l = np.where(边, l - .045, l)
    g.上(m, 种, np.clip(l, .40, .86)); return g, m
def 船():
    g = 图(400, 300); X, Y = g.X, g.Y
    线(g, [(262, 62), (256, 236)], 6.5, (.33, .045, 44)); 线(g, [(260.3, 64), (254.3, 236)], 1.6, (.62, .07, 66)); 线(g, [(262, 63), (388, 163)], 1.3, (.36, .04, 44))      # 桅杆和前头一根拉绳
    舷 = np.interp(X, [104, 122, 160, 215, 285, 340, 380, 398], [150, 158, 167, 173, 174, 169, 160, 150]); m = (Y > 舷) & (X > 106 + .22 * np.maximum(Y - 150, 0)) & (X < 397 - .50 * np.maximum(Y - 150, 0)); d = Y - 舷; 板 = np.floor((d - 5) / 9); f = (d - 5) / 9 - 板; j = np.floor((X + 37 * rnd(板, 0 * 板, 61)) / 61)
    l = .42 + .06 * (rnd(j, 板, 62) - .5) - .012 * 板 - .05 * np.clip((X - 300) / 90, 0, 1) + .03 * (nz(X, Y, 26, 5, 63) - .5); l = np.where(f < .12, l - .08, np.where(f < .26, l + .035, l)); l = np.where(d < 5, .53 - .05 * (d > 3.5), l); g.上(m, np.where(d < 5, 3, 5), np.clip(l, .26, .62))
    g.点(长段(m & ~移(m, 0, 1), 6), (.84, .075, 72)); 沙堆(g, [(84, 190), (104, 183), (124, 176), (150, 180), (190, 184), (232, 181), (270, 184), (320, 181), (352, 175), (376, 177), (399, 187)], 47, 184); a = g.存('旧船', .27); G = []
    for i in range(7):
        q, z = 帆((i - 3) / 3); 线(q, 桁, 4.2, (.34, .05, 44), (.70, .08, 68)); 
        for s in np.linspace(.06, .95, 13): x, y = 桁[0][0] + (桁[1][0] - 桁[0][0]) * s, 桁[0][1] + (桁[1][1] - 桁[0][1]) * s; 线(q, [(x + 1, y - 2), (x - 1, y + 4)], 1.5, (.62, .06, 70))
        线(q, [帆角, (128, 161)], 1.4, (.36, .04, 44)); 线(q, [桁[1], (387, 160)], 1.6, (.36, .04, 44)); q.L[z] = 气(q.L[z], 0); G.append(q.存('斜帆_格', .17))
    (OUT / '斜帆_格.png').unlink(); G = np.stack(G); on = G[..., 3].any(0); y0, y1 = np.nonzero(on.any(1))[0][[0, -1]]; x0, x1 = np.nonzero(on.any(0))[0][[0, -1]]; Image.fromarray(np.concatenate(list(G[:, y0:y1 + 1, x0:x1 + 1]), 1)).save(OUT / '斜帆_动.png'); return a, (int(x0), int(y0), int(x1 - x0 + 1), int(y1 - y0 + 1))
# ---------------------------------------------------------------- 放哪儿
原点 = dict(石柱=(4988, 172), 断拱=(7430, 722), 旧船=(7770, 746)); 管 = dict(石柱=(['后二', 0], .78, 4780, .78, 166, [-60, -20, 300, 340]), 断拱=(['后一', 0], .88, 7240, 1, 0, None), 旧船=(['后一', 0], .88, 7740, 1, 0, None))
def 位置(帆框=None):
    f = OUT / '位置.json'; J = json.loads(f.read_text()) if f.exists() else {}
    for n, (x, y) in 原点.items():
        if not (OUT / f'{n}.png').exists(): continue
        im = Image.open(OUT / f'{n}.png'); b = im.getbbox(); 
        if b != (0, 0, *im.size): im.crop(b).save(OUT / f'{n}.png'); J.setdefault(n, {})['裁'] = b[:2]
        b = J.get(n, {}).get('裁', (0, 0)); over, sp, ref, spy, ry, fy = 管[n]; q = dict(裁=list(b), pic=f'{n}.png', at=[x + b[0], y + b[1]], size=list(Image.open(OUT / f'{n}.png').size), over=over, look='new', ref=ref, speed=sp)
        if spy != 1: q.update(speed_y=spy, ref_y=ry)
        if fy: q['fade_y'] = fy
        J[n] = q
    if 帆框: x, y = 原点['旧船']; J['斜帆'] = {**J['旧船'], 'pic': '斜帆_动.png', 'at': [x + 帆框[0], y + 帆框[1]], 'size': [帆框[2], 帆框[3]], 'cells': 7, 'wind': .3}; J['斜帆'].pop('裁')
    f.write_text(json.dumps(J, ensure_ascii=False, indent=1))
if __name__ == '__main__':
    A = sys.argv[1:] or ['柱', '拱', '船']; 框 = None; OUT.mkdir(parents=True, exist_ok=True)
    if '柱' in A: 柱()
    if '拱' in A: 拱()
    if '船' in A: 框 = 船()[1]
    位置(框)
