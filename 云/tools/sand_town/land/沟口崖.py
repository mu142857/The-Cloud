"""凉沟两边的崖，从沟口到半腰、到沟底头上是一整面，三张 5_崖身.png（沟口 0～1040、半腰 1040～2080、沟底 2080 起，x = 沟坐标 − 1000）拼成一张长的一起画，再切回去；沟口的 6_后排.png 只改篱笆。
先跑 干瀑.py 再跑这个。藤、窗、晾的布、黑道口从原图抠出来不碰。
原来两面都是大小、明暗差不多的碎斑，石阶压在同一颜色里；两头的窟窿后面填着一块米色，篱笆像贴上去的。
现在：硬层厚、出檐、劈成长短不一的大块，软层掏进去、暗；朝沟的边受光，往崖里沉；石阶后头压暗一档；东崖当中新崩掉一大块，露着没晒过的石头。
窟窿画出洞壁的厚度，外头是一层层远地和一条田埂，篱笆歪了、缺了，一半有光。从 地面_新/打磨前/沟口崖/ 的原样重画。"""
from 埋物 import *; import shutil, 崖石; from pathlib import Path
from 渠土 import 糊
from 地底 import 涂色
CL = Path(__file__).resolve().parents[4]; F = CL / '云/art/sand_town/凉沟'; O = CL / '云/art/sand_town/地面_新/打磨前/沟口崖'
窗 = ((1493, 63, 1534, 110), (1553, 60, 1574, 94), (1693, 40, 1717, 77), (1628, 88, 1654, 114), (1572, 164, 1608, 204), (1524, 300, 1548, 324), (1594, 280, 1630, 320), (1678, 368, 1700, 406))      # 半腰坐标
阶 = {'西': (((65, 430), (180, 548)), ((180, 555), (65, 678)), ((205, 682), (300, 796))), '东': (((1598, 435), (1508, 548)), ((1505, 555), (1610, 678)), ((1478, 685), (1390, 795)))}
窟 = {'西': (0, 338, 50, 422), '东': (1682, 334, 1760, 422)}
def lab_(P): return KG.rgb2lab(P.a[..., :3])
def 大片(m, n):
    """只留连成一片、不少于 n 格的。"""
    余 = set(zip(*(q.tolist() for q in np.nonzero(m)))); o = np.zeros(m.shape, bool)
    while 余:
        队 = [余.pop()]; 块 = []
        while 队:
            y, x = 队.pop(); 块.append((y, x))
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    if (y + a, x + b) in 余: 余.discard((y + a, x + b)); 队.append((y + a, x + b))
        if len(块) >= n: o[tuple(zip(*块))] = True
    return o
