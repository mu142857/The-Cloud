"""她贴身走过去的石头：原来一个模子贴很多遍、浮着、边上一圈一样亮。挑最显眼的十一处重画，压进土里、有接地的影子。
  暗渠地面七口井的井沿石（main 两边、cliff 后圈）　赶集路坑底的卵石　地窖和沟底脚下重复的小弯线　暗渠里两处土坡上的石头
从 地面_新/打磨前/脚边石头/ 的原样重画，出到 云/art/sand_town/脚边石头/<块>/。走线、透明轮廓不动。"""
from 埋石 import *
原 = CL / '云/art/sand_town/地面_新/打磨前/脚边石头'; 出 = CL / '云/art/sand_town/脚边石头'
位 = dict(sand_qu_s1=(640, -1960), sand_qu_s2=(1840, -1960), sand_qu_s3=(3040, -1960), sand_qu_s4=(4240, -1960), sand_ganji=(4040, 40), sand_huaishu=(0, 0), sand_yaopo=(1440, -270), sand_zhenxi=(-1960, 0), sand_tukeng=(3100, 220), sand_qu_x2=(1840, -1400), sand_qu_x4=(4240, -1400))
def 滚(q, dx, dy): return np.roll(np.roll(q, dy, 0), dx, 1)
def 胖(q, n=1):
    for _ in range(n): q = q | 滚(q, 1, 0) | 滚(q, -1, 0) | 滚(q, 0, 1) | 滚(q, 0, -1)
    return q
def 抹(B, m, q, sd):
    """把旧石头抹掉：每一段从近的那头的土里照镜子接过来，同一段里是连着的一截，不出碎点"""
    好 = m & ~q; 旧 = B.a.copy(); H, W = q.shape; r = np.random.RandomState(sd)
    for i in np.nonzero((q & m).any(1))[0]:
        行 = q[i] & m[i]; 头 = np.nonzero(行 & ~np.roll(行, 1))[0]
        for a in 头:
            b = a
            while b < W and 行[b]: b += 1
            左 = [k for k in range(a - 1, max(-1, a - 40), -1) if 好[i, k]]; 右 = [k for k in range(b, min(W, b + 40)) if 好[i, k]]; 中 = a + (b - a) * (.5 + .22 * math.sin(i * .9 + sd)) if 左 and 右 else (b if 左 else a)
            if not 左 and not 右:                                                             # 这一行没有好土：用上一行刚接好的
                if i: B.a[i, a:b, :3] = B.a[i - 1, a:b, :3]
                continue
            for j in range(a, b): 列, d = (左, j - a) if j < 中 else (右, b - 1 - j); n = len(列); d = d % (2 * n); B.a[i, j, :3] = 旧[i, 列[d if d < n else 2 * n - 1 - d], :3]
def 顺层抹(B, m, q, 顶, sd=1):
    """按离地面多深取色：同一深度、左右最近的好土取中间值。土层顺着坑的弯度接过去，不碎"""
    L = lab_(B); 好 = m & ~q; X, Y = B.X, B.Y; 深 = np.round(Y - np.array([顶(x) for x in X[0]])[None] + 1.3 * bn(X, Y, 26, 9, sd)).astype(int)
    for d in np.unique(深[q]):
        g = np.nonzero(好 & (深 == d))
        if not len(g[0]): g = np.nonzero(好 & (np.abs(深 - d) <= 3))
        for i, j in zip(*np.nonzero(q & (深 == d))):
            n = np.argsort(np.abs(g[1] - j))[:15]; v = L[g[0][n], g[1][n]]; B.a[i, j, :3] = B.a[g[0][n], g[1][n], :3][np.argsort(v[:, 0])[len(v) // 2]]
    崖石.调(B, q & (bn(X, Y, 16, 3, sd + 1) > .30), -.022); 崖石.调(B, q & (bn(X, Y, 13, 3, sd + 2) > .34), .020)
def 块块(q):
    q = q.copy(); 出_ = []
    for i, j in zip(*np.nonzero(q)):
        if not q[i, j]: continue
        s, c = [(i, j)], []; q[i, j] = False
        while s:
            y, x = s.pop(); c.append((y, x))
            for v, u in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1), (y + 1, x + 1), (y - 1, x - 1), (y + 1, x - 1), (y - 1, x + 1)):
                if 0 <= v < q.shape[0] and 0 <= u < q.shape[1] and q[v, u]: q[v, u] = False; s.append((v, u))
        出_.append(np.array(c))
    return 出_
