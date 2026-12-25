"""身子擦过去会动的第二批（sand-touch，12-25）：凉沟沟底的大叶子和蕨、垂藤、泉边香蒲（水里的倒影一起）、姐妹家和姥姥家门口的挂灯（墙上的光一起），暗渠闸门上的叶子、缸顶草棚垂下的席角，镇地道的老树根须。
  python3 -B 出二.py       出 云/art/sand_town/擦过去二/
  python3 -B 出二.py 装    再拷进游戏。排在 出.py 装 后头。另外改三处：倒影5、倒影5_满 两张图里去掉香蒲；data/maps/sand_lg.json 的 anim 去掉 吊灯1、吊灯2；data/maps/sand_lg_dusk.json 的 lamps 去掉两盏灯笼和码头的灯
重跑 lianggou_make.py、lianggou_dusk.py 以后要再跑一遍，不然灯和香蒲的倒影会画两份。怎么抠、怎么收都在 出.py。"""
import os, sys, importlib; sys.dont_write_bytecode = True
from pathlib import Path
_H = Path(__file__).resolve().parent; exec(compile((_H / '出.py').read_text().split('# ---- 凉沟')[0], str(_H / '出.py'), 'exec'))
O = C / '云/art/sand_town/擦过去二'
def 层图(段, 层):
    for d in (*先, '踩上去会动/抠好的', '.'):
        for q in (沟画 / d / 段 / f'{层}.png', 沟画 / d / f'{段}_{层}.png'):
            if q.exists(): return 读(q)
_左上 = 左上
def 左上(b, l):
    if not l.startswith('houses/'): return _左上(b, l)
    h = next(h for h in fresh.walk(b, True)['houses'] if h['id'] == l.split('/')[1]); return AT[b][0] + h['at'][0], AT[b][1] + h['at'][1]
def 抠(b, l, 框, 要, 补='空'):
    """框（世界坐标）里 要(像素) 的抠出来。补：空 / 横（同一行最近的）/ 竖（同一列最近的）/ 数（抄上下差这么多行的那块板）/ 图（底下那层）"""
    新, 原, (ax, ay) = 图(b, l); x0, y0, x1, y1 = 框[0] - ax, 框[1] - ay, 框[2] - ax, 框[3] - ay; s = 原[y0:y1, x0:x1]; m = 要(s) & (s[..., 3] > 0); g = np.where(m[..., None], s, 0).astype(np.uint8); 全 = np.zeros(原.shape[:2], bool); 全[y0:y1, x0:x1] = m
    for y, x in zip(*np.nonzero(全)):
        if isinstance(补, np.ndarray): 新[y, x] = 补[y, x] if 补[y, x, 3] else 0; continue
        if 补 == '空': 新[y, x] = 0; continue
        if isinstance(补, int): 新[y, x] = 原[y + 补, x]; continue
        for k in range(1, 60):
            c = [q for q in (((y, x - k), (y, x + k)) if 补 == '横' else ((y - k, x), (y + k, x))) if 0 <= q[0] < 原.shape[0] and 0 <= q[1] < 原.shape[1] and not 全[q] and 原[q][3]]
            if c: 新[y, x] = 原[c[0]]; break
    return g
def 加(类型, 名, 层, 图层, 块, bits, **多): 件.append(dict(type=类型, name=名, layer=层, 图层=图层, 块=[块], bits=bits, **多))
def 扎(g, x, y, 秒, 推, 停, 风): g, at = 剪(g, x, y); return dict(cell=T.放(g), at=at, period=round(秒 * 1.6, 2), freq=round(1 / 秒, 2), push=推, damp=停, blow=风)
def 挂(法, g, x, y, 拴, 秒, 多, 风, 晚=0., 长=None): g, at = 剪(g, x, y); h, w = g.shape[:2]; return dict(kind=法, cell=T.放(g), at=at, hold=拴, long=长 or at[1] + h - 1 - 拴, period=秒, most=多, blow=风, late=晚)
沟 = lambda x0, y0, x1, y1: (x0 + G[0], y0 + G[1], x1 + G[0], y1 + G[1]); 都 = lambda s: s[..., 3] > 0; di = ('sand_lg_di', 'main')
叶层 = 层图('沟底', '7b_叶'); 后层 = 层图('沟底', '6_后排')
def 叶(框, 底=None):
    """只要「叶」那一层的，露出来的是它后头那层"""
    x0, y0, x1, y1 = 框; k = 叶层[y0 - 2080:y1 - 2080, x0 - 1000:x1 - 1000]; return 抠(*di, 沟(*框), lambda s: (s == k).all(-1), 后层)
