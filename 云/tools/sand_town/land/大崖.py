"""镇上大土崖（槐树下/cliff、陶瓦镇/sand_yaopo/cliff，镇 900～2130）：层、裂缝、洞都在了，远看还是一整面。加几样大的、有来历的：
三道挑出来的硬土檐（一块块断开，檐底下压着深影子）、一段塌了半截的旧护墙、再加一口塌了的老窑（里头剩一摞瓦坯）。
在 石阶下.py 之后跑。只画在土上，台阶、洞、梯子、架子不动。从 地面_新/打磨前/大崖/ 的原样重画。"""
from 埋物 import *; import shutil, 崖石, 土层, 桥石; from pathlib import Path
from 渠土 import 糊
CL = Path(__file__).resolve().parents[4]; T = CL / '云/art/sand_town/逆光'; S = CL / '云/art/sand_town/地面_新/打磨前/大崖'; 块_ = {'槐树下': (0, 0), '陶瓦镇/sand_yaopo': (1440, -270)}; x0, y0, x1, y1 = 880, 8, 2200, 404
def lab_(P): return KG.rgb2lab(P.a[..., :3])
def 上色(B, q, l, a, b): B.a[q, :3] = KG.lab2rgb(np.stack([np.broadcast_to(v, B.X.shape) for v in (np.round(np.asarray(l) / .0125) * .0125, a, b)], -1)[q])
def 层线(X, xm): f = lambda x: .045 * x + 8 * wave(x, 211, 6100) + 3.4 * wave(x, 67, 6101); return f(np.full(X.shape, float(xm))) - f(X)      # 和土层平行的一条线
def 檐(B, m, 底l, xa, xb, y, 厚, 探, sd):
    """挑出来的一条硬土：顶上接光，正面一块一块断开、厚薄不一，断口往里缩；底下的影子一截深一截浅。两头慢慢没进崖里。"""
    X, Y = B.X, B.Y; xm = (xa + xb) / 2; r = np.random.default_rng(sd); J = [xa]
    while J[-1] < xb: J.append(J[-1] + r.choice([7, 19, 36, 66], p=[.20, .26, .32, .22]) * r.uniform(.8, 1.2))
    J = np.array(J); xx = X + 1.6 * wave(Y, 9, sd) + .25 * (Y - y); i = np.clip(np.searchsorted(J, xx.ravel(), 'right') - 1, 0, len(J) - 2).reshape(X.shape); f, g = xx - J[i], J[i + 1] - xx; R = lambda n: cellrand(i, 0 * i, sd + n); 收 = np.clip(np.minimum(X - xa, xb - X) / 46., 0, 1) ** .7
    顶 = y + 层线(X, xm) + 2.4 * (R(1) - .5) + 1.0 * wave(X, 7, sd + 2); h = 厚 * 收 * (.40 + 1.0 * R(3)) * (1 + .22 * wave(X, 41, sd + 13)) + 1.3 * wave(X, 11, sd + 4); 缺 = R(5) > .88; h = np.where(缺, h * .35, h); t = Y - 顶; 面 = m & (t >= 0) & (t < h) & (h > 2) & (X > xa) & (X < xb)
    l = 底l + .030 + .026 * (R(6) - .5) + .040 * (t < 1.4 + 1.5 * R(7)) - .034 * (h - t < 2) - (.012 + .034 * (R(12) > .45)) * (f < 1.1 + .8 * (t > h * .5)) + .012 * ((f >= 1.9) & (f < 3.2)) * (R(12) > .45) - .014 * (g < 2.2) - .016 * (bn(X + 60 * R(8), Y, 13, 5, sd + 9) > .35)
    深 = 探 * 收 * (.5 + .8 * R(10)) + 1.5 * bn(X, 0 * Y, 9, 9, sd + 11); 影 = m & ~面 & (t >= h - .5) & (t < h + 深) & (X > xa + 8) & (X < xb - 8); lab = lab_(B); 上色(B, 影, np.minimum(lab[..., 0], 底l) - np.where(t < h + 深 * .5, .066, .036), lab[..., 1], lab[..., 2]); 上色(B, 面, l, lab[..., 1] * .5 + .5 * .046, lab[..., 2] * .5 + .5 * .040)
