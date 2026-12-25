"""把主角和居民放到地底下的画面里，看走进天光柱、走过壁灯身上跟不跟着变。照 sun_body.gdshader、hero_sun.gdshader 地底下那几句算（没有踩边、棚子那些）。不出成品，只看图。
在 cloud_steam 下 import：放(底图, 镜头左上角, [(谁, x, 脚底y, 朝向, 动作)…], 新) → RGB 数组。坐标都是「槐树下」的"""
import 屋里的人 as M, json, numpy as np; from pathlib import Path; from PIL import Image
书 = json.loads(Path('data/sun/taowa.json').read_text()); lab, rgb, tone = M.lab, M.rgb, M.tone; _图 = {}
照旧 = [r for s in 书['块'].values() for r in s.get('照旧', [])]
def 光在(X, Y):
    o = np.zeros(X.shape + (3,))
    for n in 书['块']:
        x, y, w, h = 书['块'][n]['框']; m = (X >= x) & (X < x + w) & (Y >= y) & (Y < y + h)
        if m.any():
            if n not in _图: _图[n] = np.array(Image.open(f'art/sun/taowa_{n}.png').convert('RGB')) / 255.
            o[m] = _图[n][Y[m] - y, X[m] - x]
    return o
def 井在(X, Y):
    o = np.zeros(X.shape)
    for ax, ay, bx, by, a, b, k in 书['井光']: t = (Y - ay) / (by - ay); o = np.maximum(o, (t >= 0) * (t <= 1.05) * np.clip(((a + (b - a) * np.clip(t, 0, 1)) / 2 - abs(X - ax - (bx - ax) * t)) / 14 + .4, 0, 1) * k)
    return np.floor(o * 6 + .5) / 6