def 线距(X, Y, p, q): dx, dy = q[0] - p[0], q[1] - p[1]; t = np.clip(((X - p[0]) * dx + (Y - p[1]) * dy) / (dx * dx + dy * dy), 0, 1); return X - p[0] - t * dx, Y - p[1] - t * dy, t
def 崖(A, 边名, x0, x1, 檐, 倾, sd, 疤, 底, y0=0):
    y1 = 底; s = np.s_[y0:y1, x0:x1]; B = Board(x0, y0, x1 - x0, y1 - y0); B.a[...] = A[s]; 原 = B.a.copy(); X, Y = B.X, B.Y; ok = B.a[..., 3] > 0; lab = lab_(B); l0 = lab[..., 0]
    边 = ok & (~np.roll(ok, 1, 0) | ~np.roll(ok, -1, 0) | ~np.roll(ok, 1, 1) | ~np.roll(ok, -1, 1)); 边[0] = 边[-1] = False; 边[:, 0 if x0 == 0 else -1] = False
    藤 = ok & (Y > 1040) & ((lab[..., 1] < -.012) | (l0 > .60) | (l0 < .115)); 藤 = 大片(grow(藤, 1), 150); 藤 = grow(藤, 1) | grow(grow(藤, 3) & (l0 < 糊(l0, ok, 5) - .05), 1); 色 = np.degrees(np.arctan2(lab[..., 2], lab[..., 1])); 浓 = np.hypot(lab[..., 1], lab[..., 2]); 件 = 大片((色 > 74) | (l0 > .47) | (l0 < .17) | (浓 > .085), 9)
    for a, b, c_, d in 窗: 藤 |= (X >= a) & (X < c_) & (Y >= b + 1040) & (Y < d + 1040) & 件
    c = 窟.get(边名, (0, 0, 0, 0)); 洞 = grow((X >= c[0]) & (X < c[2]) & (Y >= c[1]) & (Y < c[3]) & (l0 > .56), 2); 粗 = 糊(l0, ok, 5); 栏 = np.zeros(ok.shape, bool)
    if 边名 == '西': 栏 = grow(ok & (np.abs(l0 - 粗) > .085) & ((X > 60) & (X < 174) & (Y > 395) & (Y < 438 + (X - 65) * 1.03) | (X > 204) & (X < 296) & (Y > 655) & (Y < 806)), 0)
    里 = ok & ~边; m = 里 & ~洞 & ~栏 & ~藤 & ~(grow(边, 1) & (l0 > .60)); 横 = (np.where(ok, 1, 0)); 距 = np.full(ok.shape, 200.)                      # 离沟边多远
    for k in range(200, 0, -4): 距 = np.where(ok & ~np.roll(ok, k if x0 else -k, 1), np.minimum(距, k), 距)
    距 = 糊(距, ok, 5); 中值 = float(np.median(l0[m])); 行 = np.array([np.median(l0[i][m[i]]) if m[i].sum() > 25 else np.nan for i in range(ok.shape[0])]); 有行 = ~np.isnan(行); 行 = np.interp(np.arange(len(行)), np.nonzero(有行)[0], 行[有行]); 行 = np.convolve(np.pad(行, 90, 'edge'), np.ones(181) / 181, 'valid'); 平均 = np.broadcast_to(行[:, None], ok.shape); 大 = 糊(l0, m, 15)
    V = Y + 倾 * (X - x0) + 9 * wave(X, 173, sd) + 3.4 * wave(X, 47, sd + 1) + 1. * wave(X, 11, sd + 2); r = np.random.default_rng(sd); 厚 = []; h = False; t = -60.
    while t < 2700: w = r.choice([20, 34, 58, 92], p=[.25, .3, .25, .2]) if h else r.choice([6, 13, 24, 36], p=[.3, .3, .25, .15]); 厚.append((t, w, h)); t += w; h = not h
    J = np.array([a for a, _, _ in 厚] + [t]); H = np.array([z for *_, z in 厚]); 厚度 = np.array([w for _, w, _ in 厚]); k = np.clip(np.searchsorted(J, V.ravel(), 'right') - 1, 0, len(H) - 1).reshape(X.shape); 硬 = H[k]; fv = V - J[k]; gv = J[k + 1] - V
    没 = ~硬 & (bn(X + 211. * k, 31. * k, 118, 1.7, sd + 41) > -.12 + .52 * (1 - np.abs(2 * fv / 厚度[k] - .7) / 1.3) + .06 * bn(X, Y, 9, 5, sd + 42)); 没 &= 厚度[k] < 30      # 软层走着走着就没了，两块硬层并成一块
    U = X + 60 * cellrand(k, 0 * k, sd + 3) + .22 * fv + 2.5 * wave(Y, 23, sd + 4) + 1.2 * wave(Y, 7, sd + 5); W = np.array([38., 54., 74., 96.])[(cellrand(k, 0 * k, sd + 6) * 3.99).astype(int)]; j = np.floor(U / W); fu = np.mod(U, W); 有 = cellrand(j, k, sd + 7) > .30; 向 = cellrand(j - (~有) * 1, k, sd + 8)
    v = 平均 - .034 + .22 * (大 - 平均) + .070 * np.clip(1 - 距 / 60., 0, 1) - .030 * np.clip((距 - 90) / 110., 0, 1)
    v = v + np.where(硬, .014 + .070 * (向 - .5), -.054) + .036 * (硬 & (fv < 2.2 + 1.2 * bn(X, Y, 15, 7, sd + 9)) & (bn(X, 0 * Y, 41, 9, sd + 10) > -.25)) - .042 * (硬 & 有 & (fu < 1.3 + 1.6 * cellrand(j, k, sd + 11)) & (fv < W * .2 + 40 * cellrand(j, k, sd + 12))) + .022 * (硬 & 有 & (fu > 2.5) & (fu < 5.5) & (向 > .45)) - .028 * (硬 & (gv < 3 + 2 * bn(X, Y, 19, 7, sd + 13)))
    v = v - .026 * (~硬 & (fv < 4 + 2.4 * bn(X, Y, 23, 7, sd + 14))) + .012 * (~硬 & (bn(X, Y, 27, 2.2, sd + 15) > .3)) + .012 * (bn(X, Y, 43, 21, sd + 16) > .3) - .012 * (bn(X, Y, 33, 17, sd + 17) > .36)
    for y檐, 深 in 檐:      # 两道大檐：上头一层伸出来，边上一线光，底下一片深影子，影子的下沿参差
        d = Y - y檐 + 倾 * 1.6 * (X - x0) + 7 * wave(X, 113, sd + 30) + 3 * (cellrand(np.floor((X + 3 * wave(Y, 9, sd + 31)) / 23.), 0 * X, sd + 32) - .5); v = v + .038 * ((d > -3) & (d <= 0)) * (bn(X, 0 * Y, 37, 9, sd + 33) > -.3) + .016 * ((d > -20 - 6 * bn(X, 0 * Y, 31, 9, sd + 34)) & (d <= -3)); 沿 = 深 * (.75 + .5 * bn(X, 0 * Y, 43, 9, sd + 35) + .25 * bn(X, 0 * Y, 9, 9, sd + 36)); v = v - .062 * ((d > 0) & (d < 沿 * .5)) - .040 * ((d >= 沿 * .5) & (d < 沿))
    for p, q in 阶.get(边名, ()): dx, dy, t = 线距(X, Y, p, q); 中 = (t > .02 + .05 * bn(X, Y, 13, 9, sd + 26)) & (t < .97 - .06 * bn(X, Y, 11, 9, sd + 27)); v = v - .030 * (中 & (np.hypot(dx, dy) < 26 + 5 * bn(X, Y, 19, 11, sd + 18)) & (距 > 6)) - .026 * (中 & (dy > 0) & (np.hypot(dx, dy) < 13 + 3 * bn(X, Y, 11, 9, sd + 19)))
    v = np.where(没 & ~(有 & (fu < 1.6)), 平均 - .020 + .040 * (向 - .5) + .22 * (大 - 平均) + .070 * np.clip(1 - 距 / 60., 0, 1) - .030 * np.clip((距 - 90) / 110., 0, 1) + .012 * (bn(X, Y, 43, 21, sd + 16) > .3) - .012 * (bn(X, Y, 33, 17, sd + 17) > .36), v)
    x, y, rx, ry = 疤; 号 = (k * 400 + (j - (~有) * 1) + 60).astype(int); _, 反 = np.unique(号, return_inverse=True); 反 = 反.reshape(X.shape); 数 = np.bincount(反.ravel()); 心x, 心y = np.bincount(反.ravel(), X.ravel()) / 数, np.bincount(反.ravel(), Y.ravel()) / 数; 选 = (np.abs(心x - x) < rx) & (np.abs(心y - y) < ry) & (数 > 300); z = m & 选[反] & (np.abs(X - x + .3 * (Y - y)) < rx * 1.05 + 6 * bn(0 * X, Y, 9, 13, sd + 24)) & (距 > 12) & ~(bn(X, Y, 13, 9, sd + 20) + .5 * bn(X, Y, 5, 5, sd + 21) > .62)      # 崩掉的是整块整块的：边顺着层和裂缝走; 面 = X - x + .5 * (Y - y) + 5 * wave(Y, 31, sd + 22); v = np.where(z, v * .35 + (平均 + .040) * .65 + .030 * (面 < -rx * .2) - .030 * (面 > rx * .42) + .012 * (bn(X, Y, 25, 17, sd + 23) > .25), v); 上 = m & ~z & np.roll(z, -3, 0); v = v + .034 * 上; print('崩', int(z.sum()), int((m & 选[反]).sum()), np.percentile(距[ok], (5, 50, 95)), float(v[z].mean()) if z.any() else 0, float(v[m].mean())); 影 = z & ~np.roll(z, 6, 0); v = v - .075 * 影; v = v - .030 * (z & ~影 & ~np.roll(z, 3, 1))
    if 边名 != '柱': 化 = np.clip((底 - 50 - Y + 16 * bn(X, Y, 23, 5, sd + 40)) / 14., 0, 1) if 边名 == '东' else 1.; v = v * 化 + l0 * (1 - 化)
    v = np.round(v / .0125) * .0125; col = np.stack([糊(lab[..., i], m, 12) for i in (1, 2)], -1); col[z] = col[z] * .45 + np.array([.054, .052]) * .55; B.a[m, :3] = KG.lab2rgb(np.stack([v, col[..., 0], col[..., 1]], -1)[m])
    边名 in 窟 and 洞里(B, 边名, 洞 & ok, 中值); assert (B.a[..., 3] == 原[..., 3]).all(); A[s] = B.a; print(边名, int(m.sum()), round(中值, 3))
