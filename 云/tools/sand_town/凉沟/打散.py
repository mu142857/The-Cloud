"""把凉沟里「一个模子贴很多遍」的八处和黑道脚边那道亮线重画（12-25，主对话派的）。
读的是游戏真正在用的那张（先看 踩上去会动/抠好的，再看 前景/重画/凉沟，再看 凉沟/），画完存到 凉沟/重复的/ 同样的路径，原稿不动。
颜色全从原图上取，不加新颜色；走的线、台沿的轮廓、水、机关不碰。坐标是沟坐标。
  python3 -B 打散.py          全画
  python3 -B 打散.py 蕨 菜     只画这几处（别的照上次存的）"""
import sys, math; from pathlib import Path; import numpy as np; from PIL import Image
CL = Path(__file__).resolve().parents[4]; sys.path.insert(0, str(CL / 'cloud_steam/tools')); import moved
SRC = CL / '云/art/sand_town/凉沟'; REDO = SRC.parent / '前景/重画/凉沟'; CUT = SRC / '踩上去会动/抠好的'; OUT = SRC / '重复的'
AT = {'沟底': (1000, 2080), '沟口': (1000, 0), '半腰': (1000, 1040), '黑道': (-20, 1670)}
def 源(p):
    c = CUT / p.replace('/', '_'); s = REDO / p if (REDO / p).exists() else SRC / p
    return Path(moved.held(c if c.exists() else moved.held(s)))
class 图:
    def __init__(s, p): s.p = p; s.a = np.array(Image.open(源(p)).convert('RGBA')); s.x0, s.y0 = AT[p.split('/')[0]]; s.h, s.w = s.a.shape[:2]; s.原 = s.a.copy()
    def 切(s, x0, y0, x1, y1): return np.s_[y0 - s.y0:y1 - s.y0, x0 - s.x0:x1 - s.x0]
    def 点(s, x, y, c, 只空=False, 只实=False):
        x, y = int(round(x)) - s.x0, int(round(y)) - s.y0
        if 0 <= x < s.w and 0 <= y < s.h and not (只空 and s.a[y, x, 3]) and not (只实 and not s.a[y, x, 3]): s.a[y, x] = (*c, 255)
    def 归色(s):
        """改过的格子一律换成这张原图上本来就有的、最近的颜色，不添新颜色"""
        有 = np.unique(s.原[s.原[..., 3] > 0][:, :3], axis=0).astype(int); z = (s.a != s.原).any(-1) & (s.a[..., 3] > 0); c, i = np.unique(s.a[z][:, :3], axis=0, return_inverse=True); 近 = np.array([有[np.abs((有 - v) * (3, 5, 2)).sum(1).argmin()] for v in c.astype(int)]); s.a[z, :3] = 近[i.reshape(-1)]
    def 存(s): s.归色(); f = OUT / s.p; f.parent.mkdir(parents=True, exist_ok=True); Image.fromarray(s.a).save(f); print(s.p, int((s.a != s.原).any(-1).sum()))
def 曲(p, n=60):
    """过几个点的顺滑线"""
    p = np.array(p, float); t = np.linspace(0, 1, n)
    if len(p) == 2: return p[0] + (p[1] - p[0]) * t[:, None]
    if len(p) == 3: return (1 - t)[:, None]**2 * p[0] + 2 * (t * (1 - t))[:, None] * p[1] + t[:, None]**2 * p[2]
    return (1 - t)[:, None]**3 * p[0] + 3 * (t * (1 - t)**2)[:, None] * p[1] + 3 * (t**2 * (1 - t))[:, None] * p[2] + t[:, None]**3 * p[3]
def 细线(g, p, c, 梢=None, 梢从=.7, **k):
    """一格宽的线，拐弯的地方不堆成直角"""
    q = []
    for x, y in np.round(曲(p, 160)).astype(int):
        if q and q[-1] == (x, y): continue
        if len(q) > 1 and abs(q[-2][0] - x) == 1 and abs(q[-2][1] - y) == 1: q.pop()
        q.append((int(x), int(y)))
    for i, (x, y) in enumerate(q): g.点(x, y, 梢 if 梢 and i >= len(q) * 梢从 else c(i / len(q)) if callable(c) else c, **k)
    return q
def 片(g, p, w, 暗, 明, 筋=None, 边=None, 形=.45, **k):
    """一片叶子：中间一根筋，朝右上的半边亮，背着的半边暗。形：最宽的地方在哪儿"""
    q = 曲(p); lo, hi = np.floor(q.min(0) - w - 1).astype(int), np.ceil(q.max(0) + w + 1).astype(int); Y, X = np.mgrid[lo[1]:hi[1] + 1, lo[0]:hi[0] + 1]
    d = np.hypot(X[..., None] - q[:, 0], Y[..., None] - q[:, 1]); i = d.argmin(-1); d = d.min(-1); t = i / (len(q) - 1); 宽 = w * np.where(t < 形, np.sin(t / 形 * np.pi / 2)**.7, np.cos((t - 形) / (1 - 形) * np.pi / 2)**.8); m = d <= np.maximum(宽, .35)
    T = np.gradient(q, axis=0); n = np.stack([-T[:, 1], T[:, 0]], 1); s = (X - q[i, 0]) * n[i, 0] + (Y - q[i, 1]) * n[i, 1]; 朝 = n[i, 0] * .7 - n[i, 1] * .7; 亮 = s * 朝 > 0
    for y, x in zip(*np.nonzero(m)):
        c = 明 if 亮[y, x] else 暗
        if 边 and 亮[y, x] and d[y, x] > 宽[y, x] - 1 and t[y, x] > .35: c = 边
        if 筋 and d[y, x] < .5 and .1 < t[y, x] < .8: c = 筋
        g.点(X[y, x], Y[y, x], c, **k)