def 石(B, m, cx, cy, w, h, sd, l, 色, 反=.10, 埋=.3, 斜=0., 沿=.10, 影=.07, 方=0., 折=0.):
    """一块压在土里的石头。反 = 亮面暗面差多少；埋 = 下头几成在土里；沿 = 顶上见光的边多亮，只亮一截。影子贴着右下的地，左边一点没有"""
    X, Y = B.X, B.Y; r = np.random.default_rng(sd); n = int(r.integers(6, 9)); th = np.sort((np.arange(n) + r.uniform(-.34, .34, n)) * 2 * np.pi / n); rr = r.uniform(.80, 1.10, n); k = .8 - .35 * 方; c, s = math.cos(斜), math.sin(斜)
    P = [(cx + a * c - b * s, cy + a * s + b * c) for a, b in ((w / 2 * q * np.sign(math.cos(t)) * abs(math.cos(t)) ** k, h / 2 * q * np.sign(math.sin(t)) * abs(math.sin(t)) ** k) for t, q in zip(th, rr))]
    全 = 里(X + .6 * bn(X, Y, 5, 4, sd + 1), Y + .5 * bn(X, Y, 5, 4, sd + 2), P); 土 = cy + h * (.5 - 埋) + min(1.7, h * .16) * bn(X, 0 * Y, 7, 9, sd + 3) + .13 * (X - cx) * r.choice([-1, 1]); z = m & 全 & (Y < 土)
    if not z.any(): return z
    u, v = (X - cx) * c + (Y - cy) * s, -(X - cx) * s + (Y - cy) * c; 棱y = -h * r.uniform(.06, .20) + r.uniform(-.22, .22) * u + .7 * bn(u, 0 * v, 6, 9, sd + 4); 棱x = w * r.uniform(-.10, .24) + r.uniform(-.5, .5) * v
    L = np.where(v < 棱y, l + 反 * .5, np.where(u < 棱x, l, l - 反 * .5)) - .014 * (bn(u, v, 7, 3, sd + 6) > .30) + .010 * (bn(u, v, 8, 3, sd + 7) > .30); L = L - 反 * .35 * (Y > 土 - 1.3)
    地影 = m & ~z & (滚(z, 2, 1) | 滚(z, 1, 1) | 滚(z, 1, 0)) & (Y > cy - h * .10) & (Y < 土 + 2.2); 崖石.调(B, 地影, -影); 崖石.调(B, m & ~z & ~地影 & (滚(z, 3, 1) | 滚(z, 2, 2)) & (Y > cy) & (Y < 土 + 2.2) & (bn(X, Y, 4, 4, sd + 8) > -.2), -影 * .5)
    涂色(B, z, L, *色); 顶 = z & ~滚(z, 0, 1) & (bn(X, 0 * Y, 6, 9, sd + 9) > -.15 + .5 * (u > w * .22)); 涂色(B, 顶, l + 反 * .5 + 沿, 色[0], 色[1] + .010)
    if w > 11: q = z & (np.abs(u - w * r.uniform(-.2, .15) - r.uniform(-.5, .5) * v - 折 * (np.abs(v + h * .16) - h * .16) - (折 > 0) * 1.1 * bn(0 * u, v, 9, 3, sd + 12)) < (.95 if 折 else .6)) & (v > -h * .45) & (v < h * r.uniform(0, .2)); 涂色(B, q, l - 反 * .6, *色)
    堆 = m & ~z & (Y >= 土) & (Y < 土 + 1.3) & (滚(z, 0, 1) | 滚(z, 0, 2)) & (bn(X, Y, 5, 5, sd + 10) > .0); 崖石.调(B, 堆, .030); return z
