"""两处脚下反复用同一小块的路面：暗渠四条薄路沿（最底下 1650～2400、上层 2200～3440、东头 3700～3900）、集市桥面两段的石板缝（sand_ji_s2、sand_ji_s3 整条街）。只改颜色，走线和轮廓不动。
从 打磨前/路面打散 的原样重画，出到 云/art/sand_town/路面打散/<块>/main.png"""
from 埋石 import *
from 脚边石头 import 滚, 胖, 块块
原 = CL / '云/art/sand_town/地面_新/打磨前/路面打散'; 出 = CL / '云/art/sand_town/路面打散'; 位 = dict(sand_qu_x1=(640, -1400), sand_qu_x2=(1840, -1400), sand_qu_x3=(3040, -1400), sand_ji_s2=(6670, -292), sand_ji_s3=(7695, -292))
def 开(块, X0, Y0, W, H, f):
    p = 出 / 块 / 'main.png'; a = np.array(Image.open(p if p.exists() else 原 / 块 / 'main.png').convert('RGBA')); ax, ay = 位[块]; x0, y0 = X0 - ax, Y0 - ay; W = min(W, a.shape[1] - x0); B = Board(X0, Y0, W, H); q = a[y0:y0 + H, x0:x0 + W]; B.a[...] = q; m = q[..., 3] > 0; f(B, m); B.a[..., 3] = q[..., 3]; B.a[~m] = q[~m]
    n = a.copy(); n[y0:y0 + H, x0:x0 + W] = B.a; p.parent.mkdir(parents=True, exist_ok=True); Image.fromarray(n).save(p); print(块, X0, '改', int((n != a).any(-1).sum()))
def 路沿(线, sd, 避=()):
    px, py = zip(*线)
    def f(B, m):
        X, Y = B.X, B.Y; W = m.shape[1]; L = lab_(B); 顶 = np.zeros(W, int); r = np.random.default_rng(sd)
        for j in range(W): c = round(float(np.interp(X[0, j], px, py)) - Y[0, 0]); g = [i for i in range(c - 5, c + 6) if m[i, j]]; 顶[j] = g[0] if g else c
        深 = np.arange(m.shape[0])[:, None] - 顶[None]; 层 = np.zeros((9, W, 3))
        for d in range(9): v = L[np.clip(顶 + d, 0, m.shape[0] - 1), np.arange(W)]; 层[d] = np.stack([np.median(v[max(0, j - 11):j + 12], 0) for j in range(W)])      # 左右二十来格取中间值：小豁口没了，灯照亮的地方还亮
        土 = 层[7:9].mean(0); 面 = 层[2:4].mean(0); 底面 = 层[4:6].min(0); 底面 = np.minimum(底面, 面 - [.045, 0, 0]); 沿 = 层[0]; x = 0.; i = 0
        while x < W:
            w = float(r.choice([13, 19, 26, 34, 47])) * r.uniform(.85, 1.15); 厚 = r.choice([4, 5, 5, 6, 7]); 亮 = r.uniform(-.022, .024); 底歪 = r.uniform(-.05, .05); 缺 = r.random()
            for j in range(int(x), min(W, int(x + w))):
                u = j - x; h = int(round(厚 + 底歪 * u + .8 * bn(np.array([[float(j)]]), np.array([[0.]]), 7, 9, sd + i)[0, 0] - .8 * (u < 1)))
                for d in range(9):
                    y = 顶[j] + d
                    if y >= m.shape[0] or not m[y, j]: continue
                    if d == 0: c = 沿[j] + [亮 * .6 - .045 * (缺 < .35 and w * .3 < u < w * .3 + 5), 0, 0]
                    elif d < h: c = (面[j] if d < h * .5 + .4 + .6 * np.sin(u * .35 + i) else 底面[j]) + [亮 + .016 * (d == 1) - .012 * (u > w * .7), 0, 0]
                    elif d == h: c = 土[j] + [-.050, 0, 0]
                    else: c = 土[j]
                    if d and u < 1.0 and d <= h: c = 面[j] + [-.075, 0, 0]
                    q = np.zeros(m.shape, bool); 新[y, j] = c; 标[y, j] = True
            x += w; i += 1
    def g(B, m):
        global 新, 标; 新 = np.zeros(m.shape + (3,)); 标 = np.zeros(m.shape, bool); f(B, m); [标.__setitem__((slice(None), (B.X[0] >= p) & (B.X[0] <= q)), False) for p, q in 避]; 涂色(B, 标 & m, 新[..., 0], 新[..., 1], 新[..., 2]); X, Y = B.X, B.Y; 崖石.调(B, 标 & m & (bn(X, Y, 6, 2, sd + 90) > .38), -.022); 崖石.调(B, 标 & m & (bn(X, Y, 8, 2, sd + 91) > .40), .020)
    return g
