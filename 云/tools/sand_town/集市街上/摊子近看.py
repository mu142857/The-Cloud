"""摊子近看：台面、筐、炉灶、货的表面重画。外形一格不动，每一片的平均明暗和原来一样，光从左上来。
源图只读，出到 art/sand_town/集市街上/摊子近看/，名字和原图一样；会晃的（布、锁）另在 拆好/ 里出零件图看样用。"""
import numpy as np; from PIL import Image; from 街上的棚子 import S, H, 上色, rgb2lab, lab2rgb, 读
from scipy.ndimage import label
出 = S / '集市街上/摊子近看'; (出 / '拆好').mkdir(parents=True, exist_ok=True); 集 = S / '沙漠房子/成品/集市'
源 = {'菜铺里的筐': S / '沙漠房子/成品/屋里的东西/菜铺里的筐.png', '摊_旧帽子': S / '沙漠房子/待审/崖里减件/集市/摊_旧帽子.png', '摊_卖布的': S / '集市街上/布庄/摊_卖布的.png'}
哪 = lambda n: 源.get(n, 集 / f'{n}.png')
亮度 = lambda a: np.asarray(rgb2lab(a[..., :3])).reshape(*a.shape[:2], 3)
def 格(a): return np.mgrid[:a.shape[0], :a.shape[1]].astype(float)
def 框(a, l, t, r, b): m = np.zeros(a.shape[:2], bool); m[t:b, l:r] = a[t:b, l:r, 3] > 0; return m
def 噪(a, 种, 横=1, 竖=1): r = np.random.default_rng(种); h, w = a.shape[:2]; return np.kron(r.uniform(-1, 1, (h // 竖 + 2, w // 横 + 2)), np.ones((竖, 横)))[:h, :w]


def 只明暗(a, m, d, 档=.024, 留=.6):
    """颜色照原来的，只动亮暗"""
    lab = 亮度(a); L = lab[..., 0]; 均 = L[m].mean(); N = 均 + 留 * (L - 均) + d - d[m].mean(); N = np.round(N / 档) * 档; N += 均 - N[m].mean(); b = a.copy(); b[m, :3] = np.asarray(lab2rgb(np.dstack([N, lab[..., 1:]])[m][None])).reshape(-1, 3); return b


def 粒(m, 大, 种):
    """一堆一粒粒的：每粒左上亮、右下暗，粒和粒当中有缝；整堆左边接光、底下暗"""
    r = np.random.default_rng(种); Y, X = np.mgrid[:m.shape[0], :m.shape[1]].astype(float); ys, xs = np.nonzero(m); P = [(y + r.uniform(-.24, .24) * 大, x + (大 / 2 if k % 2 else 0) + r.uniform(-.26, .26) * 大) for k, y in enumerate(np.arange(ys.min(), ys.max() + 大, 大 * .82)) for x in np.arange(xs.min() - 大, xs.max() + 2 * 大, 大)]
    D = np.stack([np.hypot((Y - y) * 1.15, X - x) for y, x in P]); o = np.argsort(D, 0)[:2]; 一, 二 = np.take_along_axis(D, o, 0); py = np.array([p[0] for p in P])[o[0]]; px = np.array([p[1] for p in P])[o[0]]; 各 = r.uniform(-.022, .022, len(P))[o[0]]
    d = 各 - .026 * ((X - px) + (Y - py)) / (大 / 2); d = np.where((二 - 一 < .62) & (X + Y > px + py - .4), -.052, d); u = (X - (xs.min() + xs.max()) / 2) / max((xs.max() - xs.min()) / 2, 1); return d - .020 * u - .018 * (Y - ys.min()) / max(ys.max() - ys.min(), 1)


def 板(m, 种, 缝=(), 横缝=(), 顶=0):
    """木板：一条条木纹，板和板当中一道缝（缝左边那条棱接光），顶上一条面板的厚度，压下来一道影"""
    Y, X = np.mgrid[:m.shape[0], :m.shape[1]].astype(float); t = np.where(m.any(0), m.argmax(0), 0); 下 = Y - t; r = np.random.default_rng(种); d = np.zeros(m.shape)
    纹 = np.kron(r.uniform(-1, 1, (m.shape[0], m.shape[1] // 9 + 2)), np.ones((1, 9)))[:, :m.shape[1]]; d += np.where(np.abs(纹) > .62, .016 * np.sign(纹), 0)
    for i, c in enumerate(缝): d = np.where(np.abs(X - c) < .5, -.060, np.where(np.abs(X - c - 1) < .5, .026, d))
    for c in 横缝: d = np.where(np.abs(下 - c) < .5, -.056, np.where(np.abs(下 - c - 1) < .5, .024, d))
    if 顶: d = np.where(下 < 1, .085, np.where(下 < 顶, .040 + .012 * np.sign(纹), np.where(下 < 顶 + 1, -.075, np.where(下 < 顶 + 2, -.035, d))))
    b = m.shape[0] - 1 - m[::-1].argmax(0); return np.where((b - Y < 1) & (下 > 6), d - .030, d) - .012 * (X - X[m].min()) / max(np.ptp(X[m]), 1)


def 编(m, 种, 宽=3, 高=2, 口=2, 式=0):
    """编的筐，三种：0 棋盘格（一上一下，隔行错开）；1 斜纹（压二挑二，每行错一格，斜着走）；2 细横条夹粗竖筋。口上一道粗边；左亮右暗"""
    Y, X = np.mgrid[:m.shape[0], :m.shape[1]].astype(float); t = np.where(m.any(0), m.argmax(0), 0); y0 = Y[m].min(); xs = X[m]; c, h = (xs.min() + xs.max()) / 2, np.ptp(xs) / 2 + .5; u = ((X - c) / h).clip(-.98, .98); 弧 = np.arcsin(u) * h / 1.25 + 60; 行 = np.floor((Y - y0 - 口) / 高); q = np.mod(弧 + (行 % 2) * 宽, 2 * 宽); 上 = q < 宽
    d = np.where(上, .030, -.030); d = np.where(上 & (np.mod(Y - y0 - 口, 高) >= 高 - 1), .002, d); d = np.where(~上 & (np.mod(q, 宽) < 1), -.058, d); 绞 = np.mod(X + (Y - y0) * 2, 4) < 2
    if 式 == 1: q = np.mod(弧 - (Y - y0) * 1., 5); d = np.where(q < 1, -.056, np.where(q < 2.1, .036, np.where(q < 3.6, .008, -.022)))
    if 式 == 2: q = np.mod(弧, 5.2); 横 = np.mod(Y - y0 - 口, 2) < 1; d = np.where(横, .020, -.034) + np.where(np.mod(np.floor(弧 / 5.2) + np.floor((Y - y0) / 2), 2) < 1, .008, -.008); d = np.where(q < 1.7, np.where(q < .9, .052, .018), np.where(q < 2.6, -.060, d))
    d = np.where(Y - y0 < 口, np.where(绞, .058, .018), np.where(Y - y0 < 口 + 1, -.066, d)); return d - .040 * u - .022 * (Y - y0) / np.ptp(Y[m])


def 摞(m, 种, 厚=2, 口=True):
    """一只摞一只：每只上沿一线亮，底下一线暗，左亮右暗；最上面那只看得见里头"""
    Y, X = np.mgrid[:m.shape[0], :m.shape[1]].astype(float); d = np.zeros(m.shape); y0 = int(Y[m].min()); r = np.random.default_rng(种); 各 = 0.
    for y in range(y0, int(Y[m].max()) + 1):
        x = np.flatnonzero(m[y])
        if not len(x): continue
        k = (y - y0) // 厚; j = (y - y0) % 厚; u = np.linspace(-1, 1, len(x)); 各 = r.uniform(-.016, .016) if j == 0 else 各
        v = (.040 if j == 0 else -.034) - .034 * u + 各; v = np.where(np.abs(u + .55) < .22, v + .022, v); v[-1] -= .03
        if 口 and y == y0 and len(x) > 5: v[2:-2] = -.050; v[:2] = .06
        d[y, x] = v
    return d


def 圆(X, Y, cx, cy, r): return (X - cx) / r, (Y - cy) / r, np.hypot(X - cx, Y - cy) / r
def 分(m, C):
    """把连在一起的几只按圆心分开"""
    Y, X = np.mgrid[:m.shape[0], :m.shape[1]].astype(float); D = np.stack([np.hypot(X - x, Y - y) / r for x, y, r in C]); return np.where(m, D.argmin(0), -1)


def 干果():
    o = 读(哪('摊_干果_货')); a = o.copy(); L = 亮度(o)[..., 0]; 台 = np.zeros(L.shape, bool); 台[16:, :21] = 1; 台[15:, 20:] = 1; 台 &= o[..., 3] > 0
    堆 = (o[..., 3] > 0) & ~台
    for i, (l, r, 大) in enumerate(((0, 13, 3.6), (13, 30, 4.6), (30, 45, 3.2))): m = 堆.copy(); m[:, :l] = 0; m[:, r:] = 0; a = 上色(a, m, 粒(m, 大, 5 + i), .024, .2, 移=((-.10, .10), (-.04, .08), (-.12, .12))[i])
    左, 右 = 台.copy(), 台.copy(); 左[:, 21:] = 0; 右[:, :21] = 0
    a = 上色(a, 左, 板(左, 3, (7, 14), (), 3), .022, .1); a = 上色(a, 右, 板(右, 8, (28, 37), (), 3), .022, .1); Y, X = 格(o)          # 两张台子拼的，高低差一格
    影 = 台 & (Y < 17) & (Y >= np.where(X < 21, 16, 15)) & np.roll(堆, 1, 0).any(0)[None] & 台; a[影 & (np.roll(堆, 1, 0)), :3] = (a[影 & np.roll(堆, 1, 0), :3] * (.79, .71, .70)).astype(np.uint8)          # 果子压在台面上的影
    return a, o
def 筐(n, 种, 式):
    o = 读(哪(n)); 全 = o[..., 3] > 0; 宽 = 全.sum(1); 沿 = int(宽.argmax()); 盖 = 全.copy(); 盖[沿:] = 0; 身 = 全 & ~盖; Y, X = 格(o); a = 上色(o, 身, 编(身, 种, 式=式), .024, .15); 顶 = 盖 & (宽[:, None] > 3); c = X[顶].mean(); w = np.ptp(X[顶]) / 2 + 1; 高 = np.ptp(Y[顶]) + 1; ρ = np.hypot((X - c) / w, (Y - 沿) / (高 + 1)); θ = np.arctan2(沿 - Y, (X - c) * 高 / w)          # 盖子是一圈圈盘出来的
    圈 = np.floor(ρ * 4.2 + .1); d = np.where(np.mod(ρ * 4.2 + .1, 1) < .34, -.046, .016) + .020 * np.where(np.mod(θ * 5 + 圈 * 1.6, 2) < 1, 1, -1) - .034 * (X - c) / w; return 上色(a, 顶, d, .024, .15), o



def 菜筐(n, 种, 顶, 式):
    """菜铺的三只：跟干果筐一样编，菜不动。顶 = 筐口在第几行"""
    o = 读(哪(n)); Y, X = 格(o); L = 亮度(o); 菜 = np.zeros(o.shape[:2], bool)
    if n == '菜铺的菜筐': 菜 = (L[..., 1] < 0) & (Y < 8)
    if n == '菜铺里的筐': 菜 = (Y < 9) & ((Y < 顶) | (L[..., 0] < .455))
    身 = (o[..., 3] > 0) & (Y >= 顶) & ~菜; 整 = (o[..., 3] > 0) & (Y >= 顶); d = 编(整, 种, 3, 2 if 种 % 2 else 3, 式=式); return 上色(o, 身, d, .024, .15), o


def 桌(a, m顶, 腿, 种, 板厚=2):
    Y, X = 格(a); t = np.where(m顶.any(0), m顶.argmax(0), 0); 下 = Y - t; r = np.random.default_rng(种); 缝 = [x for x in range(int(X[m顶].min()) + 9, int(X[m顶].max()) - 4, 13)]; d = np.where(下 < 1, .055 + .010 * np.sign(np.sin(X * .9 + 种)), -.050); d = np.where(np.isin(X, 缝), d - .055, d); a = 上色(a, m顶, d, .022, .2)
    for m in 腿: x0, y0 = X[m].min(), Y[m].min(); d = np.where(X - x0 < 1, .034, np.where(X - x0 < 2, .004, -.026)); d = np.where(Y - y0 < 3, d - .055 + .015 * (Y - y0), d) + np.where((X - x0 == 1) & (np.sin(Y * .8 + x0) > .8), -.03, 0); a = 上色(a, m, d, .022, .2)
    return a
def 烤饼():
    o = 读(哪('摊_烤饼_货')); a = o.copy(); 全 = o[..., 3] > 0; Y, X = 格(o); 牌 = 框(o, 20, 0, 41, 17); 圈 = 牌 & (Y > 0) & (Y < 16); u, v, ρ = 圆(X, Y, 30.5, 8, 8); d = -.030 * u - .030 * v + np.where(ρ > .92, -.045, np.where(ρ > .72, .040, 0)); 坑 = np.min([np.hypot(X - 30.5 - 4.6 * np.cos(q), Y - 8 - 4.6 * np.sin(q)) for q in np.arange(6) * np.pi / 3 + .3] + [np.hypot(X - 30.5, Y - 8)], 0); d = np.where(坑 < .75, d - .060, np.where((坑 < 1.8) & (u + v < .2), d + .022, d)); d += np.where(噪(o, 4, 2, 2) > .90, -.022, 0); a = 上色(a, 圈, d, .024, .1)
    for l, r, t, b, 种 in ((3, 19, 31, 48, 2), (19, 36, 37, 49, 6)):
        m = 框(o, l, t, r, b); d = 摞(m, 种, 2, False); d += np.where((噪(o, 种 + 9, 2, 1) > .70) & m, -.040, 0); a = 上色(a, m, d, .024, .1)          # 烤焦的斑
    顶 = 框(o, 0, 48, 45, 52); 顶 &= 亮度(o)[..., 0] < .56; a = 桌(a, 顶, [框(o, 2, 52, 7, 75), 框(o, 38, 52, 43, 75)], 3); 影 = 顶 & (Y - np.where(顶.any(0), 顶.argmax(0), 0) < 1) & ((X > 3) & (X < 18) | (X > 19) & (X < 33)); a[影, :3] = (a[影, :3] * (.75, .68, .67)).astype(np.uint8); return a, o


def 泥灶(a, m, 口, 种):
    """泥砖砌的：一皮一皮错缝，口子上头熏黑，左亮右暗"""
    Y, X = 格(a); y0 = Y[m].min(); 皮 = np.floor((Y - y0) / 4); d = np.where(np.mod(Y - y0, 4) >= 3, -.030, 0.); 竖 = np.mod(X + 皮 * 4 + 种, 8) < 1; d = np.where(竖 & (np.mod(Y - y0, 4) < 3), -.030, d); d = np.where((np.mod(Y - y0, 4) < 1) & ~竖, .022, d); 缺 = 噪(a, 种, 3, 2) > .45; d = np.where(缺, d * .2 + .006, d); c, w = X[m].mean(), np.ptp(X[m]) / 2; cx, cy = 口; 熏 = np.exp(-((X - cx) / 5.) ** 2 - ((Y - cy) / 4.5) ** 2) * (Y < cy + 3); return d - .040 * (X - c) / w - .090 * 熏 - .02 * (Y - y0) / np.ptp(Y[m])
def 熄(a, 口, 种):
    """炉口里没有火的样子：黑膛，底下一层灰，压着两根烧剩的柴。火和热气另出（摊子的火.py），摊子收了就只剩这样"""
    Y, X = 格(a); b = Y[口].max(); x0, x1 = X[口].min(), X[口].max(); r = np.random.default_rng(种); a = a.copy(); a[口, :3] = (32, 17, 14); a[口 & (Y > b - 5), :3] = (42, 24, 19); 灰堆 = 口 & (Y > b - 1.6 - 1.2 * np.sin((X - x0) / max(x1 - x0, 1) * 3.1)); a[灰堆, :3] = (92, 72, 62); a[灰堆 & (r.random(口.shape) > .66), :3] = (122, 98, 84)
    for k, (p, q, h) in enumerate(((x0 + 1, x0 + 7, 2), (x0 + 5, x1 - 1, 3))):
        for x in range(int(p), int(q) + 1): y = int(b - h - (1 if k and x > x0 + 7 else 0)); a[y, x, :3] = (70, 42, 32) if 口[y, x] else a[y, x, :3]; a[y + 1, x, :3] = (26, 14, 12) if 口[y + 1, x] else a[y + 1, x, :3]
    return a
def 早饭():
    o = 读(哪('摊_桥头早饭_货')); a = o.copy(); 全 = o[..., 3] > 0; Y, X = 格(o); L = 亮度(o); 黄 = 全 & (L[..., 0] > .74) & (Y > 36); 洞 = 全 & (L[..., 0] < .27) & (Y > 30)
    身 = 框(o, 0, 26, 32, 44) & ~黄 & ~洞; a = 上色(a, 身, 泥灶(a, 身, (14, 32), 2), .022, .15); a = 熄(a, 黄 | 洞, 1)
    锅 = 框(o, 0, 14, 36, 26); 口 = 锅 & (Y < 15); 身 = 锅 & ~口; u = (X - 17) / 16; d = -.055 * u + np.where(Y < 17, np.where(Y < 16, .045, -.030), 0) - .060 * ((Y - 17) / 9).clip(0, 1) ** 2 + np.where(np.abs(u + .55) < .12, .045, 0) + np.where((np.mod(Y, 4) < 1) & (np.abs(u) < .8) & (噪(o, 3, 4, 1) > -.2), -.016, 0); a = 上色(a, 身, d, .024, .2); d = np.where(np.mod(X * .8 + np.sin(X), 5) < 2, -.05, .02); a = 上色(a, 口, d, .024, .2)          # 锅里的粥，冒着小泡
    屉 = 框(o, 40, 0, 56, 16); d = 摞(屉, 4, 4, False); 竹 = np.mod(X, 3) < 1; d = np.where(竹 & (np.mod(Y, 4) > 0), d - .034, d); a = 上色(a, 屉, d, .024, .1)          # 蒸屉，一层层竹篾
    碗 = 框(o, 58, 0, 73, 17); lab = L[..., 0]; d = 摞(碗, 7, 3); 新 = 上色(a, 碗, d, .024, .9)
    红 = 碗 & ((Y < 7) | (Y > 9)); 灰 = 碗 & ~红; a = 只明暗(a, 碗, d, .024, .55); return a, o


def 陶碗():
    o = 读(哪('摊_陶碗_货')); a = o.copy(); 全 = o[..., 3] > 0; Y, X = 格(o); L = 亮度(o)[..., 0]; 货 = 全 & (L > .47); 暗 = 全 & ~货; 袋 = 框(o, 64, 36, 101, 54) & (X > 65); 袋 = label(袋)[0]; 袋 = 袋 == np.bincount(袋.ravel())[1:].argmax() + 1
    面 = np.zeros(L.shape, bool)
    for x in range(o.shape[1]):          # 斜着的台面：每一列从上往下头一段暗的
        y = np.flatnonzero(暗[:, x] & (np.arange(L.shape[0]) > 18)); 
        if len(y): 面[y[0]:y[0] + 3, x] = 暗[y[0]:y[0] + 3, x]
    面 &= ~袋; 腿们 = 暗 & ~面 & ~袋; k, n = label(腿们); a = 桌(a, 面, [k == i for i in range(1, n + 1) if (k == i).sum() > 30], 5)
    货 &= ~面; k, n = label(货, np.ones((3, 3))); 段 = ((0, 11.8, 1), (11.8, 25.6, 2), (25.6, 34.2, 3), (34.2, 51, 4), (64, 77.4, 5), (77.4, 91, 6), (91, 103, 7))
    for l, r, 种 in 段:
        m = 货 & (X >= l) & (X < r)
        if m.sum() > 8: a = 上色(a, m, 摞(m, 种, 2 if 种 % 3 else 3), .024, .2, 移=(-.10, .10) if 种 % 2 else (.12, .12))
    底 = np.roll(货, 1, 0) & 面; a[底, :3] = (a[底, :3] * (.79, .71, .70)).astype(np.uint8)
    d = np.zeros(L.shape); c = X[袋].mean(); u = (X - c) / 17; v = (Y - 36) / 16; d += -.030 * u - .050 * v
    for q in (-.75, -.35, .1, .5, .85): p = (u - q * (1 + .5 * v)) * 17; d += np.where(np.abs(p) < .6, -.050, np.where(np.abs(p + 1.1) < .6, .030, 0)) * (v > .12 + .15 * abs(q))
    织 = (np.mod(X, 2) < 1) & (np.mod(Y, 2) < 1); d = np.where(织, d - .012, d); 沿 = 袋 & ~np.roll(袋, 1, 0); d = np.where(沿 & (u < .4), .055, d); a = 上色(a, 袋, d, .022, .2); return a, o


def 瓜():
    o = 读(哪('摊_瓜')); a = o.copy(); 全 = o[..., 3] > 0; Y, X = 格(o); C = [(5.6, 11.5, 5.6), (12.4, 5.3, 5.6), (18.2, 13.2, 6.6), (25.2, 7., 5.6), (31.4, 15.4, 5.6), (42.4, 15.6, 6.2), (54.2, 17.8, 6.8), (61.4, 12., 5.8), (68.4, 21., 6.4)]; k = 分(全, C)
    for i, (cx, cy, r) in enumerate(C):
        m = k == i; u, v, ρ = 圆(X, Y, cx, cy, r)
        if i == 5:          # 切开的那只
            皮 = m & (ρ > .84); 肉 = m & ~皮; a = 上色(a, 皮, -.03 * u - .04 * v, .024, .3); 籽 = np.min([np.hypot(X - cx - 2.7 * np.cos(q), (Y - cy - 2.7 * np.sin(q))) for q in np.arange(7) * np.pi * 2 / 7 + .2], 0); d = np.where(ρ > .68, .035, -.012) - .02 * u; d = np.where(籽 < .62, -.115, d); d = np.where(ρ < .22, -.030, d); a = 上色(a, 肉, d, .024, .2); continue
        斜 = (-.5, .15, .4, -.2, .3, 0, -.1, .45, -.35)[i]; s, c = np.sin(斜), np.cos(斜); p, q = u * c + v * s, -u * s + v * c; 弧 = p / np.sqrt(np.maximum(1 - q ** 2 * .82, .10)); 棱 = np.mod((弧 + 1.25) * (1.25 if i % 2 else 1.45) + i * .3, 1); d = np.where(棱 < .20, -.042, np.where(棱 < .55, .014, 0)); d += -.034 * u - .046 * v; d = np.where((ρ > .93) & (v > -.1), d - .045, d); d = np.where((np.hypot(u + .38, v + .42) < .24), d + .040, d)
        蒂 = np.hypot(p, q + .86) < .20; d = np.where(蒂, -.085, d); 边 = m & (np.roll(k, 1, 1) != i) & (np.roll(k, 1, 1) >= 0); d = np.where(边, d - .035, d); a = 上色(a, m, d, .024, .15)
    return a, o


def 帽子():
    o = 读(哪('摊_旧帽子')); a = o.copy(); 全 = o[..., 3] > 0; Y, X = 格(o); cx, cy = 41.4, 14.; u, v = (X - cx) / 16.3, (Y - cy) / 14.6; ρ = np.hypot(u, v); 大 = 全 & (X > 24.6) & (X < 57.6) & (ρ < 1.06); 小 = 全 & ~大; θ = np.arctan2(v, u)
    环 = ρ * 7.6; 圈 = np.floor(环); 辫 = np.mod(θ * (圈 * 2.1 + 3) / np.pi * 1.6 + 圈 * .5, 1) < .5; d = np.where(np.mod(环, 1) < .30, -.040, np.where(辫, .020, -.006)) - .045 * u - .035 * v; 冠 = np.hypot((X - 41.) / 9.2, (Y - 14.) / 8.4); d = np.where((冠 > .84) & (冠 < 1.04), -.080, d); d = np.where((冠 >= 1.04) & (冠 < 1.34) & (u + v > .1), d - .050, d); d = np.where(冠 <= .84, d + .012 - .035 * (X - 41) / 9 + np.where(np.hypot((X - 39.5) / 4.6, (Y - 13) / 2.0) < 1, -.045, 0), d); d = np.where(ρ > .95, d + np.where(u + v < 0, .035, -.030), d); a = 上色(a, 大, d, .024, .35)
    k, n = label(小, np.ones((3, 3)))
    for i in range(1, n + 1):
        m = k == i
        if m.sum() < 12: continue
        y0, y1 = Y[m].min(), Y[m].max(); c = X[m].mean(); 冠宽 = max(np.flatnonzero(m[int(y1) - 3 if y1 - y0 > 4 else int(y0)]).size, 4) / 2; w = np.ptp(X[m]) / 2; d = -.036 * (X - c) / w; 带 = np.abs(Y - (y1 - 2)) < .5; d = np.where(带 & (np.abs(X - c) < 冠宽 + .6), d - .085, d); 沿 = (y1 - Y < 2); d = np.where(沿 & (y1 - Y >= 1), d + .038, np.where(沿, d - .030, d)); d = np.where(~沿 & ~带 & (np.abs(X - c + 冠宽 * .45) < 1), d + .040, d); d = np.where((Y - y0 < 1) & (np.abs(X - c) < 1.2), d - .040, d); a = 只明暗(a, m, d, .024, .5)
    return a, o


def 锁车():
    o = 读(哪('摊_修锁的')); a = o.copy(); Y, X = 格(o); 身 = 框(o, 0, 14, 35, 27); 身 &= ~((X > 33) & (Y < 16)); a = 上色(a, 身, 板(身, 6, (11, 23), (6, 9), 2), .022, .1); 钉 = 身 & np.isin(Y, (18, 25)) & np.isin(X, (3, 9, 13, 21, 25, 31)); a[钉, :3] = (a[钉, :3] * .62).astype(np.uint8); 钉 = np.roll(钉, -1, 1) & 身; a[钉, :3] = np.minimum(a[钉, :3] * 1.22, 255).astype(np.uint8)
    轮 = 框(o, 2, 27, 21, 42); u, v, ρ = 圆(X, Y, 11.4, 33.5, 8.3); d = -.045 * u - .045 * v + np.where(ρ > .92, -.02, np.where(ρ > .78, .03, 0)) + np.where(ρ < .17, .05, 0); a = 上色(a, 轮, d, .022, .1); return a, o


def 布卷():
    n = '摊_卖布的'; o = 读(哪(n)); a = o.copy(); Y, X = 格(o); lab = 亮度(o); C = [(47.5, 90.8, 6.8), (60.5, 90.8, 6.8), (73.5, 90.5, 6.8), (86., 90.3, 6.8), (54.5, 80.3, 6.8), (67.5, 80.3, 6.8), (80., 80.3, 6.8), (63., 69.8, 7.2)]
    卷 = (o[..., 3] > 0) & (Y > 61) & (lab[..., 0] < .53) & np.any([np.hypot(X - x, Y - y) < q + 1.2 for x, y, q in C], 0); h = 分(卷, C); r = np.random.default_rng(3)
    for i, (cx, cy, R) in enumerate(C):
        m = h == i; u, v, ρ = 圆(X, Y, cx, cy, R); θ = np.arctan2(v, u) / (2 * np.pi); 圈 = np.mod(ρ * 2.15 - θ - r.uniform(), 1); d = np.where(圈 < .34, -.040, .016) - .030 * u - .038 * v; d = np.where(ρ > .90, np.where(u + v < 0, .040, -.060), d); d = np.where(ρ < .16, -.090, d); a = 上色(a, m, d + r.uniform(-.012, .012), .022, .3, 移=((.0, .08), (-.10, .10), (-.06, .04))[i % 3])
    return a, o


def 炉子():
    o = 读(哪('烤饼的炉子')); a = o.copy(); 全 = o[..., 3] > 0; Y, X = 格(o); L = 亮度(o)[..., 0]; 黄 = 全 & (L > .74); 下 = 黄 & (Y > 15); 洞 = 全 & (L < .18) & (Y > 12); 身 = 全 & ~黄 & ~洞; a = 上色(a, 身, 泥灶(a, 身, (13, 14), 5), .022, .45); 顶 = 黄 & (Y < 4); a[顶, :3] = np.where((Y[顶] > 0)[:, None], (44, 24, 19), (96, 60, 46)); return 熄(a, 下 | 洞, 2), o


if __name__ == '__main__':
    import sys; sys.path.insert(0, str(H.parents[3] / 'cloud_steam/tools')); import swing
    活 = {'摊_干果_货': 干果, '干果筐一': lambda: 筐('干果筐一', 3, 2), '干果筐二': lambda: 筐('干果筐二', 8, 1), '摊_烤饼_货': 烤饼, '烤饼的炉子': 炉子, '摊_桥头早饭_货': 早饭, '摊_陶碗_货': 陶碗, '摊_瓜': 瓜, '摊_旧帽子': 帽子, '摊_修锁的': 锁车, '摊_卖布的': 布卷, '菜铺的菜筐': lambda: 菜筐('菜铺的菜筐', 5, 6, 0), '菜铺里的筐': lambda: 菜筐('菜铺里的筐', 7, 6, 2), '菜铺顶的筐': lambda: 菜筐('菜铺顶的筐', 4, 0, 1)}
    for n, f in 活.items():
        a, o = f(); assert (a[..., 3] == o[..., 3]).all(), n; Image.fromarray(a).save(出 / f'{n}.png'); m = o[..., 3] > 0; print(n, '明暗差', round(float(亮度(a)[..., 0][m].mean() - 亮度(o)[..., 0][m].mean()), 4), '换了', int((a != o).any(-1).sum()), '/', int(m.sum()))
        if n in swing.HANG:
            l, b = swing.strips(n, Image.fromarray(a)); _, c = swing.strips(n, Image.fromarray(o)); assert [q[1:] for q in b] == [q[1:] for q in c]; b[0][0].save(出 / f'拆好/{n}_动.png'); g = Image.open(S.parents[2] / f'cloud_steam/art/jing/新/集/{n}.png'); l = l if l.size == g.size else l.crop(l.getbbox()); assert l.size == g.size, (n, l.size, g.size); l.save(出 / f'拆好/{n}.png')