# ---- 沟底：蕨、大叶子、垂藤
加('rooted', '沟底的蕨', 'main', 'main', 'sand_lg_di', [扎(叶(q), q[0] + G[0], q[1] + G[1], *数) for q, 数 in (((1586, 2228, 1624, 2245), (.5, 2., .19, .4)), ((1624, 2228, 1637, 2246), (.5, 2., .19, .4)), ((1637, 2212, 1682, 2247), (.75, 3.5, .15, .9)))], foot=2246 + G[1])
_p = 读(S / 'art/newlook/areas/sand_lg_di/props/沟底的大叶子.png'); 加('rooted', '沟底的大叶子', 'prop', '', '', [扎(_p, 7000, -1239, .7, 2.6, .16, .5)], prop='sand_lg_di/沟底的大叶子', foot=-1239 + _p.shape[0])
垂 = lambda 框, 拴, 秒, 多, 风, 晚=0.: 挂('布', 叶(框), 框[0] + G[0], 框[1] + G[1], 拴 + G[1], 秒, 多, 风, 晚)
加('dangle', '大叶子上头的垂藤', 'main', 'main', 'sand_lg_di', [垂((1536, 2184, 1561, 2214), 2184, 1.1, 4., 1.6), 垂((1561, 2184, 1573, 2230), 2184, 1.3, 5., 2., .1), 垂((1573, 2184, 1592, 2206), 2184, 1., 3.5, 1.4, .2)])
加('dangle', '老根腿上的垂藤', 'main', 'main', 'sand_lg_di', [垂((2090, 2146, 2136, 2222), 2160, 1.6, 4., 1.2)])
码头藤 = [垂((2404, 2144, 2431, 2186), 2146, 1.2, 4., 1.5), 垂((2431, 2144, 2449, 2194), 2146, 1.4, 4.5, 1.6, .1), 垂((2404, 2194, 2424, 2234), 2196, .9, 3.5, 1.4), 垂((2424, 2194, 2448, 2234), 2196, 1., 4., 1.5, .1)]      # 码头的灯照得着它们，下头一起加
# ---- 泉边香蒲，连水里的
蒲 = (1262, 2198, 1318, 2236); 件头 = 扎(叶(蒲), 蒲[0] + G[0], 蒲[1] + G[1], .7, 4., .14, 1.4); 水图 = {}; dips = {}
def 水底(n):
    """倒影5 是竖着排的八格，560×72 一格。游戏里那张已经去掉香蒲的话，用自己留的那份"""
    f, k, y = S / f'art/newlook/lianggou/{n}.png', O / f'抠/{n}.png', O / f'原/{n}.png'; a = 读(f)
    return 读(y) if k.exists() and y.exists() and np.array_equal(a, 读(k)) else a