def 石缝(线, sd):
    px, py = zip(*线)
    def f(B, m):
        X, Y = B.X, B.Y; L = lab_(B); W = m.shape[1]; r = np.random.default_rng(sd); 顶 = np.zeros(W, int)
        for j in range(W): c = round(float(np.interp(X[0, j], px, py)) - Y[0, 0]); g = [i for i in range(c - 4, c + 6) if m[i, j]]; 顶[j] = g[0] if g else c
        列 = np.stack([L[np.clip(顶 + d, 0, m.shape[0] - 1), np.arange(W)] for d in range(14)]); l = 列[..., 0]; 缝 = []; j = 6
        while j < W - 6:
            暗 = min(l[3:9, j - 5].mean(), l[3:9, j + 5].mean()) - l[3:9, j].mean()
            if 暗 > .09 and l[3:9, j].mean() == min(l[3:9, k].mean() for k in range(j - 3, j + 4)) and l[4:9, j - 5].min() > .42 and l[4:9, j + 5].min() > .42 and abs(列[4:9, j - 5, 1].mean() - .045) < .03: 缝.append(j); j += 9
            else: j += 1
        样 = 0
        缝 = [j for j in 缝 if not 7340 < X[0, j] < 7385]                                       # 木梯子的头搭在这儿，不碰
        for n, j in enumerate(缝):
            x = X[0, j]; d = Y - (顶[j] + Y[0, 0]); 近 = m & (np.abs(X - x) < 6) & (d >= 1) & (d < 11); 左, 右 = 列[:, j - 5], 列[:, j + 5]; 新 = B.a.copy(); 缝色 = np.median(列[3:9, j], 0); 缝色 = 缝色 if 缝色[0] < .34 else np.array([.33, .048, .026])
            for i in range(1, 11):                                                             # 先把旧缝抹平：左半抄左边，右半抄右边
                for k in range(-4, 5): y = 顶[j + k] + i; s = 顶[j - 5] + i if k <= 0 else 顶[j + 5] + i; 新[y, j + k, :3] = B.a[s, j - 5 if k <= 0 else j + 5, :3]
            B.a[...] = 新; 样 = (样 + int(r.integers(1, 6))) % 6; 斜 = r.uniform(-.22, .22); 弯 = 1.1 * bn(0 * X, Y, 5, 5, sd + n); u = X - x - 斜 * (d - 5) - 弯; 宽 = r.choice([.6, .6, 1.1]); 到 = r.uniform(7.5, 11); 口 = 近 & (np.abs(u) < 宽) & (d < 到)
            def 暗(q, 几成): v = lab_(B); 涂色(B, q, v[..., 0] * (1 - 几成) + 缝色[0] * 几成, v[..., 1] * (1 - 几成) + 缝色[1] * 几成, v[..., 2] * (1 - 几成) + 缝色[2] * 几成)
            if 样 == 2: 崖石.调(B, 近 & (np.abs(u) < 2.2 - .2 * d) & (d < 6), .035); 半 = 3.2 + 1.6 * (n % 3) * .5; 暗(口 & (d > 半), .92); 暗(口 & (d <= 半) & (d > 半 - 1.6), .45); continue        # 上半截让沙填满，从中间往下是实的缝，两块石板才分得开
            暗(口, .95 if 样 != 5 else .6); 暗(口 & (样 == 5) & (d > 4), .85); 崖石.调(B, 近 & ~口 & 滚(口, 1, 0) & (bn(X, Y, 5, 5, sd + n + 300) > -.1), .026)
            if 样 == 0: 暗(近 & (u > -4.5) & (u < 0) & (d < 3.2 + .6 * u), .7)                                                # 左边磕掉一个角
            if 样 == 1: 向 = r.choice([-1, 1]); 暗(近 & (np.abs((X - x) * 向 - .45 * (d - 3) - 1) < .6) & (d > 3.5) & (d < 8.5), .5)      # 贴着缝往下劈开一片
            if 样 == 3: 暗(近 & (u > 0) & (u < 5) & (d < 1.9), .55)                                                         # 右边那块沉下去一点
            if 样 == 4: 暗(近 & (np.abs(u) < 2.2) & (d > 8 - 1.1 * np.abs(u)), .8)                                           # 底下磨开了
        # 石板面上：每块深浅差一点，踩光的、掉皮的几溜不一样
        L = lab_(B); d = Y - (顶[None] + Y[0, 0]); 石面 = m & (d >= 1) & (d < 11) & (L[..., 0] > .40) & (L[..., 1] > .018) & (L[..., 1] < .070) & (L[..., 2] > .035); 界 = [0] + 缝 + [W]
        梯 = (X > 7360) & (X < 7385); 石面 &= ~梯
        for n, (a_, b_) in enumerate(zip(界, 界[1:])):
            q = 石面 & (X >= X[0, 0] + a_) & (X < X[0, 0] + b_); 崖石.调(B, q, r.uniform(-.016, .012)); 长, 错 = r.uniform(9, 22), r.uniform(0, 900); 崖石.调(B, q & (d > 2) & (bn(X + 错, Y, 长, 2, sd + 500 + n) > .22), -.026); 崖石.调(B, q & (d > 1) & (d < 8) & (bn(X + 错, Y, 长 * .8, 2, sd + 700 + n) > .30), .024)
        print('   石缝', len(缝), '道', [int(X[0, j]) for j in 缝][:40])
    return f
