"""大崖上两处石头（槐树下、陶瓦镇 sand_yaopo 的 cliff）。
  旧护墙（1602～1728, 206～286）：原来石头一样浅、一圈细缝，像贴上去的砖。拆了重垒：大小差得多，下头大上头小，缝里是黑的潮土，顶上几块歪了、掉了。
  鼓楼崖脚那堆石头（1511～1610, 145～181）：原来是平涂的多边形，换成有裂有棱、半埋在碎土里的。
在 大崖、后壁 之后跑，从 地面_新/打磨前/崖砌/ 的原样重画。轮廓、台阶、走线不动。"""
from 埋物 import *; import shutil, 崖石, 埋石; from 地底 import 涂色, lab_; from 渠土 import 糊; from pathlib import Path
CL = Path(__file__).resolve().parents[4]; F = CL / '云/art/sand_town/逆光'; O = CL / '云/art/sand_town/地面_新/打磨前/崖砌'; 块_ = {'陶瓦镇/sand_yaopo': (1440, -270), '槐树下': (0, 0)}
x0, y0, x1, y1 = 1360, -20, 1820, 330
def 旧石(W, m, x, y, w, h, sd, 斜, l, 色):
    """垒墙的石头，正对着看：角磨圆了，面上有凿痕和磕掉的坑，上沿断续一线光，下沿收暗。"""
    X, Y = W.X, W.Y; r = np.random.default_rng(sd); c, s = math.cos(斜), math.sin(斜); u, v = (X - x) * c + (Y - y) * s, -(X - x) * s + (Y - y) * c; u = u + 1.1 * bn(X, Y, 7, 5, sd + 1); v = v + 1.0 * bn(X, Y, 8, 4, sd + 2) + r.uniform(-.07, .07) * u; p, q = r.uniform(3, 6), r.uniform(2.6, 4.5)
    z = m & ((np.abs(u) / (w / 2)) ** p + (np.abs(v) / (h / 2)) ** q < 1) & ~((r.choice([-1, 1]) * u / (w / 2) + r.choice([-1, 1]) * v / (h / 2)) > r.uniform(1.15, 1.8)); 上, 下 = z & ~np.roll(z, 1, 0), z & ~np.roll(z, -2, 0)
    L = l + .016 * (v < -h * .14 + 1.3 * wave(u, 9, sd + 3)) - .020 * (v > h * .20 + 1.4 * wave(u, 11, sd + 4)) + .012 * (bn(u, v, 11, 2.4, sd + 5) > .2) - .016 * (bn(u, v, 9, 2.4, sd + 6) > .27) - .012 * (u > w * .28 + 1.6 * wave(v, 5, sd + 7)) + .040 * (上 & (bn(X, Y, 7, 7, sd + 8) > -.08)) - .028 * 下 - .034 * (bn(X, Y, 4, 3, sd + 11) > .40)
    if r.uniform() < .5 and w > 13: k = w * r.uniform(-.25, .25) + r.uniform(-.6, .6) * v + 1.2 * wave(v, 4, sd + 9); L = L - .048 * ((np.abs(u - k) < .7) & (v * r.choice([-1, 1]) < h * r.uniform(0, .4)))
    崖石.调(W, m & ~z & (np.roll(z, 1, 0) | np.roll(z, 2, 0) | np.roll(z, 1, 1)), -.024); 涂色(W, z, L, *色); return z