for n in ('倒影5', '倒影5_满'):
    a = 水底(n); b = a.copy(); 线 = []
    for k in range(8):                                                 # 岸沿的倒影是连着的一条，香蒲从它底下长出来：每一列从上往下，岸沿断开的地方起
        c = a[k * 72:k * 72 + 72]; 岸 = np.array([next((y for y in range(int(np.argmax(c[:, x, 3] > 0)), 72) if c[y, x, 3] == 0 or (c[y, x, 1] > 60 and y > 18)), 72) for x in range(328, 372)]); 线.append(int(np.median(岸)))
    顶 = max(线); g = []
    for k in range(8): m = np.zeros((72, 560), bool); m[顶:, 328:372] = a[k * 72 + 顶:k * 72 + 72, 328:372, 3] > 0; g.append(np.where(m[..., None], a[k * 72:k * 72 + 72], 0)[顶:, 324:376].astype(np.uint8)); b[k * 72:k * 72 + 72][m] = 0
    高 = max(int(np.flatnonzero(q[..., 3].any(1))[-1]) + 1 for q in g); print(n, '香蒲从第', 顶, '行起，高', 高)
    dips[n] = dict(at=[324, 顶], cells=[T.放(q[:高]) for q in g], tall=round((2235 - 2203) / 高, 3)); 水图[n] = (a, b)
加('rooted', '泉边香蒲', 'main', 'main', 'sand_lg_di', [件头], foot=2235 + G[1], dips=dips)
# ---- 两盏挂灯：灯、火苗、墙上的光
_w = os.getcwd(); os.chdir(沟画.parents[2] / 'tools/sand_town/会动'); _a = sys.argv; sys.argv = ['x']; sys.path.insert(0, '.')
_灯 = importlib.import_module('灯'); 傍 = importlib.import_module('傍晚'); os.chdir(_w); sys.argv = _a; Q = {q['n']: q for q in json.loads((C / '云/art/sand_town/会动/灯/灯.json').read_text())}; 序 = {q[0]: n for n, q in enumerate(傍.灯们)}; 照 = 傍.底图.__globals__
def 底(x0, y0, x1, y1, 工程, 哪=[None, 'sand_lg_yao/main']):
    """傍晚.py 的 底图()，要抠的那一层换成给的这张"""
    o = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
    for f in ('sand_lg_di/cliff', 'sand_lg_kou/main', 'sand_lg_yao/main', 'sand_lg_di/main'):
        b, l = f.split('/'); a = 哪[0] if f == 哪[1] else 图(b, l)[1]; ax, ay = 左上(b, l); X, Y = x0 + G[0] - ax, y0 + G[1] - ay; h, w = a.shape[:2]; l0, t0, r0, d0 = max(X, 0), max(Y, 0), min(X + x1 - x0, w), min(Y + y1 - y0, h)
        if l0 < r0 and t0 < d0: c = a[t0:d0, l0:r0]; m = c[..., 3] > 0; o[t0 - Y:d0 - Y, l0 - X:r0 - X][m] = c[m]
    return o
def 光(灯, dx, a, b, 图_):
    """傍晚.py 的 点灯()，灯往旁边挪 dx 格：毛边的样子和取的那一框不变，只有圆心挪"""
    n, 屋, x, y, R, 力, 框, 样 = 灯; 灯2 = (n, 屋, x, y, round(R * a), 力 * b, 框, 样); 傍.底图 = 底; 底.__defaults__[0][0] = 图_
    if dx == 0: return 傍.点灯(灯2, S)
    源 = np.mgrid
    class 挪:
        def __getitem__(s, k): Y, X = 源[k]; return Y, X - dx                      # 圆心往右挪 = 墙往左挪；底下的颜色、要不要亮照原来的格子
    傍.np = type('np2', (), {'__getattr__': lambda s, k: 挪() if k == 'mgrid' else getattr(np, k)})(); o = 傍.点灯(灯2[:6] + (None, 样), S); 傍.np = np; return o
