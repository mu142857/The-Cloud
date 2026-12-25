"""街上人脚下的影子，照 scripts/sun.gd 的 _shadows() 和 sun_shadow.gdshader、sun_puddle.gdshader 算。不出成品，只看图。在 cloud_steam 下 import：
  景(镜头x, 镜头y, 段) → 没有人的一屏；画(底, 角, 段, [(谁, x, 朝向, 动作[, y])…], 新) → 影子和人。坐标都是「槐树下」的，y 不写就站在最上面那条路上
谁 = "主角"、art/patrol 里的名字、"变:图的路径"（她变成的东西）；名字前加 ! 的是以前没挂上影子的，旧的那张不画影子。新 = False 是改之前的画法"""
import sys, json, math; from pathlib import Path; sys.dont_write_bytecode = True; sys.path[:0] = [str(Path(__file__).resolve().parent), 'tools']
import 屋里的人 as M, numpy as np; from PIL import Image
书 = json.loads(Path('data/sun/taowa.json').read_text()); SUN = json.loads(Path('data/sun.json').read_text()); DAY = json.loads(Path('data/day.json').read_text())['光']; SKY = json.loads(Path('data/sky.json').read_text()); lab, rgb, tone = M.lab, M.rgb, M.tone; _图 = {}; T = None
hexc = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], float); 平 = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a)))); 折 = lambda l, x: float(np.interp(x, *zip(*l)))
def 数(段, k):
    v = DAY[段].get(k)
    return v if v is not None else SUN['时段']['evening' if 段 == 'evening' else 'noon'].get(k)
def 低(段, x, 深): f = lambda k: DAY[段].get(k, DAY[段].get('日低', DAY[段]['几成'])); return f('日低') if 深 else f('日低') + (f('日低集') - f('日低')) * 平(4420, 4740, x)
def 太阳(角, 段):
    """太阳在角色那一层的哪儿、长影子剩几成（漫天沙）"""
    c = np.array(角, float); 深 = False
    for q in 书['另起']:
        x, y, w, h = q['框']
        if x <= c[0] + 240 < x + w and y <= c[1] + 135 < y + h: c = c + q['挪']; 深 = True
    way = SKY['走法']['暗渠地上' if 深 else '地上']; c[1] += 折(way['抬'], c[0]) if '抬' in way else 0; a = 书['天到']; c = np.clip(c, [a[0], a[2]], [a[1], a[3]]); n = 低(段, c[0], 深); s = next((s for s in way['段'] if c[0] < s['到']), way['段'][-1]); v = SKY['图']['天']['速']
    沉 = min(折(way['傍晚沉'], c[0]), 50 + round((c[1] - 181) * .06)) if '傍晚沉' in way else 0; p = np.array([s['日'][0] - round((c[0] - s['起']) * v[0]), s['日'][1] + round((SKY['傍晚下移'] + 沉 * 平(.62, 1, n)) * n) - round((c[1] - 181) * v[1])], float); k = 折(way['大光'], c[0]) if '大光' in way else 0
    if k > 0: p = p + (np.array([折(way['光三位'], c[0]), 84 + round(70 * n) - round((c[1] - 181) * .06)]) - p) * k
    return np.array(角, float) + p, 折(way['影浓'], c[0])
def 罩(X, Y, 下=False):
    X, Y = np.broadcast_arrays(np.asarray(X).astype(int), np.asarray(Y).astype(int)); o = np.zeros(X.shape + (3,))
    for n, s in 书['块'].items():
        x, y, w, h = s['框']; m = (X >= x) & (X < x + w) & (Y >= y) & (Y < y + h)
        if m.any():
            f = Path(f'art/sun/taowa_{n}.png')
            if n not in _图: _图[n] = np.array(Image.open(f).convert('RGB')) / 255. if f.exists() else np.zeros((h, w, 3))
            t = _图[n]
            if not 下: o[m] = t[Y[m] - y, X[m] - x]
            elif t.shape[0] >= h * 1.5: o[m] = t[Y[m] - y + h, X[m] - x]
    return o