def 护墙(B, m, 底l, xa, xb, ya, yb, sd):
    """旧护墙：从前怕这一片塌，拿石头垒过。左头塌了，石头滚在脚下，露出后头潮的土；右头还咬在崖里。"""
    X, Y = B.X, B.Y; M = 桥石.层砌(sd, ya - 6, [8, 10, 11, 13], (1.1, 2.5), x0=xa - 40, x1=xb + 40, n=18)(X, Y + 1.6 * wave(X, 53, sd + 1) - .02 * (X - xa), gap=(.4, 1.3), rad=(1.6, 4.5), rough=.9)
    顶 = np.interp(M.cx, [xa, xa + 18, xa + 40, xa + 62, xb - 30, xb], [yb - 8, yb - 24, yb - 34, ya + 14, ya, ya + 5]) + 10 * (M.R(71) - .5); 右 = xb + 16 * (M.R(72) - .5) - 5; 在 = m & (M.cy > 顶) & (M.cx < 右) & (M.cx > xa) & (M.cy > ya + 1) & (Y < yb) & ~((M.R(73) > .90) & (M.cy < 顶 + 24)); 石 = 在 & (M.d > 0)
    潮 = m & ~在 & (Y > ya + 2 + 5 * bn(X, Y, 21, 9, sd + 2)) & (Y < yb) & (X > xa - 4 + 7 * bn(X, Y, 9, 13, sd + 3)) & (X < xa + 78) & (np.interp(X, [xa, xa + 78], [ya + 22, ya]) < Y); 崖石.调(B, 潮, -.034 - .014 * (bn(X, Y, 15, 6, sd + 4) > .2)); 在 &= ~((bn(X, Y, 9, 7, sd + 7) + .5 * bn(X, Y, 4, 4, sd + 8) > .30 + .11 * np.minimum(np.minimum(X - xa, xb - X) / 3., np.minimum((Y - 顶) / 2., (yb - Y) / 2.5)).clip(0, 9))); 石 &= 在; 右影 = m & ~在 & (np.roll(在, 2, 1) | np.roll(在, 2, 0)); 崖石.调(B, 右影, -.016)
    A = .26 + .4 * np.clip((xb - M.cx) / (xb - xa), 0, 1); l = np.where(石, 底l + .012 + 桥石.石光(M, X, Y, A, .62), 底l - .055) - .016 * np.clip((Y - yb + 12) / 12, 0, 1); 上色(B, 在, l, .052 + .006 * (M.R(74) > .7), .042)
    r = np.random.default_rng(sd + 5)
    for n in range(9): x = xa - 6 + 74 * r.uniform(0, 1) ** 1.2; w = r.uniform(6, 15); 崖石.块(B, m, x, yb + r.uniform(-1, 3) + (3 if n > 5 else 0), w, w * r.uniform(.55, .8), sd + 10 + n, float(底l[int(yb - y0) - 6, int(x - x0)]) + r.uniform(-.045, -.01), .42, None, 1 if n % 3 else -1)
    影 = m & ~在 & (Y >= yb) & (Y < yb + 5 + 2 * bn(X, Y, 11, 5, sd + 6)) & (X > xa - 6) & (X < xb); 崖石.调(B, 影 & (lab_(B)[..., 0] > 底l - .05), -.026)
