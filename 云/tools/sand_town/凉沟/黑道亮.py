"""黑道重新打光（12-25，主对话派的）：原来游戏里中间值只有 12，黑成一片。石头、树根、路的形状都不动，只给几处弱光：
西口照进来的、洞顶石缝漏下来的一线（落在滴水的那摊水上）、墙上两块湿了反光的、东头出口的绿。没光的地方到深暖褐为止。
游戏里人走进洞以后 cave_eyes.gdshader 还要把 x 150～460 压掉四成，这里照那个数先补回来，那份代码不用改。坐标是沟坐标。
  python3 -B 黑道亮.py     全画，存到 凉沟/黑道亮/（原稿不动）"""
from 件 import *; import 打散 as D; from scipy import ndimage as N
SRC = D.SRC; OUT = SRC / '黑道亮'; X0, Y0 = -20, 1670
def 开(p): f = D.OUT / p; return np.array(Image.open(f if f.exists() else D.源(p)).convert('RGBA'))
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def 压(x, y=None):                                                              # 和 cave_eyes.gdshader 一样，连十四档台阶和左右错开都一样，补回来以后不留竖条
    if y is not None: s = np.sin(np.floor((y + .5) / 3) * 12.9898) * 43758.5453; x = x + .5 + (s - np.floor(s)) * 4 - 2
    v = .4 * ss(20, 150, x) * (1 - ss(460, 640, x)); return 1 - (v if y is None else np.floor(v * 14 + .5) / 14)
路 = [(-20, 1914), (24, 1913.5), (160, 1910), (300, 1930), (440, 1946), (580, 1938), (720, 1918), (860, 1904), (1000, 1900), (1020, 1900)]; 地 = lambda x: np.round(np.interp(x, *zip(*路)))
缝顶, 落 = (441, 1762), (402, 1941)                                              # 那一线光从哪儿进来、落在哪儿
光 = dict(西=(-24, 1890, 250, 95, .25, .060, 62), 缝=(402, 1944, 88, 62, .20, .052, 76), 湿一=(612, 1898, 64, 46, .07, .034, 96), 湿二=(724, 1836, 74, 46, .085, .040, 104), 东=(1012, 1866, 330, 118, .29, .078, 114))      # 中心、横竖多远、多亮、多艳、什么颜色
def 场(X, Y, n):
    x, y, a, b, *_ = 光[n]; return np.clip(1 - np.hypot((X - x) / a, (Y - y) / b), 0, 1)
def 底(L): return np.maximum(L + .040 * np.clip(1 - (L - .158) / .16, 0, 1.25), .182)      # 没光的地方：最暗到深暖褐，亮的不动
def 出色(L, C, h, X, 补=True, Y=None):
    L = np.round(L / .012) * .012; h = np.radians(h); q = lab2rgb(np.stack([L, C * np.cos(h), C * np.sin(h)], -1)).astype(float)
    if 补: q = q / 压(X, Y)[..., None]; q = q * np.minimum(1, 255 / np.maximum(q.max(-1, keepdims=True), 1))      # 补不回来的整个压低，颜色不发灰
    return np.clip(np.round(q), 0, 255).astype(np.uint8)
def 拆(a): l = rgb2lab(a[..., :3]); return l[..., 0].copy(), np.hypot(l[..., 1], l[..., 2]), np.degrees(np.arctan2(l[..., 2], l[..., 1]))
def 混(C, h, w, c2, h2):
    """颜色往光的颜色靠 w 成"""
    a = C * np.cos(np.radians(h)) * (1 - w) + c2 * np.cos(np.radians(h2)) * w; b = C * np.sin(np.radians(h)) * (1 - w) + c2 * np.sin(np.radians(h2)) * w; return np.hypot(a, b), np.degrees(np.arctan2(b, a))
def 石头(L, 实):
    """按接缝分块。回：每格属于哪块、是不是接缝、离接缝多远、往里的方向"""
    缝 = 实 & (L < N.median_filter(L, 9) - .012); 缝 |= 实 & (L < N.percentile_filter(L, 75, 7) - .028); 号, n = N.label(实 & ~缝); d = N.distance_transform_edt(实 & ~缝); s = N.gaussian_filter(d, 1.); gy, gx = np.gradient(s); g = np.hypot(gx, gy) + 1e-6; return 号, n, 缝, d, gx / g, gy / g