def 地们(x):
    o = []
    for b in T.B:
        u = x - b['x']
        for q in b['w']['paths']:
            if q['kind'] == 'ladder': continue
            for a, c in zip(q['points'], q['points'][1:]):
                if min(a[0], c[0]) <= u <= max(a[0], c[0]) and a[0] != c[0]: o.append(b['y'] + a[1] + (c[1] - a[1]) * (u - a[0]) / (c[0] - a[0]))
    return sorted(o)
def 地(x, y, 高=12): q = [v for v in 地们(x) if abs(v - y) <= 高]; return min(q, key=lambda v: abs(v - y)) if q else None
def 离(r, x, y): return math.hypot(max(r[0] - x, x - r[0] - r[2], 0), max(r[1] - y, y - r[1] - r[3], 0))
def 几成长(x, y):
    a = b = 0
    for s in 书['处']: k = max(1 - 离(s['框'], x, y) / 32, 0); a, b = (max(a, k), b) if s['影'] == '长' else (a, max(b, k))
    return a * (1 - b)
def 处数(x, y, 名, v):
    for s in 书['处']:
        if s['影'] == '长' and 名 in s: v += (s[名] - v) * max(1 - 离(s['框'], x, y) / 32, 0)
    return v
def 点(a, b): v = np.sin(a * 12.9898 + b * 78.233) * 43758.5453; return v - np.floor(v)
def 抖(X, Y): g = X / 13., Y / 3.4; i, j = np.floor(g[0]), np.floor(g[1]); f = [q - np.floor(q) for q in g]; f = [q * q * (3 - 2 * q) for q in f]; return (点(i, j) * (1 - f[0]) + 点(i + 1, j) * f[0]) * (1 - f[1]) + (点(i, j + 1) * (1 - f[0]) + 点(i + 1, j + 1) * f[0]) * f[1] - .5
def 长影(o, 角, 段, im, 格, p, 浓, 坡, 日, 糊):
    """p 脚底；格 [宽, 高, 脚x, 脚y]。im 已经翻好，格里的脚 x 是翻过以后的"""
    w, h, fx, fy = 格; 斜, 半 = 数(段, '影斜'); 压 = 数(段, '影压'); far = (fy - 3) / 压; H, W = o.shape[:2]; yy, xx = np.mgrid[:H, :W]; X, Y = xx + 角[0], yy + 角[1]; u = X - p[0]; e = np.maximum(np.floor(Y - p[1] - u * 坡 + .01), 0); 在 = (Y - p[1] - u * 坡 >= 0) & (e <= far)
    rel = X - np.floor(日[0] + .5); away = abs(rel); b = 半 + 斜 * e - away; 从 = np.sign(rel) * .5 * (-b + np.sqrt(b * b + 4 * away * 半)) - rel + u; ox, oy = fx + 从, fy - 3 - e * 压; close = np.clip((e - .5) / 5, 0, 1); v = np.zeros(X.shape); A = im[..., 3] > 127
    for i in range(-2, 3):
        for j in range(-2, 3): qx, qy = np.floor(ox + .5 + i * (1 + 糊 * close)).astype(int), np.floor(oy + .5 + j * (1 + 糊 * close)).astype(int); m = (qx >= 0) & (qy >= 0) & (qx < A.shape[1]) & (qy < A.shape[0]); v[m] += A[qy[m], qx[m]]
    f = np.clip(e * 压 / (fy - 3), 0, 1); a = np.clip((v / 25 - .1 * np.exp(-e / 1.2) - (.42 if 糊 > 1 else .30) + 抖(X, Y) * (.22 + f * .3) * min(糊, 1)) / (.1 + f * .45) + .5, 0, 1) * (1 - .62 * np.clip((f - .25) / .75, 0, 1)); t = 罩(X, Y, True); a = a * 浓 * t[..., 0] * (1 - t[..., 1]) * 在; a = np.floor(a * 6 + .5) / 6
    石 = 处数(*p, '石', 0); 薄 = hexc(SUN['影色'][0]) * (1 - 石) + hexc(书['石影色'][0]) * 石; 墨 = hexc(SUN['影色'][1]) * (1 - 石) + hexc(书['石影色'][1]) * 石; c = 薄 + (墨 - 薄) * (a * a)[..., None]; k = (a ** .7 * 透)[..., None]; o[:] = o * (1 - k) + c * k