def 补(a, 洞, 框, 别取=None):
    """把抠掉的地方照左右两边的土接上：一行一行，从两头的颜色淡过去，再借上下的花纹，不留一块平的"""
    y0, y1, x0, x1 = 框; r = np.random.RandomState(7)
    for y in range(y0, y1):
        z = np.nonzero(洞[y, x0:x1])[0] + x0
        if not len(z): continue
        for g in np.split(z, np.nonzero(np.diff(z) > 1)[0] + 1):
            l, n = g[0] - 1, g[-1] + 1; L = a[y, l, :3].astype(float); R = a[y, n, :3].astype(float) if n < a.shape[1] else L; w = len(g); s = r.uniform(.3, .7)
            if 别取 is not None:
                甲, 乙 = 别取[y, l], n >= a.shape[1] or 别取[y, n]; s = 0. if 甲 and not 乙 else 1. if 乙 and not 甲 else s
                if 甲 and 乙: L = R = a[y - 1, l + 1, :3].astype(float)
            for i, x in enumerate(g): a[y, x, :3] = np.round(L if (i + .5) / w < s else R)
def 胖(m, n=1):
    for _ in range(n): m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
    return m
def 是(a, 色): return np.logical_or.reduce([(a[..., :3] == c).all(-1) for c in 色]) & (a[..., 3] > 0)
做 = {}
def 记(n, *层): return lambda f: 做.__setitem__(n, (层, f)) or f
def 长短(n, r, 亮, 灭):
    """有长有短、有断有续：交替的亮段和暗段，长短差得开"""
    o = np.zeros(n, int); i = int(r.uniform(0, 灭[1])); k = 0
    while i < n: w = int(r.choice(亮)); o[i:i + w] = 1 + (k % 3 == 1); i += w + int(r.uniform(*灭) if r.rand() < .55 else r.uniform(1, 3)); k += 1
    return o
# ---------------------------------------------------------------- 〇 黑道脚边那道亮线
@记('黑道线', '黑道/8_脚下.png')
def _(g):
    a = g.a; m = a[..., 3] > 0; t = m.argmax(0); 有 = m.any(0); r = np.random.RandomState(27); 亮色 = (64, 43, 25); 半 = (47, 31, 18); o = 长短(g.w, r, [3, 4, 6, 9, 15, 23], (4, 26))
    for x in np.nonzero(有)[0]:
        y = t[x]
        if tuple(a[y, x, :3]) != 亮色: continue
        底 = a[min(y + 2, g.h - 1), x, :3].copy(); a[y, x, :3] = [底, 亮色, 半][o[x]]
        if o[x] == 1 and r.rand() < .25: a[y + 1, x, :3] = 半
    # 线底下压几块半埋的石片和土坷垃，把一级一级的台阶盖过去
    for x, w, h in ((196, 9, 3), (221, 5, 2), (243, 14, 4), (268, 6, 2), (289, 4, 2), (318, 11, 3), (371, 7, 3), (402, 16, 4), (460, 6, 2), (521, 12, 3), (588, 5, 2), (640, 10, 3)):
        i = x - g.x0
        if not 有[i:i + w].all() or tuple(g.原[t[i], i, :3]) != 亮色: continue
        for j in range(w):
            y = t[i + j]; d = max(1, round(h * math.sin(math.pi * (j + .7) / (w + .6))**.6))
            for k in range(d): a[y + k, i + j, :3] = 亮色 if k == 0 and j > w * .3 else 半 if k < d - 1 or j > w * .6 else (26, 8, 3)
            if j > 1: a[y + d, i + j, :3] = (26, 8, 3)
# ---------------------------------------------------------------- 一 井里土层的卵石
@记('卵石', '沟底/5_崖身.png')
def _(g):
    a = g.a; 旧 = 卵石在(g); 下 = 旧 | np.roll(旧, 1, 0) | np.roll(旧, 2, 0) | np.roll(旧, 3, 0); L = a[..., :3].astype(float) @ (.3, .59, .11); 洞 = (胖(旧, 1) | 胖(下, 1) & (L < 中值(L) - 3)) & (a[..., 3] > 0) & ~留(g); 洞 |= np.roll(洞, 1, 1) & ~留(g) & (a[..., 3] > 0) & (L > 中值(L) + 5); 补(a, 洞, (0, g.h, 0, g.w), 留(g)); r = np.random.RandomState(61)
    土色 = lambda x, y: a[y - g.y0, x - g.x0, :3].astype(float)
    def 石(cx, cy, w, h, 斜, sd, 露=.55, 深=1.):
        """半埋着的一块：上头一个面受点光，正面暗，下半截没进土里；不描边"""
        q = np.random.RandomState(sd); 底 = 土色(int(cx), int(cy)); n = q.randint(5, 8); th = np.sort((np.arange(n) + q.uniform(-.3, .3, n)) * 2 * np.pi / n); R = q.uniform(.82, 1.06, n); P = np.array([(w / 2 * u * math.cos(k), h / 2 * u * math.sin(k)) for k, u in zip(th, R)])
        w, h = w * 1.18, h * 1.2; 石色 = np.array([136, 114, 84.]); 面, 正, 影 = 底 * (1 - .62 * 深) + 石色 * .62 * 深, 底 * (1 - .34 * 深) + 石色 * .34 * 深, 底 * .72; 棱 = q.uniform(-.25, .05) * h; 折 = q.uniform(-.2, .3) * w
        for y in range(int(cy - h), int(cy + h) + 2):
            for x in range(int(cx - w), int(cx + w) + 1):
                u, v = x - cx, y - cy - (x - cx) * 斜; 里 = all((P[(k + 1) % n][0] - P[k][0]) * (v - P[k][1]) - (P[(k + 1) % n][1] - P[k][1]) * (u - P[k][0]) >= 0 for k in range(n)); 线 = h * (露 - .5) + math.sin(u * .9 + sd) * .8
                if not (0 <= y - g.y0 < g.h and 0 <= x - g.x0 < g.w) or not a[y - g.y0, x - g.x0, 3] or 留住[y - g.y0, x - g.x0]: continue
                if 里 and v < 线: a[y - g.y0, x - g.x0, :3] = np.clip(np.round(面 if v < 棱 + .12 * u and u < 折 + w * .3 else 正 if v < 棱 + h * .28 or u < 折 else 正 * .84), 0, 255)
                elif 里 and v < 线 + 1.2 and u > -w * .2: a[y - g.y0, x - g.x0, :3] = np.round(影)
    留住 = 胖(留(g), 1)
    # 每一段摆法不一样：一堆大的带碎的、横插的一溜石板、空一截、零星两三粒
    for t in 石头单: 石(*t)
    for x, y, n, w, sd in 碎单:
        q = np.random.RandomState(sd)
        for _k in range(n):
            u, v = int(x + q.normal(0, w)), int(y + q.normal(0, w * .16)); L = q.choice([1, 2, 2, 3])
            for j in range(L):
                i = (v - g.y0, u + j - g.x0)
                if 0 <= i[0] < g.h - 1 and 0 <= i[1] < g.w and a[i][3] and not 留住[i]: a[i][:3] = np.clip(a[i][:3] * (1.38 if j else 1.2), 0, 255)