def 洞里(B, 名, 洞, 平均):
    """窟窿：先是一圈洞壁的厚度，顶和离沟近的那一边暗、下沿擦着一点光；外头亮，天、两层远地、一条田埂。"""
    X, Y = B.X, B.Y; c = 窟[名]; 西 = 名 == '西'; 内 = 洞.copy(); n = 7 if 西 else 9
    for i in range(1, n + 1): 移 = np.roll(np.roll(洞, i, 0), -i if 西 else i, 1); 移[:, :1 if 西 else 0] = True; 内 &= 移 | ((X < 3) if 西 else (X > 1756)) & np.roll(洞, i, 0)
    内 &= (Y > c[1] + 8 + 2.5 * bn(X, 0 * Y, 11, 9, 7301)); 壁 = 洞 & ~内; g = 壁 & (np.roll(内, -2, 0) | np.roll(内, 2 if 西 else -2, 1)); 涂色(B, 壁, 平均 - .125 + .018 * (bn(X, Y, 9, 5, 7302) > .15), .045, .034); 涂色(B, g, 平均 - .02, .050, .046)
    天 = Y + .05 * X; 涂色(B, 内, .835 + .020 * (Y > c[1] + 26 + 2 * wave(X, 23, 7303)), .022, .070)
    for y, h, l, a, b, sd in ((376, 7, .770, .034, .066, 7304), (386, 5, .700, .040, .066, 7306), (397, 4, .610, .040, .066, 7308)):
        t = y + (h * .5) * wave(X, 37, sd) + 1.3 * wave(X, 9, sd + 1) + (3 * np.clip(np.sin(X / 13. + sd), .2, 1) if h == 7 else 0); q = 内 & (Y > t); 涂色(B, q, l + .022 * (Y < t + 1.4) - .018 * (bn(X, Y, 17, 3, sd + 9) > .3), a, b)
    q = 内 & (Y > 411 + 1.2 * wave(X, 13, 7310)); 涂色(B, q, .47 + .03 * (Y < 413), .044, .056)