def 照(L, C, h, X, Y, 实, 种=3, 乘=1.):
    号, n, 缝, d, nx, ny = 石头(L, 实); r = np.random.RandomState(种); 偏 = np.r_[0, r.uniform(-.5, .5, n)]; O = 底(L); 圆 = 号[1880 - Y0, 612 - X0] if L.shape[1] > 700 else 0; O = np.where((号 == 圆) & (np.hypot((X - 612) / 17, (Y - 1880) / 14) < 1), O + .03, O) if 圆 else O      # 这块又圆又黑，像个小门洞
    for k, (x, y, a, b, 亮, c2, h2) in 光.items():
        g = 场(X, Y, k); 均 = np.r_[0, N.mean(g, 号, np.arange(1, n + 1))] if n else np.zeros(1); 大 = np.r_[1, N.sum(实, 号, np.arange(1, n + 1))]; w = np.where(大[号] > 900, np.floor((g + (种噪(X, Y, 种) - .5) * .10) * 7) / 7, 均[号]); w = np.clip(w * (1 + .55 * 偏[号]), 0, 1); w = np.where(缝, g * .28, w)
        dx, dy = x - X, (y - 14) - Y; m = np.hypot(dx, dy) + 1e-6; 朝 = -(nx * dx + ny * dy) / m; 边 = np.where(d <= 1.5, 1., np.where(d <= 3.2, .55, 0)) * (~缝)
        O += 乘 * 亮 * w**1.15 * (.74 + 边 * np.where(朝 > .35, .62, np.where(朝 < -.35, -.34, 0))); C, h = 混(C, h, np.clip(w * 1.15, 0, .85), c2 * (.6 + .6 * w), h2)
    return O, C, h