def 开(块, 名, X0, Y0, W, H, f):
    p = 出 / 块 / (名 + '.png'); a = np.array(Image.open(p if p.exists() else 原 / 块 / (名 + '.png')).convert('RGBA')); ax, ay = 位[块]; H_, W_ = a.shape[:2]; x0, y0 = max(0, X0 - ax), max(0, Y0 - ay); x1, y1 = min(W_, X0 - ax + W), min(H_, Y0 - ay + H); B = Board(x0 + ax, y0 + ay, x1 - x0, y1 - y0); B.a[...] = a[y0:y1, x0:x1]; 前 = B.a.copy(); m = 前[..., 3] > 0; f(B, m); B.a[..., 3] = 前[..., 3]; B.a[~m] = 前[~m]
    n = a.copy(); n[y0:y1, x0:x1] = B.a; p.parent.mkdir(parents=True, exist_ok=True); Image.fromarray(n).save(p); print(块, 名, X0, '改了', int((n != a).any(-1).sum()), '格')
# ── 七口井。每口：左边几块、右边几块（离井心 从, 到, 多深, 顶上让沙盖几格）。块数、宽窄、高低没有两口一样
井 = [('sand_qu_s1', 1070, [(-24, -14, 13, 0), (-40, -27, 7, 2)], [(13, 27, 9, 0)]), ('sand_qu_s1', 1540, [(-20, -14, 8, 0), (-34, -21, 12, 0)], [(13, 22, 14, 0), (25, 32, 6, 2)]), ('sand_qu_s2', 2450, [(-31, -14, 10, 0)], [(13, 20, 14, 0), (22, 33, 8, 1)]), ('sand_qu_s2', 2940, [(-23, -14, 9, 0), (-39, -25, 12, 1)], [(13, 24, 12, 0)]),
     ('sand_qu_s3', 3440, [(-27, -14, 8, 0), (-37, -31, 6, 3)], [(13, 23, 14, 0)]), ('sand_qu_s3', 4030, [(-24, -14, 14, 0)], [(13, 28, 9, 0), (32, 38, 6, 3)]), ('sand_qu_s4', 5200, [(-22, -14, 12, 0), (-35, -25, 8, 1)], [(13, 26, 10, 0)])]
def 砌(B, z, u, v, x0, x1, h, sd, r, l, a, b):
    """一块凿过的旧石头：顶面受光、正面、底下背光；左上磕掉一个角，右边一条斜的转角，每块明暗不一样"""
    X, Y = B.X, B.Y; w = x1 - x0; n = (u - x0) / w; 斜 = r.uniform(-.25, .25); 转 = r.uniform(.50, .80); 角 = n + 斜 * (v / h - .5) > 转; 顶 = v < 2.0 + r.uniform(0, 1.6) + r.uniform(-.10, .10) * (u - x0); 底 = v > h * r.uniform(.66, .84) + r.uniform(-.12, .12) * (u - x0)
    L = l + .070 * 顶 - .050 * (角 & ~顶) - .055 * 底 + .016 * (bn(X, Y, 5, 4, sd + 7) > .28) * ~底; 涂色(B, z, L, a, b)
    坑 = z & ~顶 & (bn(X, Y, 3, 3, sd + 8) > .62); 涂色(B, 坑, l - .065, a, b)