透 = SUN['影透']
def 短影(o, 角, p, rx, ry, 浓, 暖, 段们):
    """段们 [(从第几列, 到第几列, 地y)]；一整条斜的就给 坡（一个数）"""
    H, W = o.shape[:2]; yy, xx = np.mgrid[:H, :W]; X, Y = xx + 角[0] - p[0], yy + 角[1]; 墨 = hexc(SUN['影色'][1]); 薄 = hexc(SUN['影色'][0]); c = 墨 + (薄 - 墨) * 暖
    def 上(u, v, m): r = ((np.floor(u) + .5) / rx) ** 2 + ((np.floor(v) + .5) / ry) ** 2; k = np.where(m & (r < 1), SUN['扁影透'] * 浓 * np.where(r > .62, .72, 1), 0)[..., None]; o[:] = o * (1 - k) + c * k
    if isinstance(段们, float): v = Y - p[1] - 1 - X * 段们; 上(X, v, (abs(X) <= 40) & (v >= -2) & (v < 5))
    else:
        for a, b, g in 段们: 上(X, Y - g - 1, (X >= a) & (X < b) & (Y >= g) & (Y < g + 6))
def 一段段(x, y, rx, f):
    o = []
    for way in (1, -1):
        i = 0 if way > 0 else -1; 起 = i; at = y
        while abs(i) <= rx + 1:
            g = f(x + i)
            if g is None or abs(g - at) > 12: break
            if round(g) != at: 起 != i and o.append((起, i, at) if way > 0 else (i + 1, 起 + 1, at)); 起 = i; at = round(g)
            i += way
        if 起 != i: o.append((起, i, at) if way > 0 else (i + 1, 起 + 1, at))
    return o
def 上色(im, x, y, fx, fy, 种类, 段, 日):
    k = M.种[种类]; a = im[..., 3] > 127; l = lab(im[..., :3].astype(float)); yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]; X, Y = x - fx + xx, y - fy + yy; m = 罩(X + np.clip((日[0] - X) * .05, -7, 7), Y + np.clip((日[1] - Y) * .05, -5, 0)); 软 = 罩(np.array([x]), np.array([y - 28]))[0, 2]; r = m[..., 0]; v = np.where(r > .8, 软, np.where(r > .55, 1, np.where(r > .3, .5, .45 * np.floor(软 * 5 + .5) / 5)))[..., None]
    o = rgb(tone(l, k['晒']) * (1 - v) + tone(l, k['影']) * v) * (np.array(数(段, '亮')) * (1 - v) + np.array(数(段, '暗')) * v); z = lambda dx, dy: np.pad(a, 1)[1 + dy:1 + dy + a.shape[0], 1 + dx:1 + dx + a.shape[1]]; 边 = M.边(段); 右 = 日[0] > x; rim = (~z(0, -1) | (~z(1 if 右 else -1, 0) & (fy - yy > 8))) & (r <= .55); return np.where(rim[..., None], np.where((fy - yy > k['头'])[..., None], 边['亮边'], 边['侧边']), o)
def 景(x, y, 段):
    global T
    for n in ('town_map', 'fresh', 'crowd_spots', 'swing', 'hang_rest', 'hang_sim', 'hang_town'): sys.modules.pop(n, None)
    sys.argv = ['town_map.py', '屏', str(x), str(y), '--newlook', '--时段', 段]; import town_map as _T; T = _T; T.person = lambda s: (Image.new('RGBA', (1, 1)), 0, 0); T.crowd = lambda *a: None
    u, v = x - T.X0, y - T.Y0; return np.array(T.whole(False).crop((u, v, u + 480, v + 270)).convert('RGB')).astype(float)
