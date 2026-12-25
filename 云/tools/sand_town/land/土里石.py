"""镇子地底下还剩的三处平石头、格子砖（陶瓦镇各块、槐树下的 main）。
  大石（2278～2384, 276～353）：原来一大片平色带个暗侧面 → 一块滑下来的砂岩：斜着的层理一道道、两条裂、下半截埋在土里。
  旧墙甲（2833～2972, 440～516）、旧墙乙（1088～1222, 540～602）：原来是一格格一样的砖 → 重垒，大小差得多，一段从左塌、一段中间塌穿。
在 埋石 之后跑，从 地面_新/打磨前/土里石/ 的原样重画。轮廓、走线不动。"""
from 埋物 import *; import shutil, 崖石, 埋石; from 地底 import 涂色, lab_; from 渠土 import 糊; from 崖砌 import 旧石; from pathlib import Path; from PIL import Image, ImageDraw
CL = Path(__file__).resolve().parents[4]; F = CL / '云/art/sand_town/逆光'; O = CL / '云/art/sand_town/地面_新/打磨前/土里石'
块_ = {'槐树下': (0, 0), '陶瓦镇/sand_tu_zhong': (0, 540), '陶瓦镇/sand_yaopo': (1440, -270), '陶瓦镇/sand_tu_dong': (1440, 680)}
def 圈(B, pts): z = np.zeros(B.X.shape, bool); z |= poly_(B, pts); return z
def poly_(B, pts):
    im = Image.new('1', (B.w, B.h)); ImageDraw.Draw(im).polygon([(x - B.x0, y - B.y0) for x, y in pts], fill=1); return np.array(im)
def 底色(B, m, 旧): lab = lab_(B); 好 = m & ~grow(旧, 3); 中 = np.median(lab[好], 0); 好 &= (np.abs(lab - 中) < (.05, .012, .012)).all(-1); return [糊(lab[..., i], 好, 40) for i in range(3)]
def 补土(B, z, q, sd, 移):
    """搬旁边同几层的真土过来（顺着层走），再按这里该有的深浅调一下，不留框。"""
    X, Y = B.X, B.Y; lab = lab_(B); 源 = lab.copy(); 做完 = ~z
    for dx, dy in 移:
        s = np.roll(np.roll(lab, dx, 1), dy, 0); g = np.roll(np.roll(~z & (B.a[..., 3] > 0), dx, 1), dy, 0); g &= (X >= B.x0 + max(dx, 0)) & (X < B.x0 + B.w + min(dx, 0)); Q = np.stack(q, -1); d = Q - np.roll(np.roll(Q, dx, 1), dy, 0); 偏 = np.abs(s - np.roll(np.roll(Q, dx, 1), dy, 0)); 净 = g & ~grow((偏[..., 1] > .009) | (偏[..., 2] > .010) | (偏[..., 0] > .055), 1); t = 净 & ~做完; 源[t] = (s + d)[t]; 做完 |= t
    剩 = ~做完; 源[剩] = np.stack(q, -1)[剩]; v = Y - .06 * X + 2.4 * wave(X, 47, sd); 源[..., 0] -= 剩 * (.016 * (np.mod(v, 21) < 3 + 2 * bn(X, Y, 19, 5, sd + 2)) - .008 * (bn(X, Y, 17, 4, sd + 3) > .2)); 涂色(B, z, 源[..., 0], 源[..., 1], 源[..., 2])