石头单 = [(1244, 2424, 21, 13, -.10, 1), (1262, 2430, 11, 8, .15, 2, .6), (1256, 2417, 8, 6, .2, 3), (1331, 2424, 26, 6, -.13, 4, .8, .8), (1352, 2417, 19, 5, -.16, 5, .8, .7), (1409, 2427, 14, 11, .1, 6), (1398, 2432, 7, 5, 0, 7), (1489, 2412, 17, 12, -.18, 8, .5), (1503, 2418, 9, 6, .1, 9), (1546, 2402, 8, 6, 0, 10),
       (1640, 2394, 24, 14, -.06, 11), (1622, 2400, 10, 7, .2, 12), (1657, 2403, 7, 5, 0, 13), (1757, 2394, 15, 6, -.2, 14, .8), (1773, 2400, 9, 5, -.1, 15, .7), (1836, 2411, 12, 9, .1, 16),
       (1012, 2636, 13, 8, .05, 21, .6, .9), (1156, 2622, 15, 8, -.1, 22, .6), (1319, 2607, 16, 10, .12, 23), (1333, 2612, 7, 5, 0, 24), (1441, 2614, 22, 7, -.12, 25, .8, .7), (1530, 2593, 9, 7, .1, 26), (1548, 2596, 15, 10, -.1, 27), (1668, 2581, 11, 6, -.2, 28, .7), (1064, 2430, 18, 9, .06, 31), (1080, 2436, 8, 5, 0, 32), (1022, 2436, 9, 7, .1, 33),
       (1010, 2886, 12, 8, .1, 41), (1322, 2872, 19, 11, -.08, 42), (1338, 2878, 8, 5, .1, 43), (1302, 2880, 6, 5, 0, 44), (1404, 2866, 21, 6, -.2, 45, .8, .8),
       (1546, 2869, 20, 12, -.08, 46), (1563, 2874, 9, 6, .1, 47, .6), (1592, 2856, 15, 6, -.22, 48, .8), (1484, 2874, 8, 6, .1, 49)]
碎单 = [(1250, 2433, 9, 12, 51), (1410, 2434, 6, 8, 52), (1450, 2424, 5, 14, 53), (1650, 2406, 10, 13, 54), (1764, 2404, 6, 8, 55), (1325, 2615, 7, 10, 56), (1540, 2602, 6, 9, 57), (1072, 2440, 6, 8, 58), (1326, 2882, 9, 14, 59), (1160, 2628, 4, 7, 60), (1556, 2880, 7, 12, 61)]
def 中值(L): from PIL import ImageFilter; return np.array(Image.fromarray(L.astype(np.uint8)).filter(ImageFilter.MedianFilter(31))).astype(float)
def 卵石在(g):
    """找旧的卵石：三条带子里比旁边的土亮出一截的小块，螺、贝壳、鱼骨、破缸不算"""
    a = g.a.astype(float); L = a[..., :3] @ (.3, .59, .11); 中 = 中值(L); X = np.arange(g.w) + g.x0; Y = np.arange(g.h)[:, None] + g.y0; z = np.zeros(L.shape, bool)
    for y0, 半 in ((2422, 40), (2604, 34), (2874, 36)): f = y0 + 22 * np.sin(X / 210. + y0) + 9 * np.sin(X / 71.); z |= np.abs(Y - f) < 半
    z = z & (L > 中 + 13) & (a[..., 3] > 0) & (X < 1862) & (a[..., 0] - a[..., 1] < 27) & ~留(g); 石块 = np.zeros(z.shape, bool)
    for P in 连片(z):      # 卵石都不大；长条的岩层、崖上的白边不算
        if np.ptp(P[:, 1]) <= 36 and np.ptp(P[:, 0]) <= 18 and len(P) >= 3: 石块[P[:, 0], P[:, 1]] = True
    return 石块
def 留(g):
    X = np.arange(g.w) + g.x0; Y = np.arange(g.h)[:, None] + g.y0; o = np.zeros((g.h, g.w), bool); a = g.原
    for x, y, R in ((1398, 2372, 13.6), (1540, 2388, 12.5), (1690, 2392, 11.8), (1120, 2716, 12), (1300, 2880, 15), (1500, 2890, 12), (1740, 2906, 14)): o |= np.hypot(X - x, Y - y) < R
    o |= (X > 1240) & (X < 1500) & (Y > 2468) & (Y < 2560); o |= ((X - 1087) / 46)**2 + ((Y - 2582) / 62)**2 < 1; o |= 胖((a[..., 0].astype(int) - a[..., 1] >= 27) & (X < 1160), 1)      # 大鱼骨、破缸
    绿 = (a[..., 1].astype(int) > a[..., 0].astype(int) + 4) | (a[..., :3].sum(-1) < 40); return o | 胖(绿, 2) | (a[..., 3] == 0)