def 画():
    for p in 出.glob('*/main.png'): p.unlink()
    开('sand_qu_x1', 1652, -990, 188, 28, 路沿([(1650, -970), (1840, -979)], 11)); 开('sand_qu_x2', 1840, -1008, 560, 40, 路沿([(1840, -979), (2040, -988), (2400, -998)], 12))
    开('sand_qu_x2', 2204, -1330, 836, 44, 路沿([(2200, -1296), (2400, -1308), (2630, -1320), (2940, -1320), (3040, -1326)], 13, [(2429, 2470), (2919, 2964)]))                 # 两根竖陶管的口不碰
    开('sand_qu_x3', 3040, -1342, 400, 30, 路沿([(3040, -1326), (3160, -1332), (3440, -1328)], 15)); 开('sand_qu_x3', 3700, -1020, 200, 26, 路沿([(3700, -1010), (3740, -1010), (3900, -1008)], 16))
    开('sand_ji_s2', 6670, 268, 1025, 70, 石缝([(6670, 319), (6724, 317), (6982, 306), (7040, 304), (7110, 301), (7190, 298), (7324, 293), (7370, 292), (7695, 280)], 21))
    开('sand_ji_s3', 7695, 258, 1085, 60, 石缝([(7695, 280), (7728, 279), (7896, 273), (8040, 268), (8180, 273), (8420, 282), (8604, 288), (8780, 294)], 22))
if __name__ == '__main__': 画()