def 收光(名, 光们, ms, 格, 幅):
    A = [q for r in 光们 for q in r]; l = min(X + np.flatnonzero(a[..., 3].any(0))[0] for a, (X, Y) in A); t = min(Y + np.flatnonzero(a[..., 3].any(1))[0] for a, (X, Y) in A); r_ = max(X + np.flatnonzero(a[..., 3].any(0))[-1] for a, (X, Y) in A) + 1; d = max(Y + np.flatnonzero(a[..., 3].any(1))[-1] for a, (X, Y) in A) + 1
    def 裁(a, X, Y): f = np.zeros((d - t, r_ - l, 4), np.uint8); i, j = max(l - X, 0), max(t - Y, 0); s = a[j:j + d - max(t, Y), i:i + r_ - max(l, X)]; f[max(Y - t, 0):max(Y - t, 0) + s.shape[0], max(X - l, 0):max(X - l, 0) + s.shape[1]] = s; return f
    print(名, '光', r_ - l, '×', d - t); return dict(at=[int(l + G[0]), int(t + G[1])], ms=ms, level=格, zero=幅, cells=[[T.放(裁(a, *p)) for a, p in r] for r in 光们])
def 照亮(b, 满, 灯y):
    """会动的零件给灯照着的样子，四档各一张：照得到的用那团光里的颜色，照不到的就是傍晚的颜色"""
    c = T.q[b['cell']]; h, w = c.shape[:2]; x0, y0 = b['at'][0] - G[0], b['at'][1] - G[1]; 照着 = False; 亮们 = []; yy, xx = np.mgrid[y0:y0 + h, x0:x0 + w]; m = c[..., 3] > 0; 暗 = c[..., :3] / 255. * 傍.乘(灯y - 160, '近')
    for a, (X, Y) in 满:
        e = np.zeros_like(c); e[..., :3] = np.round(np.clip(暗, 0, 1) * 255); e[..., 3] = 255; i, j = xx - X, yy - Y; 内 = (i >= 0) & (i < a.shape[1]) & (j >= 0) & (j < a.shape[0]); s = np.zeros_like(c); s[内] = a[j[内], i[内]]; k = s[..., 3] > 0; e[k] = s[k]; e[~m] = 0; 照着 |= bool((k & m).any()); 亮们.append(e)
    if 照着: b['eve'] = [T.放(e) for e in 亮们]
    return b
灯形 = []
def 抠灯(灯框):
    """姥姥家那盏和姐妹家的是同一个灯，后头是墙，原来前头压着十几粒叶子：照姐妹家那个样子抠一只整的，背后补墙，叶子留在灯后头"""
    新, 原, (ax, ay) = 图('sand_lg_yao', 'main'); x0, y0, x1, y1 = [v - o for v, o in zip(沟(*灯框), (ax, ay, ax, ay))]; s = 原[y0:y1, x0:x1]; 芯 = lambda a: [int(q.min()) for q in np.nonzero((a[..., :3] == (0xfd, 0xee, 0xc1)).all(-1) & (a[..., 3] > 0))]
    if not 灯形:
        g = 抠('sand_lg_yao', 'main', 沟(*灯框), lambda s: s[..., 3] > 0); 头 = next(y for y in range(g.shape[0]) if (g[y, :, 3] > 0).sum() > 1); 灯形.append(np.where(np.arange(g.shape[0])[:, None, None] >= 头, g, 0).astype(np.uint8)); return g, None
    f = 灯形[0]; a, b = 芯(f), 芯(s); g = np.zeros_like(s); 前 = np.zeros_like(s)
    for y, x in zip(*np.nonzero(f[..., 3])):
        v, u = y - a[0] + b[0], x - a[1] + b[1]; g[v, u] = f[y, x]
        if not np.array_equal(s[v, u], f[y, x]): 前[v, u] = s[v, u]; continue
        X, Y = x0 + u, y0 + v; 墙 = next(k for k in range(x0, x1 + 20) if 原[y1 + 2, k, 3])          # 灯底下那一行，墙从哪一列起
        if X >= 墙: 新[Y, X] = next(原[Y, k] for k in range(X, X + 20) if k - x0 >= s.shape[1] or not f[min(max(v - b[0] + a[0], 0), f.shape[0] - 1), min(max(k - x0 - b[1] + a[1], 0), f.shape[1] - 1), 3])
        elif Y - y0 <= b[0]: 新[Y, X] = next(原[k, X] for k in range(Y, Y - 20, -1) if k - y0 - b[0] + a[0] < 0 or not f[k - y0 - b[0] + a[0], x, 3])
        else: 新[Y, X] = 0
    print('灯前头的叶子', int((前[..., 3] > 0).sum()), '格'); return g, 前