def 井沿(k):
    块, cx, 左, 右 = 井[k]
    def f(B, m):
        X, Y = B.X, B.Y; L = lab_(B); 顶 = np.array([np.nonzero(m[:, j])[0].min() if m[:, j].any() else 999 for j in range(m.shape[1])]); 顶 = np.where(顶 == 0, 999, 顶); 深 = (np.arange(m.shape[0])[:, None] - 顶[None]); u = X - cx; 外 = (u < -13) | (u > 12)
        灰 = m & (深 >= 1) & (深 < 13) & 外 & (np.abs(u) < 36) & (L[..., 0] > .20) & (L[..., 0] < .60) & (L[..., 2] < .052); 缝 = np.zeros(m.shape, bool)
        for i in range(m.shape[0]):                                                           # 两块旧石头中间那条发白的缝、石头底下那道浅边，一起抹
            for 侧 in (灰[i] & (u[i] < 0), 灰[i] & (u[i] > 0)):
                c = np.nonzero(侧)[0]
                if len(c) > 5: 缝[i, c.min():c.max() + 1] = True
        旧 = m & 外 & (深 >= 1) & (深 < 14) & 胖(缝, 1); 旧 |= m & 外 & (深 >= 1) & (np.abs(u) < 16) & 缝; 抹(B, m & 外, 旧, 500 + k); r = np.random.default_rng(700 + k)
        for i, (x0, x1, h, 盖) in enumerate(左 + 右):
            sd = 7000 + 100 * k + 10 * i; w = x1 - x0; l = .400 + r.uniform(-.045, .055); 红, 黄 = .046 + r.uniform(-.005, .008), .034 + r.uniform(-.004, .012); c = (x0 + x1) / 2; 内 = min(abs(x0), abs(x1)) < 15; 歪 = r.uniform(-.05, .05) if 内 else r.uniform(.06, .20) * r.choice([-1, 1])
            v = 深 - 歪 * (u - c) - 盖; hh = h - 盖; 圆 = np.clip(np.abs(u - c) / (w / 2) - .55, 0, 1) / .45; 边 = .5 * bn(0 * X, Y, 4, 4, sd + 2) + r.uniform(-.12, .12) * 深; z = m & 外 & (深 >= 1) & (u > x0 + 边) & (u < x1 + 边) & (v >= (0 if 内 else 1.8 * 圆 ** 2)) & (v < hh + .6 * bn(X, 0 * Y, 5, 9, sd + 1) - 2.4 * 圆 ** 2)
            影 = m & ~z & (滚(z, 1, 1) | 滚(z, 2, 1) | 滚(z, 0, 1) | 滚(z, 1, 2)) & (深 > 2) & 外; 崖石.调(B, 影, -.13); 崖石.调(B, m & ~z & ~影 & (滚(z, 3, 2) | 滚(z, 2, 3)) & (深 > 3) & 外 & (bn(X, Y, 4, 4, sd + 4) > -.3), -.055)
            砌(B, z, u, v, x0, x1, hh, sd, r, l, 红, 黄); 沿 = z & (v < 1.1 + (0 if 内 else 1.8 * 圆 ** 2)) & (bn(X, 0 * Y, 5, 9, sd + 10) > -.2) & (u < x0 + w * r.uniform(.55, .95)); 涂色(B, 沿, l + .24, .040, .052)
            沙 = z & (v > hh * .55) & (bn(X, 0 * Y, 6, 9, sd + 12) + .25 * (v / hh) > .45); 抹(B, m & ~z & ~影 & 外, 沙, 900 + sd)
    开(块, 'main', cx - 60, 位[块][1] + 360, 120, 80, f)
    if k in (0, 6): return                                                                 # 盖着木板的、长着树的，后头没有石圈
    a = np.array(Image.open(原 / 块 / 'main.png').convert('RGBA')); j = cx - 位[块][0] - 20; top = 位[块][1] + 300 + int(np.nonzero(a[300:, j, 3])[0].min())
    def g(B, m):
        X, Y = B.X, B.Y; L = lab_(B); u = X - cx; 区 = m & (Y >= top - 13) & (Y <= top) & (u > -25) & (u < 25); 灰 = 区 & (L[..., 0] < (.55 if k == 2 else .48)) & (L[..., 2] < .046) & (np.abs(u) < 24.5) & (Y >= top - 11); 行 = 灰.sum(1); 高行 = np.nonzero(行 > 12)[0]; 高 = int(Y[高行.min(), 0]) if len(高行) else top - 9; r = np.random.default_rng(800 + k)
        旧 = m & (Y <= top) & (Y >= 高 - 2) & (np.abs(u) < 27) if k in (3, 4) else 区 & (Y >= 高 - 3) & (胖(灰, 1) | 胖(灰, 3) & (L[..., 0] > (.60 if k == 2 else .74)) & (L[..., 1] > .02)); 抹(B, m, 旧, 8300 + k)
        if k in (1, 2, 5):                                                                     # 旧石头顶上那道亮边：用它上头一行的山接下来
            j0 = 高 - 4 - int(Y.min())
            for i in range(j0 + 1, j0 + 5): c = (np.abs(u[0]) < 27) & m[i] & m[j0] & (L[j0, :, 0] > .40); B.a[i, c] = B.a[j0, c]
        去单点(B, 区)
        样 = [[(-24, -13, 6), (-12, 0, 9), (1, 7, 7), (9, 22, 8)], [(-23, -17, 5), (-16, -3, 9), (-2, 8, 7), (13, 24, 6)], [(-22, -10, 8), (-8, -2, 5), (0, 13, 9), (14, 21, 6)], [(-24, -10, 7), (-9, 1, 9), (3, 9, 6)], [(-20, -14, 6), (-12, 3, 8), (4, 14, 9), (17, 24, 5)]][k - 1]
        for i, (x0, x1, h) in enumerate(样):
            sd = 8000 + 100 * k + 10 * i; w = x1 - x0; c = (x0 + x1) / 2; 圆 = np.clip(np.abs(u - c) / (w / 2) - .5, 0, 1) / .5; 上 = top - h + 2.2 * 圆 ** 2 + r.uniform(-.09, .09) * (u - c) + .4 * bn(X, 0 * Y, 5, 9, sd); z = m & (Y >= 上) & (Y <= top) & (u >= x0) & (u <= x1); l = .385 + r.uniform(-.045, .045)
            崖石.调(B, m & ~z & 滚(z, 1, 0) & (Y <= top), -.12); 砌(B, z, u, Y - 上, x0, x1, h, sd, r, l, .046 + r.uniform(-.004, .006), .034 + r.uniform(-.004, .008)); 涂色(B, z & ~滚(z, 0, 1) & (bn(X, 0 * Y, 5, 9, sd + 3) > -.1) & (u < x0 + w * r.uniform(.5, .95)), l + .24, .042, .052)
    开(块, 'cliff', cx - 45, top - 24, 90, 26, g)