def 画(底, 角, 段, 们, 新=True):
    o = 底.copy(); 日, 沙 = 太阳(角, 段); 贴 = []
    for 谁, x, 朝, 动, *y in 们:
        没 = 谁[0] in '!变'; 谁 = 谁.lstrip('!'); 变 = 谁[0] == '变'; 她 = 谁 == '主角' or 变
        if 变: im = np.array(Image.open(谁[2:]).convert('RGBA')); q = np.argwhere(im[..., 3] > 127); im = im[q[:, 0].min():q[:, 0].max() + 1, q[:, 1].min():q[:, 1].max() + 1]; fx, fy = im.shape[1] // 2, im.shape[0]
        else: im, (fx, fy) = M.主角(朝) if 她 else M.人(谁, 朝, 动)
        if 没 and not 变 and not 新: b = json.loads(Path(f'art/patrol/{谁}/{谁}.json').read_text()); w, h = b['frame']; i = b['anims'][动]['frames'][0]; c = b['cols']; im = np.array(Image.open(f'art/patrol/{谁}/{谁}.png').convert('RGBA'))[i // c * h:i // c * h + h, i % c * w:i % c * w + w][:, ::朝]
        g = 地(x, y[0], 40) if y else 地们(x)[0]; Yf = round(g)
        if not 她: fy -= 0
        f = lambda u, Yf=Yf: 地(u, Yf); g0, g1 = f(x - 10), f(x + 10); 坡 = np.clip(((g1 or g) - (g0 or g)) / 20, -.7, .7); 长 = 几成长(x, Yf) * 沙; 暗 = 罩(np.array([x]), np.array([Yf - 22]))[0, 2]; 宽 = im.shape[1] / 2 - 1 if 变 else 31 if 她 else 12; 糊 = 1.3 if 她 else .5
        偏 = 0
        if 新 and 谁 in SUN['脚宽']: q = SUN['脚宽'][谁]; 宽 = min(32, max(8, (q[1] - q[0]) / 2)); 偏 = round((q[0] + q[1]) / 2 * 朝)
        铺 = 1.
        if 新 and 长 > 0: c = 罩(x + np.arange(-10, 11, 5)[None], Yf + np.array([3, 7, 11])[:, None], True); 铺 = min(1., float((c[..., 0] * (1 - c[..., 1])).mean()) * 1.6)
        if 没 and not 新: 长 = 0
        if 长 > 0 and 暗 < .98: 长影(o, 角, 段, im, (im.shape[1], im.shape[0], fx, fy), (x, Yf), 数(段, '影浓') * 处数(x, Yf, '影浓', 1) * 长 * (1 - 暗), 坡, 日, 糊)
        thin = max(1 - 长 * 铺, .35 + .45 * 暗) if 她 or 新 else 1 - 长 * 铺
        if thin > 0 and (新 or not 没): 短影(o, 角, (x + 偏, Yf + round(偏 * 坡)), 宽 + 3, 3.6 if 宽 > 20 else 2.8, thin * (1 - .35 * 暗), 长 * (.6 - .25 * 铺) if 新 else .35 * 长 if 她 else 0, 一段段(x, Yf, 宽 + 3, f) if 她 else float(坡))
        贴.append((im[..., :3] * np.array(数(段, '亮')) if 变 or 没 and not 新 else 上色(im, x, Yf, fx, fy, '主角' if 她 else SUN['谁用哪档'].get(谁, '人'), 段, 日), im[..., 3] > 127, x - fx - 角[0], Yf + 1 - fy - 角[1]))
    for t, a, u, v in 贴: yy, xx = np.nonzero(a); Y, X = yy + v, xx + u; m = (Y >= 0) & (X >= 0) & (Y < o.shape[0]) & (X < o.shape[1]); o[Y[m], X[m]] = t[yy[m], xx[m]]
    return np.clip(o, 0, 255)