def 挂灯(名, 火名, 灯框, 秒, 屋):
    灯 = 傍.灯们[序[名]]; 日, 前 = 抠灯(灯框); b = 挂('摆', 日, 灯框[0] + G[0], 灯框[1] + G[1], 灯框[1] + G[1], 秒, 3.2, 1.1); x0, y0 = b['at'][0] - G[0], b['at'][1] - G[1]; h, w = T.q[b['cell']].shape[:2]
    格, ms = _灯.拍(40 + 序[名] * 7, False); q = Q['灯_' + 名]; assert ms == q['ms']; 新, 原, _ = 图('sand_lg_yao', 'main'); 满 = [光(灯, 0, *v, 原) for v in _灯.变]; 核 = 读(C / f'云/art/sand_town/会动/灯/灯_{名}.png'); N = q['size'][0]
    for k in range(4):                                             # 四档和现在用的一格一格对
        if k not in 格: continue
        a, (X, Y) = 满[k]; f = np.zeros((N, N, 4), np.uint8); i, j = X - q['at'][0], Y - q['at'][1]; f[j:j + a.shape[0], i:i + a.shape[1]] = a; r = 核[格.index(k) * N:格.index(k) * N + N]; print(名, '第', k, '档和现在的差', int((f != r).any(-1).sum()), '格')
    身 = []
    for a, (X, Y) in 满:
        c = np.zeros((h, w, 4), np.uint8); s = a[y0 - Y:y0 - Y + h, x0 - X:x0 - X + w]; m = T.q[b['cell']][..., 3] > 0; c[m] = np.where(s[m][:, 3:] > 0, s[m], 0)
        if 前 is not None:                                              # 原来有几粒叶子压在灯上：灯一歪开，叶子就孤零零留在灯面上。灯整只挂到叶子前头，那几格照灯上同色的别处点亮
            d = T.q[b['cell']]; 挡 = m & (前[b['at'][1] - G[1] - 灯框[1]:, b['at'][0] - G[0] - 灯框[0]:][:h, :w, 3] > 0); 亮 = {tuple(p): r for p, r in zip(d[m & ~挡].tolist(), c[m & ~挡])}
            for v, u in zip(*np.nonzero(挡)): c[v, u] = 亮[tuple(d[v, u].tolist())]
        身.append(T.放(c))
    幅 = 7; 光们 = [[光(灯, dx * 1.6 if dx else 1e-6, *v, 新) for v in _灯.变] for dx in range(-幅, 幅 + 1)]
    火 = next(q for q in json.loads((O / '原/sand_lg.json').read_text() if (O / '原/sand_lg.json').exists() else (S / 'data/maps/sand_lg.json').read_text())['gou']['anim'] if q['n'] == 火名); 火图 = 读(S / f'art/newlook/lianggou/{火名}.png'); fh = 火['size'][1]; 火格 = [火图[k * fh:k * fh + fh] for k in range(火['cells'])]; 有 = np.any([c[..., 3] > 0 for c in 火格], 0); u, v = np.flatnonzero(有.any(0)), np.flatnonzero(有.any(1)); 种 = []; 火位 = []
    for c in 火格:
        c = c[v[0]:v[-1] + 1, u[0]:u[-1] + 1]; i = next((i for i, (e, _) in enumerate(种) if np.array_equal(e, c)), None)
        if i is None: 种.append((c, T.放(c))); i = len(种) - 1
        火位.append(种[i][1])
    b['lamp'] = dict(fire=dict(at=[火['at'][0] + int(u[0]) + G[0], 火['at'][1] + int(v[0]) + G[1]], ms=火['ms'], cells=火位), glow=收光(名, 光们, ms, 格, 幅) | dict(body=身))
    加('dangle', 名, 'main', 'main', 'sand_lg_yao', [b], lamps=True, wall=f'sand_lg_yao/{屋}')