# ── 赶集路的坑底
def 去单点(B, q):
    """一格一格的碎点：跟上下左右都差得远的，换成左边那格"""
    L = lab_(B); 差 = lambda dx, dy: np.abs(np.roll(np.roll(L, dy, 0), dx, 1) - L).sum(-1) > .07; t = q & 差(1, 0) & 差(-1, 0) & 差(0, 1) & 差(0, -1); B.a[t] = np.roll(B.a, 1, 1)[t]
def 坑底(B, m):
    X, Y = B.X, B.Y; L = lab_(B); 灰 = m & (L[..., 2] < .042) & (L[..., 0] > .30) & (L[..., 0] < .66) & (L[..., 1] < .052); 石_ = np.zeros(m.shape, bool)
    for c in 块块(灰):
        if len(c) >= 8: 石_[c[:, 0], c[:, 1]] = True
    for x, y, a, b in ((4546, 441, 10, 5), (4532, 455, 12, 5.5), (4553, 454, 11, 5), (4584, 471, 12, 5.5), (4727, 475, 13, 6), (4744, 444, 6, 4), (4744, 466, 11, 5), (4698, 460, 8, 4), (4664, 478, 9, 4.5), (4695, 477, 10, 4.5)): 石_ |= m & (((X - x) / a) ** 2 + ((Y - y) / b) ** 2 < 1)      # 旧石头底下那几块发绿的圆影
    边 = m & 胖(石_, 2) & ~石_ & (L[..., 0] > .70) & (L[..., 1] < .06); 面 = np.array([np.nonzero(m[:, j])[0].min() if m[:, j].any() else 0 for j in range(m.shape[1])]) + int(Y.min()); 顶 = lambda x: float(面[int(np.clip(x - X.min(), 0, len(面) - 1))]); 顺层抹(B, m, m & (胖(石_, 1) | 边), 顶, sd=610); 去单点(B, 滚(m, 0, 2) & 滚(m, 1, 0) & 滚(m, -1, 0)); 色 = (.040, .042)
    for i, (x, dy, w, h, 埋, 斜) in enumerate([(4668, 13, 31, 16, .38, .05), (4694, 8, 19, 11, .30, -.10), (4640, 7, 22, 12, .34, .08), (4648, 17, 13, 8, .30, -.2), (4714, 14, 15, 9, .35, .2), (4622, 11, 11, 7, .30, .1), (4588, 15, 17, 11, .36, .38), (4603, 5, 8, 5, .3, .2), (4676, 3, 9, 5, .3, 0), (4730, 6, 12, 7, .34, -.3), (4757, 16, 21, 12, .38, -.32), (4772, 7, 8, 5, .3, -.3), (4707, 24, 10, 6, .3, 0), (4560, 22, 9, 6, .35, .3)]):
        r = np.random.default_rng(620 + i); 石(B, m, x, 顶(x) + dy, w, h, 6300 + 20 * i, .455 + r.uniform(-.03, .03), (色[0] + r.uniform(-.004, .004), 色[1] + r.uniform(-.006, .006)), 反=.13, 埋=埋, 斜=斜, 沿=.12, 影=.12, 折=.62 if i == 0 else 0.)
