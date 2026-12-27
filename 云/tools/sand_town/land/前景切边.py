"""前景切边.py 镜头全.pkl [输出.md]：全星球走得快的前景图，每张量四条边：
原图 = 贴着图边的一行一列里连着多少格不透明；露 = 人能走到的所有镜头位置里，这条边有多长真落在画面里（>=6 才记）；
自画 = 图里头自己画出来的竖直边连着多少格（叶子、布、果子不该有）。摆法照 town_map.gd 和 lianggou.gd。只读，不改图。"""
import sys, json, pickle, numpy as np
from pathlib import Path
from PIL import Image
G = Path(__file__).resolve().parents[4] / '云/planets'
if len(sys.argv) > 3: G = Path(sys.argv[3])
sys.path.insert(0, str(G / 'tools')); import swing
S = np.array(pickle.load(open(sys.argv[1], 'rb'))).astype(float); u = lambda v: np.clip(v, 0, 1); g = lambda v: u(v) ** 2 * (3 - 2 * u(v)); 行 = []
def run(v):
    m = r = 0
    for q in v: r = r + 1 if q else 0; m = max(m, r)
    return m
def 量(名, a, x, y, 亮, 镜):
    H, W = a.shape; ok = 亮 & (x < 480) & (x + W > 0) & (y < 270) & (y + H > 0); 原 = {}; 露 = {}
    for n, v, see in (('左', a[:, 0], (x > 0) & (x < 480)), ('右', a[:, -1], (x + W > 0) & (x + W < 480)), ('上', a[0], (y > 0) & (y < 270)), ('下', a[-1], (y + H > 0) & (y + H < 270))):
        m = run(v)
        if m >= 6: 原[n] = m
        i = np.nonzero(ok & see)[0]
        if m < 6 or not len(i): continue
        best = (0, None, 0); c = 0
        for j in i[::max(1, len(i) // 200)]:
            vv = v[int(max(0, -y[j])):int(270 - y[j])] if n in '左右' else v[int(max(0, -x[j])):int(480 - x[j])]; m = run(vv)
            if m >= 6: c += 1
            if m > best[0]: best = (m, (int(镜[j, 0]), int(镜[j, 1])), len(i))
        if best[0] >= 6: 露[n] = best
    b = np.pad(a, 1); 直 = max(((run(b[:, k] & ~b[:, k - 1]), k - 1) for k in range(2, W + 1)), default=(0, 0)); 直2 = max(((run(b[:, k] & ~b[:, k + 1]), k - 1) for k in range(1, W)), default=(0, 0))
    行.append((名, (W, H), 原, 露, max(直, 直2), int(ok.sum())))
J = json.load(open(G / 'data/maps/sand_jing.json'))
for w in J['wide']:
    if w.get('look', 'new') != 'new' or w.get('speed', 1) <= 1 or 'add' in w or 'crop' in w or 'with' in w: continue
    t = Image.open(G / w['pic'].removeprefix('res://planets/')).convert('RGBA'); W, H = w['size']
    if 'hang' in w: t = swing.pose(t, w['size'], w['hang'], 0, 0)
    elif t.width > W: t = t.crop((0, 0, W, H))
    a = np.array(t)[..., 3] > 127; H, W = a.shape; cx, cy = S[:, 0], S[:, 1]; k = np.ones(len(S))
    if 'fade_y' in w: f = w['fade_y']; k = g((cy - f[0]) / (f[1] - f[0])) * (1 - g((cy - f[2]) / (f[3] - f[2])))
    d = cx - w['ref']; x = w['at'][0] + d - np.floor(d * w['speed']) - cx; dy = cy - w.get('ref_y', 0); y = np.full(len(S), float(w['at'][1]))
    if 'speed_y' in w: y = y + dy - np.floor(dy * w['speed_y'] + .5)
    y = y - cy; fl = w.get('flat', [0, 0]); y = np.where(fl[0], np.minimum(y, 0), y); y = np.where(fl[1], np.maximum(y, 270 - H), y)
    量(w['pic'][15:-4], a, x, y, k > .3, S)
L = json.load(open(G / 'data/maps/sand_lg.json'))['gou']; ax, ay = L['at'] if isinstance(L['at'], list) else (5440, -3445); C = S - [ax, ay]; C = C[(C[:, 0] >= -20) & (C[:, 0] <= 2300) & (C[:, 1] >= -20) & (C[:, 1] <= 2940)]
for q in L['front']:
    a = np.array(Image.open(G / q['pic'].removeprefix('res://planets/')).convert('RGBA').crop((0, 0, *q['size'])))[..., 3] > 127; cx, cy = C[:, 0], C[:, 1]; x = q['at'][0] - (cx if q['speed'] == [1, 1] else np.floor((cx - q['ref']) * q['speed'][0] + .5)); y = q['at'][1] - cy; ok = np.ones(len(C), bool)
    for n, v in (('cam_x', cx), ('cam_y', cy)):
        if n in q: ok &= (v >= q[n][0]) & (v <= q[n][1])
    if 'edge' in q: ok &= g((cx - q['edge'][0]) / (q['edge'][1] - q['edge'][0])) > .3
    量('凉沟/' + q['n'], a, x, y, ok, C + [ax, ay])
行.sort(key=lambda r: -max([b[0] for b in r[3].values()] or [0])); print(len(S), len(C), '共', len(行), '张；露出来的', sum(bool(r[3]) for r in 行))
T = ['| 图 | 大小 | 图边不透明 | 画面里露出来（长度，镜头） | 图里自画的竖直边 |', '|---|---|---|---|---|'] + [f"| {n} | {s[0]}×{s[1]} | {' '.join(f'{k}{v}' for k, v in o.items()) or '无'} | {'；'.join(f'{k}{v[0]} {v[1]}' for k, v in l.items()) or '无'} | {z[0]}（x {z[1]}） |" for n, s, o, l, z, c in 行]
if len(sys.argv) > 2 and sys.argv[2] != '-': open(sys.argv[2], 'w').write('\n'.join(T) + '\n')
for r in 行:
    if r[3] or r[4][0] >= 10 or not r[5]: print(r[0], r[1], {k: v[:2] for k, v in r[3].items()}, '自画', r[4], '' if r[5] else '不出现')
