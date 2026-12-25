"""晒场最前面的矮东西：两捆割下来的草，挨着一只倒扣的旧筐。整件压在屏幕底边，最高的地方到不了她的膝盖。画法和别的前景一样（前景/重画.py）。
python3 -B 草捆.py 夹  → 夹/前景_草捆.png、前景_草捆_傍晚.png"""
import sys, math; from pathlib import Path; sys.dont_write_bytecode = True
sys.path[:0] = [str(Path(__file__).resolve().parents[1] / '前景')]
import numpy as np; from PIL import Image; import 重画 as 重, 笔; from 重画 import F, 席, 绳, 土, 黑洞, 木
W, H = 236, 78
def 捆(s, x, y, 长, 粗, 斜, z, seed, 朝=1):
    """一捆草：躺着。朝 = 割口朝哪边。割口那头齐，绳子勒出一道细腰，过了腰往外炸开，穗子沉，往下弯。"""
    r = np.random.default_rng(seed); c, e = math.cos(斜), math.sin(斜); n = int(粗 * 1.7); 序 = sorted(range(n), key=lambda i: -abs(2 * (i + .5) / n - 1) + r.uniform(-.25, .25))
    for i in 序:
        o = 2 * (i + .5) / n - 1; o = np.clip(o + r.uniform(-.07, .07), -1, 1); 深 = math.sqrt(max(1 - o * o, 0)); 末 = r.uniform(.72, 1.04); 弯 = r.uniform(2, 9); P = []; tt = r.choice([-.16, -.08, 0, .06, .13], p=[.15, .25, .25, .2, .15])
        for t in np.linspace(-1, 末, 10):      # t：-1 割口，1 穗
            束 = np.interp(t, [-1, -.62, -.34, -.12, .3, 1], [.86, .82, .50, .74, 1.0, 1.42]); u = t * 长 / 2 * -朝; v = o * 粗 / 2 * 束 + 弯 * max(t - .3, 0) ** 2 * 1.6; P.append((x + u * c - v * e, y + u * e + v * c))
        s.tube(P, 2.6, 1.7, 席, z + 粗 * .40 * 深, tt - .05 * o, flat=.7)
        if i % 3 == 0:                          # 穗：一粒粒挨着
            (x0, y0), (x1, y1) = P[-2], P[-1]; l = math.hypot(x1 - x0, y1 - y0); dx, dy = (x1 - x0) / l, (y1 - y0) / l
            for k in range(4): s.stone(x1 - dx * k * 2.7 - dy * (k % 2 - .5) * 2.2, y1 - dy * k * 2.7 + dx * (k % 2 - .5) * 2.2, 2.2, 1.8, 1.6, 席, z + 粗 * .40 * 深 + 2, .10 + .05 * (k % 2), 2, 0)
    for k in (-2.4, .3, 3.0):
        u = (-.34 * 长 / 2) * -朝 + k; s.tube([(x + (u + 2.2 * (1 - (v / (粗 * .27)) ** 2)) * c - v * e, y + (u + 2.2 * (1 - (v / (粗 * .27)) ** 2)) * e + v * c) for v in np.linspace(-粗 * .27, 粗 * .27, 7)], 2.8, None, 绳, z + 粗 * .40 + 4, .10, twist=4)
    X, Y = x + 朝 * 长 / 2 * c, y + 朝 * 长 / 2 * e
    for i in range(int(粗 * 1.1)): g, h = r.uniform(0, 6.283), r.uniform(0, 1) ** .5; s.stone(X + math.cos(g) * h * 粗 * .13, Y + math.sin(g) * h * 粗 * .40, 1.7, 1.7, 1.2, 席, z + 粗 * .42, r.choice([.16, .04, -.12]), 2, 0)      # 割口：一根根的断头