# ── 地窖、沟底脚下的小弯线
def 弯线(块, 走):
    def f(B, m):
        X, Y = B.X, B.Y; L = lab_(B); y = np.interp(X[0], *走); 深 = Y - y[None]; 带 = m & (深 >= 2) & (深 < 17); 中 = np.array([np.median(L[带[:, j], j, 0]) if 带[:, j].sum() > 6 else 9. for j in range(m.shape[1])])[None]; 亮 = 带 & (L[..., 0] > 中 + .05) & (L[..., 0] < .44) & (L[..., 1] > .058); q = np.zeros(m.shape, bool); n = 0
        for c in 块块(亮):
            if 3 <= np.ptp(c[:, 1]) + 1 <= 16 and np.ptp(c[:, 0]) <= 4 and len(c) <= 24: q[c[:, 0], c[:, 1]] = True; n += 1
        抹(B, m, m & 胖(q, 1), 640); print('   抹掉弯线', n, '道'); r = np.random.default_rng(650 + abs(位[块][0])); x = X.min() + 35
        while x < X.max() - 20:                                                               # 换成零星几块半埋的石头：有一阵没有，有一阵两三块挤着
            for k in range(int(r.choice([1, 1, 2, 3]))):
                x_ = x + r.uniform(-15, 15); w = float(r.choice([6, 9, 13, 19])) + r.uniform(-1, 1); h = w * r.uniform(.42, .62); y_ = float(np.interp(x_, *走)) + 3 + h * .5 + r.uniform(0, 6); j, i = int(x_ - X.min()), int(y_ - Y.min())
                if not (0 < i < m.shape[0] - 6 and 4 < j < m.shape[1] - 4) or 中[0, j] > .34 or not m[i, j]: continue      # 有光斑的、没有土的地方不放
                l, a, b = (float(v) for v in np.median(L[max(0, i - 4):i + 5, max(0, j - 6):j + 7].reshape(-1, 3), 0)); 石(B, m & (深 >= 1), x_, y_, w, h, int(r.integers(1e6)), l + .070, (a * .80, b + .003), 反=.055, 埋=.34, 斜=r.uniform(-.25, .25), 沿=.045, 影=.035)
            x += r.uniform(70, 190)
    x0, x1 = min(走[0]), max(走[0]); y0, y1 = min(走[1]), max(走[1]); 开(块, 'main', int(x0), int(y0) - 6, int(x1 - x0) + 1, int(y1 - y0) + 40, f)
# ── 暗渠里两处土坡
def 坡(块, 框, 阶, 旧, 点, sd, 亮):
    """旧 = 原来那些小石头的位置（椭圆圈出来抹掉）；台阶边她要踩，阶 圈出来的地方以外一格不碰"""
    X0, Y0, X1, Y1 = 框
    def f(B, m):
        X, Y = B.X, B.Y; 离 = 阶(X, Y); q = np.zeros(m.shape, bool)
        for x, y, a, b in 旧: q |= m & 离 & (((X - x) / (a + 1)) ** 2 + ((Y - y) / (b + 1)) ** 2 < 1)
        抹(B, m & (q | (lab_(B)[..., 0] < .70)), q, sd); 去单点(B, q); r = np.random.default_rng(sd); L2 = lab_(B)
        for i, (x, y, w, h, 斜) in enumerate(点):
            j, k = int(x - X.min()), int(y - Y.min()); l, a, b = (float(v) for v in np.median(L2[max(0, k - 5):k + 6, max(0, j - 8):j + 9].reshape(-1, 3), 0)); 石(B, m & 离, x, y, w, h, sd + 20 * i, l + (.040 if 亮 else .055) + r.uniform(-.018, .012), (a * .66, b * .8 + .004), 反=.10 if 亮 else .070, 埋=.36, 斜=斜, 沿=.07 if 亮 else .055, 影=.085 if 亮 else .055)
    开(块, 'cliff', X0, Y0, X1 - X0, Y1 - Y0, f)