def 种噪(X, Y, s): return N.zoom(np.random.RandomState(s).rand(X.shape[0] // 9 + 3, X.shape[1] // 16 + 3), (9, 16), order=1)[:X.shape[0], :X.shape[1]]
def 格(a, x0, y0): Y, X = np.mgrid[y0:y0 + a.shape[0], x0:x0 + a.shape[1]].astype(float); return X, Y
def 一线(X, Y, L, C, h, 根):
    """洞顶石缝漏下来的一线光：三股，宽窄长短不一；树根挡着的那一段底下是断的，根朝上的那面亮"""
    t = (Y - 缝顶[1]) / (落[1] - 缝顶[1]); 中 = 缝顶[0] + (落[0] - 缝顶[0]) * t; 在 = (t > 0) & (t <= 1.02); u = X - 中; 抖 = np.round(np.interp(Y, np.arange(1700, 2030, 23), np.random.RandomState(5).uniform(-1, 1, 15)))
    股 = [(-3.2 - 4.2 * t, 1.6 + 1.6 * t, .0, 1., .075), (1.2 + .8 * t, 1.5 + 2.4 * t, .0, 1., .105), (6. + 6.5 * t, .8 + 1.0 * t, .10, .72, .050)]
    挡 = np.zeros(L.shape, bool)
    for j in range(1, L.shape[0]): 挡[j] = np.roll(挡[j - 1], -1 if j % 5 == 0 else 0) | 根[j]
    挡深 = np.zeros(L.shape); 
    for j in range(1, L.shape[0]): 上 = np.roll(挡深[j - 1], -1 if j % 5 == 0 else 0); 挡深[j] = np.where(根[j], 1, np.where(上 > 0, 上 + 1, 0))
    影 = (挡深 > 0) & (挡深 < 7 + 7 * ((X.astype(int) * 5) % 3)) & ~根
    for c, w, a, b, 亮 in 股:
        z = 在 & (np.abs(u - c - 抖) < w) & (t >= a) & (t <= b); z1 = z & ~影; L = L + z1 * 亮 * np.where(np.abs(u - c - 抖) < w * .5, 1.25, .85) * (.75 + .35 * t); w_ = z1 * .55; C, h = 混(C, h, w_, .050, 78)
    照着 = 根 & ~np.roll(根, 1, 0) & 在 & (np.abs(u) < 5 + 7 * t); 二 = 根 & np.roll(照着, 1, 0); L = np.where(照着, .60, np.where(二, .44, L)); C = np.where(照着 | 二, .066, C); h = np.where(照着 | 二, 76, h)
    r = np.random.RandomState(8)
    for _ in range(13):                                                          # 光里的浮尘
        s = r.uniform(.12, .95); y, x = int(缝顶[1] + s * (落[1] - 缝顶[1])) - Y0, int(缝顶[0] + s * (落[0] - 缝顶[0]) + r.uniform(-3, 5) * (.4 + s)) - X0
        if not 根[y, x]: L[y, x] = max(L[y, x], .46); C[y, x] = .055; h[y, x] = 80
    return L, C, h
def 改顶(L, C, h, X, Y, 顶):
    """洞顶九道裂缝原来是一个模子隔着一样远摆的：抹掉，换成四道长短、走向都不一样的，其中一道透光"""
    for A in (L, C, h): m = N.median_filter(A, (3, 25)); A[顶] = m[顶]
    def 裂(p, 深=.05, 宽=1):
        q = 曲_(p)
        for i in range(len(q) - 1):
            for t in np.linspace(0, 1, 12):
                x, y = q[i] + (q[i + 1] - q[i]) * t; x, y = int(round(x)) - X0, int(round(y)) - Y0
                if 0 <= y < L.shape[0] and 0 <= x + 宽 < L.shape[1] and 顶[y, x]: L[y, x:x + 宽] -= 0 if L[y, x] < .125 else 深; 顶[y, x + 宽] and L[y, x + 宽] > .13 and L.__setitem__((y, x + 宽), L[y, x + 宽] + .016)
    def 曲_(p):
        r = np.random.RandomState(int(p[0][0])); o = []
        for a, b in zip(p[:-1], p[1:]):
            n = max(int(np.hypot(b[0] - a[0], b[1] - a[1]) / 7), 1); o += [np.array(a) + (np.array(b) - a) * i / n + (r.uniform(-1.6, 1.6, 2) if i else 0) for i in range(n)]
        return o + [np.array(p[-1], float)]
    裂([(96, 1690), (120, 1706), (128, 1722), (156, 1731), (170, 1746)]); 裂([(128, 1722), (112, 1738)], .035)
    裂([(470, 1690), (458, 1712), (462, 1728), (448, 1744), (442, 1766)], .06, 2); 裂([(462, 1728), (486, 1737), (500, 1752)], .04)
    裂([(668, 1734), (640, 1722), (606, 1719), (590, 1704)]); 裂([(842, 1690), (850, 1708), (874, 1716), (880, 1738)]); 裂([(874, 1716), (912, 1708)], .035)
def 墙():
    a = 开('黑道/5_洞壁.png'); X, Y = 格(a, X0, Y0); L, C, h = 拆(a); 底线 = np.array([_顶沿(L[:, i], i) for i in range(L.shape[1])]); 底线 = N.median_filter(底线, 9); 顶 = Y - Y0 < 底线[None] - 1
    根 = 找根(a, L, C, h, X, Y, 顶); 改顶(L, C, h, X, Y, 顶); O, C2, h2 = 照(L, C, h, X, Y, np.ones(L.shape, bool) & ~根); g = 根; O = np.where(g, 底(L) + .02, O)
    for k in ('西', '东', '缝', '湿二'): f = 场(X, Y, k); O = np.where(g, O + f * 光[k][4] * .6 * (g & ~np.roll(g, 1, 0) | (L > .27)), O)
    O = np.where(顶, 底(L) + 场(X, Y, '东') * .05, O); C2 = np.where(顶, C, C2); h2 = np.where(顶, h, h2)
    沿 = 顶 & ~np.roll(顶, -2, 0); 东 = np.clip((X - 760) / 240, 0, 1); 断 = 种噪(X, Y, 9) > .42; O = np.where(沿 & 断, O + .10 * 东, O); C2, h2 = 混(C2, h2, 沿 * 断 * 东 * .7, .06, 112)
    缝里 = 顶 & (np.abs(X - np.interp(Y, [1728, 1744, 1766], [462, 448, 442]) - .5) < 1.2) & (Y > 1731); O = np.where(缝里, np.interp(Y, [1731, 1764], [.34, .74]), O); C2 = np.where(缝里, .062, C2); h2 = np.where(缝里, 80, h2)      # 光从这道缝里来
    O, C2, h2 = 一线(X, Y, O, C2, h2, 根); O, C2, h2 = 湿光(X, Y, L, O, C2, h2, 根 | 顶)
    a[..., :3] = 出色(O, np.maximum(C2, .022), h2, X, Y=Y); return a
def _顶沿(l, i):                                                                 # 洞顶的下沿：那道最暗的线
    s = l[40:105]; return 40 + int(np.argmin(N.uniform_filter1d(s, 3)))
def 找根(a, L, C, h, X, Y, 顶):
    """老树根：比墙艳、比墙亮，加上贴着它的暗边"""
    z = (C > .036) & (L > .20) & (X > 190) & (X < 750) & (Y > 1722) & (Y < 1912) & (np.abs(L - N.median_filter(L, 21)) > .02); n, k = N.label(N.binary_closing(z, iterations=1), np.ones((3, 3))); s = N.sum(z, n, np.arange(1, k + 1)); z = np.isin(n, 1 + np.nonzero(s > 60)[0]); return z
def 湿光(X, Y, L, O, C, h, 别):
    """墙上渗水的两块：几块石头湿了，朝光的那个角上有一小片反光，斜着断成几截；不描边。水道从石缝里淌下来，有的断有的连"""
    号, n, 缝, d, nx, ny = 石头(L, np.ones(L.shape, bool)); r = np.random.RandomState(31)
    def 点(x, y, l, c=.046, hh=102):
        j, i = int(y) - Y0, int(x) - X0
        if 0 <= j < L.shape[0] and not 别[j, i] and y < 地(x) - 1: O[j, i] = max(l, O[j, i] + .03); C[j, i] = c; h[j, i] = hh
    # 每处：从哪儿起、上沿亮多长、几道往下淌（离起点几格、多长）
    for x, y, 长, 亮, 淌 in ((688, 1808, 9, .43, ((1, 13), (5, 22), (6, 8))), (712, 1804, 17, .50, ((2, 9), (7, 27), (8, 17), (14, 12))), (742, 1811, 6, .40, ((2, 19), (4, 7))), (727, 1852, 11, .42, ((3, 8), (8, 13))), (752, 1857, 5, .38, ((2, 10),)),
                          (596, 1884, 8, .40, ((2, 14), (6, 7))), (622, 1879, 13, .45, ((3, 8), (8, 18), (9, 11))), (645, 1889, 5, .37, ((1, 9),)), (607, 1907, 7, .36, ((4, 9),))):
        j = y - Y0; 候 = [k for k in range(-9, 10) if 缝[j + k - 1, x + 长 // 2 - X0] and not 缝[j + k, x + 长 // 2 - X0]]; y += min(候, key=abs) if 候 else 0      # 挪到最近那块石头的上沿
        for i in range(长):
            k = next((k for k in range(-4, 6) if 缝[y + k - 1 - Y0, x + i - X0] and not 缝[y + k - Y0, x + i - X0]), None)
            if k is not None and np.sin(i * 1.7 + x) > .15: 点(x + i, y + k, 亮 if 1 < i < 长 - 2 else 亮 - .07)
        for i, l in 淌:
            u = x + i
            for q in range(1 + (i * 3 + x) % 5, l):
                if (q + i) % 8 == 5: continue
                点(u, y + q, 亮 - .05 - .10 * q / l + (.06 if q == l - 1 else 0), .040, 100)
                if q % 9 == 7: u += r.choice([-1, 0, 1])
    return O, C, h
def 脚下():
    a = 开('黑道/8_脚下.png'); X, Y = 格(a, X0, Y0); 实 = a[..., 3] > 0; L, C, h = 拆(a); 深 = Y - 地(X); O = 底(L); r = np.random.RandomState(4)
    面 = 实 & (深 < 6 + (种噪(X, Y, 6) - .5) * 5); O = np.where(面, O + .036, O)                      # 走的那一层看得清
    for k, 厚 in (('西', 15), ('缝', 9), ('东', 11)):
        x, _, w, _, 亮, c2, h2 = 光[k]; 深_ = Y - np.interp(X, *zip(*路)); f = np.clip(1 - np.abs(X - x + (种噪(X, Y * 6, 40) - .5) * 26 - 深 * 2.3) / (w * (.62 if k == '缝' else 1.)), 0, 1); f = f * np.clip(1 - 深_ / (厚 * (.55 + .75 * 种噪(X, Y, 12))), 0, 1); f = f * (np.clip((X + 14 + (种噪(X, Y, 41) - .5) * 26) / 62, .12, 1) if k == '西' else 1); f = np.floor(f * 9 + .5) / 9; O = np.where(实, O + 亮 * 1.05 * f, O); C, h = 混(C, h, np.clip(f * 1.1, 0, .85), c2, h2)
    X_, 光斑 = X - 落[0], []; 圈 = (np.abs(X_ + 1) / 21)**2 + ((深 - 1) / 5.2)**2
    内 = 实 & (圈 < 1 + (种噪(X, Y, 15) - .5) * .7); O = np.where(内, np.maximum(O, .47), O); 内2 = 实 & (圈 < .42); O = np.where(内2, .60, O); C = np.where(内, .062, C); h = np.where(内, 76, h)
    水 = 实 & ((np.abs(X_ + 2) / 12)**2 + ((深 - 2.6) / 2.1)**2 < 1); O = np.where(水, .27, O); C = np.where(水, .040, C); h = np.where(水, 82, h)      # 滴水的那摊水
    for x, y, n, l in ((-9, 2, 6, .52), (0, 1, 8, .80), (-4, 3, 5, .66), (4, 3, 4, .44), (-2, 4, 3, .40)): z = 实 & (X_ >= x) & (X_ < x + n) & (深 == y); O = np.where(z, l, O); C = np.where(z, .05, C)
    沿 = 实 & (深 < 1) & 内 & (np.abs(X_ + 1) > 3); O = np.where(沿 & (np.floor(X / 3) % 5 != 2), .80, O)
    进 = np.clip((X + (np.sin(Y * 2.3) * 5 + np.sin(Y * 1.1) * 4)) / 46, 0, 1); 进 = np.floor(进 * 6 + .5) / 6; z = 实 & (X < 60) & (深 < 14); 外 = np.where(深 < 1, .36, .285 - .004 * 深); O = np.where(z, 外 + (O - 外) * 进, O); C, h = 混(C, h, np.where(z, 1 - 进, 0), .052, 56)      # 从洞外的暗路慢慢亮起来，x 0 上不留一刀
    a[实, :3] = 出色(O, np.maximum(C, .024), h, X, Y=Y)[实]; return a
def 洞口墙(墙_):
    a = 开('洞口/2_洞口石壁.png'); X, Y = 格(a, -10, 1670); 实 = a[..., 3] > 0; L, C, h = 拆(a); O = 底(L); f = np.floor(场(X, Y, '西') * 6) / 6; O += .05 * f * (L > .22); a[实, :3] = 出色(O, np.maximum(C, .024), h, X, Y=Y)[实]
    l = 拆(开('黑道/5_洞壁.png'))[0][:a.shape[0], 10:10 + a.shape[1] + 60]; 号, n, 缝, *_ = 石头(l, np.ones(l.shape, bool)); 大 = N.sum(~缝, 号, np.arange(n + 1)); 心 = N.mean(np.mgrid[:l.shape[0], :l.shape[1]][1], 号, np.arange(n + 1)); 换 = (心[号] > 134) & (号 > 0) & (大[号] < 2500); 换 = N.binary_dilation(换, iterations=2)
    x = np.arange(l.shape[1])[None]; 界 = 128 + 14 * np.sin(Y[:, :1] / 11.) * np.sin(Y[:, :1] / 4.7 + 1) + 7 * np.sign(np.sin(Y[:, :1] / 6.1)); 换 = (换 & (x > 104)) | (x > 界); 换 = 换[:, :a.shape[1]] & 实; w = 墙_[:a.shape[0], 10:10 + a.shape[1]]; a[换] = w[换]; return a
def 厚边(n, x0, y0, 墙_=None, 路_=None):
    """里头原来是一整片平的黑：东口的接着洞壁画，崖柱的背光面画成一块块石头"""
    a = 开(f'洞口/{n}.png'); X, Y = 格(a, x0, y0); 实 = a[..., 3] > 0; v, c = np.unique(a[实][:, :3], axis=0, return_counts=True); 黑_ = 实 & (np.abs(a[..., :3].astype(int) - v[c.argmax()]).sum(-1) < 7); L, C, h = 拆(a); O = 底(L)
    if 墙_ is not None:
        A = np.empty(a.shape, np.uint8); A[:] = 墙_[4:40, 960 - X0].mean(0).round(); j = (Y - Y0).astype(int); i = np.minimum((X - X0).astype(int), 墙_.shape[1] - 1); z = (j >= 0) & (j < 墙_.shape[0]); A[z] = 墙_[j[z], i[z]]; z = j < 0; A[z] = 墙_[np.clip(-j[z], 0, 90) % 90, i[z]]; b = a.copy(); b[实, :3] = 出色(O, C, h, X)[实]; b[黑_, :3] = A[黑_][:, :3]; return b
    l, c_, h_ = 拆(开('黑道/5_洞壁.png')); j = (200 - np.abs((Y - y0).astype(int) % 280 - 140)).clip(105, 235); i = (X - x0).astype(int) % 60 + 850; l = l[j, i]; O = np.where(黑_, 底(l) - .012, O); C = np.where(黑_, .028, C); h = np.where(黑_, 54, h); a[实, :3] = 出色(O, C, h, X, Y=Y)[实]
    if 路_ is not None: j, i = (Y - Y0).astype(int), (X - X0).astype(int); z = 实 & (Y >= 1911) & (Y < 地(X) + 5) & (X > 2 + 5 * np.sin(Y * 2.3)); z[z] &= 路_[j[z], i[z], 3] > 0; a[z] = 路_[j[z], i[z]]      # 底下带的那一截路，跟脚下那张一样
    return a
def 前根():
    """贴着镜头那几条黑根：有树皮的纹，朝出口那边一道断断续续的绿边。它在最前面，不吃洞里那层压暗"""
    a = 开('黑道/10_前景远.png'); 实 = a[..., 3] > 0; Y, X = np.mgrid[:a.shape[0], :a.shape[1]]; 左 = 实 & ~np.roll(实, 1, 1); 右 = 实 & ~np.roll(实, -1, 1); 纹 = np.sin(X * 2.1 + np.sin(Y / 7.) * 2.2) > .45; O = np.where(纹, .235, .190); n = 种噪(X, Y, 22); O = np.where(右 & (n > .40), .27 + .16 * np.clip((Y - 40) / 150, 0, 1), O); C = np.where(右 & (n > .40), .050, .028); h = np.where(右 & (n > .40), 110, 56); O = np.where(左 & (n > .6), .26, O)
    a[实, :3] = 出色(O, C, h, X.astype(float), 补=False)[实]; return a
def 土块():
    """黑道口那块半圆石头：改成一大一小两块斜插在土里的，只有朝洞口的几个面亮。大小、脚底那条线没变"""
    a = 开('黑道/件/洞里的土块.png'); H, W_ = a.shape[:2]; a[:] = 0; Y, X = np.mgrid[:H, :W_].astype(float); P = lambda p: D_多边(p, X, Y)
    大 = P([(0, 19.6), (1, 13), (5, 6), (10, 1.2), (14, -.4), (19, 3), (22, 9), (23.5, 19.6)]); 小 = P([(19, 19.6), (21, 13.2), (25, 11), (29, 13), (30.6, 19.6)]); O = np.full((H, W_), .235); C = np.full((H, W_), .036); h = np.full((H, W_), 58.)
    面左 = P([(0, 19.6), (1, 13), (5, 6), (10, 1.2), (11, 7), (7, 13), (6, 19.6)]); 面顶 = P([(10, 1.2), (14, -.4), (19, 3), (16, 6), (11, 7)]); 面中 = P([(11, 7), (16, 6), (17, 13), (13, 19.6), (6, 19.6), (7, 13)])
    O[大 & 面中] = .285; O[大 & 面左] = .345; O[大 & 面顶] = .39; O[小] = .25; O[小 & (X < 25) & (Y < 15 + (X - 21) * .4)] = .33; O[大 & (np.abs(X - 17.5 - (Y - 6) * .12) < .6) & (Y > 6)] = .20; O[大 & (np.abs(Y - 14 - (X - 9) * .25) < .5) & (X > 8) & (X < 15)] = .225
    for x, y in ((6, 5), (7, 4), (8, 3), (9, 2), (3, 9), (2, 11), (12, 0), (13, 0)): O[y, x] = .47 if 大[y, x] else O[y, x]
    实 = 大 | 小; 土 = 实 & (Y >= H - 2 - ((X * 7 % 5) < 2)); O[土] = .245; h[土] = 54; O[小 & np.roll(大, 1, 1)] = .20; a[实, 3] = 255; a[实, :3] = 出色(O, C, h, X + 205)[实]; return a
def D_多边(p, X, Y):
    m = np.zeros(X.shape, bool); q = p[1:] + p[:1]
    for (x1, y1), (x2, y2) in zip(p, q): m ^= ((y1 > Y) != (y2 > Y)) & (X < (x2 - x1) * (Y - y1) / (y2 - y1 + 1e-9) + x1)
    return m
def 筐():
    a = 开('黑道/件/洞里的烂筐.png'); 实 = a[..., 3] > 0; Y, X = np.mgrid[:a.shape[0], :a.shape[1]].astype(float); L, C, h = 拆(a); a[实, :3] = 出色(底(L) + .05 * (L > .24) * (X < 13), C, h, X + 510)[实]; return a
def 湿石头():
    """东头那块：样子照游戏里那张（sand-land 画的），身子原来全黑、像个洞，只把身子提到看得出是石头"""
    a = np.array(Image.open(D.CL / 'cloud_steam/art/newlook/areas/sand_lg_an/props/洞里的湿石头.png').convert('RGBA')); 实 = a[..., 3] > 0; Y, X = np.mgrid[:a.shape[0], :a.shape[1]].astype(float); L, C, h = 拆(a); 身 = 实 & (L < .36); n = 种噪(X * 1, Y, 3); O = np.where(身, .235 + .10 * np.clip((X - 8) / 25, 0, 1) * np.clip(1 - Y / 26, 0, 1) + (L - np.median(L[身])) * .8, L); a[实, :3] = 出色(O, np.maximum(C, .036), np.where(身, 108, h), X + 784, False)[实]; return a
def 全():
    w, 脚 = 墙(), 脚下(); return {'黑道/5_洞壁.png': w, '黑道/8_脚下.png': 脚, '洞口/2_洞口石壁.png': 洞口墙(w), '洞口/4_东口厚边.png': 厚边('4_东口厚边', 935, 1490, w), '洞口/5_崖柱厚边_里.png': 厚边('5_崖柱厚边_里', 0, 1490, 路_=脚), '洞口/1_崖柱厚边_外.png': 厚边('1_崖柱厚边_外', -140, 1490), '黑道/10_前景远.png': 前根(), '黑道/件/洞里的土块.png': 土块(), '黑道/件/洞里的烂筐.png': 筐(), '黑道/件/洞里的湿石头.png': 湿石头()}
if __name__ == '__main__':
    for p, a in 全().items(): f = OUT / p; f.parent.mkdir(parents=True, exist_ok=True); Image.fromarray(a).save(f); o = 开(p); print(p, a.shape, '轮廓变', int(((o[..., 3] > 0) != (a[..., 3] > 0)).sum()))