def 淡(c): return c @ np.array([.3, .59, .11]) * .65 + c * .35      # sun.gdshaderinc 的 well_mul
def 上色(谁, 朝, 动, x, y, 新, 段='noon'):
    im, (ax, ay) = M.主角(朝) if 谁 == '主角' else M.人(谁, 朝, 动); 种类 = '主角' if 谁 == '主角' else '人'; k = M.种[种类]; a = im[..., 3] > 127; c = im[..., :3].astype(float); l = lab(c); H, W = a.shape; yy, xx = np.mgrid[:H, :W]; X, Y = x - ax + xx, y - ay + yy; up = ay - yy; 边 = M.边(段); q = M.R.数(段)
    z = lambda dx, dy: np.pad(a, 2)[2 + dy:2 + dy + H, 2 + dx:2 + dx + W]; top = ~z(0, -1); f = 光在(X, Y); 软 = 光在(np.array([x]), np.array([y - 28]))[0, 2]; 深 = f[..., 0] > .8; v = np.where(深, 软, 0)[..., None]
    o = rgb(tone(l, k['晒']) * (1 - v) + tone(l, k['影']) * v); 柱 = f[..., 1] > .25; o = np.where(柱[..., None], np.where(top[..., None], np.where((up > k['头'])[..., None], 边['亮边'], 边['侧边']), rgb(tone(l, k['柱'])) * np.array(q['亮'])), o)
    if any(r[0] <= x < r[0] + r[2] and r[1] <= y - 5 < r[1] + r[3] for r in 照旧):
        o = c.copy()
        if 谁 != '主角':
            p = Path(f'art/patrol/{谁}/{谁}.png'); b = json.loads(p.with_suffix('.json').read_text()); w, h = b['frame']; n = b['anims'][动]['frames'][0]; o = np.array(Image.open(p).convert('RGBA'))[n // b['cols'] * h:n // b['cols'] * h + h, n % b['cols'] * w:n % b['cols'] * w + w, :3].astype(float); o = o if 朝 > 0 else o[:, ::-1]
    if 新:
        调 = M.她 if 谁 == '主角' else M.居民; s = 井在(X, Y); g = s[..., None]; o = o * (1 - g) + rgb(tone(l, np.array(k['柱'], float) * np.array([调['柱亮'], 1, 1, 1, 1, 1]))) * 淡(np.array(q['柱光'], float) * np.array(调['柱色'])) * g; g = g * .8 * (top & (s > .2))[..., None]; o = o * (1 - g) + np.where((up > k['头'])[..., None], 边['亮边'], 边['侧边']) * g
        L = min(书['油灯'], key=lambda e: np.hypot(e[0] - x, (e[1] - y + 28) * .8) / e[2]); 边_ = 1 if L[0] > x else -1
        g = np.floor(np.clip(1 - np.hypot(L[0] - X, (L[1] - Y) * .8) / (L[2] * 1.5), 0, 1) * 5 + .5) / 5 * L[3]; 朝灯 = np.clip((X - x) * 边_ / 10., -1, 1); 沿 = ~z(边_, 0); g = g[..., None]
        亮 = o / 255 + (o / 255 * np.array([.34, .34, .06]) + np.array([.05, .026, .004])) * g * np.clip(.55 + .45 * 朝灯, .1, 1)[..., None]; e = np.minimum(g * 1.7, .85); o = np.where(沿[..., None] & (g > 0), o * (1 - e) + np.array([255, 161, 77]) * e, 亮 * 255)
    if 谁 == '主角':
        for p in ((220, 150, 50), (245, 201, 92)): n = abs(c - p).max(-1) < 3; o[n] = c[n]
    return np.clip(o, 0, 255), a, (ax, ay)
def 变成的(图, x, y, 新, 段):
    """她变成的东西：air.gdshader 里 by_us 那一支。图 = 东西那张图的路径，站在 x、脚底 y"""
    im = np.array(Image.open(图).convert('RGBA')); q = np.argwhere(im[..., 3] > 127); im = im[q[:, 0].min():q[:, 0].max() + 1, q[:, 1].min():q[:, 1].max() + 1]; a = im[..., 3] > 127; H, W = a.shape; ax, ay = W // 2, H; yy, xx = np.mgrid[:H, :W]; X, Y = x - ax + xx, y - ay + yy; c = im[..., :3].astype(float); 天 = json.loads(Path('data/air_new.json').read_text())['时段']['evening' if 段 == 'evening' else 'noon']; o = c * np.array(天['地下色'])
    if 新:
        g = 井在(X, Y)[..., None]; o = o * (1 - g) + c * 1.1 * 淡(np.array(M.R.数(段)['柱光'], float)) * g; L = min(书['油灯'], key=lambda e: np.hypot(e[0] - x, (e[1] - y + 28) * .8) / e[2]); 边_ = 1 if L[0] > x else -1; g = (np.floor(np.clip(1 - np.hypot(L[0] - X, (L[1] - Y) * .8) / (L[2] * 1.5), 0, 1) * 5 + .5) / 5 * L[3])[..., None]; 朝灯 = np.clip((X - x) * 边_ / 14., -1, 1); 沿 = ~np.pad(a, 1)[1:-1, 1 + 边_:1 + 边_ + W]
        亮 = o / 255 + (o / 255 * np.array([.34, .34, .06]) + np.array([.05, .026, .004])) * g * np.clip(.55 + .45 * 朝灯, .1, 1)[..., None]; e = np.minimum(g * 1.7, .85); o = np.where(沿[..., None] & (g > 0), o * (1 - e) + np.array([255, 161, 77]) * e, 亮 * 255)
    return np.clip(o, 0, 255), a, (ax, ay)
def 放(底, 角, 们, 新=True, 段='noon'):
    o = np.array(底).copy(); H, W = o.shape[:2]
    for 谁, x, y, 朝, 动 in 们:
        t, a, (ax, ay) = 变成的(谁[2:], x, y, 新, 段) if 谁[:2] == '变:' else 上色(谁, 朝, 动, x, y, 新, 段); yy, xx = np.nonzero(a); Y, X = yy + y - ay - 角[1], xx + x - ax - 角[0]; m = (Y >= 0) & (Y < H) & (X >= 0) & (X < W); o[Y[m], X[m]] = t[yy[m], xx[m]]
    return o