# ---------------------------------------------------------------- 二 井里三块小台的亮线
@记('小台', '沟底/8_脚下.png')
def _(g):
    a = g.a; 亮, 次, 苔, 暗, 泥 = (213, 201, 126), (145, 146, 72), (108, 116, 52), (55, 84, 47), (55, 40, 23)
    for k, (y, x0, x1) in enumerate(((2370, 1070, 1210), (2500, 1130, 1270), (2660, 1190, 1330))):
        s = a[g.切(x0, y - 2, x1, y + 12)]; m = s[..., 3] > 0; 列 = np.nonzero(m.any(0))[0]; r = np.random.RandomState(80 + k); t = m.argmax(0); n = len(列); o = 长短(n, r, [2, 3, 5, 8, 14], (5, 22)); 口 = [.28, .7, .5][k]
        for i, x in enumerate(列):
            u = i / n; y_ = t[x]; 近 = abs(u - 口) < [.16, .12, .22][k]; s[y_, x, :3] = 亮 if o[i] == 1 and 近 else 次 if o[i] else (苔 if r.rand() < .6 else 暗)
            if not 近 and o[i] == 0 and m[y_ + 1, x]: s[y_ + 1, x, :3] = 暗 if r.rand() < .7 else 泥
        for _k in range([3, 5, 2][k]):      # 苔从台沿上搭下来几绺，长短不一
            i = int(r.uniform(4, n - 6)); w = r.randint(3, 9)
            for j in range(w):
                x = 列[min(i + j, n - 1)]; h = int(1 + r.uniform(2, 6) * math.sin(math.pi * (j + .5) / w))
                for d in range(h):
                    if t[x] + 1 + d < s.shape[0] and m[t[x] + 1 + d, x]: s[t[x] + 1 + d, x, :3] = 苔 if d == 0 else 暗
# ---------------------------------------------------------------- 三 井里的根须
@记('根须', '沟底/7b_叶.png')
def _(g):
    a = g.a; 暗, 中, 明, 亮 = (18, 9, 2), (33, 22, 4), (52, 38, 11), (76, 62, 26)
    for x0, y0, x1, y1 in ((1105, 2378, 1131, 2458), (1168, 2508, 1196, 2594), (1280, 2600, 1306, 2654), (1238, 2668, 1262, 2730)): a[g.切(x0, y0, x1, y1)] = 0
    s = a[g.切(1030, 2290, 1230, 2500)]; s[是(s, ((207, 199, 133),))] = (52, 38, 11, 255)      # 上头几根细的：断成点的亮边收成一条连着的暗线
    色 = lambda t: 明 if t < .2 else 亮 if t < .55 else 明
    def 根(p, 粗=0., 须=()):
        q = 细线(g, p, 色)
        for i, (x, y) in enumerate(q):
            if i < len(q) * 粗: g.点(x - 1, y, 暗); (i % 9 in (2, 3, 4)) and g.点(x, y, 亮)
        for k, dx, dy in 须: x, y = q[int(len(q) * k)]; 细线(g, [(x, y), (x + dx * .7, y + dy * .3), (x + dx, y + dy)], 明)
    根([(1112, 2378), (1119, 2404), (1107, 2424), (1114, 2447)], .5, ((.35, -6, 13), (.6, 7, 11)))
    根([(1122, 2378), (1125, 2386), (1121, 2397)])
    根([(1176, 2508), (1172, 2530), (1184, 2541), (1181, 2562)], .75, ((.5, 5, 17), (.82, -5, 8), (.3, -4, 9)))
    根([(1283, 2600), (1292, 2612), (1287, 2624)], .3)
    根([(1243, 2668), (1239, 2684), (1250, 2697), (1244, 2719)], .35, ((.55, 6, 9),)); 根([(1251, 2668), (1253, 2676), (1250, 2683)])