def 瓦坯(B, m, x, yb, w, h, sd):
    """一摞没进窑烧的瓦坯：弯的薄片一片扣一片，摞得有点歪，颜色比烧过的灰黄。"""
    X, Y = B.X, B.Y; n = np.floor((yb - Y - 2.2 * (1 - ((X - x) / (w / 2)).clip(-1, 1) ** 2)) / 3.); t = np.mod(yb - Y - 2.2 * (1 - ((X - x) / (w / 2)).clip(-1, 1) ** 2), 3.); o = 2.6 * (cellrand(n, 0 * n, sd) - .5) + .05 * w * np.sin(n * .5); z = m & (n >= 0) & (n < h / 3) & (np.abs(X - x - o) < w / 2 - 1.4 * cellrand(n, 0 * n, sd + 1)) & ~((n > h / 3 - 3) & (X > x + 3))
    上色(B, m & ~z & np.roll(z, 2, 1), .215, .044, .030); 上色(B, z, .375 + .045 * (cellrand(n, 0 * n, sd + 2) - .5) - .060 * (t < 1) * (bn(X, 7 * n, 7, 5, sd + 3) > -.35) + .022 * (t >= 2) - .040 * (X - x - o > w * .22) - .02 * (X - x - o < -w * .36), .044, .040)
def 老窑(B, m, 底l, cx, yb, w, h, sd):
    """塌了的老窑：半圈砖拱剩左边那大半，右边压在滑下来的土底下；里头一摞没烧的瓦坯，地上是拱上掉下来的窑砖。"""
    X, Y = B.X, B.Y; u, v = (X - cx) / (w / 2), (yb - Y) / h; R_ = np.sqrt(u ** 2 + np.clip(v, 0, 9) ** 2 * (1 + .1 * u)); 角 = np.arctan2(np.clip(v, 0, 9), -u); 内 = m & (R_ < 1) & (Y < yb); k = np.floor(角 / .118); 厚_ = 8. / w * 2; 砖 = m & (R_ >= 1) & (R_ < 1 + 厚_ * (.9 + .35 * cellrand(k, 0 * k, sd))) & (Y < yb) & (角 < 2.25 + .12 * cellrand(k, 0 * k, sd + 1)) & (cellrand(k, 0 * k, sd + 2) < .93)
    滑 = yb - h * np.interp(X, [cx - w * .12, cx + w * .12, cx + w * .38, cx + w * .62], [-.05, .16, .74, 1.15]) + 1.6 * bn(X, 0 * Y, 13, 9, sd + 3); 土_ = 内 & (Y > 滑)
    lab = lab_(B); 上色(B, 内, .222 + .030 * (v < .5) * (u < .2) + .020 * (bn(X, Y, 15, 7, sd + 4) > .2), .044, .030); 焦 = m & ~内 & ~砖 & (R_ < 1.5 + .35 * bn(X, Y, 19, 9, sd + 5)) & (v > .5) & (np.abs(u) < .8); 崖石.调(B, 焦, -.030); 崖石.调(B, m & ~内 & ~砖 & grow(砖, 2), -.032)
    瓦坯(B, 内 & ~土_, cx - w * .27, yb, 19, 27, sd + 40)
    r = np.random.default_rng(sd + 41)                     # 塌下来的窑砖：拱上掉的，方头方脑，歪在地上摞着
    for x, y, bw, bh, a in ((-33, 0, 10, 5, .1), (-3, 0, 11, 5, -.06), (7, -1, 9, 5, .22), (1, -5, 10, 5, .35), (-38, -4, 7, 5, -.5), (12, -6, 9, 5, -.3)):
        c_, s_ = math.cos(a), math.sin(a); px, py = X - cx - x, Y - (yb - 3 + y); p, q_ = px * c_ + py * s_, -px * s_ + py * c_; z = 内 & (np.abs(p) < bw / 2) & (np.abs(q_) < bh / 2); 上色(B, 内 & ~z & np.roll(np.roll(z, 1, 0), 1, 1), .205, .044, .030); 上色(B, z, .335 + r.uniform(-.02, .03) + .045 * (q_ < -bh / 2 + 1.2) - .035 * (p > bw / 2 - 2), .062, .046)
    f = np.mod(角 / .118, 1); l = 底l - .012 + .05 * (cellrand(k, 0 * k, sd + 6) - .5) + .034 * (R_ > 1 + 厚_ * .72) - .036 * (R_ < 1 + 厚_ * .18) - .05 * (f < .13) - .03 * (角 > 1.7); 上色(B, 砖, l, .058, .044)
    d = Y - 滑; 上色(B, 土_, 底l - .030 + .034 * (d < 1.6) - .022 * (d > 9 + 5 * bn(X, Y, 11, 7, sd + 7)) + .018 * (bn(X, Y, 7, 4, sd + 8) > .4), .052, .036)
    r = np.random.default_rng(sd + 9)
    for n in range(7): x = cx + w * r.uniform(-.1, .5); q = 6 + 5 * r.uniform(); y = yb - h * np.interp(x, [cx - w * .12, cx + w * .12, cx + w * .38, cx + w * .62], [0, .14, .70, 1.1]) * r.uniform(.2, .95) + 2; 崖石.块(B, 土_, x, y, q, q * .62, sd + 20 + n, float(底l[int(yb - y0) - 6, int(cx - x0)]) - .03, .38, None if n % 2 else 集桥.STONE, 1)
    沿 = m & (Y >= yb) & (Y < yb + 2.4 + 1.3 * bn(X, 0 * Y, 9, 9, sd + 10)) & (np.abs(u) < 1.12); 上色(B, 沿, 底l + .034 - .03 * (u > .5), .048, .042); 崖石.调(B, m & ~沿 & np.roll(沿, 3, 0) & (Y > yb), -.036)