def 篱(P):
    """荆条篱笆重编：桩子粗细高低不一，有一根歪了；条子绕着桩子一前一后，右头两层散了翘出来；左后方有光，桩子和条子朝上的边亮。"""
    x0, y0, x1, y1 = 0, 372, 56, 424; s = np.s_[y0:y1, x0:x1]; B = Board(x0, y0, x1 - x0, y1 - y0); B.a[...] = P[s]; X, Y = B.X, B.Y; 旧 = (B.a[..., 3] > 0) & (X < 46); B.a[旧] = 0; 脚 = 420
    桩 = ((2, 27, 1.6, .02), (11, 35, 2.0, -.05), (20, 25, 1.5, .10), (28, 31, 1.8, .02), (39, 22, 1.6, -.22))
    for i, (px, h, w, a) in enumerate(桩): cx = px + a * (脚 - Y) + .4 * wave(Y, 9, 7320 + i); q = (np.abs(X - cx) < w * .5 + .3) & (Y < 脚) & (Y > 脚 - h + .5 * (X - cx)); B.a[q, 3] = 255; 涂色(B, q, .245 + .10 * (X < cx - .2) + .05 * (Y < 脚 - h + 2), .030, .046)
    for i, (dy, r_, 翘) in enumerate(((4, 41, 0), (7, 43, .0), (10, 40, 0), (13, 43, .04), (16, 30, .0), (19, 34, -.10), (22, 17, -.06))):
        t = 脚 - dy - 1.1 * np.sin((X - 2) / 9. * math.pi + i * math.pi) - 翘 * np.maximum(X - 26, 0) * 2.2 * -1 * (-1 if 翘 < 0 else 1) - .4 * wave(X, 17, 7330 + i); 前 = np.sin((X - 2) / 9. * math.pi + i * math.pi) > -.55; q = (np.abs(Y - t) < 1.05) & (X < r_) & (Y < 脚); 桩在 = B.a[..., 3] > 0; q &= 前 | ~桩在; B.a[q, 3] = 255; 涂色(B, q, .29 + .11 * (Y < t - .1) + .03 * (cellrand(np.floor(X / 7), i + 0 * X, 7340) - .5), .034, .050)
    P[s] = B.a
def 画():
    段 = (('沟口', 0), ('半腰', 1040), ('沟底', 2080)); A = np.zeros((3160, 1760, 4), np.uint8)
    for n, y in 段:
        (O / n).mkdir(parents=True, exist_ok=True); o = O / n / '5_崖身.png'
        if not o.exists(): shutil.copy2(F / n / '5_崖身.png', o)
        a = np.array(Image.open(o).convert('RGBA')); A[y:y + a.shape[0]] = a
    崖(A, '西', 0, 430, ((250, 20), (740, 24), (1200, 20), (1640, 22)), -.05, 7201, (40, 590, 56, 60), 2184); 崖(A, '东', 1170, 1760, ((262, 22), (578, 30), (820, 24), (1330, 26), (1760, 28)), .06, 7241, (1676, 604, 74, 46), 2070); 崖(A, '柱', 340, 640, ((1920, 18),), .02, 7281, (520, 2060, 34, 40), 2284, 1764)
    for n, y in 段: h = Image.open(O / n / '5_崖身.png').size[1]; Image.fromarray(A[y:y + h]).save(F / n / '5_崖身.png')
    o = O / '沟口/6_后排.png'
    if not o.exists(): shutil.copy2(F / '沟口/6_后排.png', o)
    P = np.array(Image.open(o).convert('RGBA')); 篱(P); Image.fromarray(P).save(F / '沟口/6_后排.png')
if __name__ == '__main__': 画()