挂灯('姐妹家的灯笼', '吊灯2', (2184, 1114, 2198, 1142), 1.25, 'jie'); 挂灯('姥姥家的灯笼', '吊灯1', (1380, 1700, 1394, 1728), 1.25, 'lao')
# 码头那盏：灯在盆码头那份里自己会晃，光原来不跟。照着的藤现在会动，光里不能再画着它：光只照树干和灯架，藤自己带一份照亮的
_名 = '码头的灯'; _灯们 = 傍.灯们[序[_名]]; 底.__defaults__[0][1] = 'sand_lg_di/main'; 新, 原, _ = 图(*di); 格, ms = _灯.拍(40 + 序[_名] * 7, False); _q = Q['灯_' + _名]; assert ms == _q['ms']; 满 = [光(_灯们, 0, *v, 原) for v in _灯.变]; 核 = 读(C / f'云/art/sand_town/会动/灯/灯_{_名}.png'); N = _q['size'][0]
for k in sorted(set(格)): a, (X, Y) = 满[k]; f = np.zeros((N, N, 4), np.uint8); i, j = X - _q['at'][0], Y - _q['at'][1]; f[j:j + a.shape[0], i:i + a.shape[1]] = a; r = 核[格.index(k) * N:格.index(k) * N + N]; print(_名, '第', k, '档和现在的差', int((f != r).any(-1).sum()), '格')
加('dangle', _名 + '的光', 'main', 'main', 'sand_lg_di', [dict(kind='摆', cell=T.放(np.zeros((1, 1, 4), np.uint8)), at=[2462 + G[0], 2213 + G[1]], hold=2212 + G[1], long=1, period=1.2, most=0, blow=0, late=0, lamp={'with': '盆码头', 'glow': 收光(_名, [[光(_灯们, dx * 1.6 if dx else 1e-6, *v, 新) for v in _灯.变] for dx in range(-5, 6)], ms, 格, 5)})], lamps=True)
[照亮(b, 满, 2219) for b in 码头藤]
加('dangle', '码头桩上的垂藤', 'main', 'main', 'sand_lg_di', 码头藤)
# ---- 暗渠
绿 = lambda s: (s[..., 1].astype(int) >= s[..., 0].astype(int) - 14) & (s[..., 1].astype(int) > s[..., 2].astype(int) + 14) & (s[..., 1] > 74)
x4 = lambda *q: (AT['sand_qu_x4'][0] + q[0], AT['sand_qu_x4'][1] + q[1], AT['sand_qu_x4'][0] + q[2], AT['sand_qu_x4'][1] + q[3]); 门 = lambda 框, 补: 抠('sand_qu_x4', 'cliff', x4(*框), (lambda s: (s[..., 1].astype(int) >= s[..., 0].astype(int) - 14) & (s[..., 1].astype(int) > s[..., 2].astype(int) + 14)) if isinstance(补, int) else 绿, 补); bits = []
for 法, 框, 补, 拴, 长, 秒, 多 in (('叶', (1125, 109, 1140, 118), '横', 1139, -14, .7, 2.), ('叶', (1141, 111, 1156, 118), 27, 1141, 14, .6, 2.), ('布', (1153, 145, 1171, 157), -27, 145, 11, .7, 2.4), ('布', (1173, 171, 1184, 180), -53, 171, 8, .55, 2.)):
    w = x4(*框); bits.append(挂(法, 门(框, 补), w[0], w[1], (AT['sand_qu_x4'][0] if 法 == '叶' else AT['sand_qu_x4'][1]) + 拴, 秒, 多, .7, round(.07 * len(bits), 2), 长))