def 护墙(B, m, 底):
    X, Y = B.X, B.Y; xa, xb, yb = 1598, 1730, 287; 顶 = np.interp(X, [xa, 1612, 1630, 1652, 1674, 1700, 1722, xb], [276, 262, 250, 232, 219, 209, 212, 222]) + 3 * wave(X, 23, 7101) + 1.6 * wave(X, 7, 7102)
    里 = m & (Y < yb + 1) & (X > xa - 6) & (X < xb + 5); lab = lab_(B); 底a, 底b = 糊(lab[..., 1], m, 16), 糊(lab[..., 2], m, 16); 看 = lambda q, x_, y_: float(q[int(np.clip(y_ - y0, 0, B.h - 1)), int(np.clip(x_ - x0, 0, B.w - 1))])
    def 垒():                                               # 从底下往上：底下一层高的，夹一层塞缝的薄石；越到顶越歪、越缺
        r = np.random.default_rng(7110); y = yb + .5; k = 0; 全 = np.zeros(X.shape, bool)
        while y > 206:
            h = [16, 9, 14, 12, 6, 13, 10, 8, 11, 7][k % 10]; x = xa + r.uniform(-9, 3)
            while x < xb - 3:
                w = float(np.clip(h * r.choice([.85, 1.3, 1.7, 2.3, 2.9], p=[.2, .25, .25, .2, .1]), 7, 33)) + r.uniform(-1, 1); cx, cy = x + w / 2, y - h / 2 + r.uniform(-1, 1); 近 = cy - float(np.interp(cx, X[0], 顶[0])); 少, 歪, 亮, 高 = r.uniform(), r.uniform(-.22, .22), r.uniform(-.026, .022), h - r.uniform(-.6, 1.6)
                if 近 > 0 and cx < xb - w * .3 + 2 and not (近 < 12 and 少 < .25): 全 |= 旧石(B, 里, cx, cy, w - .6, 高, 7120 + k * 40 + int(x - xa), 歪 if 近 < 8 else 歪 * .2, 看(底, cx, cy) - .012 + 亮 - .016 * (cy > 268), (看(底a, cx, cy) - .002, 看(底b, cx, cy) - .004))
                x += w + r.uniform(-.3, 1.6)
            y -= h - .4; k += 1
        return 全
    k0 = B.a.copy(); 全 = 垒(); B.a[...] = k0; 坑 = 里 & (全 | grow(全, 1) & (bn(X, Y, 7, 5, 7105) > -.15) | grow(全, 5) & erode(grow(全, 5), 5)); 涂色(B, 坑, 底 - .074 + .012 * (bn(X, Y, 9, 4, 7107) > .2), 底a, 底b - .003); 垒()
    沿 = yb - 3 + 2.6 * wave(X, 19, 7112) + 1.6 * wave(X, 6, 7113) + 1.2 * bn(X, 0 * Y, 3, 3, 7114); 涂色(B, m & (Y > 沿) & (Y < yb + 2) & (X > xa - 8) & (X < xb + 6), 底 + .012 * (Y < 沿 + 1.3) - .016 * (bn(X, Y, 9, 3, 7115) > .15), 底a, 底b)      # 墙脚让土埋住一截
    for x, yy, w, h, sd, a in ((1609, 282, 17, 10, 1, .3), (1594, 284, 11, 7, 2, -.2), (1623, 283, 12, 8, 3, .5), (1600, 274, 9, 6, 4, .9), (1583, 285, 7, 4, 5, 0.)): 埋石.崩石(B, m & (Y < yb), x, yy - 2, w, h, 7600 + sd, a, float(np.interp(x, X[0], 底[int(yy - y0)])) - .006, .2, (看(底a, x, yy) - .002, 看(底b, x, yy) - .002), w > 12)
    影 = m & ~全 & (X > xb - 4) & (X < xb + 9 + 5 * bn(X, Y, 9, 9, 7111)) & (Y > 顶 + 3) & (Y < yb); 崖石.调(B, 影, -.018)