def 大石(B, m):
    X, Y = B.X, B.Y; 旧 = m & grow(圈(B, [(2260 + a, 260 + b) for a, b in ((18, 63), (31, 46), (49, 32), (65, 26), (80, 20), (98, 17), (116, 14), (121, 26), (125, 37), (123, 60), (104, 80), (74, 93), (42, 95), (27, 89), (25, 78))]), 2); q = 底色(B, m, 旧); 补土(B, 旧, q, 8101, ((-112, -5), (-104, 14), (100, 20), (-70, 30)))
    u, v = (X - 2331) * .94 - (Y - 314) * .34, (X - 2331) * .34 + (Y - 314) * .94                       # 顺着石头的长边
    形 = m & 圈(B, [(2280, 326), (2284, 313), (2297, 302), (2312, 293), (2328, 286), (2346, 279), (2362, 279), (2374, 286), (2380, 296), (2381, 309), (2374, 318), (2372, 333), (2352, 343), (2330, 350), (2304, 350), (2288, 343)]) ; 形 = 形 & (far(~形, 6) > 1.2 + 1.3 * bn(X, Y, 9, 7, 8110)); 埋 = Y > 338 + .10 * (X - 2331) * -1 + 3.2 * wave(X, 31, 8111) + 1.6 * wave(X, 9, 8112); 石 = 形 & ~埋
    w = u * -.0 + v + .16 * u + 2.2 * wave(u, 53, 8113) + .9 * wave(u, 11, 8114); e = np.array([-60, -22, -17, 1, 4, 60, 61, 62, 63, 64.]); i = np.clip(np.searchsorted(e, w.ravel()) - 1, 0, 8).reshape(w.shape); f, g = w - e[i], e[i + 1] - w; 硬 = np.array([.010, -.014, .004, -.018, -.004, 0, 0, 0, 0])[i]
    l = q[0] * .4 + .6 * .262 + .022 + 硬 + .026 * (v < -9 + 2.5 * wave(u, 23, 8130) + .12 * u) - .042 * np.clip((v + 4) / 40, -.2, 1) - .016 * np.clip(u / 50, -1, 1) + .020 * (f < 1.3) * (硬 > 0) * (bn(X, Y, 11, 5, 8115) > -.1) - .030 * (g < 1.4) * (硬 > 0) * (bn(X, Y, 15, 5, 8116) > -.35) + .010 * (bn(u, v, 17, 4, 8117) > .22) - .012 * (bn(u, v, 13, 5, 8118) > .28) - .022 * (bn(X, Y, 4, 3, 8119) > .46)
    k1 = u + 14 + .55 * v + 2.4 * wave(v, 19, 8120) + 1.2 * wave(v, 5, 8121); k2 = u - 24 - .35 * v + 2.0 * wave(v, 15, 8122) + 1.0 * wave(v, 5, 8123); 裂1, 裂2 = np.abs(k1) < .5 + .9 * np.clip((-v + 8) / 30, 0, 1), (np.abs(k2) < .8) & (v < 9 + 2 * wave(u, 5, 8124)); l = l - .016 * (k1 > 0) - .010 * (k2 > 0) + .018 * ((k1 < -1) & (k1 > -2.6) & (v < 6)); l = np.where(裂1 | 裂2, q[0] * .5 + .5 * .20, l)
    边 = 石 & ~np.roll(石, 1, 0); l = l + .034 * (边 & (bn(X, Y, 9, 9, 8125) > -.05)); 沿 = 形 & 埋 & (np.roll(石, 1, 0) | np.roll(石, 2, 0)); 崖石.调(B, m & ~石 & (np.roll(np.roll(石, 3, 0), 2, 1) | grow(石, 1)), -.024); 涂色(B, 石, np.maximum(l, .195), q[1] * .75 + .25 * .050, q[2] * .75 + .25 * .036); 崖石.调(B, m & 沿, .014)
    for x, y, a, b, sd, s in ((2286, 345, 15, 9, 1, .2), (2378, 336, 13, 9, 2, -.4), (2368, 344, 7, 5, 3, .2), (2302, 353, 8, 5, 4, 0.)): 埋石.崩石(B, m, x, y, a, b, 8140 + sd, s, float(q[0][int(y - B.y0), int(x - B.x0)]) + .022, .3, (float(q[1][int(y - B.y0), int(x - B.x0)]), float(q[2][int(y - B.y0), int(x - B.x0)])), a > 12)