加('dangle', '闸门上的叶子', 'cliff', 'cliff', 'sand_qu_x4', bits)
hx, hy = 左上('sand_qu_s2', 'houses/gang/屋身'); 加('dangle', '缸顶的席角', 'body', 'houses/gang/屋身', 'sand_qu_s2', [挂('布', 抠('sand_qu_s2', 'houses/gang/屋身', (hx + 112, hy + 30, hx + 129, hy + 56), lambda s: s[..., 0] > 100), hx + 112, hy + 30, hy + 30, 1.15, 5., 2.)])
# ---- 镇地道
根色 = lambda s: (s[..., 0] < 0x48) & (s[..., 1] < 0x1c)
加('dangle', '地道的老树根须', 'cliff', 'cliff', 'sand_huaishu', [挂('布', 抠('sand_huaishu', 'cliff', q, 根色, '横'), q[0], q[1], 438, 秒, 多, .5, 晚) for q, 秒, 多, 晚 in (((542, 440, 553, 482), 1.7, 3.6, 0.), ((554, 440, 564, 460), 1.1, 2.4, .1), ((567, 440, 581, 474), 1.5, 3.2, .2))])
# ---- 集市粮窖：梁上的三串干椒、两辫蒜。她站着，帽子刚好扫得到
_a, _b = 左上('sand_ji_x5', 'main'); 串 = []
for (x0, y0, x1, y1), 绳, 蒜, 秒, 多 in (((521, 75, 531, 108), (525,), 0, 1.2, 3.), ((531, 75, 541, 98), (535,), 0, 1., 2.6), ((581, 75, 593, 101), (586, 587), 1, 1.35, 2.2), ((682, 75, 692, 103), (686,), 0, 1.1, 2.8), ((758, 75, 770, 107), (764,), 1, 1.5, 2.2)):
    def 要(s, x0=x0, 绳=绳, 蒜=蒜):
        c = s[..., :3].astype(int); r, g, b = c[..., 0], c[..., 1], c[..., 2]; m = (r > 0x74) & (g > 0x50) if 蒜 else (g < 0x36) & (r - g > 0x2e) | (g < 0x48) & (r - g > 0x46); o = (r > 0x62) & (r < 0x70) & (abs(g - 0x42) < 3)
        for x in 绳: m[:, x - x0] |= o[:, x - x0]
        return m
    串.append(挂('摆', 抠('sand_ji_x5', 'main', (x0 + _a, y0 + _b, x1 + _a, y1 + _b), 要, '横'), x0 + _a, y0 + _b, y0 + _b, 秒, 多, .35, round(.1 * len(串), 1)))
加('dangle', '粮窖的辣椒和蒜', 'main', 'main', 'sand_ji_x5', 串)
if __name__ == '__main__':
    [(O / d).mkdir(parents=True, exist_ok=True) for d in ('抠', '原')]
    for n, (a, b) in 水图.items(): Image.fromarray(a).save(O / f'原/{n}.png', optimize=True); Image.fromarray(b).save(O / f'抠/{n}.png', optimize=True)
    许['sand_lg_yao'] = 14; 收('擦过去二')      # 姥姥家灯笼左上角压着的 14 粒叶子到灯后头去了
    if '装' in sys.argv:
        for n in 水图: (S / f'art/newlook/lianggou/{n}.png').write_bytes((O / f'抠/{n}.png').read_bytes())
        for f, 键, 名们 in (('sand_lg.json', ('gou', 'anim'), ('吊灯1', '吊灯2')), ('sand_lg_dusk.json', ('lamps',), ('灯_姐妹家的灯笼', '灯_姥姥家的灯笼', '灯_码头的灯'))):
            p = S / 'data/maps' / f; s = p.read_text(); d = json.loads(s); q = d
            for k in 键[:-1]: q = q[k]
            有 = [i for i in q[键[-1]] if i['n'] in 名们]
            if 有: (O / '原' / f).write_text(s); q[键[-1]] = [i for i in q[键[-1]] if i['n'] not in 名们]; p.write_text(json.dumps(d, ensure_ascii=False, indent=1 if '\n' in s.strip() else None) + ('\n' if s.endswith('\n') else ''))
            print(f, '去掉', [i['n'] for i in 有])
