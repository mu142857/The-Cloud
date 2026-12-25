"""各区拆「踩上去会动」的东西共用的几样：图集、从大图里剪一块、照原来梯子的颜色配一套木头色、把木台最上面那层抄一份出来。
坐标都是各区自己的大图坐标；底 = dict(a=整张 RGBA, x0, y0)。画梯子的在 ../凉沟/板.py。"""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / '凉沟'))
import 板 as N
import json
CLOUD_ = Path(__file__).resolve().parents[3]; ART_ = CLOUD_ / 'art/sand_town'
读 = lambda p: np.array(Image.open(p).convert('RGBA'))
def 交(区, T, 件, 抠, corner, layers, 脚本, 坐标, 锁着=()):
    """写 图.png、件.json 和 抠好的/（原图在 art/sand_town/ 底下的路径 → 拆过的图。锁着 = 一开始收着、打通了才放下来的梯子，写进 locked：opens.gd 接好以前 hang.gd 不画它们。cloud_steam/tools/moved.py 按这个路径找）"""
    出 = ART_ / '踩上去会动' / 区; [f.unlink() for f in (出 / '抠好的').rglob('*.png')]; 件.sort(key=lambda d: ('deck', 'shed', 'bough', 'lean', 'ropeladder', 'dangle').index(d['type'])); 图 = T.图(); 出.mkdir(parents=True, exist_ok=True); Image.fromarray(图).save(出 / '图.png', optimize=True)
    for p, a in 抠.items(): q = 出 / '抠好的' / p; q.parent.mkdir(parents=True, exist_ok=True); Image.fromarray(a).save(q, optimize=True)
    (出 / '件.json').write_text(json.dumps(dict(_说明=f'tools/sand_town/踩上去会动/{脚本} 出的，别手改。坐标 = {坐标}', corner=corner, layers=layers, things=件, locked=list(锁着)), ensure_ascii=False, separators=(',', ':'))); print('图', 图.shape[1::-1], len(件), '样，拆过的图', len(抠), '张，件.json', (出 / '件.json').stat().st_size // 1024, 'KB')
class 图集:
    """先收着，最后按高矮排好再定位置（放() 给出去的那个 [x, y, 宽, 高] 到 图() 才填上）。"""
    def __init__(s, w=1024): s.w, s.q = w, []
    def 放(s, a): r = [0, 0, a.shape[1], a.shape[0]]; s.q.append((r, a)); return r
    def 图(s):
        x = y = h = 0
        for r, a in sorted(s.q, key=lambda q: (-q[1].shape[0], -q[1].shape[1])):
            if x + r[2] > s.w: x, y, h = 0, y + h + 1, 0
            r[0], r[1] = x, y; x += r[2] + 1; h = max(h, r[3])
        o = np.zeros((y + h, s.w, 4), np.uint8)
        for (x, y, w, h), a in s.q: o[y:y + h, x:x + w] = a
        return o
def 剪(a, m, x0, y0):
    """m 这些像素剪成一小张：(小图, 左上角坐标)"""
    Y, X = np.nonzero(m); t, b, l, r = Y.min(), Y.max() + 1, X.min(), X.max() + 1
    return np.where(m[t:b, l:r, None], a[t:b, l:r], 0).astype(np.uint8), [int(l + x0), int(t + y0)]
def _lin(c): c = np.asarray(c, float) / 255; return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def lab(c):
    m = _lin(c) @ np.array([[.4122214708, .2119034982, .0883024619], [.5363325363, .6806995451, .2817188376], [.0514459929, .1073969566, .6299787005]]); return np.cbrt(m) @ np.array([[.2104542553, 1.9779984951, .0259040371], [.7936177850, -2.4285922050, .7827717662], [-.0040720468, .4505937099, -.8086757660]])
def rgb(l):
    l = np.asarray(l, float); q = np.stack([l[..., 0] + .3963377774 * l[..., 1] + .2158037573 * l[..., 2], l[..., 0] - .1055613458 * l[..., 1] - .0638541728 * l[..., 2], l[..., 0] - .0894841775 * l[..., 1] - 1.2914855480 * l[..., 2]], -1) ** 3
    c = q @ np.array([[4.0767416621, -1.2684380046, -.0041960863], [-3.3077115913, 2.6097574011, -.7034186147], [.2309699292, -.3413193965, 1.7076147010]]); c = np.clip(c, 0, 1); return np.round(255 * np.where(c <= .0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - .055)).astype(int)
def 木色(原, 亮=0.):
    """照原来那架梯子的颜色配：六档木头、四档绳子，明暗的中间和它一样。原 = 那些像素的 RGB。"""
    q = lab(np.asarray(原).reshape(-1, 3)); L, a, b = float(np.median(q[:, 0])) + 亮, float(np.median(q[:, 1])), float(np.median(q[:, 2])); f = lambda d, k=1.: tuple(rgb([np.clip(L + d, .12, .95), a * k, b * k])); return [f(-.15), f(-.10), f(-.05), f(0), f(.055), f(.13)], [f(-.11), f(.0, 1.1), f(.07, 1.1), f(.14, 1.)]
def 补(a, m):
    """m 这些像素挖掉，照同一行两边最近的颜色填上：土是一层一层横着的，梯子又只有几像素宽，看不出来。一行挖空的照原样留空"""
    for y in np.flatnonzero(m.any(1)):
        ok = np.flatnonzero(~m[y] & (a[y, :, 3] > 0)); xs = np.flatnonzero(m[y] & (a[y, :, 3] > 0))
        if len(ok) and len(xs): i = np.searchsorted(ok, xs); l, r = ok[np.maximum(i - 1, 0)], ok[np.minimum(i, len(ok) - 1)]; a[y, xs] = a[y, np.where((np.abs(xs - l) <= np.abs(r - xs)) & (l < xs) | (r < xs), l, r)]
def 跟光(T, d, 原, m, y0, 封=9.):
    """原来那架哪几行亮、哪几行暗（洞里越往下越暗），新的照着来。原、m 从第 y0 行起"""
    Y = [i for i in range(len(m)) if m[i].any()]; v = np.array([np.median(lab(原[i][m[i]][:, :3])[:, 0]) for i in Y]); k = np.convolve(np.pad(v, 12, 'edge'), np.ones(25) / 25, 'valid'); 中 = np.median(v)
    for c, at in [(d['side'], d['side_at'][1])] + [(g['cell'], g['at'][1]) for g in d['rungs']]:
        a = next(q for r, q in T.q if r is c)
        for j in range(len(a)):
            o = a[j, :, 3] > 0
            if o.any(): l = lab(a[j, o, :3]); l[:, 0] = np.clip(l[:, 0] + np.minimum(np.interp(at + j - y0, Y, k) - 中, 封), .10, .95); a[j, o, :3] = rgb(l)
    # 原来那几档朝天的边是亮的（太阳擦着、光柱照着），新的也亮：离得最近的那一档，中间一段换成那个亮色，头尾缺一两格
    亮 = m & (lab(原[..., :3])[..., 0] > 中 + .16); r = np.random.RandomState(abs(int(d['x'])))
    for g in d['rungs']:
        z = slice(max(0, round(g['y']) - y0 - 4), round(g['y']) - y0 + 5); q = 亮[z]
        if q.sum() < 4: continue
        a = next(q_ for r_, q_ in T.q if r_ is g['cell']); 色 = np.median(原[z][q][:, :3], 0); w = a.shape[1]
        for x in range(r.randint(1, 4), w - r.randint(1, 4)):
            t = np.flatnonzero(a[:, x, 3] > 0)
            if len(t): a[t[0], x, :3] = 色
def 分块(x0, x1, w=12): n = max(3, round((x1 - x0) / w)); e = [round(x0 + (x1 - x0) * k / n) for k in range(n + 1)]; return [[a, b] for a, b in zip(e, e[1:])]
def 抄台(名, a, ax, ay, P, th, T, soft=1., 板=None, 底=()):
    """木台、棚顶最上面那几行抄一份出来让它沉。原来的留着，只把头几行换成再上面一行，沉下去时不露缝。
    P 是走线 [(x,y),…]；a 是要抠的那张（改在上头），底 是压在它底下、也要一起抠的几张 [(图, x0, y0)…]。"""
    x0, x1 = round(P[0][0]), round(P[-1][0]); xs = np.arange(x0, x1); ys = np.round(np.interp(xs, *zip(*P))).astype(int); y0, y1 = ys.min(), ys.max(); g = np.zeros((y1 - y0 + th, x1 - x0, 4), np.uint8)
    深 = min(3 if soft <= 1 else 4, th)                                                   # 能沉多深就清几行，不然沉下去时上头会剩一条悬着的边
    for i, y in enumerate(ys):
        c = a[y - ay:y - ay + th, x0 + i - ax].copy(); g[y - y0:y - y0 + len(c), i] = c
        for q, qx, qy in ((a, ax, ay), *底):
            if 0 <= x0 + i - qx < q.shape[1] and 0 <= y - qy < q.shape[0] - 2: u = q[y - qy - 1, x0 + i - qx].copy() if y > qy else np.zeros(4, np.uint8); q[y - qy:y - qy + 深, x0 + i - qx] = u if u[3] else 0
    o = dict(type='deck', name=名, y=int(y0), x0=x0, x1=x1, planks=板 or 分块(x0, x1), deck=T.放(g), deck_top=0)
    if soft != 1: o['soft'] = soft
    if y1 > y0: o['line'] = [[float(p[0]), float(p[1])] for p in P]
    return o