def 旧墙(B, m, 圈点, 顶点, xa, xb, yb, sd, 序, 亮, 落, 移):
    X, Y = B.X, B.Y; 旧 = m & grow(圈(B, 圈点), 2); q = 底色(B, m, 旧); 补土(B, 旧, q, sd, 移); 顶 = np.interp(X, *zip(*顶点)) + 2.6 * wave(X, 21, sd + 5) + 1.4 * wave(X, 7, sd + 6); 里 = m & (Y < yb + 1) & (X > xa - 8) & (X < xb + 8); 看 = lambda p, x, y: float(p[int(np.clip(y - B.y0, 0, B.h - 1)), int(np.clip(x - B.x0, 0, B.w - 1))])
    def 垒():
        r = np.random.default_rng(sd + 10); y = yb + .5; k = 0; 全 = np.zeros(X.shape, bool)
        while y > 顶.min() - 4:
            h = 序[k % len(序)]; x = xa + r.uniform(-9, 4)
            while x < xb - 3:
                w = float(np.clip(h * r.choice([.85, 1.3, 1.7, 2.2, 2.8], p=[.2, .25, .25, .2, .1]), 7, 32)) + r.uniform(-1, 1); cx, cy = x + w / 2, y - h / 2 + r.uniform(-1, 1); 近 = cy - float(np.interp(cx, X[0], 顶[0])); 少, 歪, 差, 高 = r.uniform(), r.uniform(-.24, .24), r.uniform(-.022, .022), h - r.uniform(-.6, 1.6)
                if 近 > 0 and cx < xb - w * .3 + 2 and not (近 < 11 and 少 < .28) and 少 > .035: 全 |= 旧石(B, 里, cx, cy, w - .6, 高, sd + 20 + k * 40 + int(x - xa), 歪 if 近 < 8 else 歪 * .2, 看(q[0], cx, cy) + 亮 + 差 - .012 * (cy > yb - 14), (看(q[1], cx, cy) + .002, 看(q[2], cx, cy) - .002))
                x += w + r.uniform(-.3, 1.6)
            y -= h - .4; k += 1
        return 全
    k0 = B.a.copy(); 全 = 垒(); B.a[...] = k0; 坑 = 里 & (全 | grow(全, 1) & (bn(X, Y, 7, 5, sd + 7) > -.15) | grow(全, 5) & erode(grow(全, 5), 5)); 涂色(B, 坑, np.maximum(q[0] - .040 + .010 * (bn(X, Y, 9, 4, sd + 8) > .2), .165), q[1], q[2]); 垒()
    沿 = yb - 3 + 2.6 * wave(X, 19, sd + 9) + 1.6 * wave(X, 6, sd + 11); 涂色(B, 里 & (Y > 沿) & (Y < yb + 2), q[0] + .012 * (Y < 沿 + 1.3) - .012 * (bn(X, Y, 9, 3, sd + 12) > .15), q[1], q[2])
    for n, (x, y, a, b, s) in enumerate(落): 埋石.崩石(B, m, x, y, a, b, sd + 700 + n, s, 看(q[0], x, y) + 亮 + .006, .25, (看(q[1], x, y), 看(q[2], x, y)), a > 12)
def 开(x0, y0, x1, y1, 图):
    B = Board(x0, y0, x1 - x0, y1 - y0); B.a[...] = 0; 存 = []
    for k, (px, py) in 块_.items():
        if k not in 图: continue
        a = 图[k]; X0, X1, Y0, Y1 = max(px, x0), min(px + a.shape[1], x1), max(py, y0), min(py + a.shape[0], y1)
        if X0 >= X1 or Y0 >= Y1: continue
        g = (np.s_[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0], np.s_[Y0 - py:Y1 - py, X0 - px:X1 - px]); v = a[g[1]]; z = v[..., 3] > 0; B.a[g[0]][z] = v[z]; 存.append((k, g, z))
    return B, 存
def main():
    图 = {}
    for k in 块_:
        f, o = F / k / 'main.png', O / k.split('/')[-1] / 'main.png'
        if not f.exists(): continue
        if not o.exists(): o.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, o)
        图[k] = np.array(Image.open(o).convert('RGBA'))
    for 窗, 画 in (((2240, 240, 2430, 390), 大石), ((2680, 400, 3020, 560), lambda B, m: 旧墙(B, m, [(2820 + a, 420 + b) for a, b in ((12, 68), (38, 56), (48, 41), (86, 20), (140, 18), (145, 30), (156, 50), (158, 72), (160, 82), (146, 96), (14, 99))], [(2830, 505), (2846, 492), (2864, 480), (2884, 462), (2906, 451), (2930, 443), (2952, 447), (2972, 456)], 2838, 2968, 513, 8200, [15, 9, 13, 11, 6, 12, 9, 8], .020, ((2836, 511, 14, 9, .3), (2826, 514, 8, 5, -.2), (2848, 507, 9, 7, .8)), ((134, 8), (134, -14), (120, 26)))),
                  ((1050, 500, 1260, 640), lambda B, m: 旧墙(B, m, [(1060 + a, 510 + b) for a, b in ((26, 76), (52, 64), (80, 42), (94, 28), (146, 28), (160, 40), (165, 58), (163, 88), (55, 94), (28, 88))], [(1086, 588), (1104, 566), (1122, 553), (1140, 556), (1152, 576), (1168, 582), (1184, 566), (1200, 549), (1222, 553)], 1094, 1220, 599, 8400, [13, 8, 15, 10, 7, 12, 9], .022, ((1158, 594, 17, 11, .35), (1147, 598, 9, 6, -.3), (1172, 597, 10, 7, .1), (1090, 598, 11, 7, .2)), ((0, -62), (0, 70), (-90, 0), (90, 0))))):
        B, 存 = 开(*窗, 图); ok = B.a[..., 3] > 0; al = B.a[..., 3].copy(); 画(B, ok); assert (B.a[..., 3] == al).all()
        for k, g, z in 存: v = 图[k][g[1]]; c = (v != B.a[g[0]]).any(-1) & z; v[z] = B.a[g[0]][z]; print(k, int(c.sum()))
    for k, a in 图.items(): Image.fromarray(a).save(F / k / 'main.png')
if __name__ == '__main__': main()