def 画():
    B = Board(x0, y0, x1 - x0, y1 - y0); B.a[...] = 0; 存 = []
    for k, (px, py) in 块_.items():
        f = T / k / 'cliff.png'; o = S / k.split('/')[-1] / 'cliff.png'
        if not o.exists(): o.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, o)
        a = np.array(Image.open(o).convert('RGBA')); X0, X1, Y0, Y1 = max(px, x0), min(px + a.shape[1], x1), max(py, y0), min(py + a.shape[0], y1); g = (np.s_[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0], np.s_[Y0 - py:Y1 - py, X0 - px:X1 - px]); v = a[g[1]]; z = v[..., 3] > 0; B.a[g[0]][z] = v[z]; 存.append((f, a, g, z))
    X, Y = B.X, B.Y; ok = B.a[..., 3] > 0; 原 = B.a.copy(); lab = lab_(B); 土 = ok & (lab[..., 0] > .27) & (lab[..., 0] < .50) & (lab[..., 1] > .030) & (lab[..., 1] < .075); 硬 = ok & ~grow(土, 1) | ~ok; m = 土 | ok & ~grow(硬, 1) & (lab[..., 0] > .25); 级 = np.floor((Y - 183.2) / 8.08); m &= ~((np.abs(X - 1603 - 7.13 * 级) < 6.2) & (X > 1590) & (X < 1712)); 底 = 糊(lab[..., 0], 土, 16)
    for A in ((968, 1186, 233, 11, 11, 6901), (1560, 1772, 137, 12, 14, 6911), (1330, 1520, 60, 9, 9, 6921), (1772, 1990, 176, 11, 12, 6931)): 檐(B, m, 底, *A)
    护墙(B, m, 底, 1602, 1728, 206, 286, 6951)
    老窑(B, m | ok & (np.abs(X - 1884) < 50) & (Y > 104) & (Y < 166), 底, 1884, 158, 84, 46, 6971)
    assert (B.a[..., 3] == 原[..., 3]).all(); c = (B.a != 原).any(-1); print('大崖', int(c.sum()))
    for f, a, g, z in 存: a[g[1]][z] = B.a[g[0]][z]; Image.fromarray(a).save(f)
if __name__ == '__main__': 画()