def 筐(s, cx, 顶, z):
    """倒扣的旧筐：竖着的骨，横着的篾一道压一道绕过去；口在下边，埋在土里；底上破了一块"""
    yy = s.Y - 顶; 半 = np.interp(yy, [0, 4, 12, 30, 60], [15, 22, 27, 31, 34]); m = (yy > 0) & (np.abs(s.X - cx) < 半); q = np.clip((s.X - cx) / np.maximum(半, 1), -1, 1); a = np.arcsin(q); 弯 = yy - 5 * np.sqrt(1 - q * q) + 5; 行 = np.floor(弯 / 3.4); f = 弯 / 3.4 - 行; g = a * 5.2; 骨 = np.abs(g - np.round(g)); 压 = np.mod(np.round(g) + 行, 2) < 1
    旧 = np.random.default_rng(3).uniform(-.07, .07, 80)[np.clip(行 + 9, 0, 79).astype(int)]; s.put(m, z + 24 * np.sqrt(1 - q * q) + 1.3 * np.sqrt(np.clip(1 - (2 * f - 1) ** 2, 0, 1)), 席, 旧 - .02 + np.where(f > .78, -.16, 0)); s.put(m & (骨 < .15) & 压 & (yy > 5), z + 24 * np.sqrt(1 - q * q) + 2.4, 木, .10)
    s.put(((s.X - cx) / 16) ** 2 + ((s.Y - 顶 - 1.4) / 2.6) ** 2 < 1, z + 26, 席, .10); 洞 = np.hypot((s.X - cx + 9) / 6.5, (yy - 13) / 4.4) + .7 * s.nz(5, 4, 3) < .95; s.put(洞, z + 28, 黑洞, 0, 0)
    for x0, y0, x1, y1 in ((-15, 11, -9, 13), (-14, 16, -10, 14), (-3, 10, -7, 12)): s.tube([(cx + x0, 顶 + y0), (cx + x1, 顶 + y1)], 2, 1.2, 席, z + 30, .12)
def 草捆():
    s = F(W, H, 611); 捆(s, 70, 47, 118, 34, -.04, 6, 3, -1); 捆(s, 116, 41, 112, 31, .05, 24, 7, 1); 筐(s, 196, 28, 30)
    s.r = np.random.default_rng(4); [s.blade(x, 72, h, l, 2.8, 席, 90, .0) for x, h, l in ((8, 20, -7), (16, 14, 4), (158, 26, -6), (163, 18, 7), (226, 17, 6))]
    # 土的两头落到屏幕底下去，不留直边
    沿 = 60 - 9 * np.exp(-((s.X - 142) / 17) ** 2) + 2.5 * np.sin(s.X / 19. + 2) + 5 * s.nz(26, 60, 5) + 22 * np.clip((16 - s.X) / 16, 0, 1) ** 1.6 + 24 * np.clip((s.X - 214) / 20, 0, 1) ** 1.6; s.put(s.Y > 沿, 96 - (s.Y - 沿) * .5, 土, -.02 + .16 * s.nz(18, 5, 6)); s.r = np.random.default_rng(8)
    for x, y, a, b, k in ((36, 72, 5, 3, .0), (104, 73, 8, 4, .06), (174, 70, 6, 4, -.03), (212, 74, 4, 2.4, .05)): s.stone(x, y, a, b, 4, 笔.石, 100, k)
    [s.tube([(x, y), (x + l * .5, y - 1.5), (x + l, y + d)], 1.8, 1.2, 席, 98, .06) for x, y, l, d in ((50, 71, 13, 1), (120, 70, 16, 2), (142, 73, 11, -2))]      # 掉在地上的几根
    return 重.lit(s, (-.45, -.80, .46), 底=.31, 沉=.08, 边=1.2, 换={id(笔.石): 重.ramp9([(.215, .040, 22), (.290, .052, 28), (.370, .060, 34), (.450, .066, 42), (.540, .070, 50)])})
if __name__ == '__main__': o = Path(sys.argv[1]); a = 草捆(); Image.fromarray(a).save(o / '前景_草捆.png'); Image.fromarray(重.末[0]).save(o / '前景_草捆_傍晚.png'); print(a.shape)