def 走线(块):
    import sys; sys.path.insert(0, str(CL / 'cloud_steam/tools')); import fresh; P = {}
    for p in fresh.walk(块, True)['paths']:
        if p['kind'] in ('ladder', 'stairs'): continue
        for (x0, y0), (x1, y1) in zip(p['points'], p['points'][1:]):
            if x0 == x1 or min(y0, y1) + 位[块][1] < 490: continue
            for x in range(int(min(x0, x1)), int(max(x0, x1)) + 1): P[x + 位[块][0]] = y0 + (y1 - y0) * (x - x0) / (x1 - x0) + 位[块][1]
    k = sorted(P); 段 = [[k[0]]] if k else []
    for a, b in zip(k, k[1:]):
        if b - a > 6 or abs(P[a] - P[b]) > 8: 段.append([])
        段[-1].append(b)
    return [(s, [P[x] for x in s]) for s in 段 if len(s) > 60]
def 画():
    import shutil
    if 出.exists():
        for p in 出.glob('*/*.png'): p.unlink()
    for k in range(7): 井沿(k)
    开('sand_ganji', 'main', 4500, 415, 340, 75, 坑底)
    for 块 in ('sand_huaishu', 'sand_yaopo', 'sand_zhenxi', 'sand_tukeng'):
        for 走 in 走线(块): 弯线(块, 走)
    坡('sand_qu_x2', (1995, -1240, 2210, -1128), lambda X, Y: Y > -1225 + (2118 - X) * .8 + 4, [(2083, -1189, 9, 5), (2130, -1184, 12, 8), (2118, -1171, 6, 4), (2137, -1171, 6, 4), (2076, -1160, 9, 6), (2060, -1160, 4, 3), (2098, -1161, 5.5, 4), (2152, -1152, 7, 6), (2133, -1146, 6, 5), (2039, -1146, 6, 4.5), (2058, -1146, 5, 4), (2074, -1146, 5, 3), (2075, -1138, 6, 3), (2196, -1145, 8, 6)],
      [(2057, -1141, 25, 14, .10), (2079, -1137, 13, 8, -.2), (2098, -1160, 15, 9, .35), (2126, -1141, 33, 18, -.06), (2116, -1187, 11, 7, .4), (2150, -1163, 14, 9, -.2), (2148, -1137, 11, 7, .1), (2084, -1176, 7, 4, .5), (2186, -1139, 20, 11, .12), (2107, -1139, 8, 5, .2)], 9200, False)
    坡('sand_qu_x4', (4700, -1290, 4985, -1186), lambda X, Y: Y > np.where(X > 4826, -1276 + (X - 4838) * .6 + 6, -9999), [(4774, -1249, 4, 3.5), (4824, -1242, 11, 8), (4812, -1231, 5.5, 4), (4832, -1231, 5, 4), (4765, -1221, 8, 7), (4790, -1221, 7, 5), (4850, -1212, 7, 5.5), (4830, -1206, 6.5, 5), (4900, -1205, 8, 6), (4745, -1205, 5, 4), (4764, -1197, 4.5, 3), (4724, -1203, 4.5, 3), (4839, -1266, 7, 4)],
      [(4742, -1199, 27, 15, .06), (4766, -1194, 12, 7, -.2), (4722, -1222, 11, 7, .3), (4797, -1227, 22, 13, -.25), (4824, -1198, 36, 18, .04), (4850, -1206, 14, 9, .3), (4866, -1236, 12, 8, -.3), (4826, -1253, 17, 10, .2), (4903, -1199, 18, 10, -.1), (4765, -1245, 8, 5, .3), (4880, -1212, 8, 5, .2)], 9400, True)
if __name__ == '__main__': 画()