def 脚石(B, m, 底):
    X, Y = B.X, B.Y; 旧 = np.zeros(X.shape, bool)              # 崖面.py 那四块的准确轮廓，再加它们投在崖上的影子
    for x, yb, w, h, sd, f in ((1584, 180, 44, 34, 2201, 1), (1540, 181, 34, 21, 2203, -1), (1561, 181, 24, 13, 2205, 1), (1518, 181, 15, 9, 2207, 1)):
        q = Board(x0, y0, x1 - x0, y1 - y0); q.a[...] = 0; 崖石.块(q, (Y < 181), x, yb, w, h, sd, .485, 1.25, flip=f); z = (q.a != 0).any(-1); 旧 |= z | np.roll(np.roll(z, 7, 1), 2, 0) & (Y < 179.5)
    旧 = grow(旧, 1) & m & (Y < 180.5); lab = lab_(B); 好 = m & ~grow(旧, 1) & (Y > 100) & (Y < 179); q = [糊(lab[..., i], 好, 30) for i in range(3)]; 层 = Y + .045 * X + 2 * wave(X, 37, 7208); 涂色(B, 旧, q[0] + .012 * (np.mod(层, 13) < 4) * (bn(X, Y, 21, 4, 7209) > -.1) - .012 * (bn(X, Y, 15, 4, 7210) > .2), q[1], q[2]); m2 = m & (Y < 180.5)
    堆 = m2 & (X > 1503) & (X < 1614) & (Y > 180 - np.interp(X, [1503, 1520, 1545, 1572, 1592, 1612], [0, 4, 8, 13, 10, 0]) - 2 * wave(X, 13, 7204) - 1.2 * wave(X, 5, 7205)); 涂色(B, 堆, q[0] - .040 + .014 * (bn(X, Y, 11, 3, 7206) > .1) - .014 * (bn(X, Y, 9, 3, 7207) > .25), q[1], q[2])
    for x, y, w, h, sd, a, dl, e in ((1585, 160, 41, 33, 1, .10, .040, .12), (1561, 170, 25, 18, 2, -.25, .018, .16), (1542, 169, 31, 21, 3, .16, .038, .2), (1603, 173, 21, 13, 4, .35, .0, .2), (1572, 176, 17, 9, 5, 0., .030, .25), (1519, 176, 15, 9, 6, -.2, .026, .3), (1530, 178, 9, 5, 7, .3, .010, .3), (1508, 178, 6, 4, 8, 0., .016, .2)):
        k = B.a.copy(); 埋石.崩石(B, m2, x, y, w, h, 7700 + sd, a, .435 + dl, e, (.055, .042), w > 14); z = (B.a != k).any(-1) & (np.abs(X - x) < w * .6); 崖石.调(B, z & ((X - x) / w + (Y - y) / h > .30 + .12 * bn(X, Y, 7, 5, 7730 + sd)), -.040); 崖石.调(B, z & ~np.roll(z, 1, 0) & (Y < y) & (bn(X, Y, 7, 7, 7740 + sd) > -.1), .030)
def main():
    B = Board(x0, y0, x1 - x0, y1 - y0); B.a[...] = 0; 存 = []; 换 = (r"    护墙\(B, m, 底, 1602.*?\)\n", ''); 有, 无 = 埋石.重出('大崖', ()), 埋石.重出('大崖', (换,))
    for k, (px, py) in 块_.items():
        f, o = F / k / 'cliff.png', O / k.split('/')[-1] / 'cliff.png'
        if not o.exists(): o.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, o)
        a = np.array(Image.open(o).convert('RGBA')); n = k.split('/')[-1]; e = (有[n] != 无[n]).any(-1); print(k, '护墙', int(e.sum()), '后来又改过', int((e & (a != 有[n]).any(-1)).sum())); a[e] = 无[n][e]
        X0, X1, Y0, Y1 = max(px, x0), min(px + a.shape[1], x1), max(py, y0), min(py + a.shape[0], y1); g = (np.s_[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0], np.s_[Y0 - py:Y1 - py, X0 - px:X1 - px]); v = a[g[1]]; z = v[..., 3] > 0; B.a[g[0]][z] = v[z]; 存.append((f, a, g, z))
    X, Y = B.X, B.Y; ok = B.a[..., 3] > 0; al = B.a[..., 3].copy(); lab = lab_(B); m = ok & (lab[..., 0] > .24) & (lab[..., 0] < .55) & (lab[..., 1] > .022); 级 = np.floor((Y - 183.2) / 8.08); 梯 = (np.abs(X - 1603 - 7.13 * 级) < 7) & (X > 1590) & (X < 1712) & (Y > 180)
    底 = 糊(lab[..., 0], m & ~梯, 16); 护墙(B, ok & ~梯 & (m | (lab[..., 0] < .30)), 底); 脚石(B, ok, 底); assert (B.a[..., 3] == al).all()
    for f, a, g, z in 存: a[g[1]][z] = B.a[g[0]][z]; Image.fromarray(a).save(f)
if __name__ == '__main__': main()