# ---------------------------------------------------------------- 四 干瀑布三层台沿的白竖条
@记('台沿', '沟底/5_崖身.png')
def _(g):
    """白竖条大多收回石头色里，只留两三处水印，宽窄、长短、疏密都不一样；石头面上添几道横着走的裂口"""
    a = g.a; L = lambda c: np.asarray(c, float) @ (.3, .59, .11); 浅, 米 = (139, 106, 74), (192, 166, 128)
    单 = [dict(框=(2153, 2399, 2420, 30), 印=[(47, 21, 15), (72, 4, 8), (196, 7, 12)], 裂=[(4, 9, 58), (88, 14, 74), (142, 7, 40), (203, 16, 34)], 亮=[(0, 19), (31, 46), (92, 9), (104, 71), (196, 5), (214, 29)]),
         dict(框=(1853, 2084, 2550, 29), 印=[(21, 5, 13), (150, 26, 17), (196, 3, 9)], 裂=[(9, 13, 39), (62, 8, 82), (118, 15, 27), (171, 10, 44)], 亮=[(3, 11), (27, 83), (128, 38), (175, 7), (190, 39)]),
         dict(框=(1629, 1745, 2690, 26), 印=[(9, 12, 14), (78, 4, 9)], 裂=[(30, 9, 45), (64, 14, 38)], 亮=[(8, 34), (57, 13), (88, 27)])]
    for k, q in enumerate(单):
        x0, x1, y, h = q['框']; r = np.random.RandomState(400 + k); s = a[g.切(x0, y, x1, y + h)]; W = s.shape[1]; 原 = s.copy(); l = L(s[..., :3]); 色差 = s[..., 0].astype(int) - s[..., 2]; 条 = (l > 86) & (s[..., 3] > 0) & (色差 > 30); 条[:1] = False
        细 = np.zeros(条.shape, bool); 细[1:-1, 1:-1] = (条[:-2, :-2] | 条[2:, 2:] | 条[2:, :-2] | 条[:-2, 2:])[...] & ~(条[:-2, 1:-1] & 条[2:, 1:-1]); 条 &= ~((np.arange(W) > W - 30) & (np.arange(h)[:, None] > 9) & (l > 150) & 细)      # 右头台底那道斜的细亮边是照出来的，留着
        底 = 条.copy(); 色 = s[..., :3].astype(float)
        for _k in range(60):      # 从四周的石头色往里填，横着先填
            if not 底.any(): break
            新, 数 = np.zeros(色.shape), np.zeros(底.shape)
            for 轴, 走, 重 in ((1, 1, 2), (1, -1, 2), (0, -1, 1)):
                b = np.roll(底, 走, 轴); 好 = 底 & ~b & (np.roll(s[..., 3], 走, 轴) > 0); 好[0 if 走 == 1 and 轴 == 0 else slice(0, 0)] = False; c = np.roll(色, 走, 轴); 挑 = 好 & (数 < 重); 新[挑] = c[挑]; 数[挑] = 重
            z = 数 > 0
            if not z.any(): break
            色[z] = 新[z]; 底 &= ~z
        s[..., :3][条] = np.round(色[条])
        for x, w, hh in q['印']:      # 水从台沿淌下来：几股宽窄不一、长短不一的挨着，中间露出石头，颜色降一档
            u = 0
            while u < w:
                股 = min(int(r.choice([1, 1, 2, 3, 4])), w - u); n = int(hh * r.choice([.35, .6, .85, 1.1])); 起 = 1 + int(r.rand() < .3)
                for e in range(股):
                    m = n - (0 if e == 股 // 2 else r.randint(1, 5))
                    for v in range(起, 起 + max(m, 1)):
                        if x + u + e < W and v < h - 4 and s[v, x + u + e, 3]: s[v, x + u + e, :3] = 米 if 股 >= 3 and e == 股 // 2 and v < 起 + m * .45 else 浅 if v < 起 + m * .8 else (104, 74, 48)
                u += 股 + int(r.choice([0, 1, 2, 4]))
        for x, v0, n in q['裂']:      # 横裂口：弯着走，中间宽两头细，底下那块的上沿接一点光
            v = float(v0)
            for u in range(n):
                v += r.choice([0, 0, 0, 0, 0, .5, -.5, 1]); i, e = int(v), min(u, n - 1 - u)
                if not (0 <= x + u < W) or not (2 < i < h - 5): continue
                for d in range(2 if e > 7 and u % 23 > 5 else 1): s[i + d, x + u, :3] = np.round(s[i + d, x + u, :3] * (.56 if d == 0 else .74))
                if e > 4 and (u // 7) % 3 == 1: s[i + 2, x + u, :3] = np.minimum(np.round(s[i + 2, x + u, :3] * 1.32), 浅)
        亮 = np.zeros(W, bool); [亮.__setitem__(slice(p, p + n), True) for p, n in q['亮']]
        for u in range(W):
            if s[0, u, 3] and L(原[0, u, :3]) > 120 and not 亮[u]: s[0, u, :3] = 浅 if math.sin(u / 5.3 + k) + math.sin(u / 13. + 2) > -.5 else (104, 74, 48)
# ---------------------------------------------------------------- 五 干瀑布的干草
@记('干草', '沟底/7b_叶.png')
def _(g):
    亮, 中, 暗, 深 = (240, 220, 176), (163, 136, 90), (115, 88, 54), (73, 50, 28); a = g.a
    z = 是(a, (亮, 中, 暗, 深)); Y = np.arange(g.h)[:, None] + g.y0; z &= Y > 2380; 团 = 干草团(z, g); print('  干草', 团)
    for x0, x1, y0, y1 in 团: s = a[g.切(x0, y0, x1 + 1, y1 + 1)]; s[是(s, (亮, 中, 暗, 深))] = 0
    #      几根 往左铺 往右铺 最高 歪 有几根穗 断茬
    式 = [(11, 6, 9, 22, 5, 2, 2), (5, 3, 4, 9, 2, 0, 3), (4, 2, 7, 17, 6, 1, 4), (13, 11, 6, 17, -4, 0, 2), (7, 2, 3, 12, 0, 0, 6), (9, 4, 12, 15, 8, 1, 0), (3, 4, 1, 13, -5, 1, 2), (9, 9, 10, 23, 2, 2, 2), (8, 8, 6, 12, -5, 1, 3)]
    for i, (x0, x1, y0, y1) in enumerate(团):
        n, 左, 右, 高, 歪, 穗, 茬 = 式[i % 9]; r = np.random.RandomState(500 + i); x = (x0 + x1) // 2; K = np.linspace(-1, 1, n) if n > 1 else [0]
        for j in r.permutation(n):
            u = K[j] + r.uniform(-.15, .15); h = 高 * (1 - .55 * abs(u)**1.4) * r.uniform(.72, 1.08); d = (左 if u < 0 else 右) * u + 歪 * h / 高; c = 深 if u < -.6 else [暗, 中, 深][int(j) % 3] if u < .2 else [中, 暗][int(j) % 2]; b = x + u * min(n, 9) * .6
            q = 细线(g, [(b, y1), (b + d * .15, y1 - h * .7), (b + d, y1 - h)], lambda t, c=c: 深 if t < .18 else c, 梢=亮 if u > .25 and r.rand() < .5 else None, 梢从=.78)
        for j in range(穗):
            h = 高 * (1.02 - .17 * j); d = 歪 + (j - .6) * 5; q = 细线(g, [(x + j, y1), (x + j + d * .1, y1 - h * .8), (x + j + d, y1 - h)], 暗 if j % 2 else 中); ex, ey = q[-1]; s = 1 if d > 0 else -1; [g.点(ex + s * o, ey - 1 + o, 亮 if o == 1 else 中) for o in range(3)]; g.点(ex, ey, 中)
        for j in range(茬): bx = x - 右 * .4 + r.uniform(-4, 9); hh = r.randint(2, 5); [g.点(bx, y1 - v, 暗 if v else 深) for v in range(hh)]
def 连片(m):
    """连在一起的一块块格子"""
    看 = np.zeros(m.shape, bool); o = []
    for y, x in zip(*np.nonzero(m)):
        if 看[y, x]: continue
        q = [(y, x)]; 看[y, x] = True; P = []
        while q:
            v, u = q.pop(); P.append((v, u))
            for b, c in ((v + 1, u), (v - 1, u), (v, u + 1), (v, u - 1)):
                if 0 <= b < m.shape[0] and 0 <= c < m.shape[1] and m[b, c] and not 看[b, c]: 看[b, c] = True; q.append((b, c))
        o.append(np.array(P))
    return o
def 干草团(z, g):
    """粘在一起的（隔 3 格以内）算一丛"""
    o = []
    for P in 连片(胖(z, 2)):
        P = P[z[P[:, 0], P[:, 1]]]
        if len(P) >= 25: o.append((int(P[:, 1].min()) + g.x0, int(P[:, 1].max()) + g.x0, int(P[:, 0].min()) + g.y0, int(P[:, 0].max()) + g.y0))
    return sorted(o)
# ---------------------------------------------------------------- 六 岸上的蕨和小圆丛（水边那几丛有倒影，不动）
绿 = dict(黑=(23, 23, 7), 深=(55, 84, 47), 暗=(87, 114, 60), 中=(124, 145, 76), 明=(164, 175, 96), 亮=(200, 202, 124), 尖=(228, 225, 159), 黄=(182, 175, 96))
def 蕨叶(g, x, f, dx, h, 垂, c, 稀=2, 长=5.):
    """一根羽叶：杆弯出去，两边的小叶从根到梢越来越短，朝上那排亮、朝下那排暗"""
    q = 曲([(x, f), (x + dx * .25, f - h), (x + dx * .75, f - h * 1.05), (x + dx, f - h + 垂)], 90); 细线(g, [(x, f), (x + dx * .25, f - h), (x + dx * .75, f - h * 1.05), (x + dx, f - h + 垂)], 绿['暗']); s = 1 if dx > 0 else -1; 走 = 0
    for i in range(1, 90):
        走 += np.hypot(*(q[i] - q[i - 1]))
        if i < 16 or 走 < 稀: continue
        走 = 0; t = i / 90; w = 长 * (1 - t)**.7 * min(1, t * 4) + .6; X, Y = q[i]
        for j in range(1, int(w) + 1): g.点(X + s * j * .5, Y - j, c[1] if j < w - 1 else c[2]); g.点(X + s * j * .45, Y + j * .9, c[0])
@记('蕨', '沟底/7b_叶.png')
def _(g):
    a = g.a; 色 = [v for v in 绿.values()] + [(213, 201, 126), (236, 222, 162), (145, 146, 72), (108, 116, 52)]
    from 半腰 import 路高 as 路
    高 = lambda x: int(路(x))
    for x0, x1 in ((1590, 1680), (1722, 1740), (1768, 1832), (1932, 1962), (2024, 2095), (2165, 2225), (2236, 2262), (2278, 2322)):
        s = a[g.切(x0, 高(x0) - 40, x1, 高(x1) + 11)]; s[...] = 0
    A, B, C = (绿['深'], 绿['暗'], 绿['中']), (绿['暗'], 绿['中'], 绿['明']), (绿['中'], 绿['明'], 绿['亮'])
    # 1650：一大丛，全往右边亮处伸，左边只有一根趴着的
    x, f = 1642, 高(1642) + 2
    for t in ((-19, 9, 7, A, 2, 4), (7, 28, 1, A, 1.6, 4.5), (15, 25, 4, B, 1.6, 5.5), (25, 21, 8, C, 1.6, 5.5), (33, 14, 9, C, 1.6, 6), (22, 9, 6, B, 2, 4.4)): 蕨叶(g, x, f, *t)
    q = 细线(g, [(x - 3, f), (x - 5, f - 9), (x - 4, f - 15)], 绿['中']); [g.点(x - 4 + dx, f - 16 + dy, 绿['亮']) for dx, dy in ((0, 0), (1, -1), (2, 0), (2, 1), (1, 2))]      # 一根还卷着的嫩芽
    # 1600：贴地的宽叶子
    for dx, h, w, c in ((-13, 4, 1.4, A), (-8, 9, 1.6, A), (-3, 12, 1.5, B), (12, 5, 1.5, A), (4, 10, 1.6, B), (8, 7, 1.7, C)): 片(g, [(1606 + dx * .2, 高(1606) + 2), (1606 + dx * .5, 高(1606) - h), (1606 + dx * 1.2, 高(1606) - h * .75)], w, c[0], c[1], None, c[2])
    # 1730：不种东西，留白；1800：一把细草，歪着，挑三根穗
    x, f = 1799, 高(1799) + 2
    for dx, h, 弯, c, 穗 in ((-9, 8, -9, A[0], 0), (-7, 15, -9, A[1], 0), (-5, 21, -5, B[1], 0), (-3, 27, 3, B[0], 1), (-2, 17, -3, A[0], 0), (0, 24, 9, B[1], 0), (1, 31, 13, B[1], 1), (3, 19, 13, C[1], 0), (4, 23, 19, B[1], 1), (6, 12, 13, C[1], 0), (8, 8, 11, B[0], 0)):
        q = 细线(g, [(x + dx, f), (x + dx + 弯 * .1, f - h * .75), (x + dx + 弯, f - h)], c, 梢=绿['亮'] if dx > 0 else None, 梢从=.8)
        if 穗: ex, ey = q[-1]; [g.点(ex + j * .5, ey - 3 + j, 绿['黄'] if j % 2 else 绿['尖']) for j in range(5)]; [g.点(ex + 1 + j * .5, ey - 2 + j, 绿['黄']) for j in range(3)]
    # 1945：两三片小叶子。2050：一丛矮的，左边压着一片枯的
    for dx, h, w, c in ((-7, 3, 1.1, A), (-2, 8, 1.3, B), (6, 5, 1.3, C)): 片(g, [(1947, 高(1947) + 2), (1947 + dx * .4, 高(1947) - h), (1947 + dx, 高(1947) - h)], w, c[0], c[1], None, c[2])
    x, f = 2062, 高(2062) + 2
    for t in ((-27, 11, 10, (绿['暗'], (145, 146, 72), 绿['黄']), 2, 3.6), (-14, 16, 7, B, 1.6, 4.6), (17, 15, 6, C, 1.6, 5), (28, 8, 6, C, 1.6, 4.6)): 蕨叶(g, x, f, *t)
    # 2165-2225：爬地的藤，叶子疏密不一
    q = 细线(g, [(2196, 高(2196) + 1), (2208, 高(2208) - 4), (2226, 高(2226) + 3), (2246, 高(2246) + 1)], 绿['深'])
    for k, h, w, c in ((.04, 4, 2.2, A), (.16, 7, 2.6, B), (.23, 5, 2., A), (.52, 5, 2.3, B), (.9, 6, 2.6, C)): x, y = q[int(len(q) * k)]; 片(g, [(x, y + 1), (x + 1, y - h * .6), (x + 3, y - h)], w, c[0], c[1], None, c[2])
    # 2300：晒黄的草，一根折了
    x, f = 2300, 高(2300) + 2; 黄 = (145, 146, 72), 绿['黄'], (213, 201, 126)
    for dx, h, 弯, c in ((-6, 7, -9, 黄[0]), (-4, 13, -6, 黄[0]), (-2, 18, 2, 黄[1]), (0, 11, 5, 黄[0]), (2, 21, 9, 黄[1]), (4, 12, 12, 黄[2]), (6, 6, 9, 黄[1])): 细线(g, [(x + dx, f), (x + dx + 弯 * .1, f - h * .75), (x + dx + 弯, f - h)], c, 梢=(236, 222, 162) if dx in (2, 4) else None, 梢从=.75)
    细线(g, [(x - 8, f), (x - 9, f - 12)], 黄[0]); 细线(g, [(x - 9, f - 12), (x - 17, f - 6)], 黄[1])
# ---------------------------------------------------------------- 七 近岸的水草
@记('近岸草', '沟底/8c_近岸.png')
def _(g):
    深, 中, 半, 亮 = (16, 37, 23), (31, 58, 34), (145, 146, 72), (182, 175, 96); a = g.a; 旧 = 是(a, (深, 中, 亮, 半, (10, 18, 6)))
    m = a[..., 3] > 0; t = m.argmax(0); 岸 = t.astype(float); 草 = np.zeros(g.w, bool); 列 = np.nonzero(是(a, (深, 中)).any(0))[0]
    for x in 列: 草[max(0, x - 2):x + 3] = True
    有 = m.any(0); 好 = np.nonzero(有 & ~草)[0]; 岸 = np.round(np.interp(np.arange(g.w), 好, t[好])).astype(int); 土 = a[..., :3].copy()
    段 = []; z = np.nonzero(草 & 有)[0]
    for q in np.split(z, np.nonzero(np.diff(z) > 1)[0] + 1): 段.append((int(q[0]) + g.x0, int(q[-1]) + g.x0, int(t[q].min()) + g.y0))
    print('  近岸草', 段)
    for x0, x1, _y in 段:
        for x in range(x0 - g.x0, x1 - g.x0 + 1):
            a[:岸[x], x] = 0; c = a[岸[x]:, x]; k = 是(c[None], (深, 中, 亮, 半))[0]; 取 = 好[np.abs(好 - x).argmin()]; c[k, :3] = 土[岸[取]:, 取][:len(c)][k] if len(土[岸[取]:, 取]) >= len(c) else (10, 18, 6); c[k, 3] = 255
    脚 = lambda x: int(岸[int(x) - g.x0]) + g.y0 + 1
    def 叶(x, 单, w=1.5):
        for dx, h, 弯, 边 in 单:      # 一片一片宽叶子；只有朝右上、伸得高的那几片尖上有光
            f = 脚(x + dx); 片(g, [(x + dx, f), (x + dx + 弯 * .2, f - h * .7), (x + dx + 弯, f - h)], w, 深, 中, 形=.3, 只空=True)
            if 边: q = 曲([(x + dx, f), (x + dx + 弯 * .2, f - h * .7), (x + dx + 弯, f - h)]); [g.点(px + (1 if 弯 >= 0 else 0), py, 亮 if i > 52 else 半) for i, (px, py) in enumerate(q) if i > 60 - 边]
    式 = [[(-7, 9, -7, 0), (-3, 17, -3, 0), (1, 13, 4, 12), (4, 8, 8, 0)], [(-3, 6, -5, 0), (1, 9, 3, 9)], [(-12, 7, -8, 0), (-8, 13, -9, 0), (-4, 21, -7, 0), (-1, 25, 2, 14), (3, 19, 9, 16), (7, 11, 11, 0), (10, 6, 8, 0)], [(-2, 20, 11, 15), (2, 12, 13, 0), (5, 6, 9, 0)],
         [(-15, 12, -10, 0), (-10, 22, -8, 0), (-5, 30, -3, 13), (0, 24, 6, 0), (4, 32, 13, 18), (9, 17, 14, 11), (14, 9, 12, 0)], [(-5, 5, -7, 0), (0, 7, -2, 0), (4, 5, 6, 8)], [(-6, 15, -13, 0), (-2, 10, -8, 0), (3, 7, 3, 0)], [(-9, 10, 3, 0), (-4, 19, 8, 0), (1, 23, 13, 17), (6, 13, 14, 0)]]
    for i, (x0, x1, y) in enumerate(段): 叶((x0 + x1) // 2, 式[i % 8] if x1 - x0 < 44 or i % 8 in (2, 4) else 式[4], 1.3 if i % 3 else 1.7)
# ---------------------------------------------------------------- 八 三层石板台上的菜
菜绿 = dict(黑=(23, 23, 7), 墨=(20, 48, 32), 深=(48, 57, 22), 暗=(74, 84, 34), 中=(108, 116, 52), 明=(145, 146, 72), 亮=(182, 175, 96), 尖=(236, 222, 162))
def 大叶菜(g, x, f, h, n, w, r, 歪=0):
    """一棵一棵分得开的大叶菜：叶柄细、浅色，叶子往两边撇，外圈的耷拉下来，里头的立着，中间看得见缝"""
    k = 菜绿; T = sorted(np.linspace(-1, 1, n) + r.uniform(-.12, .12, n), key=lambda t: -abs(t))
    for i, t in enumerate(T):
        L = h * r.uniform(.78, 1.12) * (1.1 if abs(t) < .5 else .95); s = t + 歪; bx = x + t * 2.2; mx, my = bx + s * L * .32, f - L * .45; ex, ey = bx + s * L * .95, f - L * (1.02 - .42 * abs(t)) + (3 if abs(t) > .75 else 0)
        细线(g, [(bx, f), (mx, my)], k['明'] if t > 0 else k['中']); c = (k['墨'], k['深'], k['暗']) if i < n * .4 else (k['深'], k['暗'], k['中']) if t < .15 else (k['暗'], k['中'], k['明'])
        片(g, [(mx, my), ((mx + ex) / 2 - (ey - my) * .1, (my + ey) / 2 - L * .16), (ex, ey)], w * r.uniform(.85, 1.15), c[0], c[1], c[2], k['亮'] if t > .3 else None, .55)
def 芋(g, x, f, 单):
    k = 菜绿
    for dx, h, w, 亮 in 单:
        细线(g, [(x + dx * .2, f), (x + dx * .5, f - h * .7), (x + dx, f - h)], k['暗']); c = (k['深'], k['中'], k['明']) if 亮 else (k['墨'], k['深'], k['暗']); s = 1 if dx >= 0 else -1
        片(g, [(x + dx - s * 2, f - h - 1), (x + dx + s * w, f - h), (x + dx + s * w * 1.5, f - h + w * 1.3)], w * .8, c[0], c[1], c[2], k['亮'] if 亮 else None, .35)
def 菜行(g, x0, x1, f, 种, sd):
    r = np.random.RandomState(sd); k = 菜绿
    if 种 == '大叶':
        x = x0 + 6
        while x < x1 - 4: h = r.choice([8, 11, 13, 17]); 大叶菜(g, x, f, h, r.randint(4, 8), 1.5 + h * .07, r, r.uniform(-.25, .3)); x += h * r.uniform(1.1, 1.7)
    elif 种 == '芋': m = (x0 + x1) / 2; 芋(g, m, f, [(-13, 9, 5, 0), (-7, 17, 5.5, 0), (5, 21, 6, 1), (0, 12, 4.5, 0), (13, 12, 5.5, 1)]); r.rand() < .6 and 芋(g, m + 21, f, [(-3, 7, 3.6, 0), (5, 9, 4, 1)])
    elif 种 == '苗':
        for x in np.arange(x0 + 3, x1 - 2, 8.): x += r.uniform(-2, 2); h = r.uniform(5, 10); r.rand() < .82 and [片(g, [(x, f), (x + s * 1.5, f - h), (x + s * 4, f - h - 1 + (s < 0))], 1.2, k['暗'], k['中' if s < 0 else '明']) for s in (-1, 1)]
    elif 种 == '瓜藤':
        P = [(x0, f + 1), (x0 + (x1 - x0) * .3, f - 4), (x0 + (x1 - x0) * .6, f + 3), (x1, f - 1)]; q = 细线(g, P, k['深']); i = 3
        while i < len(q) - 1:      # 藤上的叶子：柄短，朝哪边的都有，几片叠在一起，空一截，再来一片
            x, y = q[i]; s = r.choice([-1, 1, 1]); h = r.choice([3, 5, 7, 10]); l = r.uniform(3, 8); 明 = x > (x0 + x1) / 2
            片(g, [(x, y + 2), (x + s * l * .2, y - h), (x + s * l, y - h + r.uniform(0, 4))], r.uniform(1.7, 2.9), *((k['暗'], k['中'], k['明'], k['亮']) if 明 and s > 0 else (k['深'], k['暗'], k['中'], None) if r.rand() < .6 else (k['墨'], k['深'], k['暗'], None)), .6); i += int(r.choice([2, 2, 3, 4, 8]))
        for i in (.35, .8): x, y = q[int(len(q) * i)]; 细线(g, [(x, y), (x + 3, y - 6), (x + 6, y - 5), (x + 5, y - 3)], k['明'])      # 卷须
菜地 = {'沟口/6_后排.png': (927, [(1136, 1178, '大叶', 1), (1228, 1266, '芋', 2), (1329, 1376, '瓜藤', 3)], ()),
      '半腰/6_后排.png': (1082, [(1116, 1166, '瓜藤', 4), (1229, 1274, '大叶', 5), (1337, 1370, '苗', 6)], ()), '半腰/6_后排.png#2': (1241, [(1220, 1240, '芋', 7), (1284, 1340, '大叶', 9)], ())}
def 种菜(g, 键):
    f, 单, _留 = 菜地[键]; a = g.a
    for x0, x1, 种, sd in 单:
        s = a[g.切(x0 - 3, f - 22, x1 + 4, f + 8)]; 是菜 = s[..., 3] > 0
        Y = np.arange(f - 22, f + 8)[:, None]; s[是菜 & (Y >= f - 21)] = 0
        b = g.a.copy(); g.a[...] = 0; 菜行(g, x0, x1, f + 1, 种, sd); n = g.a.copy(); g.a[...] = b; z = (n[..., 3] > 0) & (g.a[..., 3] == 0); g.a[z] = n[z]
@记('菜', '沟口/6_后排.png')
def _(g): 种菜(g, '沟口/6_后排.png')
@记('菜二', '半腰/6_后排.png')
def _(g): 种菜(g, '半腰/6_后排.png'); 种菜(g, '半腰/6_后排.png#2')
if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).parent)); 层 = {}
    for n, (P, f) in 做.items():
        for p in P: 层.setdefault(p, []).append((n, f))
    要 = set(sys.argv[1:]); sys.argv = sys.argv[:1]
    for p, L in 层.items():
        if 要 and not 要 & {n for n, _ in L}: continue
        g = 图(p); [f(g) for _, f in L]; g.存()
